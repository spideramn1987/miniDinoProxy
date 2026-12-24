# RS-KLD10 ("Mini Dinosaur Egg") BLE GATT Protocol Specification

Complete byte-level protocol specification for the **RS-KLD10 / RS-KLD10-APP** (*Mini Dinosaur Egg*, vendor package `com.zoqin.bolang`, protocol family `device_0_2`).

---

## 1. BLE Discovery & GATT Profile

### Advertisement & Device Identification
- **Advertised Local Names:** `RS-KLD10-APP` (primary), `RS-KLD10`, or generic `BL-APP` (with manufacturer data `category = 0`, `type = 12`).
- **Address Type:** Public (`0x00`), e.g., `58:42:00:01:4F:C0`.
- **Authentication / Pairing:** **None.** No BLE SMP bonding, PIN, or application-level challenge/handshake is used.
- **Framing & Checksum:** Every frame starts with header byte **`0x5A`** followed by a 1-byte opcode and big-endian payload bytes. **No length header and no trailing checksum/CRC** are used.

### GATT Services & Characteristics

| Role | UUID | Handle (Captured) | Properties | Notes |
| :--- | :--- | :--- | :--- | :--- |
| **Control Service** | `0000ffe0-0000-1000-8000-00805f9b34fb` | `0x0040` | Primary Service | Main control service |
| **TX Write Characteristic** | `0000ffe1-0000-1000-8000-00805f9b34fb` | `0x0042` | `Write Without Response` (`0x04`) | Client → Projector commands (`response=False` / ATT `0x52`) |
| **RX Notify Characteristic** | `0000ffe2-0000-1000-8000-00805f9b34fb` | `0x0044` | `Notify` (`0x10`) | Projector → Client status frames (CCCD at `0x0045` = `0x2902`) |

### Recommended Connection Sequence
1. Connect to the device and enable notifications on `0xFFE2` (write `01 00` to CCCD `0x2902`).
2. Send **Time Sync (`0x02`)** so on-device timers have wall-clock time.
3. Send **Query Full Status (`5A 22`)** to receive an immediate 26-byte state snapshot on `0xFFE2`.

---

## 2. Client → Projector Commands (`0xFFE1`)

All multi-byte integers are unsigned big-endian. Percentages `1–100%` are encoded directly as `0x01..0x64`.

### Power & Channel Control

| Opcode | Name | Wire Format (Hex) | Payload Details |
| :--- | :--- | :--- | :--- |
| **`0x23`** | **Master Power** | `5A 23 <state>` | `00` = Master OFF (all lights, laser, motor, and white noise off)<br>`01` = Master ON |
| **`0x24`** | **Ocean Wave Sub-Power** | `5A 24 <state>` | `00` = Ocean Wave LEDs OFF (Star Laser stays active if enabled)<br>`01` = Ocean Wave LEDs ON |
| **`0x01`** | **Light Channel Bitmask** | `5A 01 <mask>` | 3-bit bitmask (`0x00..0x07`):<br>• `bit 0 (0x01)`: White LED (`white_light_switch`)<br>• `bit 1 (0x02)`: RGB Colour LEDs (`ipl_light_switch`)<br>• `bit 2 (0x04)`: Green Star Laser (`laser_light_switch`) |

### Ocean Wave & Star Lighting

| Opcode | Name | Wire Format (Hex) | Payload Details |
| :--- | :--- | :--- | :--- |
| **`0x03`** | **White Brightness** | `5A 03 <bri>` | `<bri>`: `0x01..0x64` (`1..100%`) |
| **`0x04`** | **Ocean Wave RGB Color** | `5A 04 <R> <G> <B> <mode>` | `<R> <G> <B>`: `0x00..0xFF`<br>`<mode>`:<br>• `00` = Color Wheel (keeps current White LED state)<br>• `01` = Dual-color **with** White LED forced ON (`RW`: `FF 00 00 01`, `BW`: `00 00 FF 01`, `GW`: `00 FF 00 01`)<br>• `02` = Dual-color **without** White LED (`RB`: `FF 00 FF 02`, `RG`: `FF FF 00 02`, `BG`: `00 FF FF 02`) |
| **`0x05`** | **RGB Colour Brightness** | `5A 05 <bri>` | `<bri>`: `0x01..0x64` (`1..100%`) |
| **`0x06`** | **Saturation / Star Brightness** | `5A 06 <target> <val>` | `<target>`:<br>• `00` = Ocean Wave RGB Saturation (`0x01..0x64`, `1..100%`)<br>• `01` = Green Star Laser Brightness (`0x01..0x64`, `1..100%`) |
| **`0x07`** | **Ocean Wave Motor Speed** | `5A 07 <speed>` | `00` = Stop (`0%`), `01` = Slow, `02` = Medium, `03` = Fast |
| **`0x08`** | **Breathe Mode** | `5A 08 <target> <state>` | `<target>`: `00` = Ocean Wave Breathe, `01` = Star Laser Breathe<br>`<state>`: `00` = Static, `01` = Breathing fade |

