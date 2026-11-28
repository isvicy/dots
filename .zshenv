# Sourced for every zsh, including non-interactive SSH commands (`ssh host mosh-server`).
# Interactive setup stays in .zshrc; keep this file minimal and side-effect free
# (no pass, no subprocess calls — it runs for every zsh invocation).
typeset -U path

# Core XDG & editor defaults
export XDG_CONFIG_HOME="$HOME/.config"
export EDITOR='nvim'

# Privacy / telemetry opt-out (applies to interactive shells, non-interactive
# agent subshells, and desktop apps using login-shell env capture)
export DO_NOT_TRACK=1
export DISABLE_TELEMETRY=1
export DISABLE_GROWTHBOOK=1
export CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1
export T3CODE_TELEMETRY_ENABLED=false # T3 Code desktop reads this via login-shell capture; restart app to apply

# Homebrew (macOS)
[ -d /opt/homebrew/bin ] && path=(/opt/homebrew/bin /opt/homebrew/sbin $path)

# home-manager standalone profile (plain Linux)
[ -d "$HOME/.nix-profile/bin" ] && path=("$HOME/.nix-profile/bin" $path)

# user toolchain: local bins + cargo + proto (proto must outrank nix-profile so
# .prototools version pins apply)
[ -d "$HOME/.npm-global/bin" ] && path=("$HOME/.npm-global/bin" $path)
[ -d "$HOME/.kimi-code/bin" ] && path=("$HOME/.kimi-code/bin" $path)
path=("$HOME/.local/bin" "$HOME/.cargo/bin" "$HOME/.proto/shims" "$HOME/.proto/bin" $path)

# pnpm global bins (claude/codex etc.)
export PNPM_HOME="$HOME/.local/share/pnpm"
# pnpm 11+ uses bin/; keep the legacy directory as a fallback.
# .config/pnpm/rc directs pnpm 10 installs into bin/ as well.
path=("$PNPM_HOME/bin" "$PNPM_HOME" $path)

# agent-browser defaults & shared Chrome session isolation on Linux dev servers
export AGENT_BROWSER_IDLE_TIMEOUT_MS=600000
export AGENT_BROWSER_DEFAULT_TIMEOUT=60000
# Share Chrome authentication on Linux dev servers without sharing agent tabs.
# Herdr pane IDs stay unique across concurrent agents in the default session.
if [[ "$OSTYPE" == linux* ]]; then
    export AGENT_BROWSER_PIN_TAB=1
    if [[ -n "${HERDR_PANE_ID:-}" && -z "${AGENT_BROWSER_SESSION:-}" ]]; then
        export AGENT_BROWSER_SESSION="herdr-${HERDR_PANE_ID//:/-}"
    fi
fi
