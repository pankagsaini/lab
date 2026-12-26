# Volatility Lab · GitHub Pages

**[Open the free site](https://pankagsaini.github.io/lab/)** · [Open the main site](https://volatilitylab.in/) · [View the source project](https://github.com/pankagsaini/volatility-lab)

This repository publishes a second address for the Volatility Lab options dashboard. Bookmark the free site to keep access if the custom domain is unavailable.

Both sites cover **NIFTY, BANKNIFTY, SENSEX, FINNIFTY and MIDCPNIFTY**. You can use the same four views on either site — Volatility, Term structure, Smile and Expiry day.

## What updates when?

| Data | How it reaches this site |
| --- | --- |
| Market quotes | The dashboard reads the same one-minute Cloudflare feed and Google backups as the main site. Check the capture time in IST for freshness. |
| Charts, code and historical files | GitHub Actions checks for a new [public build](https://github.com/pankagsaini/volatility-lab/tree/public-site), verifies the files and publishes changes. These files can arrive later than on the main site. |

Both addresses use GitHub Pages and share market data. Changing addresses can help with a domain problem. It cannot recover a missing broker quote.

## Check a publication

Compare the [published revision](https://pankagsaini.github.io/lab/build.txt) with the [last successful delivery](https://github.com/pankagsaini/lab/blob/delivery/delivery.txt). Each sync checks both the revision and the manifest. If both match and the receipt is missing or stale, it verifies the served files again and restores the receipt without rebuilding the site. If the checks keep failing, review the [sync runs](https://github.com/pankagsaini/lab/actions/workflows/sync.yml).

Dashboard and model changes belong in the [main repository](https://github.com/pankagsaini/volatility-lab). This repository contains the [file checks](verify.py) and [publishing workflow](.github/workflows/sync.yml).
