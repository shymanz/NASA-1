"""
Space Census: refresh the data behind the "Planets, Stars & Black Holes" dashboard.

Pulls three public catalogs and writes tidy CSVs:
  - NASA Exoplanet Archive (planets and their host stars)
  - GWOSC gravitational-wave event catalog (black-hole mergers)
  - NASA HEASARC X-ray binary catalogs (black holes in the Milky Way)
  - ESA Gaia archive (distances to the nearest black holes, for the fabric map)
  - NASA JPL Horizons (Sun, Moon and planet masses and positions, for the
    gravity map: each body's pull on Earth and the Sun, and orbits)
  - A light map combining all of the above by light-travel time (merger
    redshifts converted with Planck 2018 cosmology)
  - Black-hole collision math (energy released, chirp mass, merger pitch,
    horizon size), what a black hole does to what it meets, and the edge of
    the observable universe
  - arXiv papers about wormholes (none has ever been detected; this maps the
    research record: papers per year and proposed detection methods)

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
import math
import os
import re
import time
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from datetime import datetime, timezone

import requests

EXO_TAP = "https://exoplanetarchive.ipac.caltech.edu/TAP/sync"
HEASARC_TAP = "https://heasarc.gsfc.nasa.gov/xamin/vo/tap/sync"
GWOSC_EVENTS = "https://gwosc.org/eventapi/json/allevents/"
ARXIV_API = "https://export.arxiv.org/api/query"
TIMEOUT = 120

# Bodies heavier than this (solar masses) are treated as black holes.
BH_MIN_MASS = 3.0


# ----------------------------------------------------------------------------
# Helpers
# ----------------------------------------------------------------------------

RETRY_CODES = (408, 429, 500, 502, 503, 504)


def http_get(url, tries=5, **kw):
    """requests.get that waits and retries when a server is slow, busy or drops the connection."""
    for attempt in range(tries):
        try:
            r = requests.get(url, **kw)
            if r.status_code not in RETRY_CODES:
                r.raise_for_status()
                return r
            err = f"HTTP {r.status_code}"
        except (requests.ConnectionError, requests.Timeout) as e:
            err = type(e).__name__
        if attempt == tries - 1:
            raise RuntimeError(f"{url.split('/')[2]} kept failing ({err}) after {tries} tries")
        wait = 10 * (attempt + 1)
        print(f"  {url.split('/')[2]}: {err}, trying again in {wait} s")
        time.sleep(wait)

def exo_query(adql):
    """Run an ADQL query on the Exoplanet Archive and return a list of dicts."""
    r = http_get(EXO_TAP, params={"query": adql, "format": "csv"}, timeout=TIMEOUT)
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
    r = http_get(HEASARC_TAP, params={"REQUEST": "doQuery", "LANG": "ADQL", "QUERY": adql}, timeout=TIMEOUT)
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
    events = http_get(GWOSC_EVENTS, timeout=TIMEOUT).json()["events"]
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

def sky_sep_arcsec(ra1, dec1, ra2, dec2):
    """Angular separation in arcseconds (small-angle, fine for duplicate matching)."""
    dra = (ra1 - ra2) * math.cos(math.radians((dec1 + dec2) / 2))
    return math.hypot(dra, dec1 - dec2) * 3600


def fetch_xray_black_holes(out):
    """Black holes in Milky Way X-ray binaries. Returns the rows (with sky positions) for the map step."""
    print("NASA HEASARC X-ray binaries...")
    rows = []
    for x in heasarc_query("select name, alt_name, ra, dec, lii, bii, type1, type2, type3, type4, m1, m2, orbital_period from ritterlmxb"):
        if "BH" in {str(x[c]).strip() for c in ("type1", "type2", "type3", "type4")}:
            rows.append({"name": str(x["name"]), "other_name": str(x["alt_name"]).replace("--", ""),
                         "catalog": "HEASARC Ritter LMXB", "bh_mass": num(x["m1"]), "companion_mass": num(x["m2"]),
                         "orbital_period_days": num(x["orbital_period"]), "ra": float(x["ra"]), "dec": float(x["dec"]),
                         "l": float(x["lii"]), "b": float(x["bii"]), "distance_pc": None})
    for x in heasarc_query(f'select name, ra, dec, lii, bii, mass_compact_obj, "distance" from hmxbcat2 where mass_compact_obj > {BH_MIN_MASS}'):
        hmxb = {"name": str(x["name"]), "other_name": "", "catalog": "HEASARC HMXB", "bh_mass": num(x["mass_compact_obj"]),
                "companion_mass": None, "orbital_period_days": None, "ra": float(x["ra"]), "dec": float(x["dec"]),
                "l": float(x["lii"]), "b": float(x["bii"]), "distance_pc": num(x["distance"])}
        # Some systems are in both catalogs. Count them once: keep the Ritter entry if it has a
        # mass, otherwise keep this one and record the Ritter name.
        dup = next((r for r in rows if r["catalog"] == "HEASARC Ritter LMXB"
                    and sky_sep_arcsec(r["ra"], r["dec"], hmxb["ra"], hmxb["dec"]) < 60), None)
        if dup and dup["bh_mass"] is not None:
            continue
        if dup:
            hmxb["other_name"] = dup["name"]
            rows.remove(dup)
        rows.append(hmxb)

    rows.sort(key=lambda r: -(r["bh_mass"] or 0))
    cols = ["name", "other_name", "catalog", "bh_mass", "companion_mass", "orbital_period_days"]
    write_csv(f"{out}/xray_black_holes.csv", cols, [[("" if r[c] is None else r[c]) for c in cols] for r in rows])
    return rows


# ----------------------------------------------------------------------------
# Nearest black holes with trustworthy distances (for the fabric map)
# ----------------------------------------------------------------------------

LY_PER_PC = 3.26156
GAIA_TAP = "https://gea.esac.esa.int/tap-server/tap/sync"

# Dormant black holes found by ESA's Gaia: Gaia DR3 source ids, with masses from their discovery papers.
GAIA_DORMANT_BH = [
    ("Gaia BH1", 4373465352415301632, 9.62, "arXiv:2209.06833"),
    ("Gaia BH2", 5870569352746779008, 8.9, "arXiv:2302.07880"),
    ("Gaia BH3", 4318465066420528000, 33, "arXiv:2510.18757"),
]
# A Gaia parallax must be at least this many times its error to be trusted.
MIN_PARALLAX_SNR = 2


def gaia_query(adql):
    r = http_get(GAIA_TAP, params={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql}, timeout=300)
    r.raise_for_status()
    return list(csv.DictReader(io.StringIO(r.text)))


def fetch_bh_map(out, xray_rows):
    print("Gaia distances for the nearest black holes...")
    rows = []
    ids = ",".join(str(sid) for _, sid, _, _ in GAIA_DORMANT_BH)
    gaia = {int(g["source_id"]): g for g in gaia_query(f"SELECT source_id, l, b, parallax FROM gaiadr3.gaia_source WHERE source_id IN ({ids})")}
    for name, sid, mass, ref in GAIA_DORMANT_BH:
        g = gaia[sid]
        rows.append([name, "", "Dormant (Gaia)", mass, round(1000 / float(g["parallax"]) * LY_PER_PC),
                     round(float(g["l"]), 3), round(float(g["b"]), 3), "Gaia DR3 parallax", ref])

    # X-ray binaries: HMXB catalog distances where given, otherwise the nearest Gaia star
    # within 1 arcsec, kept only if its parallax is measured well enough.
    need = [r for r in xray_rows if r["distance_pc"] is None and r["bh_mass"] is not None]
    circles = " OR ".join(f"1=CONTAINS(POINT(g.ra,g.dec),CIRCLE({r['ra']},{r['dec']},1.0/3600))" for r in need)
    matches = gaia_query(
        "SELECT g.ra, g.dec, g.parallax, g.parallax_error, d.r_med_geo FROM gaiadr3.gaia_source g "
        f"JOIN external.gaiaedr3_distance d ON g.source_id = d.source_id WHERE {circles}"
    ) if need else []
    for r in need:
        near = [m for m in matches if sky_sep_arcsec(r["ra"], r["dec"], float(m["ra"]), float(m["dec"])) <= 1.0]
        if not near:
            continue
        m = min(near, key=lambda m: sky_sep_arcsec(r["ra"], r["dec"], float(m["ra"]), float(m["dec"])))
        plx, err = num(m["parallax"]), num(m["parallax_error"])
        if plx and err and plx / err >= MIN_PARALLAX_SNR:
            r["distance_pc"], r["distance_source"] = float(m["r_med_geo"]), "Gaia EDR3 distance (Bailer-Jones)"

    for r in xray_rows:
        if r["distance_pc"] and r["bh_mass"] is not None:
            rows.append([r["name"], r["other_name"] if r["catalog"] != "HEASARC HMXB" else "", "X-ray binary", r["bh_mass"],
                         round(r["distance_pc"] * LY_PER_PC), round(r["l"], 3), round(r["b"], 3),
                         r.get("distance_source", "HEASARC HMXB (Gaia EDR3)"), "HEASARC catalog"])

    rows.sort(key=lambda r: r[4])
    write_csv(f"{out}/bh_map.csv", ["name", "other_name", "kind", "mass", "distance_ly", "gal_l", "gal_b",
                                    "distance_source", "mass_source"], rows)
    return {"nearest_bh": rows[0][0], "nearest_bh_ly": rows[0][4]}


# ----------------------------------------------------------------------------
# Gravity on Earth and the Sun (NASA JPL Horizons + the black-hole map)
# ----------------------------------------------------------------------------

HORIZONS_API = "https://ssd.jpl.nasa.gov/api/horizons.api"
SOLAR_BODIES = [("10", "Sun"), ("301", "Moon"), ("199", "Mercury"), ("299", "Venus"), ("399", "Earth"),
                ("499", "Mars"), ("599", "Jupiter"), ("699", "Saturn"), ("799", "Uranus"), ("899", "Neptune")]
KM_LY = 9.4607304725808e12
KM_AU = 149597870.7
KM_PC = 3.0856775814913673e13
GM_EARTH_MOON = 398600.435436 + 4902.800066   # km^3/s^2, Earth plus Moon
# The Milky Way: Sun-center distance (GRAVITY Collaboration 2019), the Sun's
# circular speed (Eilers et al. 2019) and the mass of Sgr A* (GRAVITY 2019).
GC_DISTANCE_PC = 8178
SUN_GALACTIC_KMS = 229.0
SGR_A_MASS = 4.3e6


def horizons(body, center, day):
    """Header text and the first state vector (km, km/s) of a body seen from a center."""
    params = {"format": "text", "COMMAND": f"'{body}'", "OBJ_DATA": "'YES'", "MAKE_EPHEM": "'YES'",
              "EPHEM_TYPE": "'VECTORS'", "CENTER": f"'500@{center}'", "START_TIME": f"'{day}'",
              "STOP_TIME": f"'{day}T00:01'", "STEP_SIZE": "'1m'", "VEC_TABLE": "'2'", "OUT_UNITS": "'KM-S'"}
    r = http_get(HORIZONS_API, params=params, timeout=TIMEOUT)
    r.raise_for_status()
    text = r.text
    block = text.split("$$SOE")[1]
    pos = [float(v) for v in re.findall(r"(?<!V)[XYZ] *= *([-0-9.E+]+)", block)[:3]]
    vel = [float(v) for v in re.findall(r"V[XYZ] *= *([-0-9.E+]+)", block)[:3]]
    time.sleep(0.5)
    return text, pos, vel


def gm_of(text):
    m = re.search(r"GM[ ,(]*km\^3/s\^2\)? *= *([0-9.]+)", text)
    return float(m.group(1)) if m else None


def orbit(pos, vel, mu):
    """Distance (AU), angle in the ecliptic (deg) and period (days) of an orbit."""
    r = math.sqrt(sum(x * x for x in pos))
    a = 1 / (2 / r - sum(v * v for v in vel) / mu)
    return (round(r / KM_AU, 6 if r < KM_AU / 10 else 4), round(math.degrees(math.atan2(pos[1], pos[0])) % 360, 2),
            round(2 * math.pi * math.sqrt(a ** 3 / mu) / 86400, 2))


def fetch_gravity(out, day):
    """Pull of the Sun, Moon, planets, mapped black holes, Sgr A* and the Galaxy on Earth and the Sun."""
    print("JPL Horizons positions and masses for the solar system...")
    gm, from_earth, from_sun = {}, {}, {}
    for bid, name in SOLAR_BODIES:
        if bid != "399":
            text, pos, vel = horizons(bid, "399", day)
            from_earth[name] = (pos, vel)
            gm[name] = gm_of(text)
        if bid != "10":
            text, pos, vel = horizons(bid, "10", day)
            from_sun[name] = (pos, vel)
            gm[name] = gm[name] if gm.get(name) else gm_of(text)
    gm_sun = gm["Sun"]
    dist = lambda p: math.sqrt(sum(x * x for x in p))
    sun_on_earth = gm_sun / dist(from_earth["Sun"][0]) ** 2 * 1000   # m/s^2

    rows = []

    def add(body, group, mass, d_earth, d_sun, distant=False, orb=("", "", ""), gal=("", "")):
        pe = mass * gm_sun / d_earth ** 2 * 1000 if d_earth else None
        ps = mass * gm_sun / d_sun ** 2 * 1000 if d_sun else None
        g = lambda v: f"{v:.6g}" if v else ""
        rows.append([body, group, g(mass), g(d_earth / KM_LY if d_earth else None), g(pe), g(ps),
                     g(pe / sun_on_earth if pe else None), g(2 * mass * (KM_AU / d_sun) ** 3 if distant else None),
                     *orb, *gal])

    for bid, name in SOLAR_BODIES:
        if name == "Sun":
            add(name, "Solar system", 1, dist(from_earth[name][0]), None, orb=(0, "", ""))
            continue
        if name == "Moon":
            orb = orbit(*from_earth[name], GM_EARTH_MOON)
        else:
            orb = orbit(*from_sun[name], gm_sun + (GM_EARTH_MOON if name == "Earth" else gm[name]))
        add(name, "Solar system", gm[name] / gm_sun, dist(from_earth[name][0]) if name != "Earth" else None,
            dist(from_sun[name][0]), orb=orb)

    with open(f"{out}/bh_map.csv") as f:
        for r in csv.DictReader(f):
            d = float(r["distance_ly"]) * KM_LY
            add(r["name"], "Black hole", float(r["mass"]), d, d, True, gal=(r["gal_l"], r["gal_b"]))

    r0 = GC_DISTANCE_PC * KM_PC
    add("Sgr A* (Milky Way center)", "Black hole", SGR_A_MASS, r0, r0, True, gal=(0, 0))
    add("Milky Way (mass inside the Sun's orbit)", "Galaxy", SUN_GALACTIC_KMS ** 2 * r0 / gm_sun, r0, r0, gal=(0, 0))

    write_csv(f"{out}/gravity.csv", ["body", "group", "mass_suns", "distance_ly", "pull_on_earth", "pull_on_sun",
                                     "vs_sun_on_earth", "tide_vs_sun", "orbit_au", "orbit_angle_deg", "orbit_days",
                                     "gal_l", "gal_b"], rows)
    earth_v = dist(from_sun["Earth"][1])
    write_csv(f"{out}/rotation.csv", ["earth_orbit_speed_kms", "sun_on_earth", "sun_galactic_speed_kms",
                                      "galactic_center_ly", "galactic_pull_on_sun", "galactic_year_myr"],
              [[round(earth_v, 2), f"{sun_on_earth:.4g}", SUN_GALACTIC_KMS, round(r0 / KM_LY),
                f"{SUN_GALACTIC_KMS ** 2 / r0 * 1000:.4g}", round(2 * math.pi * r0 / SUN_GALACTIC_KMS / 3.15576e13, 1)]])
    bh = max((r for r in rows if r[1] == "Black hole" and not r[0].startswith("Sgr")), key=lambda r: float(r[4]))
    return {"strongest_bh_pull": bh[0], "strongest_bh_vs_sun": float(bh[6])}


# ----------------------------------------------------------------------------
# Light map: everything above, by light-travel time
# ----------------------------------------------------------------------------

# Planck 2018 cosmology (flat), used to turn merger redshifts into light-travel time.
H0_KMS_MPC = 67.66
OMEGA_M = 0.30966
C_KMS = 299792.458
MERGER_TYPES = {"BBH": "Two black holes", "BNS": "Two neutron stars", "NSBH": "Neutron star and black hole"}


def _simpson(f, z, n=400):
    h = z / n
    return h / 3 * sum((1 if i in (0, n) else 4 if i % 2 else 2) * f(i * h) for i in range(n + 1))


def _e(z):
    return math.sqrt(OMEGA_M * (1 + z) ** 3 + 1 - OMEGA_M)


def lookback_years(z):
    """How long light from redshift z has traveled, in years."""
    hubble_time_yr = 977.792 / H0_KMS_MPC * 1e9
    return hubble_time_yr * _simpson(lambda x: 1 / ((1 + x) * _e(x)), z)


def redshift_from_distance(d_mpc):
    """Redshift for a luminosity distance in Mpc (bisection)."""
    lo, hi = 0.0, 5.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if (1 + mid) * C_KMS / H0_KMS_MPC * _simpson(lambda x: 1 / _e(x), mid) < d_mpc:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def fetch_light_map(out):
    """One row per documented object with its light-travel distance in light-years."""
    print("Light map (stars with planets, black holes, mergers, the solar system)...")
    rows = []
    with open(f"{out}/gravity.csv") as f:
        for r in csv.DictReader(f):
            if r["group"] == "Solar system" and r["body"] != "Earth":
                rows.append([r["body"], "Solar system", f"{float(r['distance_ly']):.4g}", "", "", ""])
            elif r["body"].startswith("Sgr A*"):
                sgr = [r["body"], "Black hole", round(float(r["distance_ly"])), 0, 0, f"{float(r['mass_suns']):g} Suns"]

    hosts = exo_query("select hostname, max(sy_dist) as d, max(glon) as l, max(glat) as b, max(sy_pnum) as n "
                      "from pscomppars where sy_dist is not null group by hostname")
    for h in hosts:
        n = int(h["n"])
        rows.append([h["hostname"], "Star with planets", f"{float(h['d']) * LY_PER_PC:.5g}", f"{float(h['l']):.2f}",
                     f"{float(h['b']):.2f}", f"{n} planet{'s' if n > 1 else ''}"])

    with open(f"{out}/bh_map.csv") as f:
        for r in csv.DictReader(f):
            rows.append([r["name"], "Black hole", r["distance_ly"], r["gal_l"], r["gal_b"], f"{float(r['mass']):g} Suns"])
    rows.append(sgr)

    with open(f"{out}/gw_mergers.csv") as f:
        for r in csv.DictReader(f):
            z = num(r["redshift"])
            if not z:
                d = num(r["distance_mpc"])
                if not d:
                    continue
                z = redshift_from_distance(d)
            fm = num(r["final_mass"])
            detail = MERGER_TYPES.get(r["type"], r["type"]) + (f" · {fm:g} Suns after merging" if fm else "")
            rows.append([r["event"], "Gravitational-wave merger", f"{lookback_years(z):.4g}", "", "", detail])

    write_csv(f"{out}/light_map.csv", ["name", "kind", "light_years", "gal_l", "gal_b", "detail"], rows)
    farthest = max((r for r in rows if r[1] == "Gravitational-wave merger"), key=lambda r: float(r[2]))
    return {"light_map_objects": len(rows), "farthest_merger": farthest[0], "farthest_merger_years": float(farthest[2])}


# ----------------------------------------------------------------------------
# Black-hole collisions and the edge of the observable universe
# ----------------------------------------------------------------------------

OMEGA_R = 9.14e-5               # radiation (photons and neutrinos), Planck 2018
CMB_REDSHIFT = 1089.8
G_SI = 6.6743e-11
C_SI = 299792458.0
M_SUN_KG = 1.98847e30
GLY_PER_MPC = 3.26156e-3
HORIZON_KM_PER_SUN = 2.953
# Black holes and objects for the "what a black hole does to what it meets" table:
# (name, mass in Suns) and (name, mass in Suns, radius in km).
ENCOUNTER_BLACK_HOLES = [("Gaia BH1", 9.62), ("Gaia BH3", 33), ("GW231123 remnant", 222), ("Sgr A*", 4.3e6)]
ENCOUNTER_OBJECTS = [("Earth", 3.0035e-6, 6371), ("The Sun", 1, 695700), ("A neutron star", 1.4, 12)]


def _e_rad(z):
    return math.sqrt(OMEGA_R * (1 + z) ** 4 + OMEGA_M * (1 + z) ** 3 + 1 - OMEGA_M - OMEGA_R)


def _ln_integral(f, z, n=2000):
    """Integrate f(z) dz from 0 to z, stepping evenly in ln(1+z) so very large z works."""
    return _simpson(lambda u: f(math.exp(u) - 1) * math.exp(u), math.log(1 + z), n)


def distance_now_gly(z):
    """How far away, today, is the place whose light we see at redshift z (comoving distance)."""
    return C_KMS / H0_KMS_MPC * GLY_PER_MPC * _ln_integral(lambda x: 1 / _e_rad(x), z)


def light_travel_gyr(z):
    """How long light from redshift z has traveled, in billions of years (with radiation)."""
    return 977.792 / H0_KMS_MPC * _ln_integral(lambda x: 1 / ((1 + x) * _e_rad(x)), z)


def fetch_collisions(out):
    """Collision math for every merger, black-hole encounters, and the edge of the observable universe."""
    print("Collision math and the edge of the observable universe...")
    msun_joules = M_SUN_KG * C_SI ** 2
    rows = []
    with open(f"{out}/gw_mergers.csv") as f:
        for r in csv.DictReader(f):
            m1, m2, mf, z = num(r["mass_1"]), num(r["mass_2"]), num(r["final_mass"]), num(r["redshift"])
            if not (m1 and m2) or z is None:
                continue
            total = m1 + m2
            radiated = total - mf if mf else None
            chirp = (m1 * m2) ** 0.6 / total ** 0.2
            freq = C_SI ** 3 / (6 ** 1.5 * math.pi * G_SI * total * M_SUN_KG)
            horizon = 2 * G_SI * (mf or total) * M_SUN_KG / C_SI ** 2 / 1000
            travel = float(f"{lookback_years(z):.4g}")
            now = float(f"{distance_now_gly(z) * 1e9:.4g}")
            rows.append([r["event"], MERGER_TYPES.get(r["type"], r["type"]), m1, m2, mf if mf else "",
                         f"{radiated:.3g}" if radiated else "", f"{radiated * msun_joules:.3g}" if radiated else "",
                         f"{chirp:.3g}", f"{freq:.0f}", f"{horizon:.0f}", r["redshift"], f"{travel:.4g}", f"{now:.4g}",
                         f"{now / 1e9:.3g}", f"{travel / 1e9:.3g}"])
    write_csv(f"{out}/collisions.csv", ["event", "type", "mass_1", "mass_2", "final_mass", "radiated_suns",
                                        "radiated_joules", "chirp_mass", "merger_freq_hz", "horizon_km", "redshift",
                                        "light_years", "distance_now_ly", "distance_now_gly", "travel_gyr"], rows)

    encounters = []
    for bh, mass in ENCOUNTER_BLACK_HOLES:
        horizon = HORIZON_KM_PER_SUN * mass
        for obj, m_obj, radius in ENCOUNTER_OBJECTS:
            tidal = radius * (mass / m_obj) ** (1 / 3)
            outcome = "Torn apart before reaching the horizon" if tidal > horizon else "Swallowed whole"
            encounters.append([bh, mass, obj, f"{horizon:.4g}", f"{tidal:.4g}", outcome])
    write_csv(f"{out}/encounters.csv", ["black_hole", "mass_suns", "object", "horizon_km", "tidal_radius_km", "outcome"],
              encounters)

    big_z = 1e8   # effectively the Big Bang
    edge = distance_now_gly(big_z)
    write_csv(f"{out}/universe_edge.csv", ["age_gyr", "edge_now_gly", "cmb_now_gly", "cmb_light_years_gyr", "cmb_redshift"],
              [[round(light_travel_gyr(big_z), 2), round(edge, 1), round(distance_now_gly(CMB_REDSHIFT), 1),
                round(light_travel_gyr(CMB_REDSHIFT), 2), CMB_REDSHIFT]])
    top = max((r for r in rows if r[5]), key=lambda r: float(r[5]))
    return {"most_energetic": top[0], "most_energetic_suns": float(top[5]), "universe_edge_gly": round(edge, 1)}


# ----------------------------------------------------------------------------
# Wormholes (research record from arXiv)
# ----------------------------------------------------------------------------

ATOM = "{http://www.w3.org/2005/Atom}"
OPENSEARCH = "{http://a9.com/-/spec/opensearch/1.1/}"

# Kinds of observation a paper might propose, matched against title + abstract.
WORMHOLE_TESTS = {
    "Gravitational lensing": r"lensing|microlens|einstein ring",
    "Gravitational waves & echoes": r"gravitational.wave|\becho|ligo|quasinormal|ringdown",
    "Black-hole shadow images (EHT)": r"\bshadow|event horizon telescope|\bEHT\b",
    "Accretion disks & X-ray spectra": r"accretion|x-ray|iron line|thin disk|disk spectr",
    "Stars orbiting Sgr A*": r"sgr ?a|sagittarius|galactic cent|s2 star|S-stars",
    "Quasars, AGN & gamma-ray bursts": r"quasar|\bAGN\b|active galactic|gamma.ray burst|\bGRB",
}
OBSERVATIONAL = r"observ|detect|signature|candidate|distinguish|constrain|test|search|mimick|imprint"

# Hand-picked papers that searched real data for a wormhole or proposed a concrete
# test. Target/data/outcome are short summaries of each paper's abstract.
WORMHOLE_SEARCHES = [
    ["astro-ph/9904399", 1999, "Gamma-ray bursts", "631 burst light curves from BATSE on NASA's Compton Gamma Ray Observatory", "yes", "Search with real data", "No wormhole microlensing seen; result limits how many could exist"],
    ["1007.3620", 2010, "Soft gamma repeaters", "Known repeating gamma-ray sources", "", "Search with real data", "Known repeaters ruled out as wormhole candidates"],
    ["1303.1301", 2013, "Distant quasars", "About 50,000 quasars in the SDSS Quasar Lens Search", "", "Search with real data", "No wormhole-lensed quasars; first upper limit on how common they are"],
    ["1304.5691", 2013, "Sgr A* and nearby galaxy centers", "Proposed test for radio imaging (later the Event Horizon Telescope)", "", "Proposed test", "Black holes and wormholes should cast clearly different shadows"],
    ["1603.07448", 2016, "Bright active galaxies", "Simulated Suzaku X-ray spectra (JAXA with NASA)", "yes", "Proposed test", "X-ray missions of the time could not tell the two apart"],
    ["1912.03868", 2019, "Core of galaxy MCG-6-30-15", "XMM-Newton and NASA NuSTAR X-ray spectra", "yes", "Search with real data", "Black hole and wormhole models fit equally well: undecided"],
    ["2007.12184", 2020, "Black hole in a triple star system", "Published orbits of its two companion stars", "", "Search with real data", 'No pull from "the other side" detected; tightest limit so far'],
    ["2008.09411", 2020, "Active galactic nuclei", "Predicted gamma-ray spectrum", "", "Proposed test", "Colliding inflows inside a wormhole would give a distinctive gamma-ray signal"],
    ["2402.16460", 2024, "Magnetized accreting wormholes", "Predicted spectral lines and polarization", "", "Proposed test", "Bright but unpolarized cyclotron lines would be a wormhole signature"],
    ["2602.01615", 2026, "GW231123, the heaviest merger above", "LIGO-Virgo-KAGRA gravitational-wave data", "", "Search with real data", "Echo model scored slightly higher but not robustly: no evidence for a wormhole"],
    ["2604.01752", 2026, "Quiet binary stars and the Galactic center", "Simulated star orbits", "", "Proposed test", "Estimates how a hidden mass behind a wormhole would tug a companion star"],
]


# ----------------------------------------------------------------------------
# Echo map: the universe measured by echoes
# ----------------------------------------------------------------------------

VIZIER_ASU = ["https://vizier.cfa.harvard.edu/viz-bin/asu-tsv", "https://vizier.cds.unistra.fr/viz-bin/asu-tsv"]
SDSS_RM = "J/ApJ/851/21"   # Grier et al. 2017, SDSS reverberation-mapping project, first-year lags

# Bodies whose distances have been measured by bouncing radar or laser light off them.
RADAR_TARGETS = {
    "Moon": "Laser: Apollo retroreflectors, ranged to millimeters",
    "Mercury": "Radar: tested Einstein's delay of light near the Sun",
    "Venus": "Radar: first planet echo (1961), fixed the size of the solar system",
    "Mars": "Radar: surface and ice mapping",
    "Jupiter": "Radar: echoes from its icy moons",
    "Saturn": "Radar: echoes from its rings and Titan",
}

# Light echoes: a flash reflecting off dust reaches us later than the flash itself.
# [name, light-years, galactic l, b, extra light-years of path (echo delay in years), what it showed, source]
LIGHT_ECHOES = [
    ["RS Puppis", 6500, 252.4, -0.2, None, "A pulsing star whose 41-day light echoes in its dust measured its distance to 1%", "Kervella et al. 2008"],
    ["Eta Carinae", 7500, 287.6, -0.6, 160, "Echoes of its 1840s Great Eruption, seen again 160 years later", "Rest et al. 2012"],
    ["Tycho's supernova (1572)", 9000, 120.1, 1.4, 436, "The 1572 explosion's echo showed it was a white dwarf blowing up (type Ia)", "Krause et al. 2008"],
    ["Cassiopeia A supernova (about 1680)", 11000, 111.7, -2.1, 330, "An echo revealed the spectrum of a supernova nobody recorded seeing", "Krause et al. 2008; Rest et al. 2008"],
    ["V838 Monocerotis", 19900, 217.8, 1.0, 4, "Its 2002 outburst lit up shells of dust, which Hubble watched expand; the echo gave its distance", "Sparks et al. 2008"],
    ["Supernova 1987A", 168000, 279.7, -31.9, 1, "Rings of echoes from dust sheets in front of it in the Large Magellanic Cloud", "Crotts 1988"],
]

# DESI DR2 baryon acoustic oscillations (arXiv:2503.14738, Table 4): the "sound echo" of the Big Bang.
# [tracer, z_eff, DV/rd, err, DM/rd, err, DH/rd, err]
DESI_DR2_BAO = [
    ["Bright galaxies (BGS)", 0.295, 7.942, 0.075, None, None, None, None],
    ["Red galaxies 1 (LRG1)", 0.510, 12.720, 0.099, 13.588, 0.167, 21.863, 0.425],
    ["Red galaxies 2 (LRG2)", 0.706, 16.050, 0.110, 17.351, 0.177, 19.455, 0.330],
    ["Red and star-forming galaxies (LRG3+ELG1)", 0.934, 19.721, 0.091, 21.576, 0.152, 17.641, 0.193],
    ["Star-forming galaxies (ELG2)", 1.321, 24.252, 0.174, 27.601, 0.318, 14.176, 0.221],
    ["Quasars (QSO)", 1.484, 26.055, 0.398, 30.512, 0.760, 12.817, 0.516],
    ["Quasar light through gas (Lyman-alpha)", 2.330, 31.267, 0.256, 38.988, 0.531, 8.632, 0.101],
]
SOUND_HORIZON_MPC = 147.05    # r_d for Planck 2018, as DESI quotes it
LY_PER_MPC = 3.26156e6


def vizier_table(source, columns, where=None):
    """A VizieR table as a list of dicts, from the Harvard mirror (falling back to CDS)."""
    params = {"-source": source, "-out.max": "unlimited", "-out": ",".join(columns)}
    params.update(where or {})
    last = None
    for url in VIZIER_ASU:
        try:
            text = http_get(url, params=params, timeout=TIMEOUT, tries=3).text
        except RuntimeError as e:
            last = e
            continue
        lines = [ln for ln in text.splitlines() if ln and not ln.startswith("#")]
        if len(lines) < 3:
            continue
        head = [h.strip() for h in lines[0].split("\t")]
        return [dict(zip(head, (v.strip() for v in ln.split("\t")))) for ln in lines[3:]]
    raise RuntimeError(f"VizieR table {source} unavailable ({last})")


def _galactic(ra, dec):
    from astropy.coordinates import SkyCoord
    g = SkyCoord(ra=ra, dec=dec, unit="deg").galactic
    return round(g.l.deg, 2), round(g.b.deg, 2)


def fetch_echo_map(out):
    """Everything whose distance or size we know from an echo, from radar pings to the Big Bang's sound."""
    print("Echo map (radar, light echoes, black-hole echoes, the Big Bang's sound echo)...")
    year_s = 3.15576e7   # light covers one light-year per year
    rows = []

    with open(f"{out}/gravity.csv") as f:
        grav = {r["body"]: r for r in csv.DictReader(f)}
    for body, note in RADAR_TARGETS.items():
        r = grav.get(body)
        if not r:
            continue
        ly = float(r["distance_ly"])
        rows.append(["Radar or laser echo", body, f"{ly:.4g}", r["gal_l"], r["gal_b"],
                     f"{2 * ly * year_s:.4g}", f"{note}. Today the echo returns {2 * ly * year_s:,.1f} s after the ping."])

    for name, ly, l, b, delay_yr, note, src in LIGHT_ECHOES:
        rows.append(["Light echo", name, ly, l, b, f"{delay_yr * year_s:.4g}" if delay_yr else "", f"{note} ({src})."])

    rm = vizier_table(SDSS_RM + "/results", ["RMID", "z", "tau", "MBH", "Band"], {"Band": "Hb"})
    pos = {r["RMID"]: r for r in vizier_table(SDSS_RM + "/table1", ["RMID", "RAJ2000", "DEJ2000"])}
    for r in rm:
        p = pos.get(r["RMID"])
        if not p or not r.get("tau"):
            continue
        z, tau, m = float(r["z"]), float(r["tau"]), float(r["MBH"]) * 1e7
        l, b = _galactic(float(p["RAJ2000"]), float(p["DEJ2000"]))
        rows.append(["Black-hole echo (reverberation)", f"SDSS-RM quasar {r['RMID']}", f"{lookback_years(z):.4g}", l, b,
                     f"{tau * 86400:.4g}",
                     f"Its glowing gas echoes the black hole's flicker {tau:g} days later, so the gas is {tau:g} light-days out, "
                     f"and the black hole weighs about {m / 1e6:,.0f} million Suns (redshift {z:g}; Grier et al. 2017)."])

    bao = []
    for name, z, dv, dv_e, dm, dm_e, dh, dh_e in DESI_DR2_BAO:
        model_dm = distance_now_gly(z) * 1e9 / LY_PER_MPC          # comoving distance in Mpc, Planck 2018
        model_dh = C_KMS / H0_KMS_MPC / _e_rad(z)
        if dm is not None:
            measured, model, what = dm * SOUND_HORIZON_MPC, model_dm, "comoving distance"
        else:
            measured, model, what = dv * SOUND_HORIZON_MPC, (z * model_dm ** 2 * model_dh) ** (1 / 3), "averaged distance"
        bao.append([name, z, dv, dv_e, dm if dm is not None else "", dm_e if dm_e is not None else "",
                    dh if dh is not None else "", dh_e if dh_e is not None else "",
                    f"{measured * LY_PER_MPC / 1e9:.4g}", f"{model * LY_PER_MPC / 1e9:.4g}",
                    f"{100 * (measured / model - 1):+.1f}", what])
        rows.append(["Big Bang sound echo (DESI)", name, f"{lookback_years(z):.4g}", "", "", "",
                     f"The Big Bang's frozen sound ripple ({SOUND_HORIZON_MPC * LY_PER_MPC / 1e6:,.0f} million light-years across "
                     f"today) used as a ruler: the {what} measures {measured * LY_PER_MPC / 1e9:.2f} billion light-years "
                     f"(DESI DR2, redshift {z})."])

    if os.path.exists(f"{out}/echoes.csv") and os.path.exists(f"{out}/collisions.csv"):
        with open(f"{out}/collisions.csv") as f:
            dist = {r["event"]: r["light_years"] for r in csv.DictReader(f)}
        with open(f"{out}/echoes.csv") as f:
            for r in csv.DictReader(f):
                if r["event"] in dist:
                    rows.append(["Gravitational-wave echo search", r["event"], dist[r["event"]], "", "",
                                 r["predicted_delay_s"],
                                 f"Listened for echoes {r['predicted_delay_s']} s apart after the merger: "
                                 f"{r['verdict'].lower()} (p = {r['p_value']})."])

    write_csv(f"{out}/echo_map.csv", ["kind", "name", "light_years", "gal_l", "gal_b", "echo_seconds", "detail"], rows)
    write_csv(f"{out}/bao_echo.csv", ["tracer", "z_eff", "dv_over_rd", "dv_err", "dm_over_rd", "dm_err", "dh_over_rd",
                                      "dh_err", "echo_distance_gly", "model_distance_gly", "difference_pct", "distance_kind"], bao)
    return {"echo_map_objects": len(rows), "reverberation_quasars": sum(r[0].startswith("Black-hole") for r in rows)}


