# Codex setup

Start the agent with `:Vbio codex`, or add this checkout's `bin` directory to
PATH and run `:VbioAttach` in Vim. In the external shell, run
`vimbiosis -s ID codex` with the displayed ID. The launcher configures the
Vim-owned MCP endpoint and supplies `--no-daemon`.

## Prompt and edit hooks

Use Codex CLI 0.172.0 or newer. From this checkout's root,
run:

```sh
codex plugin marketplace add "$PWD/codex" && codex plugin add vimbiosis-hooks@vimbiosis-local
```

**IMPORTANT:** In `~/.codex/config.toml`, change `enabled = true` to
`enabled = false` under `[plugins."vimbiosis-hooks@vimbiosis-local"]`.
Vimbiosis enables the plugin for each attached session.

Start Codex through Vimbiosis and review and trust the plugin hooks in `/hooks`. The
prompt hook supplies Vim context and resets the diff baseline on the first prompt
after Stop. The pre-edit hook checks for unsaved buffers and captures the baseline.
The post-edit hook refreshes Vim and records changes. These hooks cover
`apply_patch`.

The hooks use the MCP connection supplied by Vimbiosis when it starts the agent.

To uninstall the plugin and unregister its marketplace, run:

```sh
codex plugin remove vimbiosis-hooks@vimbiosis-local && codex plugin marketplace remove vimbiosis-local
```
