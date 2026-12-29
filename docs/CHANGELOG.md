# Changelog

## 0.0.17.0

### Added
- Silo safety margin, a new option that is 12 kg by default. `Days left` and `Refill soon` do not count on that part of the estimate, so the warning comes earlier. Twice the silo ran dry with 11 and 14 kg still showing. `Pellets left`, calibration and the learned counter factor are unchanged. Set it to 0 for the old behaviour.

### Changed
- After the update `Days left` reads lower, by the margin divided by the daily use.

## 0.0.16.2

### Fixed
- Docker image: runtime dependency update, pycryptodome 4.5.0 to 4.8.0. The Home Assistant integration is unchanged.

### Security
- Docker image: `busybox`, `busybox-binsh` and `ssl_client` are upgraded (CVE-2026-124747).

## 0.0.16.1

### Fixed
- Runtime dependency update: pycryptodome 4.4.0 to 4.5.0.
- Versions now have four numbers, `A.B.C.D`. The release workflow takes `vA.B.C.D` tags and the image gets matching tags (`0.0.16.1` and `0.0`). Earlier `v0.0.x` releases count as `0.0.x.0`.

### Security
- Docker image: `sqlite-libs` is upgraded to 3.54.1-r1 (CVE-2026-119586, arbitrary command execution through `.recover`), on top of the newer `python:3.14-alpine` base image.

## 0.0.16
- The controller is found again after it gets a new IP address (for example after a router restart). When it stops answering, the integration searches for it by serial number with a broadcast, at most every 10 minutes, and stores the new address. Tested on a live controller: the broadcast answers with `Serial=…;IP=…`.
- Reconfigure: the controller address and port can be changed under Settings > Devices & services > NBE Black Star > Reconfigure. The silo estimate and history are kept. Removing and re-adding the integration would delete the silo estimate.

## 0.0.15
- Release workflow: when the GitHub release for the tag already exists, the release step keeps it and succeeds, instead of failing with HTTP 422. The image build and push are unchanged.

## 0.0.14
- **Breaking: English only.** Entity ids and names are English, for example `sensor.nbe_boiler_temperature` instead of `sensor.nbe_kedel_temperatur`. The entity name language option (`da`/`en`) and the Danish translation are removed.
- Existing installs: on the first start the integration renames its registry entries, both the `unique_id` and the entity id. An entity id is left alone if you gave it another name, or if the English id is taken by another entity. An id that had a `_2` suffix because the MQTT bridge held the name gets the clean English id.
- Update dashboards, automations and scripts that use the old ids. Home Assistant does not rewrite them.
- Bridge: names and object ids are English (`NBE_LANG` is gone). MQTT topics and the discovery `unique_id` are unchanged, so a running bridge keeps its entities and their ids. Only a new bridge install gets the English entity ids.

| Old id (after `nbe_`) | New id (after `nbe_`) |
|---|---|
| `kedel_temperatur` | `boiler_temperature` |
| `kedel_maal` | `boiler_target` |
| `varmtvand` | `hot_water` |
| `varmtvand_maal` | `hot_water_target` |
| `gulv_fremloeb` | `floor_heating_flow` |
| `gulv_oensket` | `floor_heating_target` |
| `skakt_temperatur` | `shaft_temperature` |
| `retur_temperatur` | `return_temperature` |
| `rog_temperatur` | `flue_gas_temperature` |
| `stromforbrug_ma` | `current_draw` |
| `udetemperatur` | `outdoor_temperature` |
| `braendereffekt_kw` | `burner_power` |
| `braenderbelastning` | `burner_load` |
| `ilt` | `oxygen` |
| `ilt_maal` | `oxygen_target` |
| `gulv_ventil` | `floor_valve` |
| `pellets_magasin` | `pellets_in_hopper` |
| `askeskuffe_minutter` | `ash_box_minutes` |
| `driftstilstand` | `operating_state` |
| `lysniveau` | `light_level` |
| `kedelpumpe` | `boiler_pump` |
| `gulvpumpe` | `floor_pump` |
| `forbrug_teller` | `pellet_consumption_counter` |
| `braender_energi_kwh` | `burner_energy` |
| `pellets_tilbage` | `pellets_left` |
| `dage_tilbage` | `days_left` |
| `fyld_snart_paa` | `refill_soon` |
| `kalibrer_silo_niveau` | `calibrate_silo_level` |
| `paafyldt_kg` | `refill_amount` |
| `registrer_paafyldning` | `register_refill` |

## 0.0.13
- Pellet silo estimate: `sensor.nbe_pellets_tilbage` (kg left) and `sensor.nbe_dage_tilbage` (days left at the recent burn rate). The estimate starts from a calibrated level and runs down with the counter. It learns the counter's kg factor from each no-fuel alarm (the counter counts about 1.35 units per kg on this controller), and an empty alarm resets it to zero.
- `binary_sensor.nbe_fyld_snart_paa` ("Refill soon") turns on under 2 days of burning, or when the estimate reaches zero.
- Refill: set the amount in `number.nbe_paafyldt_kg` (default 144) and press `button.nbe_registrer_paafyldning`. Set the current level with `number.nbe_kalibrer_silo_niveau`.
- Options: silo capacity (kg, optional) and counter factor (optional override, use 1.0 once the auger is calibrated on the controller).
- Alarm: `binary_sensor.nbe_alarm` is now decoded from the controller flag and the operating state. It is off while burning or on standby, and on in the no-fuel alarm (operating state 20). The raw flag is kept in the `raw` attribute. It now carries the problem class, so it can be used for notifications. Earlier versions showed on while burning.
- Dev only: Dependabot pip PRs have their hash-locked requirement files regenerated by a workflow.

