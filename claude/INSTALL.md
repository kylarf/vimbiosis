# Claude Code setup

Start the agent with `:Vbio claude`, or add this checkout's `bin` directory to
PATH and run `:VbioAttach` in Vim. In the external shell, run
`vimbiosis -s ID claude` with the displayed ID. Both paths configure the
Vim-owned MCP endpoint for that launch.

If upgrading, remove the old Vimbiosis skill symlinks and their matching
agent instructions. Restart Vim and the agent to switch to HTTP.

## Prompt and edit hooks

Use a current Claude Code release with native MCP hooks. From this checkout's root,
run:

```sh
claude plugin marketplace add "$PWD/claude" && claude plugin install vimbiosis-hooks@vimbiosis-local --scope user
```

The client registers the local marketplace and enables the plugin for your user
account. Keep the checkout at its registered path. If you previously installed
Vimbiosis hooks manually, remove only those old entries from your user or project
`settings.json` or `settings.local.json` to avoid duplicate calls.

Restart Claude Code through Vimbiosis to load the plugin. The
prompt hook supplies Vim context and resets the diff baseline on the first prompt
after Stop. The pre-edit hook checks for unsaved buffers and captures the baseline.
The post-edit hook refreshes Vim and records changes. These hooks cover
`Edit` and `Write`.

The hooks use the MCP connection supplied by the Vimbiosis launcher. Sessions
started outside Vimbiosis may report that the server is unavailable and continue
without Vim integration.

To uninstall the plugin and unregister its marketplace, run:

```sh
claude plugin uninstall vimbiosis-hooks@vimbiosis-local --scope user && claude plugin marketplace remove vimbiosis-local
```
