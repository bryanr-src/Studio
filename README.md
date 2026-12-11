# Studio: my habit tracker as an iPhone app

- `docs/index.html`: the habit tracker page. GitHub Pages serves it, and the app opens it.
- `ios/`: the small iPhone app that shows the page.
- `.github/workflows/build-ios.yml`: builds `Studio.ipa` on GitHub's cloud Mac.

## Updating
- **Change how the app looks or works:** replace `docs/index.html` with the new page.
  The app picks it up the next time it opens (or pull down to refresh). You don't need a rebuild.
- **Change the icon, name or web address:** edit files in `ios/`, then let the build run,
  download the new `Studio.ipa` from Releases and install it with Signulous.
- Never change the bundle ID (`com.habitstudio.app`), or the phone treats it as a new app with empty progress.
- Before any reinstall, open the app and use **Backup and move → Save as file**.
