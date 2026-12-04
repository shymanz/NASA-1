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