def arxiv_page(query, start, size):
    """One page of arXiv results, sorted oldest first. arXiv asks for ~3 s between calls."""
    params = {"search_query": query, "start": start, "max_results": size,
              "sortBy": "submittedDate", "sortOrder": "ascending"}
    for attempt in range(5):
        try:
            r = requests.get(ARXIV_API, params=params, timeout=TIMEOUT,
                             headers={"User-Agent": "space-census-script"})
            r.raise_for_status()
            time.sleep(3.5)
            return ET.fromstring(r.content)
        except (requests.RequestException, ET.ParseError) as e:
            print(f"  arXiv retry {attempt + 1}: {e}")
            time.sleep(10)
    raise RuntimeError("arXiv API kept failing")


def fetch_wormholes(out):
    print("arXiv wormhole papers (takes ~30 s)...")
    papers, start, total = [], 0, None
    while total is None or start < total:
        feed = arxiv_page("ti:wormhole", start, 500)
        total = int(feed.find(OPENSEARCH + "totalResults").text)
        entries = feed.findall(ATOM + "entry")
        if not entries:
            break
        for e in entries:
            papers.append({
                "year": e.find(ATOM + "published").text[:4],
                "text": " ".join((e.find(ATOM + "title").text + " " + e.find(ATOM + "summary").text).split()),
                "astro": any(c.get("term", "").startswith("astro-ph") for c in e.findall(ATOM + "category")),
            })
        start += len(entries)

    by_year = defaultdict(lambda: [0, 0])
    for p in papers:
        by_year[p["year"]][0] += 1
        by_year[p["year"]][1] += p["astro"]
    write_csv(f"{out}/wormhole_papers_by_year.csv", ["year", "papers", "astronomy_papers", "theory_papers"],
              [[y, n, a, n - a] for y, (n, a) in sorted(by_year.items())])

    tests = Counter()
    for p in papers:
        if re.search(OBSERVATIONAL, p["text"], re.I):
            for name, rx in WORMHOLE_TESTS.items():
                if re.search(rx, p["text"], re.I):
                    tests[name] += 1
    write_csv(f"{out}/wormhole_tests.csv", ["test", "papers"], tests.most_common())

    write_csv(f"{out}/wormhole_searches.csv",
              ["arxiv_id", "year", "target", "data", "nasa_data", "kind", "outcome", "url"],
              [r + ["https://arxiv.org/abs/" + r[0]] for r in WORMHOLE_SEARCHES])
    return {"wormhole_papers": len(papers), "wormholes_confirmed": 0}


