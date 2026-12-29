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
  - **Selectors (`select`):** **Saved Preset** (`select.<name>_saved_preset`), Wave Rotation Speed (`Stop`, `Slow`, `Medium`, `Fast`), Audio Source (`Bluetooth`, `White Noise`), White Noise Track (`Ocean Waves`, `White Noise`, `Summer Night`, `Thunderstorm`, `Mountain Stream`, `Rain`, `Train`, `Dinosaur Roar`), Loop Mode (`Single Repeat`, `All Loop`), Music Rhythm Scene (`Rock`, `Jazz`, `Classical`, `Ball Game`, `Game`), and Scene Preset.
  - **Persistent Live-Setup Presets (`v1.1.0`):** Configure the projector however you want, save its complete live setup under a custom name (`rs_kld10.save_preset` or the card's **Presets** button), and recall all options reliably over BLE from any Home Assistant automation (`rs_kld10.activate_preset`).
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

### Via Home Assistant Marketplace (HA 2026.11+) / HACS

1. Open **Settings → Marketplace** in Home Assistant, tap **⋮ (top-right) → Custom repositories** (or **Add from link**), paste `https://github.com/spideramn1987/miniDinoProxy`, and select **Integration** — or click the quick-open button below:

   [![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=spideramn1987&repository=miniDinoProxy&category=integration)

2. Click **Install / Download** on **RS-KLD10 Mini Dino Star Projector**, then **restart Home Assistant**. (Updates appear automatically under **Settings → System → Updates** or **Settings → Marketplace** whenever a new GitHub Release is published.)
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

---

## Saving & Triggering Stored Setups in Automations

Because an RS-KLD10 setup can combine **Ocean Wave RGBW colors, dual-color or 48 built-in scenes, Custom 8-color scenes, green Star laser brightness/breathe, built-in White Noise tracks + volume, and a countdown Sleep Timer**, this integration includes native persistent preset storage (`.storage/rs_kld10_presets`) with paced BLE replay so multi-option recall never overwhelms your ESPHome BLE Proxy.

### 1. Set Up the Device & Store Your Preset

**Option A — From the Dashboard Card (Easiest):**
1. Adjust Ocean Wave, Star, Music / White Noise, Scene, or Sleep Timer on the **`custom:rs-kld10-card`** (or via the projector's physical buttons—the card syncs live via BLE notifications).
2. Tap **Presets** in the top-right corner of the card.
3. Enter a name (e.g. `Bedtime` or `Movie Nebula`), choose whether to include Audio/White Noise and Countdown Sleep Timer, and tap **Save Current Device Setup**.

**Option B — From Home Assistant Actions / Scripts:**
Run `rs_kld10.save_preset` in **Developer Tools → Actions** (saving an existing name updates it):

```yaml
action: rs_kld10.save_preset
data:
  name: "Bedtime"
  include_audio: true
  include_sleep_timer: true
```

### 2. Trigger a Stored Preset from an Automation

#### One-Click Blueprint Import

[![Open your Home Assistant instance and show the blueprint import dialog with a specific blueprint pre-filled.](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fspideramn1987%2FminiDinoProxy%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Frs_kld10%2Factivate_saved_preset.yaml)

#### Example 1: Scheduled Bedtime Preset
Recalls every stored setting in `"Bedtime"` (lights, laser, white noise track, volume, and countdown timer) at 9:30 PM:

```yaml
alias: "Bedroom Projector - Bedtime Preset"
description: "Recall stored Bedtime options on the RS-KLD10"
triggers:
  - trigger: time
    at: "21:30:00"
conditions: []
actions:
  - action: rs_kld10.activate_preset
    data:
      name: "Bedtime"
mode: single
```

#### Example 2: Smart Button — Press to Recall, Hold to Overwrite Preset
Use any smart button so a **single press** activates your `"Favorite"` setup, while a **long press** captures whatever you just dialed in on the projector and updates `"Favorite"` in place:

```yaml
alias: "Smart Button - Recall or Save RS-KLD10 Preset"
triggers:
  - trigger: state
    entity_id: event.bedside_button_action
    attribute: event_type
    to: "single"
    id: recall
  - trigger: state
    entity_id: event.bedside_button_action
    attribute: event_type
    to: "hold"
    id: save
actions:
  - choose:
      - conditions:
          - condition: trigger
            id: recall
        sequence:
          - action: rs_kld10.activate_preset
            data:
              name: "Favorite"
      - conditions:
          - condition: trigger
            id: save
        sequence:
          - action: rs_kld10.save_preset
            data:
              name: "Favorite"
              include_audio: true
              include_sleep_timer: true
mode: single
```

#### Example 3: Select via the `Saved Preset` Entity (UI Automations)
Every saved preset also appears automatically in `select.<device>_saved_preset`, so you can trigger it with standard `select.select_option` in the visual Automation Editor:

```yaml
action: select.select_option
target:
  entity_id: select.mini_dinosaur_egg_saved_preset
data:
  option: "Bedtime"
```

#### Example 4: Snapshot Current State, Flash Alert, Then Restore
Save the live projector state to a temporary preset before changing it for an alert, then restore it afterward:

```yaml
actions:
  - action: rs_kld10.save_preset
    data:
      name: "_before_alert"
  - action: rs_kld10.set_preset_scene
    data:
      scene: "Medley: Flash"
  - delay:
      seconds: 10
  - action: rs_kld10.activate_preset
    data:
      name: "_before_alert"
```
