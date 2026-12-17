# Changelog

## 0.1.1

First regular release. It includes everything from the two betas below.

- Diagnostic and configuration entities no longer mask an unavailable device: they do not count once all its other operational entities are unavailable. Outages hidden until now are reported once after the update.

## 0.1.0-beta.2

- Ready-made dashboard added to the sidebar during setup, in English and Czech. Existing installations can turn it on in the options. Replaces the YAML file that had to be pasted by hand.
- The dashboard groups devices into Zigbee, Bluetooth, infrastructure and other, and links each one to its device page.
- The device list is no longer sent to the recorder, which rejected it in larger homes with a warning about attributes over 16 KB.
- Device registry calls that stop working in Home Assistant 2027.9 and 2027.10 were replaced.

## 0.1.0-beta.1

- Initial community integration for automatic device availability inventory.
- Label-managed exceptions, grouped transition events and a persistent notification switch.
- Independent Zigbee2MQTT bridge handling and startup/outage grace periods.
- Native dashboard, optional notification blueprint, English/Czech setup texts and guides.
- Synthetic regression tests. Runtime installation and default Marketplace catalog inclusion remain release gates.
