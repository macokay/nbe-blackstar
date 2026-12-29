<p align="center">
  <img src="custom_components/nbe_blackstar/brand/icon.png" alt="NBE Black Star" width="120" />
</p>

<h1 align="center">NBE Black Star</h1>

<p align="center">
  Read your NBE pellet burner (Black Star, Blackstar+, RTB) directly in Home Assistant — temperatures, burner power and load, pumps, oxygen and a burner energy total, over the local network and read-only.
</p>

<p align="center">
  <a href="https://www.home-assistant.io/integrations/marketplace/">
    <img src="https://img.shields.io/badge/Marketplace-Custom-41BDF5.svg" alt="Home Assistant Marketplace: custom repository" />
  </a>
  <a href="https://github.com/macokay/nbe-blackstar/releases">
    <img src="https://img.shields.io/github/v/release/macokay/nbe-blackstar" alt="GitHub release" />
  </a>
  <a href="https://github.com/macokay/nbe-blackstar/blob/master/LICENSE">
    <img src="https://img.shields.io/badge/License-GPL--3.0-blue.svg" alt="License" />
  </a>
</p>

<p align="center">
  <a href="https://www.buymeacoffee.com/macokay">
    <img src="https://img.shields.io/badge/Buy%20Me%20A%20Coffee-%23FFDD00.svg?logo=buy-me-a-coffee&logoColor=black" alt="Buy Me A Coffee" />
  </a>
</p>

---

## Features

- Boiler, hot water, floor heating, shaft and outdoor temperatures, with their targets
- Burner power (kW), burner load (%), oxygen and operating state
- Boiler pump, floor pump and alarm as binary sensors
- **Burner energy (kWh)** for the Home Assistant Energy dashboard, integrated from the burner power and kept across restarts
- Pellet consumption counter (kg)
- Pellet silo estimate with days left and a refill reminder, from the counter and your refill records
- English entity names and ids, for example `sensor.nbe_boiler_temperature`
- Read-only: the integration never changes the burner
- Talks to the controller on the local network, no cloud
- A Docker/MQTT bridge is available as an alternative, see [docs/docker.md](docs/docker.md)

<p align="center">
  <img src="docs/img/boiler-demo.png" alt="Boiler dashboard in Home Assistant with temperatures, burner power, pellet silo and 24-hour graphs" width="720" />
</p>

---

## Requirements

| Requirement | Version / Details |
|---|---|
| Home Assistant | 2025.1 or newer |
| NBE controller | V7 or v13 on the local network, with a fixed IP address |
| Serial number and pincode | Both shown in menu 18 on the burner display |

