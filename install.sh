#!/usr/bin/env bash
# Link this repository's skills, agents, and instructions into the local
# OpenCode and Claude Code configuration directories.
#
#   ./install.sh            install (idempotent, re-run after pulling)
#   ./install.sh status     show what is linked and where
#   ./install.sh uninstall  remove only links that point into this repo
#
# Override targets with OPENCODE_CONFIG_DIR / CLAUDE_CONFIG_DIR.

set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OC="${OPENCODE_CONFIG_DIR:-$HOME/.config/opencode}"
CC="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"

# Skills live in ONE physical place. ~/.claude/skills is read natively by Claude
# Code and by OpenCode (as a compatibility source), so a single link serves both.
SKILL_HUB="$CC/skills"

say()  { printf '%s\n' "$*"; }
warn() { printf 'warning: %s\n' "$*" >&2; }

link() { # link <target> <link-path>
  local target="$1" dest="$2"
  mkdir -p "$(dirname "$dest")"
  if [ -e "$dest" ] && [ ! -L "$dest" ]; then
    local backup="$dest.bak.$(date +%Y%m%d%H%M%S)"
    mv "$dest" "$backup"
    warn "moved existing $dest to $backup"
  fi
  ln -sfn "$target" "$dest"
}

unlink_ours() { # unlink_ours <path>
  local p="$1"
  [ -L "$p" ] || return 0
  local resolved
  resolved="$(readlink -f "$p" 2>/dev/null || true)"
  case "$resolved" in
    "$REPO"/*) rm -f "$p"; say "removed  $p" ;;
  esac
}

do_install() {
  local n_skills=0 n_agents=0

  for d in "$REPO"/skills/*/; do
    [ -d "$d" ] || continue
    link "$d" "$SKILL_HUB/$(basename "$d")"
    n_skills=$((n_skills + 1))
  done

  # Agent files are generated from agents/<name>/agent.md plus the two frontmatter
  # overlays. Render first, so a checkout that predates the last edit still installs
  # what the source says rather than a stale copy.
  if [ -f "$REPO/scripts/render_agents.py" ]; then
    if command -v python3 >/dev/null 2>&1; then
      python3 "$REPO/scripts/render_agents.py" --quiet
    else
      warn "python3 not found; installing the committed agent files as they are"
    fi
  fi

  # OpenCode does not read ~/.claude/agents, so agent files are linked twice.
  for f in "$REPO"/agents/opencode/*.md; do
    [ -e "$f" ] || continue
    link "$f" "$OC/agents/$(basename "$f")"
    n_agents=$((n_agents + 1))
  done
  for f in "$REPO"/agents/claude/*.md; do
    [ -e "$f" ] || continue
    link "$f" "$CC/agents/$(basename "$f")"
    n_agents=$((n_agents + 1))
  done

  # Base instructions. OpenCode reads ~/.config/opencode/AGENTS.md; Claude Code
  # reads ~/.claude/CLAUDE.md.
  link "$REPO/AGENTS.md" "$OC/AGENTS.md"
  link "$REPO/AGENTS.md" "$CC/CLAUDE.md"

  say ""
  say "installed $n_skills skill(s) and $n_agents agent file(s)"
  say "  skills -> $SKILL_HUB"
  say "  opencode agents -> $OC/agents"
  say "  claude agents   -> $CC/agents"
  say ""
  say "No restart needed: both tools watch these directories."
  say "In a running Claude Code session, /reload-skills picks up new skills."
}

do_uninstall() {
  for d in "$REPO"/skills/*/; do
    [ -d "$d" ] || continue
    unlink_ours "$SKILL_HUB/$(basename "$d")"
  done
  for f in "$REPO"/agents/opencode/*.md; do
    [ -e "$f" ] || continue
    unlink_ours "$OC/agents/$(basename "$f")"
  done
  for f in "$REPO"/agents/claude/*.md; do
    [ -e "$f" ] || continue
    unlink_ours "$CC/agents/$(basename "$f")"
  done
  unlink_ours "$OC/AGENTS.md"
  unlink_ours "$CC/CLAUDE.md"
  say "done"
}

do_status() {
  local found=0
  for p in "$SKILL_HUB"/* "$OC"/agents/*.md "$CC"/agents/*.md "$OC/AGENTS.md" "$CC/CLAUDE.md"; do
    [ -L "$p" ] || continue
    local resolved
    resolved="$(readlink -f "$p" 2>/dev/null || true)"
    case "$resolved" in
      "$REPO"/*) say "ok      $p -> $resolved"; found=$((found + 1)) ;;
    esac
  done
  [ "$found" -eq 0 ] && say "nothing installed from $REPO"
  say ""
  say "$found link(s) from $REPO"
}

case "${1:-install}" in
  install)   do_install ;;
  uninstall) do_uninstall ;;
  status)    do_status ;;
  -h|--help|help)
    sed -n '2,12p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'
    ;;
  *)
    say "unknown command: $1" >&2
    say "usage: $0 [install|status|uninstall]" >&2
    exit 2
    ;;
esac
