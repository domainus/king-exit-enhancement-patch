# King Exit Enhancement Patch

Adds a full **Options** menu (`Options.ini`), GPU-accelerated window scaling (`ke_scaler.dll`), live audio sliders, rebindable keyboard controls, and quality-of-life gameplay options to **King Exit** (`English.ver King Exit`, RJ01554607, RPG Maker VX Ace) while preserving full Langscore, Custom Menu, and XP Style Battle compatibility.

**Graphics → OLED Mode** hides film grain and scratches so black tiles and shadows stay black. Dialogue windows retain their configured theme and opacity.

## Features

- **Graphics & Display**
  - **Display Mode:** Windowed, Borderless, Windowed Fullscreen (`F11` hotkey), and Fullscreen (uses Wine/Proton-safe topmost borderless monitor-fill under Wine/Proton to avoid RGSS3's `Alt+Enter` deadlock; native `Alt+Enter` on Windows).
  - **Resolution:** `640×480 (1x)` through `2560×1440 (16:9)` plus `Fit Screen`, with `F5` routed cleanly through the display manager.
  - **GPU-Accelerated Scaling (`ke_scaler.dll`):** Zero-CRT native Direct3D 9 (DXVK Vulkan on Proton/SteamOS) primary backend, OpenGL 1.2+ secondary backend, and automatic GDI fallback. Supports **Keep 4:3** / **Stretch** aspect ratio and **Smooth** (bilinear) / **Sharp** (pixel-art) filtering at locked 60 FPS even at 1440p/4K.
  - **Window Controls:** Resizable Window, Always on Top, Screen Brightness (`-40%` to `+40%`), Window Opacity (`50%` to `100%`), Window Theme, Font Style (Langscore-safe across all languages), **Speaker Style** (`Name Box`, `Header + Rule` with face-portrait-aware divider, or `Default` — covering `?`-ending speakers like `???` / `Blockhead?` / `Stiara?`, dropped-speaker recovery, and `\a` message effects), **Dialogue Quotes** (`English ("...")`, `Japanese (「...」)` / `『...』`, or `Off`, including pure disembodied voices), Screen Shake toggle (including multi-direction Y-shake), Screen Flash toggle, and FPS Counter.
- **Audio**
  - Live **Master**, **Music (BGM)**, **Ambience (BGS)**, **Fanfares (ME)**, and **Sound Effects (SE)** sliders (`0%–100%`), **Mute All Audio**, and **Mute When Unfocused**.
  - Imports existing `Game.ini` `[AudioVol]` settings on first run and prevents double-scaling with King Exit's built-in `HZM_VXA::AudioVol`.
- **Controls**
  - **Keyboard:** **Classic** and **WASD** presets plus individual key rebinding for movement, Confirm, Cancel/Menu, Dash/Hide, Page Up/Backlog, Page Down, Scene Skip (`:X`), Auto-Advance (`:Y`), and Message Skip (`:SKIP`).
  - **Controller (XInput):** **Xbox (A=OK)** and **Nintendo (B=OK)** presets plus live per-action button rebinding for all 10 actions (including Scene Skip, Auto-Advance, Message Skip, Options Menu, and Fullscreen Toggle) with conflict swapping and `[Gamepad]` persistence in `Options.ini` (plus automatic fallback for non-XInput controllers).
- **Gameplay**
  - **Always Dash**, **Text Speed** (Normal / Fast / Instant), **Message Skip Mode** (Hold / Toggle), **Battle Speed** (`0.75x`–`2.0x`, integrated with XP Style Battle), **Remember Battle Command**, and **Reset All Options**.
- **Remaining English Translation Fixes**
  - Fills missing English dialogue and choices, corrects spelling and grammar, and translates skill messages, chapter headings, and map names in existing saves.
  - Translates remaining Japanese battle/UI strings (`Auto-Advance`, `%s's Counter!`, `Extra Action!`, Auto-Revive shatter, consumable depleted, State Swap messages, unequip & game-over penalty messages, `Vocab::EventOverflow`), playable map titles (`Bellow and the Thirty/Three Disciples`), Ending Theme & Production Assets credit labels/names, and the `seisaku` opening credit graphic (`Created by / Akai Mato`) when running in English.

## Installation (Drag & Drop)

1. Download `KingExit-Enhancement-Patch-v0.2.7-DragAndDrop.zip` from the [latest release](https://github.com/domainus/king-exit-enhancement-patch/releases/latest).
2. Extract all files directly into your King Exit folder (beside `Game.exe` and `Game.rgss3a`), overwriting `Game.ini` when prompted.
3. Launch `Game.exe` normally — no Python or Proton launch options required (`ke_scaler.dll` proxies `System\RGSS301.dll` and loads `ke_options.rb` at startup without modifying `Game.rgss3a`).
   - On the English title screen, use Left or Right to select **Options** between **Re-play** and **Game END...**, then press Confirm. **F10** also opens Options on the title screen or map.
   - Press **F11** anytime to toggle Windowed Fullscreen.

## Uninstall

Edit `Game.ini` and change `Library=ke_scaler.dll` back to `Library=System\RGSS301.dll` (and optionally delete `ke_scaler.dll`, `ke_options.rb`, and `Options.ini`). Save files (`Save*.rvdata2`) and `Game.rgss3a` are never modified.

> **Alternative (CLI installer):** If you prefer to inject into `Game.rgss3a` without touching `Game.ini`, run `python3 apply_patch.py "/path/to/kingexit"` (reversible byte-for-byte via `--restore`).

## Verification

```bash
python3 -m unittest test_patch.py -v
```
