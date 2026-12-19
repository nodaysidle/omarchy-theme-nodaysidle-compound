# nodaysidle Compound — Omarchy Theme

> *"Led one lap of fifty-eight. The last one."*

A pit wall telemetry theme for **Omarchy / Hyprland**, built for the **nodaysidle** ecosystem and tuned for **2560×1440 @ 165Hz** on Intel Arc / Wayland.

Rooted in the palette of the `F1-nodaysidle` telemetry project and in tyre compound colors, it turns the desktop into a timing screen: every workspace is a tyre, every wallpaper is a real Max Verstappen race lap, and every surface is solid so the iGPU stays cool.

![Compound on an empty workspace](preview.png)

---

## Design System & Color Tokens

Anchored in the carbon ground of F1 Telemetry Pro, with amber signal and the five tyre compounds as working colors:

| Token | Hex | Role in Ecosystem |
| :--- | :--- | :--- |
| **Carbon** | `#0D0E12` | Primary background, bar, and popups |
| **Carbon Sunken** | `#090A0D` | Tooltips and sunken containers |
| **Carbon Raised** | `#14161C` | Elevated surfaces |
| **Signal Amber** | `#FFB000` | Primary accent, login wordmark, cursor fill |
| **Soft** | `#FF3333` | Workspace 1, sector 1, critical alerts |
| **Medium** | `#FFD12E` | Workspace 2, sector 2, normal notifications |
| **Hard** | `#F0F0F0` | Workspace 3, sector 3, seconds ring |
| **Intermediate** | `#43B02A` | Workspace 4, success states |
| **Wet** | `#3D9BE0` | Workspace 5, lifted from the tyre blue so terminal text stays readable |
| **Team Blue** | `#4781D7` | FUEL meter |
| **Ink** | `#E9EAEE` | Typography (JetBrains Mono Nerd Font) |
| **Slate** | `#5D6170` | Empty workspace rings |
| **Slate Dim** | `#777C8E` | Secondary metadata, dim text (AA 4.65:1) |

---

## Key Architectural Features

### 1. Tyre Compound Workspaces
The first five workspaces are rings labeled **S, M, H, I, W**. The active ring fills, occupied rings light up in their compound color, and empty rings stay slate.

### 2. Workspace-Colored Borders
A 2px active border takes the color of the current workspace's tyre, so you can tell where you are at a glance. Workspaces past five use Signal Amber. Colors change on the `workspace.active` event, with no looping animation.

### 3. Square, Solid Windows
`rounding = 0`, blur off, shadows off, and full opacity on every window. Text stays sharp and integrated graphics stay quiet. Overrides live in `hyprland-final.lua`, because Omarchy loads a theme's `hyprland.lua` before `~/.config/hypr/looknfeel.lua`.

### 4. Pit Wall Bar
Four bar widgets replace the stock menu button and workspaces while the theme is active, and your previous setup comes back when you switch theme:
- **`nodaysidle.compound-menu`**: Amber N that opens the Omarchy menu
- **`nodaysidle.compound-workspaces`**: The tyre rings
- **`nodaysidle.compound-seconds`**: Ring and dot sweeping the current minute
- **`nodaysidle.compound-telemetry`**: CPU package temperature, uptime, and **FUEL**, the Claude usage you have left. FUEL reads Omarchy's agent usage data and hides itself when there is none

### 5. Amber Cursor
`Omarchy-Compound` is Bibata Original, sharp to match the corners, with an amber fill and carbon outline. It stays readable on dark windows, white pages, and pure amber.

### 6. NODAYSIDLE Login
The disk unlock and SDDM screens carry the amber NODAYSIDLE wordmark, set in the Omarchy pixel style.

