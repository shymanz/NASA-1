"""
Space Census: refresh the data behind the "Planets, Stars & Black Holes" dashboard.

Pulls three public catalogs and writes tidy CSVs:
  - NASA Exoplanet Archive (planets and their host stars)
  - GWOSC gravitational-wave event catalog (black-hole mergers)
  - NASA HEASARC X-ray binary catalogs (black holes in the Milky Way)

No API key needed. Requires: requests, astropy
    pip install requests astropy

Usage:
    python space_census.py                # writes to ./space_census_data
    python space_census.py --out mydir
"""

import argparse
import csv
import io
import json
import os
from collections import Counter
from datetime import datetime, timezone

import requests

EXO_TAP = "https://exoplanetarchive.ipac.caltech.edu/TAP/sync"
HEASARC_TAP = "https://heasarc.gsfc.nasa.gov/xamin/vo/tap/sync"
GWOSC_EVENTS = "https://gwosc.org/eventapi/json/allevents/"
TIMEOUT = 120

# Bodies heavier than this (solar masses) are treated as black holes.
BH_MIN_MASS = 3.0


# ----------------------------------------------------------------------------
# Helpers
# ----------------------------------------------------------------------------

def exo_query(adql):
    """Run an ADQL query on the Exoplanet Archive and return a list of dicts."""
    r = requests.get(EXO_TAP, params={"query": adql, "format": "csv"}, timeout=TIMEOUT)
    r.raise_for_status()
    if r.text.lstrip().startswith("<"):
        raise RuntimeError(f"Exoplanet Archive error for query:\n{adql}\n{r.text[:500]}")
    return list(csv.DictReader(io.StringIO(r.text)))


def heasarc_query(adql):
    """Run an ADQL query on HEASARC. It only returns binary VOTables, so astropy parses them."""
    try:
        from astropy.io.votable import parse_single_table
    except ImportError as e:
        raise SystemExit("astropy is required for the HEASARC catalogs: pip install astropy") from e
    r = requests.get(HEASARC_TAP, params={"REQUEST": "doQuery", "LANG": "ADQL", "QUERY": adql}, timeout=TIMEOUT)
    r.raise_for_status()
    return parse_single_table(io.BytesIO(r.content)).to_table()


def num(v):
    """Convert a catalog value to float, or None if it is blank/masked."""
    if v is None:
        return None
    s = str(v).strip()
    if s in ("", "--", "nan"):
        return None
    try:
        return float(s)
    except ValueError:
        return None


def write_csv(path, header, rows):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(f"  wrote {os.path.basename(path)} ({len(rows)} rows)")


# ----------------------------------------------------------------------------
# Exoplanets and host stars
# ----------------------------------------------------------------------------

def spectral_class(spectype, teff):
    s = (spectype or "").strip()
    if s and s[0] in "OBAFGKMD":
        return s[0]
    if s and s[0] in "LTY":
        return "LTY"
    t = num(teff)
    if t is None:
        return "?"
    for limit, c in [(30000, "O"), (10000, "B"), (7500, "A"), (6000, "F"), (5200, "G"), (3700, "K"), (2400, "M")]:
        if t >= limit:
            return c
    return "LTY"


STAR_LABELS = [
    ("O", "O (hottest)"), ("B", "B"), ("A", "A"), ("F", "F"), ("G", "G (Sun-like)"),
    ("K", "K"), ("M", "M (red dwarf)"), ("LTY", "Brown dwarf"), ("D", "White dwarf"), ("?", "Unclassified"),
]


def fetch_exoplanets(out, this_year):
    print("NASA Exoplanet Archive...")
    t = exo_query("select count(*) as n, count(distinct hostname) as hosts, count(distinct sy_name) as systems from pscomppars")[0]
    write_csv(f"{out}/exo_totals.csv", ["planets", "host_stars", "systems"], [[t["n"], t["hosts"], t["systems"]]])

    by_year = exo_query("select disc_year, count(*) as n from pscomppars group by disc_year order by disc_year")
    write_csv(f"{out}/exo_by_year.csv", ["year", "planets"], [[r["disc_year"], r["n"]] for r in by_year if r["disc_year"]])

    methods = exo_query("select discoverymethod, count(*) as n from pscomppars group by discoverymethod order by n desc")
    write_csv(f"{out}/exo_methods.csv", ["method", "planets"], [[r["discoverymethod"], r["n"]] for r in methods])

    cols = ["pl_name", "hostname", "disc_year", "disc_pubdate", "discoverymethod", "disc_facility",
            "pl_rade", "pl_bmasse", "pl_orbper", "pl_eqt", "sy_dist", "st_teff"]
    recent = exo_query(f"select {','.join(cols)} from pscomppars where disc_year >= {this_year - 1}")
    recent.sort(key=lambda r: r["disc_pubdate"] or "", reverse=True)
    write_csv(f"{out}/exo_recent.csv", cols, [[r[c] for c in cols] for r in recent])

    cols = ["pl_name", "hostname", "pl_rade", "pl_bmasse", "pl_eqt", "pl_insol", "sy_dist", "disc_year"]
    temperate = exo_query(
        f"select {','.join(cols)} from pscomppars "
        "where pl_rade between 0.5 and 1.6 and pl_insol between 0.3 and 1.7 order by sy_dist"
    )
    write_csv(f"{out}/exo_temperate.csv", cols, [[r[c] for c in cols] for r in temperate])

    hosts = {}
    for r in exo_query("select hostname, st_spectype, st_teff, sy_pnum from pscomppars"):
        hosts.setdefault(r["hostname"], r)
    classes = Counter(spectral_class(h["st_spectype"], h["st_teff"]) for h in hosts.values())
    write_csv(f"{out}/stars_by_class.csv", ["spectral_class", "label", "host_stars"],
              [[k, label, classes[k]] for k, label in STAR_LABELS if classes.get(k)])
    sizes = Counter(int(h["sy_pnum"]) for h in hosts.values() if h["sy_pnum"])
    write_csv(f"{out}/stars_by_planet_count.csv", ["planets_in_system", "host_stars"], [[k, sizes[k]] for k in sorted(sizes)])

    return {"planets": int(t["n"]), "host_stars": int(t["hosts"]),
            "this_year": next((int(r["n"]) for r in by_year if r["disc_year"] == str(this_year)), 0)}


