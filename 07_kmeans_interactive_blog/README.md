# K-Means Lab — Interactive Blog

## Run locally
1. Extract the ZIP.
2. Open `index.html` in a modern browser.
3. Click **Refresh live data** to fetch current weather observations.

No build step, package installation, server, or API key is required. The page uses the public Open-Meteo Forecast API for current temperature, relative humidity, and weather code for a set of cities. Internet access is required for live values. If the API is unreachable, a labelled sample dataset is used so the interactive lab and game remain usable.

## Included
- K-means explanation and WCSS formula
- Interactive K and iteration controls
- Standardized two-feature K-means implementation
- Scatter plot with cluster colors and centroids
- Cluster summaries and input data table
- Cluster Detective prediction game with score
- Responsive layout and graceful API failure handling

## Important submission note
The page is a self-contained front-end educational project. Before submitting, open `index.html` in your browser and test **Refresh live data**, **Run K-means**, the K selector, and **Start challenge** while connected to the internet. A network restriction or public API outage can prevent live data from loading; the page explicitly labels its sample-data fallback. Do not claim the fallback observations are live data.

## Data source
Open-Meteo Forecast API: https://open-meteo.com/
