# NASA space census

**Live dashboard:** [Planets, Stars & Black Holes](https://claude.ai/artifact/4RQ8We1skovDB19a98vYqR) — exoplanets and their stars, black holes and their gravity on Earth, a light map of everything documented, black-hole collisions out to the edge of the observable universe, and the wormhole research record. Run `NASA/space_census.py` to rebuild all of its data yourself.

Download your own public API to use this https://api.nasa.gov/
Make sure running in visual studio code .py you use the alt envrionment (venv)

## Your NASA API key

Some scripts call api.nasa.gov. Keep your key private:

1. Get a free key at https://api.nasa.gov.
2. Copy `.env.example` to `.env` in the repository root.
3. Put your key after `NASA_API_KEY=`.

`.env` is in `.gitignore`, so it is never committed or pushed. Anyone else who downloads the code uses their own key, or NASA's rate-limited `DEMO_KEY` if they have none.

## Data sources

`NASA/space_census.py` pulls only public catalogs and needs no API key. Please credit them if you use the data:

- NASA Exoplanet Archive (Caltech/IPAC), composite planet parameters table
- NASA HEASARC X-ray binary catalogs (`ritterlmxb`, `hmxbcat2`)
- ESA Gaia DR3 and Gaia EDR3 distances (Bailer-Jones et al.)
- GWOSC, the Gravitational Wave Open Science Center (LIGO, Virgo, KAGRA)
- NASA JPL Horizons
- arXiv

## Black-hole echo search

`NASA/gw_echoes.py` tests one idea about what is inside black holes. If a black hole bounced waves back instead of swallowing them (as black-to-white-hole models suggest), every merger would be followed by fainter copies of its signal, spaced by a delay set by the final mass and spin (Abedi, Dykaar & Afshordi 2017). Standard general relativity predicts no echoes.

The search reads LIGO Hanford and Livingston strain data from GWOSC for seven of the loudest black-hole mergers. It uses the merger itself as a template, adds up the correlation at the first five predicted echo times, and compares that score with the same search run at hundreds of quiet times in the same data. The p-value is the share of quiet times that score as high. Only the parts of each data file that are needed are downloaded.

```
pip install numpy scipy h5py
python NASA/space_census.py --echoes
```

The results go to `echoes.csv` and `echo_trace.csv`. In a test with fake echoes added to GW250114, the search caught echoes at 10% of the merger's strength (p = 0.001) but not at 3%. This is a simple, open search, not the full analysis LIGO teams run, so a low p-value would be a reason to look closer, not a discovery.

## Coming next

- Gravity by shape and spin: a lopsided body and a spinning black hole on the gravity map, with pull arrows that bend away from the center.
- Photo and negative: the Bullet Cluster in visible light, X-rays and its gravitational-lensing mass map, side by side.
- White-hole flash check: test the CHIME fast-radio-burst catalog against the Barrau–Rovelli prediction.
- Roman Space Telescope catalogs, when they become public in 2027.

## License and citation

The code is released under the [MIT License](LICENSE): anyone may use, change and share it, keeping the copyright notice. To cite it, use GitHub's "Cite this repository" button, which reads [CITATION.cff](CITATION.cff).

## Space Census app

A double-click app that opens the dashboard in your browser, plus a local page that downloads fresh data as CSV files into a `Space Census Data` folder in your home folder. No API key or Python needed.

Download it for macOS (Apple Silicon), Windows or Linux from the [latest release](https://github.com/shymanz/NASA-1/releases/latest). The app isn't signed by Apple or Microsoft, so the first launch shows a warning; the release notes say how to open it.

To run it from the code instead:

```bash
pip install -r requirements.txt
python NASA/space_census_app.py
```
