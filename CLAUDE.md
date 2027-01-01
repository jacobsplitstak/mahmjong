# MahmJong

Formerly "Mahjong table buddy," briefly "Momjong." Spell it MahmJong (capital M and J). A phone-first web app that helps a family of beginners learn and play American Mahjong at a real table with real tiles. It is a companion, not a video game. The owner is publishing it for family use under the name MahmJong without losing anything it did at v1.0.0.

The owner is non-technical. Explain things in plain words.

## Commands

```
npm run build       # rebuilds dist/index.html from src/
npm run serve       # http://localhost:8123   (add "-- --lan" to open it on a phone on the same Wi-Fi)
npm run test:logic  # hand finder against brute force, the party room rules (and 480,000 random taps on them), and the title screen toy's physics. A few seconds, no installs
npm run test:app    # about 1500 screen checks, then a party test with 4 phones and with 2 (tests/party_test.py). Needs: pip install -r tests/requirements.txt && python -m playwright install chromium webkit
```

**Live site:** https://mahmjong.app/ (domain bought on Cloudflare Registrar 2026-12-30, renews yearly). www.mahmjong.app, mahmjong.splitstak.com and mahmjong.jacoba1998.workers.dev also serve it; keep them so older home screen icons keep working.

**Hosting:** Cloudflare Worker `mahmjong` (`wrangler.jsonc` serves `dist/` as files, and `worker/index.js` answers only `/party/CODE`, the "Play together" rooms, one Durable Object per code), connected to GitHub repo `jacobsplitstak/mahmjong` with Workers Builds, the same way the owner's splitstak site is set up. Every push to `main` republishes. To update: add the changes to CHANGELOG.md (see rule 9), commit, then `npm run publish:site` (rebuilds, runs the logic tests and the screen checks, refuses if anything is uncommitted or GitHub has newer commits, pushes `main`). Always commit the rebuilt `dist/`. `dist/_headers` (from `src/pwa/_headers`) sets the live site's security headers. `npm run serve` sends the same headers, so check new features there before publishing.

GitHub Pages was tried first and abandoned: on 2026-12-30 every Pages job for this new repo (both the Actions workflow and "Deploy from a branch") sat queued and never started, while the owner's older repos had published fine. Don't move back to GitHub Pages without checking that this is fixed.

The untouched original is git tag `v1.0.0`. The byte-for-byte `verify` check was retired at the MahmJong rename (v1.1.0). The saved-data key stays `mahj-buddy-2` on purpose so saved data survives.

`python tests/app_test.py webkit` runs the same checks on Safari's engine. The original was checked on WebKitGTK with a shorter script, not with this command, so treat a first-run failure as possibly a test problem.

## Layout

| Path | What it is |
|---|---|
| `src/app.html` | Markup, styles, wording, and all screen logic. Has `/*FONTS*/`, `/*TILES*/`, `/*SOLVER*/`, `/*TOY*/` slots |
| `src/tiles.js` | Every tile drawn as SVG, including Chinese characters as outlines so no font is needed |
| `src/solver.js` | The 10 starter hands and the hand finder |
| `src/toy.js` | The physics for the title screen toy (tiles you can drag, stack and toss). Goes into the `/*TOY*/` slot |
| `tools/build.js` | Joins them into `dist/index.html`, one file, no dependencies, no network requests. Also writes the install files (manifest, `sw.js`, icons) into `dist/` |
| `worker/` | `room.mjs` is the "Play together" room logic. `index.js` runs it on Cloudflare. `tools/serve.js` runs the same logic locally |
| `src/pwa/` | Web app manifest and service worker (home screen install, works offline) |
| `dist/` | The whole website. Upload this folder to the host |
| `docs/SPEC.md` | What every screen does, saved data, and the reasons behind odd-looking code |
| `docs/RULES.md` | The game rules the app teaches, and where they came from |
| `docs/KNOWN-ISSUES.md` | Rare problems found in testing that the owner chose to set aside (2027-01-01). Don't chase them unless a real player hits one |
| `docs/ROADMAP.md` | Ways to make it official, with questions to ask the owner first |
| `docs/screenshots/` | How each screen should look (390 px wide phone) |
| `assets/` | App icons. `icon-maskable.svg` has extra room for Android's round crop. PNGs were rendered from the SVGs with headless Edge |
| `extras/` | The matching printable packet (5 pages). `npm run packet` rebuilds it with `tools/packet.js` from the app's own tiles and starter hands, so rerun it when a rule, a tile or a starter hand changes |

Never edit `dist/index.html` by hand. Edit `src/` and run `npm run build`.

## Rules for working on this

1. **Never add the National Mah Jongg League's hands** to the app, tests, docs, or sample data. Their yearly card is copyrighted. The app ships only its own 10 starter hands. "My card" lets a person type in hands from a card they own, stored only on their device. Keep it that way: no syncing, sharing, or bundling of those hands.
2. **Don't change a game rule from memory.** Check docs/RULES.md and its sources. Beginners will trust whatever the app says. The owner's order for settling any rule (2027-01-01): the printed card decides. If the card does not decide it, the League's official rules decide. If neither does, the app says nothing and docs/RULES.md lists it as open.
3. **Keep it working with no account and no network requests.** If a change needs either, ask the owner first. The one exception, chosen by the owner on 2026-12-30: Cloudflare Web Analytics, which Cloudflare adds to the live page by itself, counts visits. The CSP in `src/pwa/_headers` allows only its script (static.cloudflareinsights.com) and its report (cloudflareinsights.com). The second exception, chosen by the owner on 2026-12-30: "Play together" (v1.4.0) connects phones through the room server at `/party/CODE` on the app's own hosts. Only what the table needs goes there: party players' first names and seats, the shared step (whose turn it is, who picked, who wants a thrown tile, who is out, votes), and for a "Mahjong" who won, how, who threw the tile, the hand's points and the Jokers answer. No tiles, nothing from "Find my hand" or "My card", and no scoreboard go there: each phone keeps its own score. A room is deleted 12 hours after its last tap. Playing alone still makes no requests. The app's own code still makes no requests, and nothing a person types or saves is ever sent.
4. **Saved data must survive updates.** Keep the storage key and field names, or convert old data. Everything loaded goes through `clean()`. Add new fields there.
5. **Escape anything a person typed** (player names, hand names, backups) with `esc()` before it goes into HTML.
6. **Writing style:** plain everyday words a beginner's parent would understand. Short sentences. No em dashes. Say "face up," not "exposed," unless explaining the X on a card.
7. **Phone first:** no sideways scrolling at 320 px, tap targets of 44 px or more where there is room, readable in light and dark.
8. Run `npm run test:logic` and `npm run test:app` after changes, and add a check for each bug you fix.
9. **Changelog for every release.** Raise `version` in package.json and add a section at the top of CHANGELOG.md: `## 1.4.0 (YYYY-MM-DD)` then one `- ` line per change, in the writing style of rule 6. The build puts the newest 5 into the app's "What's new" footer and refuses to build if the top version doesn't match package.json.
