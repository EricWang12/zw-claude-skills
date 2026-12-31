---
name: trace
description: Use when a finished run should be presented as a trace page, as in "present:trace", "present the trace", "present this run", "展示这次运行", "把 trace 做成 artifact", above all a PyRUA / RUA robot episode (real arm or simulator). Follows the rua-trace skill. Not for presenting a result or a method in general (use present:slide).
---

# Present a run's trace

The method is the `rua-trace` skill. This skill only leads there, so that there is one copy to keep up to date.

1. Load the `rua-trace` skill. If it is not in the list of skills, read `../../../rua-trace/skills/rua-trace/SKILL.md` relative to this file. If neither is there, tell the user to install `rua-trace` from this marketplace, and stop.
2. Follow it from top to bottom: data map, page order, player, checks, publishing. Its `scripts/`, `assets/` and `references/` are relative to its own file.

**A run that is not a RUA episode** (another robot, an agent session, a training job): its data map does not apply. Look at the run's own files, and write down which file gives the time of each event before building anything. Keep the rest: one clock for everything, the player and clickable timeline, one block per turn, and its checks. If there is no shared clock, say so, and don't guess one.
