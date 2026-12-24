# RS-KLD10 ("Mini Dinosaur Egg") — Home Assistant BLE Integration

[![HACS Custom](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://github.com/hacs/integration)
[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=spideramn1987&repository=miniDinoProxy&category=integration)
[![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=rs_kld10)

Local push Bluetooth Low Energy (BLE) Home Assistant integration for the **RS-KLD10 / RS-KLD10-APP** (*Mini Dinosaur Egg*, vendor app **Smart Night Light** `com.zoqin.bolang`).

Works seamlessly through a local Bluetooth adapter or **any stock ESPHome Bluetooth BLE Proxy** (`bluetooth_proxy: active: true`)—with **zero cloud dependency**, **two-way live status sync**, and a **bundled Lovelace Dashboard Card (`custom:rs-kld10-card`)** that faithfully emulates the 4-tab vendor mobile app.

---

## Features

- **Automatic BLE Discovery & Roaming:** Discovers `RS-KLD10-APP`, `RS-KLD10`, and `BL-APP` devices across any Home Assistant Bluetooth adapter or ESPHome BLE Proxy.
- **Full Two-Way State Sync:** Parses the projector's 26-byte `0xFFE2` status notifications (`5A 22 ...`) and asynchronous playback/timer events (`5A 0A`, `5A 25`).
- **Complete Hardware Control:**
  - **Lights:** Ocean Wave RGBW Nebula (`light.<name>_ocean_wave`) + Green Star Laser (`light.<name>_star_laser`).
  - **All 48 Built-in Preset Scenes** across all 5 vendor categories (`Passion`, `Nature`, `Medley`, `Festival`, `Theme`) + **6 Dual-Color Chips** (`RB`, `RG`, `RW`, `BG`, `BW`, `GW`) + **Custom Multi-Color Scene Service** (`rs_kld10.set_custom_scene`).
  - **Switches:** Master Power, Ocean Wave Sub-Power, White Channel, Colour Channel, Ocean Wave Breathe, Star Breathe, and Sound-Reactive Microphone Mode.
  - **Sliders (`number`):** White Brightness (`1–100%`), Colour Brightness (`1–100%`), Colour Saturation (`1–100%`), Star Brightness (`1–100%`), Speaker Volume (`0–30`), Mic Sensitivity (`0–100%`), and Countdown Sleep Timer (`0–240 min`).
  - **Selectors (`select`):** Wave Rotation Speed (`Stop`, `Slow`, `Medium`, `Fast`), Audio Source (`Bluetooth`, `White Noise`), White Noise Track (`Track 1`–`Track 8`), Loop Mode (`Single Repeat`, `All Loop`), Music Rhythm Scene (`Rock`, `Jazz`, `Classical`, `Ball Game`, `Game`), and Scene Preset.
  - **Transport Buttons:** Play / Pause, Previous Track, Next Track, Cancel Sleep Timer, and Refresh Status.
- **Bundled App-Emulating Lovelace Card:** Automatically serves and loads `/rs_kld10/rs-kld10-card.js` so `custom:rs-kld10-card` is ready immediately in the dashboard editor.

---

## Prerequisites

If your Home Assistant server is not within direct Bluetooth range of the projector, ensure at least one ESP32 on your network runs ESPHome with active BLE proxying enabled:

```yaml
esp32_ble_tracker:
  scan_parameters:
    active: true

bluetooth_proxy:
  active: true
```

> **Note:** Close the **Smart Night Light** phone app while Home Assistant connects—the RS-KLD10 accepts one active BLE GATT client at a time.

---

## Installation

### Via HACS (One-Click Recommended)

1. Click the **Open HACS Repository** button below to add and open `miniDinoProxy` directly inside your Home Assistant HACS store:

   [![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=spideramn1987&repository=miniDinoProxy&category=integration)

   *(Or manually in Home Assistant: open **HACS → ⋮ (top right) → Custom repositories**, paste `https://github.com/spideramn1987/miniDinoProxy`, and select type **Integration**.)*
2. Click **Download** on **RS-KLD10 Mini Dino Star Projector**, then **restart Home Assistant**.
3. After restarting, your `RS-KLD10-APP` projector should be auto-discovered under **Settings → Devices & Services**, or click below to launch the setup flow directly:

   [![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=rs_kld10)

### Manual Installation
1. Copy `custom_components/rs_kld10` into your Home Assistant `<config>/custom_components/rs_kld10` folder.
2. Restart Home Assistant and add **RS-KLD10 Star Projector** in **Settings → Devices & Services**.

---

## Adding the App-Emulating Dashboard Card

The **`custom:rs-kld10-card`** Lovelace card is **bundled and auto-registered** by this integration at `/rs_kld10/rs-kld10-card.js`—no separate HACS frontend download is needed.

1. Click below to open **Dashboards** in your Home Assistant instance, edit any view, and click **+ Add Card → RS-KLD10 Star Projector Card** (or **Manual**):

   [![Open your Home Assistant instance and show your dashboards.](https://my.home-assistant.io/badges/lovelace_dashboards.svg)](https://my.home-assistant.io/redirect/lovelace_dashboards/)

   *(If you need to inspect or manually add `/rs_kld10/rs-kld10-card.js` as a JavaScript Module, open [Lovelace Resources](https://my.home-assistant.io/redirect/lovelace_resources/).)*

2. Paste the YAML configuration:

```yaml
type: custom:rs-kld10-card
title: Mini Dinosaur Egg
```

If you have multiple RS-KLD10 projectors, bind a card to a specific projector by passing its Ocean Wave light entity:

```yaml
type: custom:rs-kld10-card
entity: light.mini_dinosaur_egg_ocean_wave
title: Bedroom Star Projector
```
