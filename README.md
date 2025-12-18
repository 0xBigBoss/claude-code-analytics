# Claude Code Analytics

Analyze Claude Code transcripts for usage insights. Understand your skill usage, token consumption, and tool patterns to improve your Claude Code workflow.

## Installation

```bash
cd analytics
uv sync
```

## Usage

```bash
# Analyze skill usage
uv run cc-analytics skills

# Only last 7 days
uv run cc-analytics skills --days 7

# Help
uv run cc-analytics --help
```

## Sample Output

```
Skill Usage Report
Total invocations: 276
Unique skills: 17

┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━┓
┃ Skill                            ┃ Uses ┃ Bar                  ┃ Projects ┃
┡━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━┩
│ typescript-best-practices        │  114 │ ████████████████████ │       20 │
│ linear-cli:linear                │   92 │ ████████████████     │       40 │
│ web-fetch                        │   18 │ ███                  │        6 │
│ ...                              │  ... │ ...                  │      ... │
└──────────────────────────────────┴──────┴──────────────────────┴──────────┘
```

## Data Source

Parses Claude Code transcripts stored at `~/.claude/projects/*/*.jsonl`. No hooks or external setup required - just analyzes your existing session data.

## Roadmap

- [x] **Phase 1**: Skill usage analytics
- [ ] **Phase 2**: Token economics (cost estimation, cache hit rates)
- [ ] **Phase 2**: Tool usage patterns
- [ ] **Phase 3**: Session insights
- [ ] **Phase 3**: Recommendations engine

## License

MIT
