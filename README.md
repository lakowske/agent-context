# agent-context

A context aggregation tool for AI agents that imports commands, skills, and tool definitions from project repositories and adapts them to agent-specific formats.

## Purpose

agent-context serves as a central hub that:

1. **Discovers** commands and skills from tool projects via `.toolrc` files
2. **Aggregates** them into a unified registry (`imports.json`)
3. **Adapts** them to agent-specific formats using adapters
4. **Syncs** them to agent configuration directories

This enables:
- **Single source of truth**: Commands/skills live with their tools
- **Multi-agent support**: Same tool works with Claude Code, OpenRouter, etc.
- **Easy discovery**: New tools are automatically available to agents
- **Version control**: Tool definitions are versioned with their code

## Architecture

### Three-Layer Design

```
┌─────────────────────────────────────────────────────────┐
│ Layer 3: Agent Configs                                  │
│ ~/.claude/commands/    ~/.openrouter/prompts/           │
└─────────────────────────────────────────────────────────┘
                          ▲
                          │ (adapters convert format)
                          │
┌─────────────────────────────────────────────────────────┐
│ Layer 2: agent-context (This Project)                   │
│ - imports.json (registry)                               │
│ - adapters/ (passthrough, openrouter, etc.)             │
│ - scripts/sync-context.py                               │
└─────────────────────────────────────────────────────────┘
                          ▲
                          │ (reads .toolrc files)
                          │
┌─────────────────────────────────────────────────────────┐
│ Layer 1: Tool Projects                                  │
│ ~/Software/dev/tradingview-charts/                      │
│   ├── commands/charts.md                                │
│   ├── skills/tradingview-charts/SKILL.md                │
│   └── .toolrc                                           │
└─────────────────────────────────────────────────────────┘
```

### Claude Code Format as Standard

All commands and skills in tool projects use **Claude Code format** with YAML frontmatter:

**Command format** (`commands/*.md`):
```markdown
---
description: Capture TradingView charts and perform technical analysis
allowed-tools: Bash(*), Read(*), Write(*), Skill(tradingview-charts)
argument-hint: [symbol]
---

# Command Instructions

$ARGUMENTS

## Workflow
...
```

**Skill format** (`skills/*/SKILL.md`):
```markdown
---
name: tradingview-charts
description: Capture TradingView charts at multiple timeframes
allowed-tools: Bash(tradingview-charts:*)
---

# Skill Documentation
...
```

### Adapters

#### Passthrough Adapter (Claude Code)

Simply copies files as-is since they're already in Claude Code format:

```python
adapter.copy_command(source_file, dest_file)  # Just copy
adapter.copy_skill(source_dir, dest_dir)      # Just copy
```

#### Future: OpenRouter Adapter

Converts FROM Claude Code TO OpenRouter format:

```python
# Parse Claude Code frontmatter
frontmatter, body = parse_claude_frontmatter(content)

# Convert syntax
body = body.replace("$ARGUMENTS", "{user_input}")
body = body.replace("Skill(", "invoke_capability(")

# Map tools
tools = convert_tools_to_openrouter_format(frontmatter["allowed-tools"])
```

## Project Structure

```
agent-context/
├── imports.json              # Registry of tool projects
├── adapters/                 # Format adapters
│   ├── __init__.py
│   └── passthrough.py       # Claude Code passthrough adapter
├── scripts/
│   └── sync-context.py      # Sync script
├── src/agent_context/       # Python package (future CLI)
└── README.md
```

## Quick Start

### 1. Configure imports.json

Add your tool projects to the registry:

```json
{
  "projects": [
    {
      "name": "tradingview-charts",
      "path": "~/Software/dev/tradingview-charts",
      "enabled": true
    }
  ],
  "adapters": {
    "claude-code": {
      "adapter": "passthrough",
      "output_dir": "~/.claude"
    }
  }
}
```

### 2. Run sync script

```bash
cd ~/Software/dev/agent-context
python scripts/sync-context.py
```

Output:
```
============================================================
Agent Context Sync - Claude Code
============================================================
Output directory: /home/seth/.claude

📦 Syncing: tradingview-charts
   Path: /home/seth/Software/dev/tradingview-charts
  ✓ Copied command: charts -> /home/seth/.claude/commands/charts.md
  ✓ Copied skill: tradingview-charts -> /home/seth/.claude/skills/tradingview-charts

============================================================
✓ Sync complete!
============================================================
```

### 3. Use commands in Claude Code

Commands are now available:
```bash
/charts SPY  # Uses the charts command
```

Skills are automatically invoked based on context.

## Tool Project Format

Each tool project should have:

### .toolrc File

Metadata about the tool and its commands/skills:

```json
{
  "name": "tradingview-charts",
  "description": "TradingView chart capture and analysis",
  "version": "1.0.0",
  "category": "trading",
  "format": "claude-code",
  "commands": [
    {
      "name": "charts",
      "file": "commands/charts.md",
      "description": "Capture and analyze TradingView charts"
    }
  ],
  "skills": [
    {
      "name": "tradingview-charts",
      "directory": "skills/tradingview-charts",
      "description": "Automated TradingView chart capture"
    }
  ],
  "binaries": [
    {
      "name": "tradingview-charts",
      "path": "~/bin/tradingview-charts"
    }
  ]
}
```

### Directory Structure

```
your-tool-project/
├── .toolrc                  # Tool metadata
├── commands/               # Command definitions (Claude Code format)
│   └── yourcommand.md
├── skills/                 # Skill definitions (Claude Code format)
│   └── yourskill/
│       └── SKILL.md
├── src/                    # Tool source code
└── ...                     # Other project files
```

## Migrated Projects

The following projects have been migrated to this architecture:

1. **tradingview-charts** - Chart capture and analysis
   - Commands: `charts`
   - Skills: `tradingview-charts`

2. **ib-yard** - Interactive Brokers tools
   - Commands: `smallcap`, `ibcharts`, `daily_trade_review`
   - Skills: `ib-market-research`

3. **service-monitor** - Service health monitoring
   - Skills: `service-monitor`

4. **trading-workflows** - Trading review workflows
   - Commands: `drc`, `retrospective`, `weekly-review`, `monthly-review`

5. **network-admin** - Network and system administration
   - Skills: `network-admin`, `reverse-proxy`

## Development

### Adding a New Tool Project

1. Create `.toolrc` in your project root
2. Add commands to `commands/` directory (Claude Code format)
3. Add skills to `skills/` directory (Claude Code format)
4. Add project to `imports.json` in agent-context
5. Run `python scripts/sync-context.py`

### Creating a New Adapter

For a new agent system (e.g., AutoGPT):

1. Create `adapters/autogpt.py`
2. Implement conversion FROM Claude Code TO AutoGPT format
3. Add adapter config to `imports.json`
4. Update sync script to support new adapter

### Testing

```bash
# Run tests
make test

# Format code
make format

# Lint code
make lint
```

## Benefits

### For Tool Developers

- Commands/skills live with the tool code
- Version controlled together
- Easy to maintain and update
- Discoverable by default

### For Users

- All tools automatically available
- Consistent format across tools
- Works with multiple AI agents
- Easy to enable/disable tools

### For the Ecosystem

- Encourages modular tool development
- Reduces duplication
- Promotes reuse
- Agent-agnostic design

## Future Enhancements

1. **CLI tool** for managing imports
2. **OpenRouter adapter** for openrouter-agent
3. **Dependency resolution** between tools
4. **Version compatibility** checking
5. **Tool discovery** via GitHub topics
6. **Auto-sync** on tool updates

## License

MIT

## Author

Seth Lakowske
