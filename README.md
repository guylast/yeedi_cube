# Yeedi Cube for Home Assistant

[![Validate](https://github.com/guylast/yeedi_cube/actions/workflows/validate.yml/badge.svg)](https://github.com/guylast/yeedi_cube/actions/workflows/validate.yml)
[![Latest release](https://img.shields.io/github/v/release/guylast/yeedi_cube)](https://github.com/guylast/yeedi_cube/releases/latest)
[![Downloads](https://img.shields.io/github/downloads/guylast/yeedi_cube/total)](https://github.com/guylast/yeedi_cube/releases)
[![HACS Custom](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://github.com/guylast/yeedi_cube#install-with-hacs)

![Yeedi Cube icon](custom_components/yeedi_cube/brand/icon.png)

A Home Assistant custom integration for the Yeedi Cube (`6r6dbt`), installable through HACS.

## Version 0.1.2

- Updates Yeedi cloud metadata from app version 1.3.0 to 1.5.0. Yeedi now
  rejects the older login metadata with API error 0005.
- Uses a stable cloud client ID across Home Assistant restarts.

## Features

- Start, pause, stop, return-to-base, locate, and fan-speed controls
- Fan-speed and water-amount selectors
- Battery, cleaning, charging, mop, consumable-life, and cleaning-stat sensors
- UI-based setup through **Settings → Devices & services**

## Install with HACS

1. In HACS, open **Integrations**.
2. Open the menu and choose **Custom repositories**.
3. Add `https://github.com/guylast/yeedi_cube` as an **Integration** repository.
4. Find **Yeedi Cube**, select **Download**, and restart Home Assistant.
5. Open **Settings → Devices & services → Add integration**, search for **Yeedi Cube**, and enter your Yeedi account details.

Home Assistant 2026.3 or newer is recommended so the bundled local integration icon is displayed. Credentials stay in Home Assistant and are used to connect directly to the Yeedi/Ecovacs cloud.

## Manual installation

Copy `custom_components/yeedi_cube` from this repository into your Home Assistant configuration directory as `custom_components/yeedi_cube`, then restart Home Assistant.

## Configuration

- **Email / Password:** your Yeedi account credentials.
- **Country code:** two-letter country code, such as `IL`, `US`, or `GB`.
- **Auth domain:** normally `yeedi.com`.
- **Device class:** defaults to the Yeedi Cube class, `6r6dbt`.
- **Device nickname:** optional; use it to select one vacuum when the account contains multiple matching devices.

## Notes and support

This is an independent community project and is not affiliated with Yeedi or Ecovacs. It bundles a patched, architecture-independent `deebot_client` implementation with Yeedi Cube support. Map rendering is intentionally disabled in the bundled pure-Python fallback; vacuum control and the listed sensors/selectors remain available.

Report problems at [GitHub Issues](https://github.com/guylast/yeedi_cube/issues). Please omit account credentials, device tokens, and other private data from logs.

## License

This repository is licensed under the GNU General Public License v3.0. See [LICENSE](LICENSE).
