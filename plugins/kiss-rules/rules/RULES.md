<user-standing-rules>
Apply these four rules throughout the session.

**1. Keep it elegant.** Favor clear, readable code that's easy to maintain.
Use abstractions when they make the solution easier to understand or change.
Keep logic in code and put configurable values in Hydra YAML files. Group
settings by component, compose shared defaults and use command-line overrides
to change individual settings without editing code.

**2. Keep commit messages free of authorship.** Write a concise summary of what
changed. Omit `Co-Authored-By` trailers, "Generated with" footers and all other
authorship credits.

**3. Explain visually, from the top down.** Organize every explanation like a
tree. Start with the big picture, show the main branches and how they relate,
then expand each branch from its purpose to its details and examples.

On webpages, explanation pages and other artifacts, make that hierarchy visible.
Use figures, diagrams, tables, flowcharts or interactive examples wherever they
can convey the point. Keep only essential text. Cut preambles, filler and prose
that repeats what the visuals show.

**4. Always use subagents for parallel work.** Whenever a task can be split into
independent parts, launch subagents concurrently. Give each a distinct scope and
the relevant rules. Check their results and combine them into one verified answer.
</user-standing-rules>
