"""Build the project's public GitHub Pages site into docs/.

Reads the census output (space_census_data/), the theory documents in docs/, and
writes a static site: a home page with figures and findings, the theory paper and
math with rendered equations, a data page with every CSV, and the interactive
spacetime grid (already in docs/).

    venv/bin/pip install matplotlib markdown
    venv/bin/python NASA/space_census.py --echoes      # refresh the data first
    venv/bin/python NASA/build_site.py

GitHub Pages serves docs/ on the main branch.
"""
import csv
import html
import json
import math
import os
import re
import shutil
import sys
import zlib
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "space_census_data")
DOCS = os.path.join(ROOT, "docs")
REPO = "https://github.com/shymanz/NASA-1"
DASHBOARD = "https://claude.ai/artifact/4RQ8We1skovDB19a98vYqR"
RELEASES = REPO + "/releases/latest"

# Colours shared with spacetime_grid.html
BG, PANEL, INK, MUTED, LINE = "#04060d", "#0b1020", "#e9eefc", "#9aa6c4", "#1c2540"
GRID, GOLD, VIOLET, ROSE, TEAL, AMBER = "#a9c4ff", "#ffc861", "#9a7bff", "#ff5d7a", "#3fe0c5", "#ffa36b"

DATASETS = {
    "exo_totals.csv": "Confirmed exoplanets, host stars and planetary systems (NASA Exoplanet Archive).",
    "exo_by_year.csv": "Exoplanets confirmed each year.",
    "exo_methods.csv": "Exoplanets by discovery method.",
    "exo_recent.csv": "Planets confirmed in the last two years, with size, mass, orbit and host star.",
    "exo_temperate.csv": "Small planets that receive about as much starlight as Earth.",
    "stars_by_class.csv": "Host stars by spectral class.",
    "stars_by_planet_count.csv": "Host stars by number of known planets.",
    "gw_mergers.csv": "Every gravitational-wave merger in GWOSC: masses, distance, redshift.",
    "xray_black_holes.csv": "Black holes in X-ray binaries (NASA HEASARC).",
    "bh_map.csv": "The nearest black holes with Gaia distances and galactic positions.",
    "gravity.csv": "Pull of the Sun, planets, nearby black holes and the Milky Way on Earth (JPL Horizons).",
    "rotation.csv": "Earth's and the Sun's motion: orbital speeds and the galactic year.",
    "light_map.csv": "Every documented object at its light-travel distance.",
    "collisions.csv": "Collision math for every merger: energy radiated, chirp mass, horizon size, distance then and now.",
    "encounters.csv": "What happens when a black hole meets a star, planet or neutron star.",
    "universe_edge.csv": "Age of the universe, the edge of the observable universe and the cosmic microwave background.",
    "echoes.csv": "Echo search on seven loud mergers: predicted delay, score, p-value.",
    "echo_trace.csv": "Echo-search correlation after GW250114, both LIGO detectors.",
    "echo_map.csv": "Places measured by echoes: radar, light echoes, black-hole echoes, the Big Bang's sound echo.",
    "bao_echo.csv": "DESI DR2 sound-echo distances compared with the Planck model.",
    "wormhole_papers_by_year.csv": "Wormhole papers on arXiv each year.",
    "wormhole_tests.csv": "Wormhole papers by the observational test they propose.",
    "wormhole_searches.csv": "Papers that searched real data for wormholes, and what they found.",
    "summary.json": "Headline numbers from the latest census run.",
}


def rows(name):
    with open(os.path.join(DATA, name)) as f:
        return list(csv.DictReader(f))


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


# ----------------------------------------------------------------------------
# Figures
# ----------------------------------------------------------------------------

