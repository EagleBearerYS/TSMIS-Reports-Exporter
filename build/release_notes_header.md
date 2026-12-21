Portable Windows desktop app that bulk-exports Caltrans TSMIS reports for every
California state route — sign in once, tick the reports you want, done (see
`Start Here.txt` inside the zip).

## Pick your download

| Download | Best for | Browser it uses |
|---|---|---|
| `…-win64.zip` | Most users — smallest download | The Google Chrome / Microsoft Edge already installed on the PC |
| `…-win64-with-browser.zip` | Managed PCs where Edge sign-in misbehaves and Chrome isn't installed | Ships its own **Built-in Chromium** and uses it by default (Settings ▸ Export browser can switch to Google Chrome) |
| `…-batch-source.zip` | Developers / console fallback | Requires Python 3.11 — `1. setup (one time).bat` installs the libraries **and downloads Chromium** |

For either app zip, check the matching `.sha256` file and extract into a short,
private, writable path such as `C:\TSMIS`. Open `TSMIS Exporter.exe` and keep
the folder together. Follow local IT policy for any publisher warning.

Share the **original release zip**. A used app folder can contain a saved
session, an Edge profile, logs and reports. See `Start Here.txt` for sign-in
help and `IT-README.txt` for deployment details.
