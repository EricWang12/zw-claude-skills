# KISS rules

| Scope | Rule |
| --- | --- |
| Code | Keep it elegant. Use Hydra YAML to compose defaults and override settings by component. |
| Commit messages | Summarize the change. Omit authorship credits. |
| Explanations, webpages and artifacts | Show the big picture first. Expand each branch visually with minimal text. |
| Parallel work | Always use subagents for independent tasks. Verify and combine their results. |

Edit [rules/RULES.md](rules/RULES.md) to change the instructions. Keep the
`<user-standing-rules>` wrapper.

## Install

| Client | From the registered [marketplace](../../README.md#install) |
| --- | --- |
| Claude Code | `/plugin install kiss-rules@zw-claude-skills` |
| Codex | `codex plugin add kiss-rules@zw-claude-skills` then review the hook in `/hooks` |

Start a new session. The hook needs Bash and Python 3. The repository's
`install.sh` only installs skills, so it skips this plugin.

## How it works

```text
startup / clear / compact
        ↓
hooks/session-start → rules/RULES.md → session instructions
```

The hook supplies guidance. The host controls permissions and subagent availability.
Pass relevant rules to each subagent because it may start with a separate context.

## Manual Claude Code setup

If you use the hook without the plugin, merge this entry into
`~/.claude/settings.json` and replace the example path.

```json
{
  "hooks": {
    "SessionStart": [
      {
        "matcher": "startup|clear|compact",
        "hooks": [
          {
            "type": "command",
            "command": "/absolute/path/to/plugins/kiss-rules/hooks/session-start",
            "async": false
          }
        ]
      }
    ]
  }
}
```

## Test from the plugin directory

```bash
./hooks/session-start | python3 -m json.tool
```

`hookSpecificOutput.additionalContext` should match `rules/RULES.md` exactly.
