# Vimbiosis

Vimbiosis connects Vim 8+ (best supported on Vim 9) to Codex and Claude Code.

## Installation

Install Vimbiosis as a native Vim package. Vim loads the package
automatically on startup.

```sh
git clone https://github.com/kylarf/vimbiosis.git "$HOME/.vim/pack/vendor/start/vimbiosis"
cd "$HOME/.vim/pack/vendor/start/vimbiosis"
```

You can also use your Vim plugin manager of choice to install `kylarf/vimbiosis`
as a full repository. For example, with vim-plug, add `Plug 'kylarf/vimbiosis'`
to your plugin list and run `:PlugInstall`.

Run the hook installation commands below from the root of your Vimbiosis
checkout. If you used a plugin manager, use the checkout it installed.

### Codex

With Codex CLI 0.172.0 or newer, run this from the Vimbiosis checkout root.

```sh
codex plugin marketplace add "$PWD/codex" && codex plugin add vimbiosis-hooks@vimbiosis-local
```

**IMPORTANT:** In `~/.codex/config.toml`, change `enabled = true` to
`enabled = false` under `[plugins."vimbiosis-hooks@vimbiosis-local"]`.
Vimbiosis enables the plugin for each attached session.

Start Codex with `:Vbio codex`, then review and trust the plugin hooks in
`/hooks`. See the [Codex setup guide](codex/INSTALL.md) for more details.

### Claude Code

With a Claude Code release that supports native MCP hooks, run this from the
Vimbiosis checkout root.

```sh
claude plugin marketplace add "$PWD/claude" && claude plugin install vimbiosis-hooks@vimbiosis-local --scope user
```

Start Claude Code with `:Vbio claude`. See the
[Claude setup guide](claude/INSTALL.md) for more details.

## Usage

Start with `:Vbio codex` or `:Vbio claude`. Vim supplies session-specific MCP
configuration to the agent in its terminal split. To start an external agent
against the same Vim instance, add this checkout's `bin` directory to your
PATH. Run `:VbioAttach` in Vim, then run `vimbiosis -s ID codex` (or
`vimbiosis -s ID claude`) in your external shell using the displayed ID.
You can omit `-s ID` when exactly one live session matches your working
directory. Pass agent arguments after the agent name.

The prompt hook supplies Vim's working directory and editable file buffers.
The prompt and edit hooks call the Vim-owned MCP listener directly.
When a file buffer has focus, it also supplies the cursor and any active Visual
selection range. Ask the agent to read unsaved buffer text, open a file at a
location, or focus an existing file window using Vimbiosis MCP tools.
To enable arbitrary Ex commands and mapped keys, set
`let g:vimbiosis_allow_arbitrary_actions = 1` in your vimrc. These actions run
with Vim's local permissions.

The bridge uses Vim's job and JSON channel callbacks. It requires Python 3
available as `python3` and a Vim built with `+job`, `+channel`, `+timers`, and
`+json`; terminal launching also requires `+terminal`. Clients connect through
MCP Streamable HTTP bound only to `127.0.0.1`, authenticated with a random per-session token,
using the same transport on macOS, Linux, and Windows.

On Windows, use Git Bash with `vim`, `python3`, and the agent commands
available on its PATH. The external launcher uses native `codex.exe` or
`claude.exe`. You can also pass the full executable path. Use Windows paths
such as `C:/work/file.txt` in arguments that the native agent treats as paths.

The hook plugin installs both pre- and post-edit hooks.
Pre-edit checks block direct edits when a Vim buffer contains unsaved work and
ask the agent to wait for your decision. The first prompt after Stop resets
the diff baseline. Follow-ups delivered during the same turn share the baseline.
The first successful pre-edit check for each file captures its
disk contents for the cumulative diff shown after each edit.

Use `:VbioChanges` to review changed regions across files, or `:VbioNext` and
`:VbioPrevious` to navigate them. Run `:VbioDiff` from a file or a selected
change-list row to open a native diff tab with the pre-edit snapshot on the left
and the editable file on the right. Use `[c` and `]c` to navigate hunks,
`do` to restore a hunk from the snapshot, and `:tabclose` to leave the review.
`:VbioDiffAll` opens one review tab per changed file with a snapshot, reusing
any review tabs already open.

Outside the review tab,
entering Insert mode clears the current
buffer's highlights, virtual text and deletion signs while retaining the change
list. `:VbioClear` clears the current buffer's markers manually;
`:VbioChangesClear` clears the list and all its markers. See `:help
vimbiosis-changes`.

On Vim builds with `+textprop` and patch 9.0.0438 or newer, diff markers are
prepended inline: `+` for additions and replacement text, and `-` for removed
original lines displayed as wrapping virtual text. Added and removed rows use
their respective highlight colors without opening a sign gutter. Set `let
g:vimbiosis_enable_virtual_text = 0` in your vimrc to use gutter signs instead:
`+` for additions, `~` for modifications (with a distinct highlight color), and
`-` for deletions. With Vim's default `signcolumn=auto`, the gutter appears
only while signs are present. The default virtual-text setting is `1`, read on
each repaint; unsupported builds use gutter signs. Virtual text never changes
buffer contents; replacement updates and all marker-clearing commands remove
it.

The review list opens automatically once it contains changes to multiple files,
preserving your keyboard focus. Single-file changes do not automatically open
the list. Set `let g:vimbiosis_auto_open_changes = 0` in your vimrc to disable
automatic opening.

## License

Vimbiosis is licensed under the GNU General Public License, version 3 or (at
your option) any later version. See [LICENSE](LICENSE) for the full license
text.
