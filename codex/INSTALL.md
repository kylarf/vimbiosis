# Codex setup

Start the agent with `:Vbio codex`, or add this checkout's `bin` directory to
PATH and run `:VbioAttach` in Vim. In the external shell, run
`vimbiosis -s ID codex` with the displayed ID. The launcher configures the
Vim-owned MCP endpoint and supplies `--no-daemon`.

If upgrading, remove the old Vimbiosis skill symlinks and their matching
agent instructions. Restart Vim and the agent to switch to HTTP.

## Prompt and edit hooks

Use Codex CLI 0.172.0 or newer. From this checkout's root,
run:

```sh
codex plugin marketplace add "$PWD/codex" && codex plugin add vimbiosis-hooks@vimbiosis-local
```

The client registers the local marketplace and enables the plugin for your user
account. Keep the checkout at its registered path. If you previously installed
Vimbiosis hooks manually, remove only those old entries from your user or project
`hooks.json` to avoid duplicate calls.

Start Codex through Vimbiosis and review and trust the plugin hooks in `/hooks`. The
prompt hook supplies Vim context and resets the diff baseline on the first prompt
after Stop. The pre-edit hook checks for unsaved buffers and captures the baseline.
The post-edit hook refreshes Vim and records changes. These hooks cover
`apply_patch`.

The hooks use the MCP connection supplied by the Vimbiosis launcher. Sessions
started outside Vimbiosis may report that the server is unavailable and continue
without Vim integration.

To uninstall the plugin and unregister its marketplace, run:

```sh
codex plugin remove vimbiosis-hooks@vimbiosis-local && codex plugin marketplace remove vimbiosis-local
```
