# paper-explain

Paste a paper link (arXiv, project page, OpenReview, any PDF) or a tool's GitHub release
and say "help me understand this". The skill:

1. **Syncs the library first.** The library is a git clone of your papers repo. It
   pulls before doing anything, so agents on every machine work in the same library.
2. **Files the PDF** under the project it serves, as `<Project>/<YYYY-MM-DD>-<Short>.pdf`
   (`2026-10-15-DexAgent.pdf`). The project comes from the scope lines in the library's
   `preferences.md`.
3. **Reads the whole paper and crops the authors' figures** straight from the PDF
   (`extract_figures.py`). Then it looks at every crop, both to check the crop and to
   understand the figure, because the authors' figure is the most precise description
   of the method. If the paper has a project page, it also lists that page's figures,
   videos and viewers (`page_media.py`) and keeps the ones that show a point better or
   in motion.
4. **Writes the explainer page** next to the PDF, as `<Project>/artifact/<name>.html`,
   in the reader's style from `preferences.md`:
   - the problem told on one running example: what each baseline does and exactly
     where it breaks;
   - a related-work table: what each neighbor solves, how, and how this paper differs,
     taken from the paper's own related-work section unless you ask for a deeper search;
   - then big picture → stages → per-stage details;
   - flowcharts that carry the example's values;
   - the original figures, explained region by region.
5. **Checks the page** in headless Chromium (`check_page.py`): every flowchart draws and
   fits, and nothing scrolls sideways on a phone.
6. **Publishes it as a page of one artifact**, whose home page mirrors the folder tree.
   It finds the artifact by its title in your artifact list, so every machine publishes
   into the same one, and creates it if the list has none. Any link to a paper, opened
   in a new tab, opens that paper there, and the address bar names the paper you are
   reading, so a reload or a copied link reopens it.
7. **Commits and pushes** the library, then loads the paper into the session so it can
   answer your follow-up questions.

**Recent.** The 最近一周 tab under the title shows only the papers filed in the last 7
days. Each stays in its own project folder; the tab is a view.

**Stars.** On the library pages, star a paper (the star on its card, or 星标 in its top
bar) or a whole folder (整个文件夹, by the folder's name). The 星标 switch under the title
shows only the starred papers. Ask for "my starred papers" and the skill reads the stars
itself, from every copy of the library your account can open.

**Temporary papers.** Add "temp" (or "temporary", 临时) and the page gets an artifact of
its own. Nothing is filed in the library or pushed.

Some feedback is about how you like papers explained in general, such as "fewer bullets"
or "explain the problem on the example". That kind goes into `preferences.md` and is
pushed, so every later paper follows it on every machine.

## Install

For Codex, follow the [Codex installation instructions](../../README.md#codex).
Both hosts load the same `skills/paper-explain/SKILL.md`.

```
/plugin marketplace add EricWang12/zw-claude-skills
/plugin install paper-explain@zw-claude-skills
```

## Setup

- **The library repo.** Step 0 of `skills/paper-explain/SKILL.md` names it
  (`EricWang12/all_papers`), together with the lab-machine clone path. Point both at
  your own repo. The reader profile, the projects and the artifact title live in that
  repo's `preferences.md`. If the repo has none, the first run asks and writes one.
- **Push access** to that repo from every machine that runs the skill.
- **PDFs stay local.** The library's `.gitignore` keeps them out of git, which keeps
  the repo small. Each page records a versioned PDF link, so any machine can fetch the
  same file again.
- **Tools:** `uv` (the scripts bring PyMuPDF and Playwright through inline script
  metadata) and poppler's `pdfinfo`.
- **Page check browser.** On a new machine, install it once:
  `uv run --with playwright==1.63.0 playwright install chromium-headless-shell`

## What you say

> help me understand this paper https://arxiv.org/abs/2609.35318

> add this to my library: https://dexagent1.github.io

> what changed in this release? https://github.com/isaac-sim/IsaacLab/releases/tag/v3.0.0

> TL;DR this one for the real-to-sim project https://openreview.net/forum?id=...

> explain this, temp: https://arxiv.org/abs/2609.35318

> write the related work from my starred papers

## What you get back

- The PDF and its explainer page in the library, committed and pushed
- A link that opens the page directly: the library artifact's link plus `#<name>`
- The project it was filed under and why, plus three TL;DR lines
- A session that already holds the paper, ready for your questions. Changes to the page
  that come out of your questions and feedback wait on a list and go out together: an
  hour after your last message, or as soon as you say "update the page"
- `/remote-control` as the last line of the first reply: type it to continue the
  session from your phone or claude.ai/code
- **The repo and the artifact kept whole, both ways.** Every run first gives each side what
  the other has: a page explained in a claude.ai chat (artifact only) is copied into the
  repo and pushed, and a page that never reached the artifact is published. Nothing is
  deleted. A page changed on both sides keeps the repo's copy and is named
  (`scripts/sync_plan.py` decides which way each page goes)
- **One artifact for about 500 papers.** A version of an artifact holds at most 511
  files, so the artifact holds the pages and keeps their figures in its asset store
  (5000 files, 1 GiB; no PDF is stored). The store's file count fills first, so a page's
  stills go up as one pack of WebP images and its videos one by one: about 4 stored
  files and 2 MB a page, where one file per figure took 16 files and 2.6 MB
  (`scripts/stage_plan.py` makes the packs). Each copy publishes `figures.js`, its map
  from a figure's path to the asset or pack that stores it, and `library.js` points the
  pages' figures there; the pages and the repo's figures stay as they are
  (`scripts/figures_map.py` writes the map and checks every upload)
- **The same library on every Claude account.** Each account has its own copy of the
  artifact; the GitHub repo is the hub they share. Pages and stars made in one account
  reach the repo at that account's next run, and every other account at its own next run.
  A star or an unstar travels too: the repo's `stars.json` holds the shared set, and each
  copy remembers its stars at its last sync, so only what changed there is applied
  (`scripts/stars_sync.py`). After switching accounts, say "sync" (or "同步") to bring the
  account you are in up to date without explaining a paper
- **Pages that brief an agent.** Every page, and the home page, carries a hidden
  `agent-context` block (the paper's PDF, arXiv, project page and code links, the page's
  file in the GitHub repo, the profile, how to answer and change it). Open the artifact on
  claude.ai and ask the chat beside it: it reads the block, readers never see it