# ----------------------------------------------------------------------------

def run_census(out="space_census_data", skip_wormholes=False, echoes=False):
    """Pull every catalog into CSVs in `out` and return the summary."""
    os.makedirs(out, exist_ok=True)
    now = datetime.now(timezone.utc)
    summary = {"pulled_at": now.isoformat(timespec="seconds")}
    summary.update(fetch_exoplanets(out, now.year))
    summary.update(fetch_gw(out))
    xray_rows = fetch_xray_black_holes(out)
    summary["xray_bh"] = len(xray_rows)
    summary.update(fetch_bh_map(out, xray_rows))
    summary.update(fetch_gravity(out, now.strftime("%Y-%m-%d")))
    summary.update(fetch_light_map(out))
    summary.update(fetch_collisions(out))
    if not skip_wormholes:
        summary.update(fetch_wormholes(out))
    if echoes:
        print("Searching LIGO data for black-hole echoes (a few minutes)...")
        from gw_echoes import fetch_echoes
        rows = fetch_echoes(out)
        summary["echo_events"] = len(rows)
        summary["echo_min_p"] = min((r["p_value"] for r in rows), default=None)
    try:
        summary.update(fetch_echo_map(out))
    except (RuntimeError, OSError) as e:
        print(f"  echo map skipped: {e}")

    with open(f"{out}/summary.json", "w") as f:
        json.dump(summary, f, indent=2)

    print()
    print(f"Confirmed exoplanets:     {summary['planets']:,} around {summary['host_stars']:,} stars")
    print(f"New in {now.year}:              {summary['this_year']:,}")
    print(f"Black-hole mergers:       {summary['bbh']:,} (heaviest: {summary['heaviest']}, {summary['heaviest_mass']} solar masses)")
    print(f"X-ray binary black holes: {summary['xray_bh']:,}")
    print(f"Nearest black hole:       {summary['nearest_bh']}, {summary['nearest_bh_ly']:,} light-years")
    print(f"Strongest black-hole pull: {summary['strongest_bh_pull']}, {summary['strongest_bh_vs_sun']:.1e} of the Sun's")
    print(f"Light map:                {summary['light_map_objects']:,} objects, farthest {summary['farthest_merger']} "
          f"({summary['farthest_merger_years'] / 1e9:.1f} billion light-years)")
    print(f"Most energetic collision: {summary['most_energetic']}, {summary['most_energetic_suns']:g} Suns into gravitational waves")
    print(f"Edge of the observable universe: {summary['universe_edge_gly']} billion light-years away today")
    if "wormhole_papers" in summary:
        print(f"Wormhole papers on arXiv: {summary['wormhole_papers']:,} (confirmed wormholes: 0)")
    if summary.get("echo_events"):
        print(f"Echo search:              {summary['echo_events']} mergers, lowest p-value {summary['echo_min_p']}")
    print(f"\nCSVs saved in {os.path.abspath(out)}")
    return summary


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", default="space_census_data", help="output folder (default: space_census_data)")
    ap.add_argument("--skip-wormholes", action="store_true", help="skip the slower arXiv wormhole pull")
    ap.add_argument("--echoes", action="store_true",
                    help="also search LIGO strain data for black-hole echoes (needs numpy, scipy, h5py)")
    args = ap.parse_args()
    run_census(args.out, args.skip_wormholes, args.echoes)


if __name__ == "__main__":
    main()
