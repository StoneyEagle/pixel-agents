# Pixel Agents — NoMercy Fork

A VS Code extension that turns your AI coding agents into animated pixel art characters in a virtual office.

Each Claude Code terminal you open spawns a character that walks around, sits at desks, and visually reflects what the agent is doing — typing when writing code, reading when searching files, waiting when it needs your attention.

**This is a fork** of [Pixel Agents by hootbu](https://github.com/hootbu/pixel-agents), which itself is based on the [original extension](https://marketplace.visualstudio.com/items?itemName=pablodelucca.pixel-agents) by pablodelucca.

## Fork Additions

This fork adds features for teams that use Claude Code with custom agent definitions (`.claude/agents/*.md`):

- **Agent auto-detection** — automatically detects externally-launched Claude Code sessions and their subagents by watching JSONL transcript files
- **Agent naming** — reads `displayName` from `.claude/agents/*.md` frontmatter to give each agent a real name instead of a UUID
- **Name deduplication** — only one character per agent name in the office (no clone armies)
- **Seat ownership** — furniture items can have an `owner` field; only the named agent can auto-assign to that seat
- **Permanent owner character** — configure `ownerName` in `.claude/pixel-agent.json` to always have a human character in the office
- **Main agent naming** — configure `mainAgentName` in `.claude/pixel-agent.json` to name the primary Claude Code session
- **Stale session cleanup** — agents whose JSONL files no longer exist are automatically pruned on restore
- **Active session scoping** — subagent scanning only looks at the most recent session, not all historical sessions

### Configuration

Create `.claude/pixel-agent.json` in your workspace:

```json
{
  "mainAgentName": "Arc",
  "ownerName": "Stoney"
}
```

- `mainAgentName` — name shown for the primary Claude Code session (default: `"Claude"`)
- `ownerName` — permanent human character that always appears in the office (optional)

Add `displayName` to your agent definition frontmatter (`.claude/agents/*.md`):

```yaml
---
displayName: Bastion
---
```

Add `owner` to chair furniture in your layout to reserve seats:

```json
{
  "type": "WOODEN_CHAIR_FRONT",
  "col": 30,
  "row": 15,
  "uid": "f-gen-42-abcd",
  "owner": "Bastion"
}
```

### Quick Start (Custom Agent Names)

If you use Claude Code with custom agent definitions (`.claude/agents/`), here's how to get your agents showing up with real names:

1. **Add `displayName` to each agent file** — e.g., `.claude/agents/my-backend-engineer.md`:
   ```yaml
   ---
   displayName: Bastion
   ---
   Your agent system prompt here...
   ```

2. **Create `.claude/pixel-agent.json`** in your workspace root:
   ```json
   {
     "mainAgentName": "Claude",
     "ownerName": "YourName"
   }
   ```

3. **Reload VS Code** — agents will now appear by their `displayName` when spawned as subagents.

Only agents with a `displayName` will appear as characters. Generic/unnamed subagents are filtered out to keep the office clean.

### Layout Generator

The included `generate-layout.py` creates a multi-room office layout. To assign agents to specific seats:

1. Create `seat-owners.json` next to the script (gitignored by default):
   ```json
   {
     "owner_desk": "YourName",
     "room_a_lead": "Claude",
     "room_1_seat_1": "Bastion"
   }
   ```
   See the `SEAT_OWNERS` dict in the script for all available seat keys.

2. Run `python generate-layout.py` — it auto-loads `seat-owners.json` if present, or pass a custom path: `python generate-layout.py my-config.json`

3. The generated layout is written to `~/.pixel-agent/layout.json` (auto-loaded by the extension).

### Backwards Compatibility

All additions are optional. A vanilla Pixel Agents setup without any of these customizations works exactly as before — `owner` fields default to unset, `displayName` falls back gracefully, and the permanent owner character only spawns when configured.

## Upstream Features

All features from hootbu's fork are included:

- Seat management and desk assignment system
- Task panel with real-time agent activity tracking
- Sub-agent visualization — Task tool spawns as separate characters linked to their parent
- Adaptive status detection with "Thinking..." indicator and smarter permission timers
- Zoom persistence and pixel-perfect 1px zoom steps
- Panel state retention across tab switches
- Sound notifications on agent turn completion
- Pixel text — place custom text on walls with a built-in font renderer and z-layer control
- Real-time token usage panel with per-agent breakdown and color-coded progress bars
- Mood reactions — happy, error, and stressed emoji bubbles based on agent activity
- Achievement system — 8 unlockable achievements with progress tracking and gallery
- Office pets — cats and dogs with AI behaviors, configurable via Settings
- Costume mode — change agent appearance at runtime with 6 character models and hue shift slider

![Pixel Agents screenshot](webview-ui/public/Screenshot.png)

## Features

- **One agent, one character** — every Claude Code terminal gets its own animated character
- **Live activity tracking** — characters animate based on what the agent is actually doing (writing, reading, running commands)
- **Seat management** — assign agents to specific desks, reassign with click-to-select UI, seats auto-generated from chair furniture
- **Task panel & sub-agents** — real-time panel showing agent activities; Task tool sub-agents spawn as separate characters linked to their parent
- **Office layout editor** — design your office with floors, walls, and furniture using a built-in editor
- **Speech bubbles** — visual indicators when an agent is waiting for input or needs permission
- **Sound notifications** — optional chime when an agent finishes its turn
- **Persistent layouts** — your office design is saved and shared across VS Code windows
- **Diverse characters** — 6 diverse characters with hue-shifted variants

<p align="center">
  <img src="webview-ui/public/characters.png" alt="Pixel Agents characters" width="320" height="72" style="image-rendering: pixelated;">
</p>

## Requirements

- VS Code 1.109.0 or later
- [Claude Code CLI](https://docs.anthropic.com/en/docs/claude-code) installed and configured

## Getting Started

### Quick setup (recommended)

```bash
git clone https://github.com/StoneyEagle/pixel-agents.git
cd pixel-agents
./setup.sh
```

That's it. Builds, packages, installs, and sets up the config directory. Reload VS Code after.

### Manual install

```bash
git clone https://github.com/StoneyEagle/pixel-agents.git
cd pixel-agents
npm install && cd webview-ui && npm install && cd ..
npm run build
npx @vscode/vsce package --no-dependencies
code --install-extension pixel-agent-1.3.0.vsix --force
```

After installation, reload VS Code (**Ctrl+Shift+P / Cmd+Shift+P -> Reload Window**).

### Usage

1. Open the **Pixel Agents** panel (it appears in the bottom panel area alongside your terminal)
2. Click **+ Agent** to spawn a new Claude Code terminal and its character
3. Start coding with Claude — watch the character react in real time
4. Click a character to select it, then click a seat to reassign it
5. Open the **Task panel** to monitor agent activities and sub-agent spawning
6. Click **Layout** to open the office editor and customize your space

## Office Assets

The office tileset used in this project is **[Office Interior Tileset (16x16)](https://donarg.itch.io/officetileset)** by **Donarg**, available on itch.io for **$2 USD**.

The tileset is not included in this repository due to its license. To use the full set of office furniture and decorations, purchase the tileset and run:

```bash
npm run import-tileset
```

The extension works without the tileset — you get default characters and basic layout, but the full furniture catalog requires the imported assets.

## How It Works

Pixel Agents watches Claude Code's JSONL transcript files to track what each agent is doing. When an agent uses a tool (like writing a file or running a command), the extension detects it and updates the character's animation accordingly. No modifications to Claude Code are needed — it's purely observational.

## Credits

- **Original extension**: [pablodelucca](https://github.com/pablodelucca) — created the original Pixel Agents concept
- **Major feature fork**: [Emir Yorgun / hootbu](https://github.com/hootbu) — added seats, tasks, sub-agents, pets, achievements, costumes, and much more
- **This fork**: [Stoney Eagle / StoneyEagle](https://github.com/StoneyEagle) — agent auto-detection, naming, seat ownership, owner character

## License

This project is licensed under the [MIT License](LICENSE).
