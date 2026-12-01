# Association Rule Learning — Interactive Blog

## Contents
- `index.html` — theory, interactive rule lab, mini-game, and data notes
- `style.css` — responsive styling
- `app.js` — local association metrics, game logic, and optional remote data loading

## Run locally
1. Extract the ZIP.
2. Open `index.html` in a modern browser.
3. For the best chance of loading the optional remote dataset, use a web server (for example VS Code Live Server) and an internet connection. The bundled dataset works without a server or internet.

## Deploy
Upload the extracted files to Netlify Drop, GitHub Pages, or another static hosting service. Keep `index.html`, `style.css`, and `app.js` together in the published root directory.

## What it demonstrates
- Support, confidence, and lift
- Pairwise rules A → B and B → A
- Threshold-based rule filtering and item-frequency chart
- Rule Detective game with score
- Optional remote dataset attempt and explicit offline fallback

## Important data note
The page attempts to fetch a public CSV at load time. Public raw-file URLs can change, be blocked, or have incompatible schemas. In that case, it switches to the included fallback dataset and labels it clearly. The fallback is educational example data, not real-time market data. This static site does not claim a continuous transaction feed.

## Submission checks
- No build step or package installation required.
- Core calculations and game work offline.
- External fonts are optional; the page uses system fonts as fallback.
- Test the deployed URL once in a private/incognito window before submitting.