### 7. Real Race Data Wallpapers
Includes 8 wallpapers at native 2560×1440. Circuits are traced from recorded car positions, with nothing drawn by hand:
- `01-abu-dhabi-2021.png`: The first world title. Lap 58 in 1:26.618, with a 58-lap strip showing he led only the last one.
- `02-zandvoort-2023.png`: Home win, fastest lap 1:13.889 on softs.
- `03-interlagos-2024.png`: Fastest lap 1:20.472 on intermediates.
- `04-suzuka-2025.png`: Fastest lap 1:31.041 on hards.
- `05-monza-2025.png`: Fastest lap 1:21.003 on hards.
- `06-mexico-city-2026.png`: Fastest lap 1:19.328 on softs.
- `07-abu-dhabi-2021-blue.png`: The title wallpaper in amber on blue, its complementary color.
- `08-nodaysidle.png`: The login wordmark on carbon.

Wallpapers 02 to 06 show the fastest clean lap of each race with sector times and a speed trace. Data comes from [OpenF1](https://openf1.org) for 2023 onward and [Jolpica](https://github.com/jolpica/jolpica-f1) for 2021. OpenF1 has no 2021 telemetry, so the Yas Marina outline comes from his fastest lap of the 2023 race, and the 2021 wallpapers carry no sector times or speed trace.

---

## Installation & Activation

### 1. Register the Theme
Clone the repository and run the installer from inside it:

```bash
git clone https://github.com/nodaysidle/omarchy-theme-nodaysidle-compound.git
cd omarchy-theme-nodaysidle-compound
./install
```

### 2. Load the Overrides Last
Add this as the last line of `~/.config/hypr/hyprland.lua`:

```lua
do local p = os.getenv("HOME") .. "/.local/state/omarchy/current/theme/hyprland-final.lua"; local f = io.open(p); if f then f:close(); dofile(p) end end
```

### 3. Activate with Omarchy
```bash
omarchy theme set nodaysidle-compound
```

### 4. Pick a Wallpaper
Press `Super + Ctrl + Space` for the picker, or cycle with:

```bash
omarchy theme bg next
```

### 5. Set the Login Screen
This asks for your password and rebuilds the boot image:

```bash
omarchy plymouth set '#0D0E12' '#FFB000' ~/.local/state/omarchy/current/theme/unlock.png
```

`omarchy plymouth reset` restores the stock screen.

---

## Rebuilding Assets

```bash
python3 tools/fetch-laps.py    # Refresh lap data from OpenF1 and Jolpica
python3 tools/wallpaper.py     # Redraw every wallpaper
python3 tools/build-cursor.py  # Recompile the cursor, needs the Cursor Accent plugin
```

Add a race by listing it in `tools/laps.json`.

---

## File Architecture

```
omarchy-theme-nodaysidle-compound/
├── colors.toml               # Master color tokens for Omarchy templates
├── hyprland.lua              # Border and group colors
├── hyprland-final.lua        # Square windows, no blur, tyre-colored borders
├── shell.toml                # Bar, controls, popups, notifications, and OSD
├── unlock.png                # Login wordmark
├── preview.png               # 2560×1440 screenshot for the Omarchy theme picker
├── preview-unlock.png        # Login preview for the Omarchy unlock picker
├── install / uninstall       # Link, copy, and hook registration scripts
├── hooks/
│   └── nodaysidle-compound   # Swaps the bar and cursor on theme change
├── plugins/                  # Four Compound bar widgets
├── cursors/
│   └── Omarchy-Compound/     # Compiled amber hyprcursor
├── tools/                    # Lap fetcher, wallpaper and cursor builders, lap data
└── backgrounds/              # Eight 2560×1440 wallpapers
```

---

## Built for NODAYSIDLE
Part of the [nodaysidle](https://github.com/nodaysidle) workspace — relentless shipping, zero compromise.

Unofficial fan project, not affiliated with Formula 1, Red Bull Racing, or Max Verstappen.

Made by NODAYSIDLE — see also Kureksistant, voice control for Hyprland: https://github.com/nodaysidle/kureksistant
