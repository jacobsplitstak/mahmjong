# Making it official

## Ask the owner first
1. Who is it for: family only, or the public?
2. Is an icon on the home screen enough, or does it need to be in the App Store and Google Play?
3. What should it be called?
4. Is there a Mac available? The owner has a Windows PC and an Android phone. The family has both iPhones and Androids.
5. Free, or will it ever make money? That changes the legal questions below.

## Suggested order
**Step 1. Website that installs like an app (PWA). Recommended first.** Free or nearly free, works on both kinds of phone, no store review.
- Host `dist/` on a static host with HTTPS.
- Add a web manifest, icons (start from `assets/`), and a small service worker so it opens offline.
- Replace the `claude:search` tag with a normal description, and drop the `window.claude` lines.
- Test installing it on a real Android phone and a real iPhone.
- iPhones can clear a website's saved data after a stretch of not using it. Keep the My card backup.

**Step 2. Google Play.** Wrap the same app (Trusted Web Activity or Capacitor).
- $25 once for a developer account.
- A personal account made after November 13, 2023 must run a closed test with at least 12 people opted in for 14 days in a row before it can go public: https://support.google.com/googleplay/android-developer/answer/14151465

**Step 3. App Store.** Wrap it with Capacitor.
- $99 a year, and building needs a Mac or a cloud Mac service.
- Apple rejects apps that are only a repackaged website (Guideline 4.2). This app does real work on the phone, but bundle it offline and make it feel native rather than loading a web address.

Prices and store rules were looked up in December 2026. Check them again before paying for anything.

## Before a public release
- **Name and branding.** Don't use the League's name or logo, or the tile maker's product name, as the app's name or in a way that suggests they approve it. Keep the "unofficial" line.
- **Tile art.** The tiles were redrawn as simplified SVGs to match photos of one commercial set. That is fine for a family helper. For a public or paid app, use original or clearly generic art, or get permission.
- **Hands.** Only the starter hands ship with the app. See rule 1 in CLAUDE.md.
- **Privacy.** Everything a person types or saves stays on the device. The website counts visits with Cloudflare Web Analytics (no cookies, chosen by the owner 2026-12-30). A store app would not need that. Stores still require a short privacy policy.
- **Licenses.** Rubik and Noto Serif TC use the SIL Open Font License. Include `licenses/` with any release.

## Ideas, only if the owner wants them
- Remember which groups are face up in the hand finder.
- Shared scoreboard across phones. This needs a server, so it breaks "no account, no network."
- Choose a different tile set's artwork.
- "Any wind" and "or" lines in My card.
