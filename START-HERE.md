# Start here

1. Unzip this folder somewhere you keep projects, such as `Documents\mahjong-table-buddy`.
2. Open that folder in Claude Code. In the desktop app, choose it as the project folder. In a terminal, `cd` into it and run `claude`.
3. Paste this as your first message:

> Read CLAUDE.md and everything in docs/. This is a finished, working app that I want to turn into an official one. Before you change anything:
> 1. Run `npm run verify` and show me that it matches the original exactly.
> 2. Run `npm run serve` so I can open it and check that it looks right.
> 3. Set up git and commit the untouched original, tagged v1.0.0.
>
> Then read docs/ROADMAP.md, ask me the questions at the top of it, and give me a plan. Don't redesign or rewrite anything unless I ask.

You need Node.js 18 or newer (nodejs.org). The app itself needs no other installs. The full screen-by-screen test also needs Python.

**Just want to see the app?** Open `dist/index.html` in any browser. That is the whole app.

## Moving your own saved data

The new app will live at a new address, so it starts empty. Before you switch, open the current app, go to Hands, then My card, tap "Copy my backup," and paste it into your notes. Restore it in the new one. Scoreboard totals don't move over.