### Audio, White Noise & Sound-Reactive Rhythm

| Opcode | Name | Wire Format (Hex) | Payload Details |
| :--- | :--- | :--- | :--- |
| **`0x26`** | **Audio Source Mode** | `5A 26 <mode>` | `00` = Bluetooth Speaker mode<br>`01` = Built-in White Noise / Lullaby mode |
| **`0x27`** | **Select White Noise Track** | `5A 27 <track>` | `<track>`: `0x00..0x07` (8 built-in tracks, `Track 1`–`Track 8`) |
| **`0x28`** | **White Noise Loop Mode** | `5A 28 <loop>` | `00` = Single Track Repeat<br>`01` = All Tracks Loop |
| **`0x0A`** | **Audio Transport** | `5A 0A <cmd>` | `00` = Play / Pause toggle<br>`01` = Previous Track<br>`02` = Next Track |
| **`0x0E`** | **Speaker Volume** | `5A 0E <vol>` | `<vol>`: `0x00..0x1E` (`0..30` hardware scale; app seekbar maps `0..30`) |
| **`0x0C`** | **Sound-Reactive Mic Mode** | `5A 0C <state>` | `00` = Off, `01` = Lights flash/pulse to built-in microphone |
| **`0x0B`** | **Mic Sensitivity** | `5A 0B <sens>` | `<sens>`: `0x00..0x64` (`0..100%`) |
| **`0x0D`** | **Music Rhythm Scene** | `5A 0D <scene>` | `00` = Rock, `01` = Jazz, `02` = Classical, `03` = Ball Game, `04` = Game |

### Clock, Countdown Sleep Timer & Scheduled Alarms

| Opcode | Name | Wire Format (Hex) | Payload Details |
| :--- | :--- | :--- | :--- |
| **`0x02`** | **Sync Wall Clock** | `5A 02 <YH> <YL> <MM> <DD> <HH> <MIN> <SEC>` | 9 bytes total. Year is 16-bit big-endian (e.g. `2026` = `07 EA`), followed by Month (`01..0C`), Day (`01..1F`), Hour (`00..17`), Minute (`00..3B`), Second (`00..3B`). |
| **`0x10`** | **Set Countdown Sleep Timer** | `5A 10 <mode> <HH> <MM>` | `<mode>`: `01` = Delayed Turn OFF (when device is ON), `00` = Delayed Turn ON (when device is OFF).<br>`<HH>`: Hours (`00..04`), `<MM>`: Minutes (`00..3B`). *(Device also enforces a 4-hour default auto-shutdown.)* |
| **`0x11`** | **Cancel Sleep Timer** | `5A 11` | Cancels any active countdown sleep timer. |
| **`0x12`** | **Add Scheduled Alarm** | `5A 12 <id> <en> <act> <HH> <MM> 01 <week>` | `<id>`: `00..1D` (max 30), `<en>`: `00|01`, `<act>`: `00` Off / `01` On, `<week>`: 7-bit weekday mask. |
| **`0x13`** | **Modify Scheduled Alarm** | `5A 13 <id> <en> <act> <HH> <MM> 01 <week>` | Modifies existing scheduled alarm `<id>`. |
| **`0x14`** | **Delete Scheduled Alarm** | `5A 14 <id>` | Deletes scheduled alarm `<id>`. |

### Built-In & Custom Scenes

