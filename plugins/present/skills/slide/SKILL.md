---
name: slide
description: Use when a result, a fix or a method should be presented as a page that reads like slides, as in "present this", "present:slide", "show before and after", "make an artifact like a presentation", "explain the steps and the key points", "帮我做一个 artifact 展示效果", "像 presentation 一样", or when such a page needs a change. One idea per screen, shown with the real pictures, clips and numbers. Not for a .pptx file, and not for a robot run (use present:trace) or a page people fill in (use present:form).
---

# A page that presents like slides

One tall page. Every screen makes one point, and the picture makes it, not the text. Arrow keys and two buttons turn the pages. The user's rule for artifacts applies: show as much as possible, write as little as possible. Page text is in the user's language, short and plain.

If the user wants a deck to edit, download or hand in, use the artifact host's own Slides type or a .pptx instead.

## Order of the screens

1. **The result, shown.** The title says it with a number ("off by 12 cm before, on target now") and the before/after clip sits under it.
2. **Why it was wrong.** One cause, with the measurement that proves it.
3. **The method in three to five steps.** Each has its own small real picture and links to its detail screen.
4. **One screen per step that needs it.** Leave out the steps that explain themselves.
5. **All the results**, not only the best clip.
6. **What is still not fixed.** Always the last screen, as open as the first: a clip where it still fails, the cost, what it needs.

Five to nine screens. A screen that needs a second paragraph is two screens, or one too many.

## Start from the template

Copy `assets/deck.html` to the page's folder as `index.html`. It runs as it is, on made-up data, and has every part below. Keep the parts the story needs, delete the other sections **and their functions**, and replace everything under `REPLACE`.

| Part | Shows | Give it |
| --- | --- | --- |
| `film` | before and after, at the same moment: side by side when wide, a wipe on a phone, with a live number | one picture and one clip that hold both halves |
| `range` | when something was so | true or false over time |
| `line` | how one number grows or falls | `[x, y]` points, ticks, one or two marked points |
| `.steps` | the method at a glance | a canvas or picture per step |
| `arrows` | what was seen, and where the program puts it | a frame and two lists of points |
| `stepper` | something that improves in rounds | names, and what to draw for each |
| `strips` | every second of every recording | one error per second, `null` where it was not checked |
| `cloud` | something in space, which can be turned | coloured points and paths, z up; about 100,000 points at most |
| `.nums` | two to four big numbers | numbers from the data file |

Red is wrong or before, blue is right or after, on the whole page. Use no third meaning.

## Get the material first

- **Every number comes from a file a script wrote.** The script writes `data.json` beside the page and the page reads it with `fetch`. Never type a number from memory or from a chat, and check each claim in a title against the data.
- **Compare like with like**: same recording, same seconds, same camera, same measure. Say on the page what was measured, when a reader could take it for something else.
- **Points for `cloud`** go in a `.csv` beside the page, not in the HTML.
- **Before/after clip**: both halves go in one video, so they can never drift apart. Cut both from the same start time first.

```bash
ffmpeg -i before.mp4 -i after.mp4 -filter_complex "[0:v]scale=960:-2[a];[1:v]scale=960:-2[b];[a][b]hstack,format=yuv420p" \
  -an -c:v libx264 -crf 23 -movflags +faststart pair.mp4
ffmpeg -ss SECONDS -i pair.mp4 -frames:v 1 pair.jpg      # the still: the moment where the difference is largest
```

Clips of 5 to 15 seconds, H.264, no sound. Draw the marks (rings, outlines) into the video when it is made.

## Check, then publish

1. `uv run scripts/shots.py PAGE_FOLDER OUT_FOLDER` (path relative to this file) takes every screen at 1920, 1360, 720 and 400 px, light and dark. It must report sideways 0 and no errors. **Open every picture**: overlaps and cut-off text show only there.
2. Press every button, drag every slider, turn the 3D view, press the arrow keys.
3. **Watch every clip for people.** Make a sheet with `ffmpeg -i pair.mp4 -vf "fps=4,scale=480:-2,tile=4x5" sheet_%d.png` and look at all of them. A face, a screen with private text or a name tag means another clip or another crop.
4. Search the page and its data files for names, e-mail addresses, serial numbers, passwords and paths.
5. Read the artifact tools' page guide before the first publish. Publish the page with its files as a **new private artifact** when the user asked for an artifact, else hand over the local page. Never share it further yourself.
6. Keep the folder: page, media, the scripts that made the data, and a short `README.md` with the rebuild commands.

Report the link, the folder, and anything the data contradicted.

## Common mistakes

| Mistake | Instead |
| --- | --- |
| Opening with background | The result is the first screen |
| Two videos side by side that slowly drift apart | Both halves in one file |
| Showing only the best example | `strips` with every recording, and a screen for what still fails |
| "Much better" | The number before and after, in the same unit |
| A 3D view because it looks good | Only when the thing itself is spatial |
| A Chinese title that breaks inside a phrase | Wrap each phrase in a `<span>`, as the template does |
| Explaining a picture in a paragraph under it | A label on the picture |
