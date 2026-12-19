# Studio: my habit tracker as an iPhone app

- `page/studio.html`: the habit tracker page, exactly as it is in Claude.
- `docs/index.html`: the page the app opens (served by GitHub Pages). It's made from `page/studio.html`
  by `tools/build_app_page.py`, with the 3D code and the font packed inside so the app works offline.
- `ios/`: the small iPhone app that shows the page.
- `.github/workflows/build-page.yml`: rebuilds `docs/index.html` whenever `page/studio.html` changes.
- `.github/workflows/build-ios.yml`: builds `Studio.ipa` on GitHub's cloud Mac when `ios/` changes.

## Updating
- **Change how the app looks or works:** replace `page/studio.html` with the new page from Claude.
  The page workflow rebuilds `docs/index.html`, and the app picks it up the next time it opens
  (or pull down to refresh). You don't need a new app.
- **Change the icon, name, web address or app features:** edit files in `ios/`, then let the build run,
  download the new `Studio.ipa` from Releases and install it with Signulous.
- Never change the bundle ID (`com.habitstudio.app`), or the phone treats it as a new app with empty progress.

## Backups
- The app saves a backup file a moment after every change: Files app › On My iPhone › Studio › Backups.
  `studio-backup-latest.json` is the newest; one dated copy per day is kept for 14 days.
- If the app's own storage is ever empty, the page restores itself from the latest backup file.
- Deleting the app deletes that folder too, so copy a backup to iCloud Drive now and then,
  and use **Backup and move → Save as file** before any reinstall.