| Opcode | Name | Wire Format (Hex) | Payload Details |
| :--- | :--- | :--- | :--- |
| **`0x17`** | **Built-in Preset Scene** | `5A 17 <cat> <idx>` | Activates one of the **48 built-in scenes** across 5 categories (`00..04`); see Section 3. |
| **`0x18`** | **Activate Custom Scene** | `5A 18 <mask> <l_bri> <l_br> <spd> <w_act> <w_n> [w_bri...] <w_rate> <c_act> <c_n> [R G B bri...] <c_rate>` | Uploads and runs a user-defined multi-step scene (`action`: `00` Static, `01` Flash, `02` Breathe; up to 8 color stops). |
| **`0x1B`–`0x20`** | **Custom Scene Live Preview** | `5A 1B <mask>`, `5A 1C <w_bri>`, `5A 1D <R><G><B><bri>`, `5A 1E <spd>`, `5A 1F <l_bri>`, `5A 20 <l_breathe>` | Live preview commands emitted while editing inside the Custom Scene popup. |
| **`0x21`** | **Restore Non-Scene State** | `5A 21 <21-byte state>` | Restores cached non-scene lighting & audio state in a single packet. |
| **`0x22`** | **Query Full Status** | `5A 22` | Requests an immediate 26-byte `5A 22 ...` status notification on `0xFFE2`. |

---

## 3. Complete Table of 48 Built-in Preset Scenes (`5A 17 <cat> <idx>`)

Extracted from `DefaultDataConfig_0_2.initData()`:

### Category `0x00` — Passion (3 scenes)
| Hex Command | Index | Scene Name |
| :--- | :--- | :--- |
| `5A 17 00 00` | `0x00` | Single colors |
| `5A 17 00 01` | `0x01` | Mixed colors |
| `5A 17 00 02` | `0x02` | Multi-colors |

### Category `0x01` — Nature (11 scenes)
| Hex Command | Index | Scene Name | Hex Command | Index | Scene Name |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `5A 17 01 00` | `0x00` | Spring | `5A 17 01 06` | `0x06` | Light yellow |
| `5A 17 01 01` | `0x01` | Summer | `5A 17 01 07` | `0x07` | Emerald |
| `5A 17 01 02` | `0x02` | Autumn | `5A 17 01 08` | `0x08` | Aquamarine |
| `5A 17 01 03` | `0x03` | Winter | `5A 17 01 09` | `0x09` | Dodger blue |
| `5A 17 01 04` | `0x04` | Coral red | `5A 17 01 0A` | `0x0A` | Violet |
| `5A 17 01 05` | `0x05` | Tangerine | | | |

### Category `0x02` — Medley (22 scenes)
| Hex Command | Index | Scene Name | Hex Command | Index | Scene Name |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `5A 17 02 00` | `0x00` | Dynamic | `5A 17 02 0B` | `0x0B` | Strobe |
| `5A 17 02 01` | `0x01` | Prairie | `5A 17 02 0C` | `0x0C` | Flash |
| `5A 17 02 02` | `0x02` | Multi-colors | `5A 17 02 0D` | `0x0D` | Breathe |
| `5A 17 02 03` | `0x03` | Splendid | `5A 17 02 0E` | `0x0E` | Dreamlike |
| `5A 17 02 04` | `0x04` | Gorgeous | `5A 17 02 0F` | `0x0F` | Mediterranean |
| `5A 17 02 05` | `0x05` | Blue Sky | `5A 17 02 10` | `0x10` | Flashing |
| `5A 17 02 06` | `0x06` | Sunrise | `5A 17 02 11` | `0x11` | Romance |
| `5A 17 02 07` | `0x07` | Sunset | `5A 17 02 12` | `0x12` | Passion |
| `5A 17 02 08` | `0x08` | Ocean | `5A 17 02 13` | `0x13` | Soft |
| `5A 17 02 09` | `0x09` | Forest | `5A 17 02 14` | `0x14` | Peace |
| `5A 17 02 0A` | `0x0A` | Campfire | `5A 17 02 15` | `0x15` | Leisure |

### Category `0x03` — Festival (9 scenes)
| Hex Command | Index | Scene Name | Hex Command | Index | Scene Name |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `5A 17 03 00` | `0x00` | Birthday | `5A 17 03 05` | `0x05` | Halloween |
| `5A 17 03 01` | `0x01` | Anniversary | `5A 17 03 06` | `0x06` | Christmas |
| `5A 17 03 02` | `0x02` | Independent | `5A 17 03 07` | `0x07` | Valentine |
| `5A 17 03 03` | `0x03` | Victory | `5A 17 03 08` | `0x08` | Thanksgiving |
| `5A 17 03 04` | `0x04` | Easter | | | |