## 0.0.12
- Brand icon for the integration (shown in Home Assistant and HACS).
- The alarm entity (`binary_sensor.nbe_alarm`) is a plain on/off sensor without the "problem" class. The controller flag behind it is not defined in the V7 manual and reads on during normal operation, so it should not be used for notifications.
- README rewritten in the same format as the other integrations. Docker/MQTT bridge details moved to `docs/docker.md`.
- Docs: `Pellets in hopper` is the controller's magazine content in kg (menu 8), which you set and which only counts down. The pellet counter unit (kg) is still inferred and waits for a refill test.

## 0.0.11
- Home Assistant integration: a missed controller poll no longer makes every entity unavailable. The integration retries once after 2 seconds and keeps the last values until 3 polls in a row have failed.
- Pellet counter (`sensor.nbe_forbrug_teller`) is reported in kg with device class weight. The unit is inferred from the burner energy and is not yet confirmed on the display. Home Assistant may show a unit change in the statistics for this sensor.
- The slow pellet counter keeps its last value when its query fails, instead of dropping out for that cycle.
- Runbook: moving from the Docker/MQTT bridge to the HACS integration.
- CI: the image is also built for arm64 and imports the bridge module there.

## 0.0.10
- The device is shown as made by Mac O Kay in Home Assistant, in both the HACS integration and the Docker/MQTT bridge. The model is still Black Star 1016 (V7).
- README rewritten: the HACS integration is the recommended install, the Docker/MQTT bridge is the alternative, and the two must not run against the same controller.

## 0.0.9
- Controller requests: the sequence number now wraps at 100 instead of growing to three digits. Fixes the recurring `response sequence number 10 != request 100` errors and the reconnect each one caused.

## 0.0.7
- New readings from the controller manual (menu 15 and 18): return temperature (`retur_temperatur`), flue gas temperature (`rog_temperatur`) and current draw in mA (`stromforbrug_ma`). Not connected sensors show unknown.

## 0.0.6
- Bridge: SIGTERM (Docker and systemd stop) now runs the same shutdown path as Ctrl+C, so the energy total is flushed and the bridge publishes offline.
- Bridge: availability goes offline only after 3 consecutive failed cycles, so a single missed poll no longer flips every entity to unavailable and back.
- Bridge: the firmware version read is retried on later cycles if it failed at connect, and discovery is republished once when it succeeds. Discovery no longer accumulates duplicate entries on reconnect.
- README: runtime requirements corrected to Python 3.14, `paho-mqtt` 2.1.0 and `pycryptodome` 4.0.0.
- Home Assistant integration: the energy total is flushed when Home Assistant stops, so up to ten updates are no longer lost on restart.
- Frame errors: every `IOError` raised while encoding or decoding a frame now carries a message naming the failed check (start/end byte, short frame, frame length, sequence number, and so on) with the observed values, so the previously empty `OSError:` log lines can be traced. Accepted and rejected frames are unchanged.
- Dependencies: `requirements.in` and `requirements-dev.in` are the source; the hash-pinned `requirements.txt` and `requirements-dev.txt` are generated with pip-compile and used by CI and the Docker image, so Dependabot bumps reach the image. The `.lock` files are removed.
- Home Assistant integration: the firmware version read is retried on later polls if it failed at setup, and the device is updated when it succeeds.

## 0.0.5
- `protocol.py`: the discovery socket is no longer bound explicitly; the OS picks an ephemeral port on first send. This removes the CodeQL bind-all-interfaces alert. No behaviour change for the controller.
- Hash-pinned installs: `requirements.lock` and `requirements-dev.lock` (pip-compile, `--require-hashes`) are used by CI and the Docker image; the Docker base image is pinned by digest.
- Release workflow also checks that `manifest.json` `version` matches the tag.
- The bridge and the Home Assistant integration now share one reader implementation (`reader.py`, copied into the component like `protocol.py`).
- Bridge: the slow counter is read on the first cycle after start, not after ten cycles. An empty controller answer is retried once, like an error.
- Energy total is written every 10th update and on shutdown, reducing SD card writes.

## 0.0.4
- Native Home Assistant integration (HACS) in `custom_components/nbe_blackstar/`: config flow (IP, serial, pincode, port), polling coordinator, the same sensors and binary sensors as the bridge, burner energy total. Read-only. Use it instead of the Docker/MQTT bridge, not together with it.
- `pyproject.toml`: repository root added to the pytest path for `tests/ha`.

