# King Exit Enhancement Patch

Adds a full **Options** menu (`Options.ini`), GPU-accelerated window scaling (`ke_scaler.dll`), live audio sliders, rebindable keyboard controls, and quality-of-life gameplay options to **King Exit** (`English.ver King Exit`, RJ01554607, RPG Maker VX Ace) while preserving full Langscore, Custom Menu, and XP Style Battle compatibility.

## Features

- **Graphics & Display**
  - **Display Mode:** Windowed, Borderless, Windowed Fullscreen (`F11` hotkey), and Fullscreen (uses Wine/Proton-safe topmost borderless monitor-fill under Wine/Proton to avoid RGSS3's `Alt+Enter` deadlock; native `Alt+Enter` on Windows).
  - **Resolution:** `640×480 (1x)` through `2560×1440 (16:9)` plus `Fit Screen`, with `F5` routed cleanly through the display manager.
  - **GPU-Accelerated Scaling (`ke_scaler.dll`):** Zero-CRT native Direct3D 9 (DXVK Vulkan on Proton/SteamOS) primary backend, OpenGL 1.2+ secondary backend, and automatic GDI fallback. Supports **Keep 4:3** / **Stretch** aspect ratio and **Smooth** (bilinear) / **Sharp** (pixel-art) filtering at locked 60 FPS even at 1440p/4K.
  - **Window Controls:** Resizable Window, Always on Top, Screen Brightness (`-40%` to `+40%`), Window Opacity (`50%` to `100%`), Window Theme, Font Style (Langscore-safe across all languages), **Speaker Style** (`Name Box`, `Header + Rule`, or `Default`), **Dialogue Quotes** (`English ("...")`, `Japanese (「...」)` / `『...』`, or `Off`), Screen Shake toggle (including multi-direction Y-shake), Screen Flash toggle, and FPS Counter.
- **Audio**
  - Live **Master**, **Music (BGM)**, **Ambience (BGS)**, **Fanfares (ME)**, and **Sound Effects (SE)** sliders (`0%–100%`), **Mute All Audio**, and **Mute When Unfocused**.
  - Imports existing `Game.ini` `[AudioVol]` settings on first run and prevents double-scaling with King Exit's built-in `HZM_VXA::AudioVol`.
- **Controls**
  - **Classic** and **WASD** presets plus individual keyboard rebinding for movement, Confirm, Cancel/Menu, Dash/Hide, Page Up/Backlog, Page Down, Scene Skip (`:X`), Auto-Advance (`:Y`), and Message Skip (`:SKIP`).
  - Preserves native gamepad input and avoids phantom release triggers.
- **Gameplay**
  - **Always Dash**, **Text Speed** (Normal / Fast / Instant), **Message Skip Mode** (Hold / Toggle), **Battle Speed** (`0.75x`–`2.0x`, integrated with XP Style Battle), **Remember Battle Command**, and **Reset All Options**.
- **Remaining English Translation Fixes**
  - Translates remaining Japanese battle/UI strings (`Auto-Advance`, `%s's Counter!`, `Extra Action!`, Auto-Revive shatter, consumable depleted, State Swap messages, unequip & game-over penalty messages, `Vocab::EventOverflow`), playable map titles (`Bellow and the Thirty/Three Disciples`), Ending Theme & Production Assets credit labels/names, and the `seisaku` opening credit graphic (`Created by / Akai Mato`) when running in English.

## Installation

1. Build `ke_scaler.dll` (or use the prebuilt binary):
   ```bash
   make
   ```
2. Apply the patch to your King Exit game directory (the folder containing `Game.rgss3a`, or its parent folder):
   ```bash
   python3 apply_patch.py "/path/to/English.ver King Exit (RJ01554607)/kingexit"
   ```
3. Launch `Game.exe` normally (via Steam / Unifideck / Proton or Windows).
   - Press **F10** anytime on the Title Screen or map to open **Options** (or use in-game **Options → Settings**).
   - Press **F11** anytime to toggle Windowed Fullscreen.

## Uninstall / Restore

To restore the exact original `Game.rgss3a` byte for byte and remove `ke_scaler.dll`:

```bash
python3 apply_patch.py --restore "/path/to/English.ver King Exit (RJ01554607)/kingexit"
```

Save files (`Save*.rvdata2`) and `Game.ini` are never modified by the installer.

## Verification

```bash
python3 -m unittest test_patch.py -v
```
