# Pandas Lab — Interactive Data Analysis Blog

A static, interactive educational website for a student Pandas mini-project. It includes concise lessons, a live hourly weather-data workbench, filtering/sorting, summary metrics, CSV export, Python Pandas examples, and the Data Detective quiz game.

## Run locally

1. Extract the ZIP.
2. Open `index.html` in a modern browser, or serve the folder with a static server (recommended):

   ```bash
   python -m http.server 8000
   ```

3. Visit `http://localhost:8000`.
4. In **Live data workbench**, select a city and click **Fetch live data**.

The live data feature calls the Open-Meteo Forecast API directly from the browser and needs internet access. No API key or backend is required. If the API is temporarily unavailable, the page shows an error and lets the user retry; it does not silently substitute fake data.

## Deploy to Netlify

Drag the extracted `pandas_interactive_blog` folder into Netlify Drop, or deploy the folder with the Netlify dashboard. The `index.html` file is at the project root; no build command is needed.

## Contents

- `index.html` — page structure, lesson text, data table, quiz
- `static/style.css` — responsive styling
- `static/app.js` — live API request, table rendering, metrics, CSV download, quiz scoring

## Data source and limitations

Weather data comes from [Open-Meteo](https://open-meteo.com/). The API provides forecast values, not guaranteed observations or a machine-learning prediction. The in-browser table is implemented in JavaScript so the static website can run without a Python server; the blog demonstrates the corresponding Pandas code snippets for use in Python.

## Checklist before submission

- [ ] Open the site on a stable internet connection.
- [ ] Fetch live data and verify that rows and summary metrics appear.
- [ ] Change city, minimum temperature, and sort order.
- [ ] Download CSV and open it in a spreadsheet or Pandas.
- [ ] Complete the five-question Data Detective game and restart it.
- [ ] Verify the deployed URL on a second browser/device.
