# Volatility Lab

[Open the free Lab](https://pankagsaini.github.io/lab/) · [Main project](https://github.com/pankagsaini/volatility-lab)

Both websites use one Cloudflare feed and the same independent Google backups. The custom domain is optional. No new data collector or brokerage credential is involved.

The independent sync checks the generated public-site branch after each website build. It runs at 09:09, 18:09 and 21:09 IST, with catch-up checks at 10:47, 19:47 and 22:47 IST. GitHub may delay scheduled starts. These times apply to history and code publication. Market quotes refresh independently while the page is open.

The build copies only the allowlisted assets after verifying their digests. It never runs the incoming site code. No CNAME, archives, Google verification files or private settings are copied. After deployment the delivery branch records the public revision, manifest digest and Actions run number. An unchanged version skips publishing.

For an unscheduled release, run the existing Publish independent Lab workflow once the public-site branch is current. If a sync fails, check the last successful build.txt against the published branch before relying on any historical update. Preserve all original timestamps and missing observations.
