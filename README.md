# Daily Cambridge Learning

Daily 30–40 minute activity plan for a 3-year-old. Parent detailed guide in English + Nanny visual guide in Gujarati (low text, picture steps, exact phrases, timers, audio). Each day has a pre-generated Gujarati PDF and photo sheet — no PDF generation on the phone.

Activities are mapped to topics in the supplied Cambridge EY-1 curriculum PDF. Not Cambridge-accredited or Cambridge-recommended.

## Structure
- `index.html`, `src/` — mobile-first site (day tabs, Parent/Nanny toggle)
- `data/days.json` — all day plans (add a day here)
- `pdf/*.pdf.b64`, `img/*.png.b64` — pre-generated sheets stored as base64 text (connector pushes UTF-8 only); `build.mjs` decodes them into `dist/`
- `scripts/generate_pdfs.py` — regenerate sheets from `data/days.json` (needs Pillow + Noto Gujarati/Emoji fonts), then base64-encode outputs
- `build.mjs` — builds `dist/` for Pages and verifies every day has PDF+PNG

## Run locally
```bash
node build.mjs && python3 -m http.server -d dist 8000
```

## GitHub Pages (one-time, owner)
1. Add file `.github/workflows/pages.yml` (copy in this repo locally; the Muse GitHub App cannot push workflow files).
2. Settings → Pages → Source: **GitHub Actions**.
3. Site: https://jugalshah129.github.io/Daily-Cambirdge-Learning-/
Every push to `main` then rebuilds and deploys automatically.