### Category `0x04` — Theme (3 scenes)
| Hex Command | Index | Scene Name |
| :--- | :--- | :--- |
| `5A 17 04 00` | `0x00` | Romance |
| `5A 17 04 01` | `0x01` | Gallop |
| `5A 17 04 02` | `0x02` | Motivated |

---

## 4. Projector → Client Notifications (`0xFFE2`)

### A. 26-Byte Full Device Status Packet (`5A 22 ...`)
Sent in response to `5A 22` and after state-changing commands (`BleDataUtil_0_2.nonSceneAnalyticalData`):

```text
Offset:  00 01 02 03 04 05 06 07 08 09 0A 0B 0C 0D 0E 0F 10 11 12 13 14 15 16 17 18 19
Sample:  5A 22 00 01 07 01 01 07 50 50 50 FF 00 00 64 00 01 02 00 00 32 00 10 00 00 01
```

| Byte | Field (`DeviceInfo_0_2`) | Range | Description |
| :---: | :--- | :---: | :--- |
| `0` | Header | `0x5A` | Fixed protocol header |
| `1` | Opcode | `0x22` | Full status report opcode |
| `2` | `device_reply_status` | `0x00` / `0xFF` | `0x00` = Authoritative status; `0xFF` = Intermediate slider-drag ACK |
| `3` | `delay_lave_time_hour` | `0x00..0x04` | Countdown sleep timer remaining hours |
| `4` | `delay_lave_time_minute` | `0x00..0x3B` | Countdown sleep timer remaining minutes |
| `5` | `device_switch` | `0x00..0x01` | **Master Power** (`00` = Off, `01` = On) |
| `6` | `colored_lights` | `0x00..0x01` | **Ocean Wave Sub-Power** (`00` = Off, `01` = On) |
| `7` | Light Channel Bitmask | `0x00..0x07` | `bit 0` = White LED, `bit 1` = RGB LEDs, `bit 2` = Star Laser |
| `8` | `white_light_luminance` | `0x01..0x64` | White LED brightness (`1..100%`) |
| `9` | `ipl_light_luminance` | `0x01..0x64` | RGB LED brightness (`1..100%`) |
| `10` | `laser_light_saturation` | `0x01..0x64` | Green Star Laser brightness (`1..100%`) |
| `11` | `device_color_ipl` (R) | `0x00..0xFF` | Red channel (`0..255`) |
| `12` | `device_color_ipl` (G) | `0x00..0xFF` | Green channel (`0..255`) |
| `13` | `device_color_ipl` (B) | `0x00..0xFF` | Blue channel (`0..255`) |
| `14` | `ipl_light_saturation` | `0x01..0x64` | RGB color saturation (`1..100%`) |
| `15` | `colored_breathing_switch` | `0x00..0x01` | Ocean Wave Breathe mode (`00` = Off, `01` = On) |
| `16` | `laser_breathing_switch` | `0x00..0x01` | Star Laser Breathe mode (`00` = Off, `01` = On) |
| `17` | `turntable_speed` | `0x00..0x03` | Wave rotation speed (`0` = Stop, `1` = Slow, `2` = Medium, `3` = Fast) |
| `18` | `music_voice_switch` | `0x00..0x01` | Sound-reactive microphone mode (`00` = Off, `01` = On) |
| `19` | `music_play_switch` | `0x00..0x01` | Audio playback state (`00` = Paused, `01` = Playing) |
| `20` | `music_sensitivity` | `0x00..0x64` | Microphone sensitivity (`0..100%`) |
| `21` | `music_rhythm_scene` | `0x00..0x04` | Rhythm scene (`0` = Rock, `1` = Jazz, `2` = Classical, `3` = Ball Game, `4` = Game) |
| `22` | `music_volume` | `0x00..0x1E` | Speaker volume (`0..30`) |
| `23` | `music_Built_in_mode` | `0x00..0x01` | Audio source (`00` = Bluetooth, `01` = Built-in White Noise) |
| `24` | `music_repertoire` | `0x00..0x07` | Active White Noise / Lullaby track (`0..7`) |
| `25` | `music_rhythm_switch` | `0x00..0x01` | White Noise loop mode (`00` = Single Repeat, `01` = All Loop) |

### B. Asynchronous 3-Byte Event Notifications
- **Playback State Changed:** `5A 0A <00|01>` (`00` = Paused, `01` = Playing).
- **Scheduled Timer Triggered:** `5A 25 <timer_id>` (`0x00..0x1D`).
