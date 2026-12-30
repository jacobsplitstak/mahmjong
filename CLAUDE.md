# Mahjong table buddy

A phone-first web app that helps a family of beginners learn and play American Mahjong at a real table with real tiles. It is a companion, not a video game. It is finished and working at v1.0.0. The owner wants to publish it as an official app without losing anything it does now.

## First, prove you have the same app

```
npm run verify      # rebuilds from src/ and compares with the original, byte for byte
npm run serve       # http://localhost:8123   (add "-- --lan" to open it on a phone on the same Wi-Fi)
npm run test:logic  # hand finder against brute force, a few seconds, no installs
npm run test:app    # about 960 screen checks. Needs: pip install -r tests/requirements.txt && python -m playwright install chromium webkit
```

If `verify` fails on a fresh copy, something altered the files (often line endings on Windows; see .gitattributes). Fix that before doing anything else. After the first deliberate change it is supposed to fail: retire it then, or update docs/ORIGINAL-SHA256.txt.

`python tests/app_test.py webkit` runs the same checks on Safari's engine. The original was checked on WebKitGTK with a shorter script, not with this command, so treat a first-run failure as possibly a test problem.

## Layout

| Path | What it is |
|---|---|
| `src/app.html` | Markup, styles, wording, and all screen logic. Has `/*FONTS*/`, `/*TILES*/`, `/*SOLVER*/` slots |
| `src/tiles.js` | Every tile drawn as SVG, including Chinese characters as outlines so no font is needed |
| `src/solver.js` | The 10 starter hands and the hand finder |
| `tools/build.js` | Joins them into `dist/index.html`, one file, no dependencies, no network requests |
| `docs/SPEC.md` | What every screen does, saved data, and the reasons behind odd-looking code |
| `docs/RULES.md` | The game rules the app teaches, and where they came from |
| `docs/ROADMAP.md` | Ways to make it official, with questions to ask the owner first |
| `docs/screenshots/` | How each screen should look (390 px wide phone) |
| `assets/` | A starter app icon. Not used by the app yet |
| `extras/` | The matching printable packet |

Never edit `dist/index.html` by hand. Edit `src/` and run `npm run build`.

## Rules for working on this

1. **Never add the National Mah Jongg League's hands** to the app, tests, docs, or sample data. Their yearly card is copyrighted. The app ships only its own 10 starter hands. "My card" lets a person type in hands from a card they own, stored only on their device. Keep it that way: no syncing, sharing, or bundling of those hands.
2. **Don't change a game rule from memory.** Check docs/RULES.md and its sources. Beginners will trust whatever the app says.
3. **Keep it working with no account and no network requests.** If a change needs either, ask the owner first.
4. **Saved data must survive updates.** Keep the storage key and field names, or convert old data. Everything loaded goes through `clean()`. Add new fields there.
5. **Escape anything a person typed** (player names, hand names, backups) with `esc()` before it goes into HTML.
6. **Writing style:** plain everyday words a beginner's parent would understand. Short sentences. No em dashes. Say "face up," not "exposed," unless explaining the X on a card.
7. **Phone first:** no sideways scrolling at 320 px, tap targets of 44 px or more where there is room, readable in light and dark.
8. Run `npm run test:logic` and `npm run test:app` after changes, and add a check for each bug you fix.