## 0.0.3
- Burner energy: `energy/burner_kwh` (`sensor.nbe_braender_energi_kwh`, kWh, total_increasing) integrates the burner power over time. Total kept in `/var/lib/nbe/energy.json` (`NBE_ENERGY_FILE`), so it survives restarts. Gaps over an hour add nothing.

## 0.0.2
- `NBE_LANG=da|en` selects the entity names (default `da`). MQTT topics and entity ids stay the same in both languages.
- `pycryptodome` 4.0.0 (verified against a live controller) and Python 3.14 in the Docker image.

## 0.0.1 (first release)
- Package `nbe_blackstar` (`python -m nbe_blackstar`). Modules: `bridge`, `protocol`, `frames`, `ha_classes`, `settings`.
- Configuration from environment variables; `config.json` optional. Secrets are environment-only.
- `paho-mqtt` 2.x with the VERSION2 callback API. Pinned in `requirements.txt`.
- `logging` replaces `print`. Level from `NBE_DEBUG`.
- Device id from `NBE_DEVICE_ID` (default `nbe_<serial>`). Topic prefix follows the device id.
- Device name from `NBE_DEVICE_NAME`. Firmware version read from the controller (`sw_versions`).
- Discovery payloads carry an `origin` block (name, version, support URL).
- Removed unused climate and switch code, the command path, and the legacy-topic migration (done on existing installs).
- Docker image runs `python -m nbe_blackstar`; `docker_init` removed.

## Before the first release (changes on top of the upstream project, included in 0.0.1)

### Security
- Read-only by default. `Proxy.set()` raises `PermissionError` unless `NBE_ALLOW_WRITE=true`. The two climate `set` rows are removed from `src/nbe_schema`, so no writable entities are published to Home Assistant.
- Secrets come from the environment only: `NBE_PASS` and `MQTT_PASS` are required. A secret found in `config.json` aborts startup.
- Docker image runs as non-root user `nbe`. The service unit runs as `nbe` with `ProtectSystem=strict` and `NoNewPrivileges`.
- `.env.local` holds secrets for compose and is gitignored. `docker-compose*.yml` no longer contain passwords.

### Fixed
- `advanced_data` crashed with `UnicodeDecodeError` on non-ASCII payloads. Decoding now tries UTF-8 and falls back to latin-1. Verified live against the V7 controller: 53 items.
- `DataEntries.Append` typo (crashed switch resources).
- Missing `import sys` in `nbe.py`.
- `lock` flag was local to `nbe_update` and never blocked anything. Removed.
- Bare `except:` replaced with logged `Exception`.
- Availability: `bridge/state` now publishes `offline` when the controller query fails and `online` when it succeeds.

### Changed
- `refresh_rate` default 60 s (was 10 s), to avoid loading the controller.
- `settings.init()` runs in `start()`, and `nbe.py` only starts the loop under `__main__`. Modules can be imported in tests.
- Docker base image `python:3.13-alpine` (was `alpine:3.10`, EOL). `paho-mqtt` pinned to 1.6.1 because the code uses the v1 callback API. `pycryptodome` replaces `py3-crypto`.
- Healthcheck: the container is unhealthy if `/tmp/nbe-alive` is older than 5 minutes.

### Entities (Home Assistant)
- Danish entity names and ASCII entity ids (`sensor.nbe_<object_id>`), device `NBE kedel` (Black Star 1016, V7). `unique_id` is `<device-id>_<object_id>`.
- Corrected sources: `Varmtvand` now reads `dhw_temp` (was `sun_dhw_temp`, solar sensor). `Pellets i magasin` replaces the mislabelled `Burned total`.
- Not-connected sensors (999.9) publish `unknown`. Negative pellet count publishes `unknown`.
- Binary sensors for pumps and alarm (`off_on_alarm` is not yet verified to mean alarm).
- Upstream entities (`nbeblackstar`) removed with empty retained payloads on startup.
- Pellet counter `consumption_data/counter` (unit not verified, `total_increasing`), read every ~10 minutes.
- Calibration log: raw `content` and `counter` appended every ~10 minutes to `/var/lib/nbe/timeseries.csv` (StateDirectory).
- Removed the writable climate entities and unconnected solar/floor-tracking sensors.

### Fixed (Home Assistant error log)
- 999 filter only hides exactly 999.9, so large valid counters are shown.
- Not-connected and negative values publish an empty state instead of the text `unknown`, which HA rejected on numeric sensors.
- `Lysniveau` uses unit `%` without device class (`lm` is invalid with `illuminance`).
- MQTT Last Will: `offline` retained, so a crashed bridge does not show stale values.
- One controller session is reused across cycles and recreated only after an error.
- A silent controller raises `TimeoutError` instead of returning `None`.

### Docs and deployment
- README rewritten for public use: requirements, configuration table, Docker and systemd install, Home Assistant entities, known gaps.
- Compose files build from this repository (`build: docker/Dockerfile`) instead of pulling upstream images.
- The bridge runs in Docker, with a systemd unit as an alternative.

### Tests
- `tests/`: 15 offline tests (write guard, schema, secrets, frame decoding, query and availability). Run with `pytest` from a venv that has `requirements-dev.txt`.
