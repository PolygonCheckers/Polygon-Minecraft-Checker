# Polygon Minecraft Checker Archive

**Status:** Archived – Polygon has shut down. No longer operational.  
Open-sourced for archival purposes. No future updates. Credit Polygon if used.

## What is Minecraft Checker - Polygon?
Polygon's Minecraft account checker. Validates email:pass combos (Mojang, Microsoft), captures capes, Hypixel stats, account age, DonutSMP status via modern PyQt5 GUI.

## Features
- Checks all account types (NFA, FA, Mojang, Microsoft)
- Captures owned capes (legacy + modern)
- Shows account creation date / age
- Fetches Hypixel stats (level, bedwars, skyblock, etc.)
- Detects DonutSMP ban status
- Discord webhook support
- Dark-themed PyQt5 graphical interface
- Multi-threaded + proxy support
- Organized results folder (with Capes subfolder)

## How to Install
1. Install Python 3.9–3.11
2. `git clone` the repo or extract files
3. `cd` into the folder
4. `pip install -r requirements.txt`
5. Place `polygon_logo.png` in the same folder (optional)
6. Run: `python mcchecker.py`

Dependencies are listed in `requirements.txt`
![GUI](https://i.ibb.co/1tytYkTL/image.png)
