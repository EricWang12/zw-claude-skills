# present

Turns finished work into a page people can look at or use. Say what kind of page:

| Skill | What you get |
| --- | --- |
| **`present:slide`** | A page that reads like slides: the result first, then why, how, all results and what is still not fixed. Before/after clips, timelines, a 3D view, arrow keys |
| **`present:form`** | A page people fill in. Each person's answers are saved and can be changed; the owner sees counts and a table |
| **`present:trace`** | A trace page of one run. Follows the [`rua-trace`](../rua-trace/README.md) skill, so install that too |

*"present:slide the new calibration, before and after"*, *"present:form: who comes on Friday, and what can they eat"*, *"present:trace the last episode"*.

## Bundled files

| File | Purpose |
| --- | --- |
| `skills/slide/assets/deck.html` | the slide page with every part, on made-up sample data; open it in a browser |
| `skills/slide/scripts/shots.py` | one picture per screen at 1920, 1360, 720 and 400 px, light and dark, plus sideways scroll and script errors. Needs `uv` and a Chromium that Playwright has installed |
| `skills/form/assets/form.html` | the form page, with sample questions |

Making clips needs `ffmpeg`. Publishing and saved answers need Claude's artifact tools. Without them, slides stay a local page and a form cannot collect anything.

## Install

[Repository installation](../../README.md#install). To use a local checkout in Claude Code at once, with the `present:` names:

```bash
ln -s /absolute/path/to/zw-claude-skills/plugins/present ~/.claude/skills/present
```

The repository's `install.sh` links the skills one by one, so there they are called plain `slide`, `form` and `trace`.

## Another kind of page

Add `skills/<name>/SKILL.md` here and a row in the table above. It is then called `present:<name>`.
