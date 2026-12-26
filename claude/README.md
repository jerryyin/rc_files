# Claude Code

On Windows, setup installs Claude Code through npm for the current user. On Linux, it reuses an installed Claude command or installs the npm CLI when missing. Both prepare Node and generate private settings. Use the normal `claude` command.

When Git moves to a shared installation, Windows setup clears the user variable `CLAUDE_CODE_GIT_BASH_PATH` only if it points to a missing `%LOCALAPPDATA%\Programs\Git\bin\bash.exe` and the Git installation on PATH has Bash. Restart the terminal to pick up the change.

## Setup

```sh
python3 ~/rc_files/.setup --package claude
```

On Windows:

```powershell
py -3 "$HOME/rc_files/.setup" --package claude
```

The tracked template and generator live in `.setup/`; neither is deployed into the home directory. Normal setup reads only the public template and writes an ordinary, untracked `~/.claude/settings.json`. Generated files are restricted to the current user and, on Windows, SYSTEM and administrators. `CLAUDE_CONFIG_DIR` and `CLAUDE_KEY_FILE` can select other locations.

Fresh setup seeds the template preferences. Ordinary reruns preserve existing preferences, add missing defaults and leave existing credentials intact. Equivalent settings are not rewritten. Use `--package claude --update` to refresh template preferences while retaining settings absent from the template. Edit `.setup/settings.json.template` to keep preferences for future machines; edits to the generated local file are local to that machine.

Normal setup never reads the vault. After making the vault available or replacing its key, apply credentials explicitly:

```sh
python3 ~/rc_files/.setup credentials --vault-scope work --package claude
```

This reads `~/vault-work/claude_key.txt` and updates only its subscription header, preserving other custom headers and preferences. `--vault PATH` or `CLAUDE_KEY_FILE` selects another source. Missing keys leave the local settings unchanged. Windows credential setup and Linux container startup call the same credential phase after preparing the vault; it runs no installers. An invalid key or settings file stops the hook without changing the settings file or printing the key.

Existing source-owned settings links become ordinary files; unrelated links require reconciliation. Full configuration migration retires obsolete launcher and template links.

## First-run state

Claude records first-run answers in its own `~/.claude.json` (`$CLAUDE_CONFIG_DIR/.claude.json` when set), not in `settings.json`. Both setup and the credential phase add only the missing answers, so a new container opens straight to the prompt:

- `hasCompletedOnboarding` skips the welcome and theme picker; the theme comes from the template.
- `hasSeenAutoDefaultNudge` skips the offer to replace the template's bypass default with auto mode.
- `customApiKeyResponses.approved` gains the last 20 characters of the template's placeholder `ANTHROPIC_API_KEY`, unless that key was rejected.
- `primaryApiKey` is removed when it equals that placeholder; Claude otherwise warns on every start that the environment key overrides the saved Console key. A different saved key is kept.
- `projects[path].hasTrustDialogAccepted` trusts the home directory and plain folders below it. Claude stops looking for trusted parents at a repository root, so each Git checkout still asks once and Claude records that answer itself.

Everything else in the file stays Claude's: login, history, counters and per-project data are preserved. The file is generated, never tracked, because Claude rewrites it on every run. An unreadable state file is reported and left for Claude to recover.

## Appearance

The public template selects `custom:gruvbox-material`. The native JSON theme in `.claude.links/themes/` supplies the Gruvbox Material dark, hard palette for interface accents and subtle diff backgrounds. Syntax highlighting stays enabled, and the existing scrolling renderer stays selected. See [Claude's native theme support](https://code.claude.com/docs/en/terminal-config#create-a-custom-theme). Inside tmux, Claude clamps to 256 colors unless `CLAUDE_CODE_TMUX_TRUECOLOR` is set and `COLORTERM` is `truecolor`; the Linux tmux configuration sets both for every pane, so the theme renders with its exact colors.

Setup links the whole dedicated themes directory to `~/.claude/themes`, so edits and newly created themes stay in the checkout even when Claude replaces a theme file while saving. Edit the source or use `/theme` to preview and edit it. New theme files still need explicit staging. Theme selection itself is a local preference; update `.setup/settings.json.template` to carry a different default to future machines. Restart Claude after first deploying the directory; subsequent theme-file edits reload automatically.

## Checks

```sh
python3 -B -m unittest discover -s claude/.setup/tests
```

Tests use temporary homes and fake credentials. They cover setup, key replacement, existing preferences, first-run state, file ownership and deployment reruns. Set `RC_CLAUDE_CLI_TEST=1` to include the installed CLI check against a fake localhost gateway. No test contacts the AMD gateway.

## Alternatives considered

A launch wrapper requires shell integration and process handling on every invocation. A native credential helper adds a runtime callback and uses different authentication headers from the current gateway configuration. Seeding public defaults during setup and applying secrets only in the credential phase keeps the normal CLI invocation and gives credentials an explicit local owner.

Tracking a copy of `.claude.json` would put Claude's constantly rewritten counters and history under version control. Seeding only the answers into the untracked file keeps the checkout clean. Replacing the placeholder API key with an `apiKeyHelper` might avoid the key question without touching the state file, but it is untested against the gateway and would not remove the onboarding or trust questions.