# ----------------------------------------------------------------------------
# Gravitational-wave mergers
# ----------------------------------------------------------------------------

def merger_type(m1, m2):
    if m1 is None or m2 is None:
        return None
    if m2 >= BH_MIN_MASS:
        return "BBH"
    if m1 < BH_MIN_MASS:
        return "BNS"
    return "NSBH"


def fetch_gw(out):
    print("GWOSC gravitational-wave events...")
    events = requests.get(GWOSC_EVENTS, timeout=TIMEOUT).json()["events"]
    skip = ("marginal", "auxiliary", "Preliminary", "Initial_LIGO")
    latest = {}
    for e in events.values():
        if any(s in e["catalog.shortName"] for s in skip):
            continue
        name = e["commonName"]
        if name not in latest or e["version"] > latest[name]["version"]:
            latest[name] = e

    rows = []
    for e in latest.values():
        m1, m2 = num(e.get("mass_1_source")), num(e.get("mass_2_source"))
        kind = merger_type(m1, m2)
        if kind is None:
            continue  # some catalogs list events without masses
        rows.append([e["commonName"], e["catalog.shortName"], kind, m1, m2,
                     num(e.get("final_mass_source")), num(e.get("luminosity_distance")), num(e.get("redshift"))])
    rows.sort(key=lambda r: -(r[5] or 0))
    write_csv(f"{out}/gw_mergers.csv",
              ["event", "catalog", "type", "mass_1", "mass_2", "final_mass", "distance_mpc", "redshift"],
              [[("" if v is None else v) for v in r] for r in rows])
    return {"bbh": sum(r[2] == "BBH" for r in rows), "heaviest": rows[0][0] if rows else None,
            "heaviest_mass": rows[0][5] if rows else None}


# ----------------------------------------------------------------------------
# X-ray binary black holes (Milky Way)
# ----------------------------------------------------------------------------

def fetch_xray_black_holes(out):
    print("NASA HEASARC X-ray binaries...")
    rows = []
    for x in heasarc_query("select name, alt_name, type1, type2, type3, type4, m1, m2, orbital_period from ritterlmxb"):
        if "BH" in {str(x[c]).strip() for c in ("type1", "type2", "type3", "type4")}:
            rows.append([str(x["name"]), str(x["alt_name"]).replace("--", ""), "HEASARC Ritter LMXB",
                         num(x["m1"]), num(x["m2"]), num(x["orbital_period"])])
    for x in heasarc_query(f"select name, mass_compact_obj from hmxbcat2 where mass_compact_obj > {BH_MIN_MASS}"):
        rows.append([str(x["name"]), "", "HEASARC HMXB", num(x["mass_compact_obj"]), None, None])
    rows.sort(key=lambda r: -(r[3] or 0))
    write_csv(f"{out}/xray_black_holes.csv",
              ["name", "other_name", "catalog", "bh_mass", "companion_mass", "orbital_period_days"],
              [[("" if v is None else v) for v in r] for r in rows])
    return {"xray_bh": len(rows)}


# ----------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", default="space_census_data", help="output folder (default: space_census_data)")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    now = datetime.now(timezone.utc)
    summary = {"pulled_at": now.isoformat(timespec="seconds")}
    summary.update(fetch_exoplanets(args.out, now.year))
    summary.update(fetch_gw(args.out))
    summary.update(fetch_xray_black_holes(args.out))

    with open(f"{args.out}/summary.json", "w") as f:
        json.dump(summary, f, indent=2)

    print()
    print(f"Confirmed exoplanets:     {summary['planets']:,} around {summary['host_stars']:,} stars")
    print(f"New in {now.year}:              {summary['this_year']:,}")
    print(f"Black-hole mergers:       {summary['bbh']:,} (heaviest: {summary['heaviest']}, {summary['heaviest_mass']} solar masses)")
    print(f"X-ray binary black holes: {summary['xray_bh']:,}")
    print(f"\nCSVs saved in {os.path.abspath(args.out)}")


if __name__ == "__main__":
    main()
