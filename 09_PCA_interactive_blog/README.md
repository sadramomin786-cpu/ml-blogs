# PCA Lab — Interactive Blog

A responsive, single-page educational blog about Principal Component Analysis (PCA), built with plain HTML, CSS, and JavaScript.

## Included
- PCA concept explainer and workflow
- Interactive projection-angle and noise simulation with a canvas scatter plot
- Live CSV request to the UCI Iris dataset, with a built-in fallback sample if the remote request fails
- Browser-side standardization, covariance matrix, power-iteration eigenvector approximation, and explained-variance summary
- Five-question quiz with scoring, explanations, progress, and restart
- Responsive layout and accessibility basics

## Run locally
1. Extract the ZIP.
2. Open `index.html` in a modern browser.
3. For the live CSV request, use a connection to the internet. If the browser or network blocks the UCI request, the page falls back to a small embedded sample.

For more reliable live-data behavior in local development, serve the folder with a local static server (for example, `python -m http.server 8000`) and open `http://localhost:8000`.

## Deploy
Upload the extracted files to a static host such as Netlify Drop or GitHub Pages. No build step, package install, API key, or backend is required.

## Important data note
The Iris dataset is a fixed benchmark dataset hosted remotely, not a continuously updated feed. The page retrieves the CSV over the network at load time; “live” here means a live fetch of the hosted dataset, not continuously changing real-time observations. The fallback is only a small sample and is clearly labelled.

## Academic note
This is an educational PCA implementation. The eigenvectors are estimated using power iteration and deflation; use a well-tested library such as scikit-learn for rigorous analysis or production applications.
