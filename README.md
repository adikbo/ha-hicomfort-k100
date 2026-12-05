# Hi, Comfort K100 for Home Assistant

Unofficial, read-only Home Assistant integration for the Hi, Comfort K100 Smart Key. It polls the Riello cloud every five minutes using your Hi, Comfort email and password.

## Sensors

| Sensor | Unit |
| --- | --- |
| Water pressure | bar |
| Current central heating setpoint | °C |
| Central heating flow temperature | °C |
| Central heating return temperature | °C |
| Domestic hot water outlet temperature | °C |

Temperature sensors read the current probe values from the boiler details endpoint. A measurement is shown as unavailable when the cloud omits its value. Available measurements depend on the boiler and gateway.

## Installation

1. Copy the `custom_components/hicomfort_k100` directory into the Home Assistant configuration directory, so that `custom_components/hicomfort_k100/manifest.json` is next to the other integration files.
2. Restart Home Assistant.
3. Go to **Settings → Devices & services → Add integration → Hi, Comfort K100**.
4. Sign in with the email and password you use in Hi, Comfort. Keep your Home Assistant configuration and backups private because the integration stores credentials in its config entry.

You can copy the files through Studio Code Server or File editor on Home Assistant OS. The integration uses internet access to authenticate and fetch readings.

## Compatibility and support

Development and cloud checks used Hi, Comfort Android 1.0.12 and a K100 installation. The v0.3.0 parser was verified against representative data from that installation. Compatibility with other device models or firmware versions has not been established. The integration is community maintained and uses an undocumented cloud API, so changes on the provider side may interrupt polling.

When reporting an issue, include the integration version, Home Assistant version and a sanitized error. Remove account data, addresses, tokens and device identifiers before sharing logs.

## License

[MIT](LICENSE)
