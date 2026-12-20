# AGENTS.md (for Codex and other coding agents)

Everything an agent needs is already written down for Claude; this file only points there.

1. **Read `CLAUDE.md` first** (repo root). It is the project's rule book: what the folders are, the hard rules (no ROMs / generated C / ROM-derived files in git, all work on `dev`, `main` only on the user's request, no pull request unless asked), where tests and scratch files go on the Steam Deck, and which docs to read next.
2. **Session start / end:** follow the same steps Claude does, written in `.claude/skills/start/SKILL.md` (start) and `.claude/skills/sitzung-beenden/SKILL.md` (end of session). The parts about "Sonnet sub-agents" and Claude models do not apply to you; everything else does.
3. The user writes German and has no programming background: answer in German, plain and short; commands as one copyable block per step with progress output.

Do not duplicate rules here: when something changes, change `CLAUDE.md` (or the docs it names), not this file.
