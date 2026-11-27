# RIFTBOUND: Chronicles of the Fractured Sky

A neon sci-fi action shooter built with Python + Pygame. The game uses procedural drawing, so it does not need external image or audio assets.

## Run on Windows
1. Install Python 3.10+ from https://www.python.org/downloads/ (enable “Add Python to PATH”).
2. Extract this ZIP.
3. Double-click `RUN_RIFTBOUND.bat`, or open a terminal in this folder and run:
   `py -m pip install -r requirements.txt`
   `py main.py`

## Controls
- **WASD / Arrow keys:** Move
- **Mouse:** Aim
- **Left click / Space:** Fire
- **Left Shift / Right Shift:** Phase dash (brief invulnerability; 1.5s cooldown)
- **P:** Pause / resume
- **Enter:** Confirm menu selection
- **G:** Open galaxy selection from title screen
- **1–7:** Select a galaxy
- **Esc:** Return to galaxy selection (or quit from title)

## Seven playable galaxies
Milky Way, Andromeda, Triangulum, Sombrero, Whirlpool, Pinwheel, Cyber City.
Every galaxy is unlocked so you can test every environment immediately.

## Story
The Rift Archive detects that reality is being edited by an unknown intelligence. Each galaxy is a “memory sector”; the boss at every fifth wave protects a fragment of the source signal. Defeating it reveals more of the anomaly. The game currently contains the opening combat loop and the first layer of this story.

## Score and damage rules (transparent by design)
- Destroying a scout: **+100**
- Destroying a shooter: **+180**
- Destroying a hunter: **+250**
- Destroying a tank: **+350**
- Defeating a boss: **+2,500** and **+20 HP**
- Consecutive kills raise the combo multiplier up to **x8**. The score gained is the target's base value multiplied by the combo shown on screen.
- **Score never decreases.** Enemy collisions and enemy bullets only reduce HP. The HUD shows score, HP, wave, kills and combo separately.

## Notes
- Designed for 1280×800 at 60 FPS.
- Requires `pygame>=2.5.0`.
- The game has no external assets. Graphics are generated in Pygame. Sound effects/music are not included in this build.