**Compatible burners:** NBE RTB 10, 10 VAC, 16, 16 VAC, 30, 30 VAC, 50, 50 VAC, 80 and NBE BS+ (Blackstar+) 10, 16, 25 (v13 controller). Tested with a Black Star 1016 and a V7 controller. If you do not know your model, compare with the [NBE manual](https://www.nbe.dk/wp-content/uploads/2017/07/RTB-BS-Manual-V13-ENG-08.03.2017.pdf).

---

<!-- ha-marketplace:exclude-start -->
## Installation

### Automatic — via the Marketplace

1. In Home Assistant, go to **Settings → Marketplace**.
2. Select **Add from link** in the upper right corner.
3. Enter `https://github.com/macokay/nbe-blackstar` and select **Add**. Home Assistant asks you to connect a GitHub account the first time.
4. Open **NBE Black Star** in the list and select **Install**.
5. Restart Home Assistant.

On Home Assistant older than 2026.11, use HACS instead: add `https://github.com/macokay/nbe-blackstar` as a custom repository of type **Integration**, then download **NBE Black Star** and restart.

### Manual

1. Download the latest release from [GitHub Releases](https://github.com/macokay/nbe-blackstar/releases).
2. Copy the `custom_components/nbe_blackstar` folder to your `config/custom_components/` directory.
3. Restart Home Assistant.

### Alternative — Docker / MQTT bridge

For MQTT, or a system other than Home Assistant, see [docs/docker.md](docs/docker.md). **Use one, never both against the same controller.** The controller answers one client at a time.

<!-- ha-marketplace:exclude-end -->

---

## Configuration

1. Go to **Settings → Devices & Services → Add Integration**.
2. Search for **NBE Black Star**.
3. Enter the required fields:

| Field | Description |
|---|---|
| Controller IP address | The controller's IP on your network |
| Serial number | Shown in menu 18 on the burner display |
| Pincode | Shown in menu 18 on the burner display. Stored only in the config entry and never logged |
| Port | Controller UDP port. Default `8483` |
| Device name | Default `NBE Black Star`. Entity names start with it, for example `NBE Black Star Boiler temperature` |

<p align="center">
  <img src="docs/img/config-flow.png" alt="NBE Black Star setup dialog" width="420" />
</p>

Post-setup options are available via **Configure** on the integration card:

| Option | Description | Default |
|---|---|---|
| Seconds between reads | How often the controller is read (10 to 3600) | 60 |
| Silo capacity (kg) | Optional, for the pellet silo estimate | Empty |
| Counter factor | Optional override of the learned counter factor. Use 1.0 once the auger is calibrated on the controller | Learned |
| Safety margin (kg) | Part of the estimate that Days left and Refill soon do not count on. 0 turns it off | 12 |

---

## Data

### Entities

| Entity | Unit | Description |
|---|---|---|
| `sensor.nbe_boiler_temperature` | °C | Boiler temperature |
| `sensor.nbe_boiler_target` | °C | Boiler target |
| `sensor.nbe_hot_water` | °C | Hot water |
| `sensor.nbe_hot_water_target` | °C | Hot water target |
| `sensor.nbe_floor_heating_flow` | °C | Floor heating flow |
| `sensor.nbe_floor_heating_target` | °C | Floor heating target |
| `sensor.nbe_shaft_temperature` | °C | Shaft temperature |
| `sensor.nbe_return_temperature` | °C | Return temperature |
| `sensor.nbe_flue_gas_temperature` | °C | Flue gas temperature |
| `sensor.nbe_outdoor_temperature` | °C | Outdoor temperature |
| `sensor.nbe_burner_power` | kW | Burner power |
| `sensor.nbe_burner_load` | % | Burner load |
| `sensor.nbe_burner_energy` | kWh | Burner energy, for the Energy dashboard |
| `sensor.nbe_oxygen` | % | Oxygen |
| `sensor.nbe_oxygen_target` | % | Oxygen target |
| `sensor.nbe_floor_valve` | % | Floor valve |
| `sensor.nbe_current_draw` | mA | Current draw |
| `sensor.nbe_light_level` | % | Light level |
| `sensor.nbe_operating_state` | | Operating state (code) |
| `sensor.nbe_pellets_in_hopper` | kg | Pellets in hopper |
| `sensor.nbe_ash_box_minutes` | min | Ash box minutes |
| `sensor.nbe_pellet_consumption_counter` | kg | Pellet consumption counter |
| `binary_sensor.nbe_boiler_pump` | | Boiler pump |
| `binary_sensor.nbe_floor_pump` | | Floor pump |
| `binary_sensor.nbe_alarm` | | Alarm, on in the no-fuel alarm (see below) |
| `sensor.nbe_pellets_left` | kg | Estimated pellets left in the silo |
| `sensor.nbe_days_left` | days | Days left at the recent burn rate, not counting the safety margin |
| `binary_sensor.nbe_refill_soon` | | Refill soon: under 2 days left, or the estimate is down to the safety margin |
| `number.nbe_refill_amount` | kg | Amount for the next refill record (default 144) |
| `number.nbe_calibrate_silo_level` | kg | Set the current silo level |
| `button.nbe_register_refill` | | Register a refill |

Sensors that are not connected on your burner show unknown. The full list of controller values is in [docs/values.md](docs/values.md).

<p align="center">
  <img src="docs/img/device.png" alt="The NBE Black Star device in Home Assistant, with its controls and sensors" width="520" />
</p>

### Update interval

The controller is read every 60 seconds by default (configurable). A missed read is retried once, and the last values are kept until 3 reads in a row have failed.

---

## Updating

**Via the Marketplace:** New versions appear under **Settings → Updates**. Restart Home Assistant after the update.

**Manual:** Replace the `custom_components/nbe_blackstar` folder with the new version and restart Home Assistant.

**From 0.0.13 or earlier:** the entity ids were Danish (`sensor.nbe_kedel_temperatur`). On the first start after the update they are renamed to English (`sensor.nbe_boiler_temperature`), and the entity name language option is gone. Home Assistant does not rewrite dashboards, automations or scripts, so update the ids there. The full list of old and new ids is in [docs/CHANGELOG.md](docs/CHANGELOG.md).

---

## Known Limitations

- `Pellets in hopper` (`operating_data/content`) reports negative values on the test controller and is shown as unknown. It is not the "Magasinindhold" figure on the display, which tracks the pellet counter
- The alarm entity is decoded from the controller flag and the operating state. It is on in the no-fuel alarm (state 20) and off while burning or on standby. Only that alarm is confirmed against the display, and the raw flag is kept in the `raw` attribute. Other alarm states are not recorded yet
- The pellet silo estimate depends on your refill records. It learns its counter factor from each no-fuel alarm, and an empty alarm resets it to zero. Register every refill, and set the level with `Calibrate silo level` if it drifts
- The operating state is a code. Its text mapping and the event log are not decoded yet
- The pellet counter (kg) matches the burner display and the burner energy (about 4.6 kWh per kg). The V7 manual does not describe it
- Tested on one Black Star 1016 with a V7 controller. Other models are not verified

---

## Credits

- [e1z0/nbe-blackstar-homeassistant](https://github.com/e1z0/nbe-blackstar-homeassistant) — the original integration
- Anders Nylund — protocol reverse engineering (2013)

More: [field report](docs/field-report.md), [CHANGELOG](docs/CHANGELOG.md), [roadmap](docs/TODO.md), [contributing](.github/CONTRIBUTING.md), [security](.github/SECURITY.md), [credits](docs/CREDITS.md).

---

## License

&copy; 2026 Mac O Kay. Licensed under the GNU General Public License v3.0 or later. See [LICENSE](LICENSE) for details.

Some files keep their original notices: `src/nbe_blackstar/protocol.py` and `frames.py` are GPL-2.0-or-later (Anders Nylund, 2013), and `bridge.py`, `ha_classes.py` and `settings.py` are BSD-3-Clause (e1z0, 2021-2022). Both are compatible with GPL-3.0.
