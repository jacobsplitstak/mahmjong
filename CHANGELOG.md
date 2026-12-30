# What's new in MahmJong

This file is the only place changes are written down. The build turns it into the "What's new" list
at the bottom of the app, which shows the newest 5 versions.

How to add a release:
1. Raise the version in package.json (for example 1.3.0 to 1.4.0).
2. Add a section at the top with that version and today's date, exactly like the ones below.
3. Write one short line per change, starting with "- ". Plain words a beginner's parent would understand. No em dashes.
4. Run `npm run build`. It stops with a message if the top version doesn't match package.json.

## 1.3.1 (2026-12-30)
- The website now counts visits with Cloudflare Web Analytics. It uses no cookies, and it never sees the names, hands, or scores you type in.

## 1.3.0 (2026-12-30)
- New: a button on the Play tab keeps your phone's screen from going dark while you play.
- New: the Score tab lists every game so far, with who won and what each person got.
- New: you can score a misnamed tile. Whoever said the wrong name pays 4 times the hand, and nobody else pays.
- New: this "What's new" list.
- When a new version is ready, the app tells you, and one tap loads it.
- Fixed: a quick double tap on "Reset this app" could erase everything without asking twice.
- Fixed: with the app open in two places, like the home screen app and a browser tab, one could undo the other's changes.
- Fixed: after saving the app for use offline, an old bookmark to the page could show an error instead of the app.
- Fixed: restoring a big backup of My card hands could quietly skip a few.
- Fixed: the hand finder now lists a spare Joker under "You don't need these."
- Fixed: a leftover winner choice could give points to a seat that wasn't playing.
- A wrong quiz answer now tells you the right one.
- Clearer words in a few places, easier to see button edges, and a stronger outline when you move around with a keyboard.
- Install steps for Samsung Internet on Android.

## 1.2.0 (2026-12-30)
- The first time you open the website, a popup shows how to put MahmJong on your iPhone, Android phone, or computer.

## 1.1.0 (2026-12-30)
- New name: MahmJong. Your saved games and hands carry over.
- You can put it on your home screen, and it works without internet.

## 1.0.0 (2026-12-30)
- The original app, called Mahjong table buddy: picture lessons, a quiz, a tile guide, help for each turn, a hand finder, My card, and a score keeper.