def figures(out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({
        "figure.facecolor": BG, "axes.facecolor": BG, "savefig.facecolor": BG,
        "axes.edgecolor": LINE, "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
        "text.color": INK, "axes.titlecolor": INK, "grid.color": LINE, "font.size": 11,
        "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.alpha": 0.6,
    })
    os.makedirs(out, exist_ok=True)
    made = {}

    def save(fig, name, alt):
        fig.tight_layout()
        fig.savefig(os.path.join(out, name), dpi=150)
        plt.close(fig)
        made[name] = alt

    # 1. Exoplanets per year
    r = rows("exo_by_year.csv")
    fig, ax = plt.subplots(figsize=(8, 3.6))
    ax.bar([int(x["year"]) for x in r], [int(x["planets"]) for x in r], color=GOLD, width=0.8)
    ax.set_ylabel("Planets confirmed")
    ax.grid(axis="x", visible=False)
    save(fig, "exoplanets_by_year.png", "Bar chart of exoplanets confirmed each year since 1992, peaking in 2016 with the Kepler releases.")

    # 2. Mergers: total mass vs distance today
    r = [x for x in rows("collisions.csv") if num(x["distance_now_gly"]) and num(x["mass_1"]) and num(x["mass_2"])]
    col = {"Two black holes": VIOLET, "Two neutron stars": TEAL, "Neutron star and black hole": AMBER}
    fig, ax = plt.subplots(figsize=(8, 4.2))
    for kind, c in col.items():
        s = [x for x in r if x["type"] == kind]
        ax.scatter([num(x["distance_now_gly"]) for x in s], [num(x["mass_1"]) + num(x["mass_2"]) for x in s],
                   s=14, color=c, alpha=0.8, label=f"{kind} ({len(s)})", edgecolors="none")
    ax.set_yscale("log")
    ax.set_xlabel("Distance to that place today (billion light-years)")
    ax.set_ylabel("Total mass (Suns)")
    ax.legend(frameon=False, labelcolor=INK, loc="lower right")
    save(fig, "mergers_mass_distance.png", "Scatter plot of gravitational-wave mergers: total mass against distance today. Black-hole pairs reach 12.6 billion light-years; every merger involving a neutron star is within 2.6 billion.")

    # 3. Light map, polar, log distance
    r = [x for x in rows("light_map.csv") if num(x["light_years"]) and num(x["light_years"]) > 0]
    kinds = [("Star with planets", GOLD, 2, 0.35), ("Black hole", VIOLET, 18, 1), ("Gravitational-wave merger", TEAL, 10, 0.8),
             ("Solar system", INK, 14, 1)]
    fig = plt.figure(figsize=(7, 7))
    ax = fig.add_subplot(projection="polar")
    for kind, c, s, a in kinds:
        pts = [x for x in r if x["kind"] == kind]
        th = [math.radians(num(x["gal_l"]) if num(x["gal_l"]) is not None else (zlib.crc32(x["name"].encode()) % 3600) / 10) for x in pts]
        rad = [math.log10(num(x["light_years"])) + 9 for x in pts]
        ax.scatter(th, rad, s=s, color=c, alpha=a, edgecolors="none", label=f"{kind} ({len(pts)})")
    ticks = [-8, -4, 0, 3, 6, 9]
    ax.set_rticks([t + 9 for t in ticks])
    ax.set_yticklabels([f"10^{t} ly" for t in ticks], color=MUTED, fontsize=8)
    ax.set_xticklabels([])
    ax.grid(color=LINE)
    ax.legend(frameon=False, labelcolor=INK, loc="upper center", bbox_to_anchor=(0.5, -0.02), ncol=2, fontsize=9)
    save(fig, "light_map.png", "Polar light map with Earth at the center, distance on a log scale: the solar system, thousands of stars with planets, black holes in the Milky Way and mergers billions of light-years away.")

    # 4. Echo search
    tr, ev = rows("echo_trace.csv"), rows("echoes.csv")
    loud = tr[0]["event"]
    delay = num(next(x for x in ev if x["event"] == loud)["predicted_delay_s"])
    t = [num(x["seconds_after_merger"]) for x in tr if num(x["seconds_after_merger"]) >= 0.03]
    h1 = [num(x["h1_correlation"]) for x in tr if num(x["seconds_after_merger"]) >= 0.03]
    l1 = [num(x["l1_correlation"]) for x in tr if num(x["seconds_after_merger"]) >= 0.03]
    fig, ax = plt.subplots(figsize=(8, 3.6))
    ax.plot(t, h1, color=GRID, lw=0.8, label="LIGO Hanford")
    ax.plot(t, l1, color=GOLD, lw=0.8, alpha=0.8, label="LIGO Livingston")
    n = 1
    while n * delay <= t[-1]:
        ax.axvline(n * delay, color=ROSE, ls="--", lw=1)
        ax.text(n * delay, 9.6, f"echo {n}", color=ROSE, ha="center", fontsize=9)
        n += 1
    ax.set_ylim(0, 10)
    ax.set_xlabel(f"Seconds after the {loud} merger")
    ax.set_ylabel("Match with the merger (noise units)")
    ax.legend(frameon=False, labelcolor=INK, loc="upper right", bbox_to_anchor=(1, 0.9))
    save(fig, "echo_trace.png", f"Line chart of the echo search after {loud}: the data's match with the merger shape stays at noise level, with no peaks at the predicted echo times.")

    fig, ax = plt.subplots(figsize=(8, 3.4))
    names = [x["event"].split("_")[0] for x in ev]
    ps = [num(x["p_value"]) for x in ev]
    ax.barh(names, ps, color=VIOLET)
    ax.axvline(0.01, color=ROSE, lw=1.2)
    ax.text(0.015, len(names) - 0.4, "echo would need p < 0.01", color=ROSE, fontsize=9, va="top")
    ax.set_xlim(0, 1)
    ax.invert_yaxis()
    ax.set_xlabel("p-value (share of quiet data that scores as high)")
    ax.grid(axis="y", visible=False)
    save(fig, "echo_pvalues.png", "Bar chart of echo-search p-values for seven mergers, all between 0.12 and 0.89, far above the 0.01 an echo would need.")

    # 5. DESI sound echo vs Planck model
    b = rows("bao_echo.csv")
    fig, ax = plt.subplots(figsize=(8, 3.6))
    z = [num(x["z_eff"]) for x in b]
    ax.plot(z, [num(x["model_distance_gly"]) for x in b], color=MUTED, lw=1.5, label="Planck 2018 model")
    ax.scatter(z, [num(x["echo_distance_gly"]) for x in b], color=TEAL, s=40, zorder=3, label="DESI sound-echo distance")
    ax.set_xlabel("Redshift")
    ax.set_ylabel("Distance (billion light-years)")
    ax.legend(frameon=False, labelcolor=INK)
    save(fig, "desi_sound_echo.png", "Chart of DESI's seven sound-echo distances lying on the Planck model curve, within 2%, out to 18.7 billion light-years.")
    return made


# ----------------------------------------------------------------------------
# Markdown with equations
# ----------------------------------------------------------------------------

LINKS = {"theory_math.md": "theory.html", "inverse_theory_paper.md": "paper.html"}


def md_to_html(text):
    import markdown
    keep = []

    def stash(m, display):
        keep.append((m.group(1), display))
        return f"MATHPH{len(keep) - 1}X"

    text = re.sub(r"\$\$(.+?)\$\$", lambda m: stash(m, True), text, flags=re.S)
    text = re.sub(r"(?<![\\$])\$(?!\$)(.+?)(?<![\\$])\$(?!\$)", lambda m: stash(m, False), text)
    # Python-Markdown needs a blank line before a list that follows a paragraph line
    text = re.sub(r"(?m)^((?![ \t]*(?:[-*+]|\d+\.)[ \t]).*\S.*)\n(?=[ \t]*(?:[-*+]|\d+\.)[ \t])", r"\1\n\n", text)
    for src, dst in LINKS.items():
        text = text.replace(f"]({src})", f"]({dst})").replace(f"](docs/{src})", f"]({dst})")
    out = markdown.markdown(text, extensions=["tables", "sane_lists"])

    def restore(m):
        tex, display = keep[int(m.group(1))]
        tex = html.escape(tex.strip(), quote=False)
        return f"\\[{tex}\\]" if display else f"\\({tex}\\)"

    return re.sub(r"MATHPH(\d+)X", restore, out)


# ----------------------------------------------------------------------------
# Pages
# ----------------------------------------------------------------------------

CSS = f"""
:root{{color-scheme:dark}}
*{{box-sizing:border-box}}
body{{margin:0;background:{BG};color:{INK};font:16px/1.65 Inter,system-ui,sans-serif}}
a{{color:{GRID}}}
header.nav{{display:flex;flex-wrap:wrap;gap:6px 22px;align-items:center;padding:14px max(5vw,16px);border-bottom:1px solid {LINE}}}
header.nav b{{font:700 17px "Space Grotesk",sans-serif;margin-right:auto}}
header.nav a{{text-decoration:none;color:{MUTED}}}
header.nav a[aria-current]{{color:{INK}}}
main{{max-width:980px;margin:0 auto;padding:28px max(5vw,16px) 60px}}
h1,h2,h3{{font-family:"Space Grotesk",sans-serif;line-height:1.15;letter-spacing:-.01em}}
h1{{font-size:clamp(30px,4.4vw,46px);margin:.2em 0 .3em}}
h2{{font-size:26px;margin:1.8em 0 .5em;padding-top:.4em;border-top:1px solid {LINE}}}
h3{{font-size:19px;margin:1.4em 0 .4em}}
.lede{{color:{MUTED};font-size:18px;max-width:62ch}}
.kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin:22px 0}}
.kpi{{background:{PANEL};border:1px solid {LINE};border-radius:10px;padding:14px 16px}}
.kpi b{{display:block;font:700 26px/1.1 "Space Grotesk",sans-serif}}
.kpi span{{color:{MUTED};font-size:14px}}
.cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:12px;margin:18px 0}}
.card{{display:block;background:{PANEL};border:1px solid {LINE};border-left:3px solid var(--c,{GRID});border-radius:10px;padding:14px 16px;text-decoration:none;color:{INK}}}
.card:hover{{background:#121a33}}
.card b{{font:700 18px "Space Grotesk",sans-serif}}
.card span{{display:block;color:{MUTED};font-size:14px;margin-top:4px}}
figure{{margin:18px 0}}
figure img{{width:100%;height:auto;border:1px solid {LINE};border-radius:10px}}
figcaption{{color:{MUTED};font-size:14px;margin-top:6px}}
table{{border-collapse:collapse;width:100%;font-size:14px;margin:14px 0;display:block;overflow-x:auto}}
th,td{{border-bottom:1px solid {LINE};padding:7px 10px;text-align:left;vertical-align:top}}
th{{color:{MUTED};font-weight:600}}
code{{background:{PANEL};padding:1px 5px;border-radius:4px;font-size:.92em}}
pre{{background:{PANEL};border:1px solid {LINE};border-radius:8px;padding:12px 14px;overflow-x:auto}}
pre code{{background:none;padding:0}}
.note{{color:{MUTED};font-size:14px}}
mjx-container{{overflow-x:auto;overflow-y:hidden}}
footer{{color:{MUTED};font-size:13px;border-top:1px solid {LINE};margin-top:40px;padding-top:14px}}
"""

HEAD = """<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=Inter:wght@400;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="site.css">
{extra}</head><body>
<header class="nav"><b>Open Space Census</b>{nav}</header>
<main>
"""
MATHJAX = '<script defer src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-chtml.js"></script>\n'
NAV = [("index.html", "Home"), ("spacetime_grid.html", "Spacetime grid"), ("paper.html", "Paper"),
       ("theory.html", "Math"), ("data.html", "Data")]


def page(name, title, desc, body, math=False):
    nav = "".join(f'<a href="{h}"{" aria-current=page" if h == name else ""}>{t}</a>' for h, t in NAV)
    nav += f'<a href="{REPO}">Code</a>'
    foot = (f'<footer>Open data and code under the MIT License · <a href="{REPO}">{REPO.replace("https://", "")}</a> · '
            f'built {datetime.now(timezone.utc):%Y-%m-%d} from census data pulled {SUMMARY.get("pulled_at", "")[:10]}</footer>')
    doc = HEAD.format(title=html.escape(title), desc=html.escape(desc), extra=MATHJAX if math else "", nav=nav)
    with open(os.path.join(DOCS, name), "w") as f:
        f.write(doc + body + foot + "\n</main></body></html>\n")


def fig(name, caption):
    return (f'<figure><img src="figures/{name}" alt="{html.escape(FIGS[name])}" loading="lazy">'
            f"<figcaption>{caption}</figcaption></figure>")


def home():
    s = SUMMARY
    echoes = rows("echoes.csv")
    bao = rows("bao_echo.csv")
    worst = max(abs(num(x["difference_pct"])) for x in bao)
    far = max(num(x["echo_distance_gly"]) for x in bao)
    kpi = lambda v, l: f'<div class="kpi"><b>{v}</b><span>{l}</span></div>'
    body = f"""
<h1>Planets, stars and black holes: an open space census</h1>
<p class="lede">An open project that pulls public data from NASA, ESA, LIGO–Virgo–KAGRA, SDSS and DESI into one census. It maps everything documented from the Moon to the edge of the observable universe, searches LIGO data for black-hole echoes, and tests a new idea about gravity, the Inverse Theory, against the evidence. All data and code are free to use.</p>
<div class="kpis">
{kpi(f"{s['planets']:,}", f"confirmed exoplanets around {s['host_stars']:,} stars")}
{kpi(f"{s['bbh']:,}", "black-hole mergers heard by gravitational waves")}
{kpi(f"{s['nearest_bh_ly']:,} ly", f"to the nearest black hole, {s['nearest_bh']}")}
{kpi(f"{s['universe_edge_gly']}", "billion light-years to the edge of the observable universe")}
{kpi(f"{len(echoes)} / 0", "mergers searched for echoes / echoes found")}
{kpi(f"{s['wormhole_papers']:,}", "wormhole papers on arXiv; confirmed wormholes: 0")}
</div>

<div class="cards">
<a class="card" style="--c:{GRID}" href="spacetime_grid.html"><b>Spacetime grid</b><span>Interactive 3D model: matter, dark matter, dark energy, light, waves and time on one bending grid.</span></a>
<a class="card" style="--c:{ROSE}" href="paper.html"><b>The Inverse Theory</b><span>Black holes as the photograph, white holes as the negative, echoes as the proof. The full paper.</span></a>
<a class="card" style="--c:{VIOLET}" href="theory.html"><b>The math</b><span>Every idea in standard equations, marked established, proposal or tested.</span></a>
<a class="card" style="--c:{TEAL}" href="data.html"><b>Data</b><span>All {len(DATASETS)} census files as CSV and JSON, with sources.</span></a>
<a class="card" style="--c:{GOLD}" href="{DASHBOARD}"><b>Live dashboard</b><span>Animated maps, lens lab and echo hunt. Hosted on claude.ai and may ask you to sign in.</span></a>
<a class="card" style="--c:{AMBER}" href="{RELEASES}"><b>Desktop app</b><span>Download the Space Census app for macOS, Windows or Linux and refresh the data yourself.</span></a>
</div>

<h2>What we found</h2>

<h3>Planets around other stars</h3>
<p>The NASA Exoplanet Archive lists {s['planets']:,} confirmed planets around {s['host_stars']:,} stars, {s['this_year']} of them confirmed in {s['pulled_at'][:4]}.</p>
{fig("exoplanets_by_year.png", "Exoplanets confirmed each year. The 2014 and 2016 peaks are NASA's Kepler releases.")}

<h3>Everything documented, on one map</h3>
<p>{s['light_map_objects']:,} objects at their true light-travel distance, from the planets to the farthest merger, {s['farthest_merger']}, whose waves traveled {s['farthest_merger_years'] / 1e9:.1f} billion years.</p>
{fig("light_map.png", "Light map: Earth at the center, each ring ten times farther. Direction is galactic longitude where known.")}

<h3>Colliding black holes</h3>
<p>Gravitational-wave detectors have heard {s['bbh']} black-hole mergers. The heaviest, {s['heaviest']}, made a {s['heaviest_mass']:g}-Sun black hole and turned about {s['most_energetic_suns']:g} Suns of mass into gravitational waves.</p>
{fig("mergers_mass_distance.png", "Every merger by total mass and distance today, after the expansion of space.")}

<h3>Do black holes echo?</h3>
<p>If a black hole bounced back like a white hole, every merger would be followed by fainter copies of its signal. We searched the public LIGO data for seven of the loudest mergers and found no echoes. Fake echoes at 10% of the merger's strength were caught, so strong, prompt echoes are ruled out for these black holes.</p>
{fig("echo_trace.png", "After the loudest merger, GW250114, the match stays at noise level. Dashed lines mark where echoes should land.")}
{fig("echo_pvalues.png", "Echo-search p-values for all seven mergers. An echo would need p below 0.01.")}

<h3>Measuring the universe by echoes</h3>
<p>DESI uses the Big Bang's frozen sound ripple as a ruler. Its seven distances, out to {far:.1f} billion light-years, agree with the Planck model to within {worst:.1f}%.</p>
{fig("desi_sound_echo.png", "DESI DR2 sound-echo distances (points) against the Planck 2018 model (line).")}

<h2>Rebuild everything yourself</h2>
<pre><code>git clone {REPO}.git
cd NASA-1
python3 -m venv venv
venv/bin/pip install -r requirements.txt numpy scipy h5py matplotlib markdown
venv/bin/python NASA/space_census.py --echoes
venv/bin/python NASA/build_site.py</code></pre>
<p class="note">Data: NASA Exoplanet Archive, NASA HEASARC, ESA Gaia DR3, GWOSC (LIGO, Virgo, KAGRA), NASA JPL Horizons, arXiv, SDSS reverberation mapping (Grier et al. 2017), DESI DR2 (2025). Cite the project with the repository's CITATION.cff.</p>
"""
    page("index.html", "Open Space Census: planets, stars and black holes",
         "Open data and code: exoplanets, black holes, gravitational-wave mergers, an echo search and the Inverse Theory.", body)


def doc_page(src, name, title, desc):
    with open(os.path.join(DOCS, src)) as f:
        text = f.read()
    note = f'<p class="note">Source: <a href="{REPO}/blob/main/docs/{src}">docs/{src}</a></p>\n'
    page(name, title, desc, md_to_html(text) + note, math=True)


def data_page(out):
    os.makedirs(out, exist_ok=True)
    trs = []
    for name, about in DATASETS.items():
        path = os.path.join(DATA, name)
        if not os.path.exists(path):
            continue
        shutil.copy(path, os.path.join(out, name))
        if name.endswith(".csv"):
            with open(path) as f:
                head = f.readline().strip().split(",")
                n = sum(1 for _ in f)
            cols = ", ".join(head[:8]) + (" …" if len(head) > 8 else "")
        else:
            n, cols = 1, "JSON"
        size = os.path.getsize(path)
        size = f"{size:,} B" if size < 1024 else f"{size / 1024:,.0f} KB"
        trs.append(f'<tr><td><a href="data/{name}">{name}</a></td><td>{html.escape(about)}</td>'
                   f'<td>{n:,}</td><td>{size}</td><td><code>{html.escape(cols)}</code></td></tr>')
    body = f"""
<h1>Data</h1>
<p class="lede">Every file from the latest census run, pulled {SUMMARY.get("pulled_at", "")[:10]}. Free to use under the MIT License. Please also credit the original catalogs listed below.</p>
<table><thead><tr><th>File</th><th>What it holds</th><th>Rows</th><th>Size</th><th>Columns</th></tr></thead>
<tbody>{"".join(trs)}</tbody></table>
<h2>Sources</h2>
<ul>
<li>NASA Exoplanet Archive (Caltech/IPAC), composite planet parameters</li>
<li>NASA HEASARC X-ray binary catalogs (ritterlmxb, hmxbcat2)</li>
<li>ESA Gaia DR3 and EDR3 distances (Bailer-Jones et al. 2021)</li>
<li>GWOSC, the Gravitational Wave Open Science Center (LIGO, Virgo, KAGRA)</li>
<li>NASA JPL Horizons</li>
<li>arXiv</li>
<li>SDSS reverberation mapping: Grier et al. 2017, VizieR J/ApJ/851/21</li>
<li>DESI DR2 baryon acoustic oscillations: DESI Collaboration 2025, arXiv:2503.14738</li>
</ul>
<p class="note">Regenerate with <code>venv/bin/python NASA/space_census.py --echoes</code>; see the <a href="{REPO}#readme">README</a>.</p>
"""
    page("data.html", "Data: Open Space Census", "Every census dataset as CSV, with sources.", body)


def main():
    global SUMMARY, FIGS
    if not os.path.exists(os.path.join(DATA, "summary.json")):
        sys.exit("No census data yet: run NASA/space_census.py --echoes first.")
    with open(os.path.join(DATA, "summary.json")) as f:
        SUMMARY = json.load(f)
    with open(os.path.join(DOCS, "site.css"), "w") as f:
        f.write(CSS.strip() + "\n")
    open(os.path.join(DOCS, ".nojekyll"), "w").close()
    FIGS = figures(os.path.join(DOCS, "figures"))
    home()
    doc_page("inverse_theory_paper.md", "paper.html", "The Inverse Theory: Open Space Census",
             "Black holes as the photograph, white holes as the negative, echoes as the proof.")
    doc_page("theory_math.md", "theory.html", "The math behind the Inverse Theory: Open Space Census",
             "Each idea of the Inverse Theory in standard equations, marked established, proposal or tested.")
    data_page(os.path.join(DOCS, "data"))
    print(f"Site written to {DOCS}: index, paper, theory, data, {len(FIGS)} figures, spacetime_grid.html")


SUMMARY, FIGS = {}, {}

if __name__ == "__main__":
    main()
