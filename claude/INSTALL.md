# Claude Code setup

Start the agent with `:Vbio claude`, or add this checkout's `bin` directory to
PATH and run `:VbioAttach` in Vim. In the external shell, run
`vimbiosis -s ID claude` with the displayed ID. Both paths configure the
Vim-owned MCP endpoint for that launch.

## Prompt and edit hooks

Use a current Claude Code release with native MCP hooks. From this checkout's root,
run:

```sh
claude plugin marketplace add "$PWD/claude" && claude plugin install vimbiosis-hooks@vimbiosis-local --scope user
```

The plugin installs disabled. Vimbiosis enables it for each attached session.

Start Claude Code through Vimbiosis to load the plugin. The
prompt hook supplies Vim context and resets the diff baseline on the first prompt
after Stop. The pre-edit hook checks for unsaved buffers and captures the baseline.
The post-edit hook refreshes Vim and records changes. These hooks cover
`Edit` and `Write`.

The hooks use the MCP connection supplied by Vimbiosis when it starts the agent.

To uninstall the plugin and unregister its marketplace, run:

```sh
claude plugin uninstall vimbiosis-hooks@vimbiosis-local --scope user && claude plugin marketplace remove vimbiosis-local
```
