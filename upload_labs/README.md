# Upload Labs

An incremental/idle game where you build a massive data processing empire!

## About

Upload Labs is a deep incremental game built with Python and Pygame. Start with basic internet infrastructure and progressively unlock file types, automation, cryptocurrency mining, and prestige systems. Watch your income grow from thousands to trillions!

## Installation

### Requirements
- Python 3.7+
- Pygame

### Install Pygame

```bash
pip install pygame
```

## Running the Game

```bash
cd upload_labs
python3 main.py
```

## How to Play

### Getting Started
1. Launch the game - you'll see a startup screen with 3 save slots
2. Click on an empty slot to start a new game
3. You start with $1,000 - use it wisely!

### Basic Gameplay

**Placing Buildings:**
- Click on a building in the hotbar at the bottom
- Click on the grid to place it
- Buildings will light up green if placement is valid, red if invalid

**Creating Connections:**
- Buildings need to be connected to transfer resources
- Currently you need to manually create connections in code (this will be improved)
- Connections transfer resources from outputs to inputs

**Collecting Money:**
- Some buildings like collectors accumulate money
- Click on them when they glow to collect
- Money is used to buy more buildings and upgrades

### Controls

**Camera:**
- `W/A/S/D` or Arrow Keys - Pan camera
- `Right Mouse Button + Drag` - Pan camera
- `Mouse Wheel Up/Down` - Zoom in/out

**Building Management:**
- `Left Click` on building - Select building
- `Space` - Pause/Resume selected building
- `Delete` - Delete selected building
- `Escape` - Deselect building / Cancel placement

**Shortcuts:**
- `F5` - Quick save
- `F9` - Quick load
- `Escape` - Return to main menu

## Current Features (Phase 1 - Foundation)

✅ **Core Systems:**
- Complete building system with multiple types
- Resource flow and connections
- Camera with pan and zoom
- Save/load system with 3 save slots
- Auto-save every 60 seconds

✅ **Buildings Implemented:**
- Network Hub (Mk.1, Mk.2, Mk.3) - Provides bandwidth
- Text/Image/Audio/Video Downloaders - Download files
- Data Processor - Increases file value
- File Scanner - Quality control
- File Repairer - Repairs corrupted files
- Basic Uploader - Converts files to money
- Bulk Uploader - Processes multiple file streams
- Collectors (Mk.1, Mk.2) - Collect money
- Research Lab - Converts money to research points
- GPU Miner - Mines cryptocurrency

✅ **UI:**
- Startup screen with save slot management
- Top bar showing currencies
- Hotbar with buildable buildings
- Building info panel
- Notification system
- Number formatting (K, M, B, T, Qa, etc.)

✅ **Progression:**
- Technology unlock system (configured but not yet UI)
- Multiple building tiers
- Upgrade system (backend ready)

## What's Coming Next

**Phase 2 - Core Progression (Next Priority):**
- [ ] Technology tree UI
- [ ] Upgrade shop UI
- [ ] More building types
- [ ] Tutorial system
- [ ] Better connection creation (drag and drop)

**Phase 3 - Advanced Features:**
- [ ] Cryptocurrency market with price fluctuations
- [ ] Daily challenges
- [ ] Prestige system
- [ ] Achievements

**Phase 4 - Polish:**
- [ ] Sound effects and music
- [ ] Particle effects
- [ ] Better graphics and animations
- [ ] Blueprint save/load system

## Game Design Philosophy

- **Numbers Go BIG**: Exponential growth from $1K to $1Qa+
- **Every Upgrade Matters**: Minimum +25% improvement
- **Prestige Feels Amazing**: Next run is 3-10x faster
- **Strategic Depth**: Layout optimization, tech tree choices

## Architecture

```
upload_labs/
├── main.py              # Entry point and game loop
├── config/              # Game configuration and data
├── core/                # Core systems (game state, camera, save)
├── entities/            # Game entities (buildings, connections)
├── systems/             # Game systems (to be expanded)
├── ui/                  # UI components
├── rendering/           # Rendering systems
├── utils/               # Utilities (formatters, etc.)
└── assets/              # Game assets (sounds, fonts)
```

## Development Status

**Current Phase:** 1 (Foundation) - ✅ COMPLETE

**Estimated Completion:**
- Phase 2: 1 week
- Phase 3: 2 weeks
- Phase 4: 1 week
- **Total: 4-5 weeks to fully playable game**

## Known Issues

- Connections must be created manually in code (no drag-drop UI yet)
- No tech tree UI yet (system is implemented)
- No upgrade shop UI yet (system is implemented)
- Buildings don't show production rates visually yet
- No tutorial or help system

## Tips

1. Start by placing a Network Hub (free!)
2. Add downloaders connected to the network
3. Add uploaders to convert files to money
4. Use collectors to gather money from multiple uploaders
5. Save your game frequently with F5

## Credits

Designed and implemented based on the "Upload Labs" game design document.
Built with Python and Pygame.

## License

This is a game project. Feel free to study, modify, and learn from the code!
