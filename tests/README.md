# Browser regression

Install Playwright (`pip install playwright`, `playwright install chromium`) and run `python tests/test_e2e.py` from the repo root. Set CHROMIUM_PATH to use an installed Chromium. Tests cover the checked-out site, using a local HTTP server. The Google Sheets endpoint is mocked; no actual student data or live submission.
