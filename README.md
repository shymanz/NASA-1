Download your own public API to use this https://api.nasa.gov/
Make sure running in visual studio code .py you use the alt envrionment (venv)

## Your NASA API key

Some scripts call api.nasa.gov. Keep your key private:

1. Get a free key at https://api.nasa.gov.
2. Copy `.env.example` to `.env` in the repository root.
3. Put your key after `NASA_API_KEY=`.

`.env` is in `.gitignore`, so it is never committed or pushed. Anyone else who downloads the code uses their own key, or NASA's rate-limited `DEMO_KEY` if they have none.
