# Tami4 Edge for Home Assistant — app headers fix

A copy of Home Assistant's built-in `tami4` integration (from 2026.12.2) with one change:
every request to the Strauss cloud carries the headers the tami4edge Android app sends
(`App-Platform`, `App-Version`, `App-DeviceId`).

Since the app update of late 2026 the cloud returns an empty device list without them, and
the built-in integration fails with `IndexError: list index out of range`.

Install through HACS as a custom repository. It overrides the built-in `tami4` domain.
Remove it once the built-in integration is fixed.
