# Sourced for every zsh, including non-interactive SSH commands (`ssh host mosh-server`).
# Interactive setup stays in .zshrc; keep this file minimal and side-effect free
# (no pass, no subprocess calls — it runs for every zsh invocation).
typeset -U path

# Homebrew (macOS)
[ -d /opt/homebrew/bin ] && path=(/opt/homebrew/bin /opt/homebrew/sbin $path)

# home-manager standalone profile (plain Linux)
[ -d "$HOME/.nix-profile/bin" ] && path=("$HOME/.nix-profile/bin" $path)

# user toolchain: local bins + cargo + proto (proto must outrank nix-profile so
# .prototools version pins apply)
path=("$HOME/.local/bin" "$HOME/.cargo/bin" "$HOME/.proto/shims" "$HOME/.proto/bin" $path)

# pnpm global bins (claude/codex etc.)
export PNPM_HOME="$HOME/.local/share/pnpm"
# pnpm 11+ uses bin/; keep the legacy directory as a fallback.
# .config/pnpm/rc directs pnpm 10 installs into bin/ as well.
path=("$PNPM_HOME/bin" "$PNPM_HOME" $path)

# Share Chrome authentication on Linux dev servers without sharing agent tabs.
# Herdr pane IDs stay unique across concurrent agents in the default session.
if [[ "$OSTYPE" == linux* ]]; then
    export AGENT_BROWSER_PIN_TAB=1
    if [[ -n "${HERDR_PANE_ID:-}" && -z "${AGENT_BROWSER_SESSION:-}" ]]; then
        export AGENT_BROWSER_SESSION="herdr-${HERDR_PANE_ID//:/-}"
    fi
fi
