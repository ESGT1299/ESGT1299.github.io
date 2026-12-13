# Professional portfolio
Static English-language portfolio and public CV. The site uses HTML and CSS without a build dependency.

## Local preview
Run `python -m http.server 8000` from the repository root and open http://localhost:8000.

## Quality checks
Run `python -m unittest discover -s tests -v` with Python 3.11+. Checks cover local assets, fragment links, duplicate IDs, image attributes and accidental Word CV inclusion. They do not establish full accessibility, external link availability or privacy compliance.

Run `python -m pip install playwright==1.56.0` and
`python -m playwright install chromium`, then `python tests/browser_smoke.py`
to check keyboard access, images, navigation, CV controls and responsive layout
at phone, tablet and desktop widths. GitHub Actions runs both suites.

## Release
GitHub Pages should serve the main branch root (or an explicitly configured Pages workflow). Verify the public URL and mobile/desktop rendering after deployment. Review all public assets and history for sensitive information, permissions and licensing before release. Never commit original private CVs or credentials. Project claims must match validated evidence.
