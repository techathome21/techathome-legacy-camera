# Tech@Home Legacy Camera — LAB 0.1.0

Experimental local integration for the Netwave CGI profile, starting with Ebode IPV38WE (system firmware 17.37.2.41, Web UI 20.8.1.105).

**LAB only:** not a production release; custom integration runtime and HACS installation have not yet been validated against a real HA instance. Existing manual CGI tests validated the protocol, not this implementation.

## Installation (manual LAB)
Copy `custom_components/techathome_legacy_camera` from the LAB branch to your Home Assistant configuration directory under `custom_components`. Restart HA and add Tech@Home Legacy Camera in Settings / Devices & services. Enter the private IPv4 address, port and CGI credentials; copy the generated unique webhook ID before submitting. If password is empty, leave it empty. Use a protected local network; do not expose the camera or webhook to the internet.

In the camera web UI under Other / Alarm Service Settings, enable Motion Detect Armed and Alarm Notification by Http. Enter `http://<HA-local-IP>:8123/api/webhook/<generated-ID>` and submit. Use a different webhook ID for each camera. The LAB integration intentionally does not write alarm settings automatically. Without a webhook, polling still works (up to 30 seconds; short events may be missed). During movement, the integration polls every 2 seconds to confirm the end. HTTP faults mark coordinator entities unavailable and retry. The webhook does not distinguish event types; keep other alarm inputs disabled for this test.

## Scope
MJPEG, snapshot, motion, firmware and Web UI diagnostics, four PTZ directions, horizontal/vertical patrol and stop, one tested preset pair, brightness, contrast, two tested resolutions and vertical flip. Additional presets, alarm settings, mirror, other resolutions, IR, device input/output and automatic webhook provisioning are deferred until confirmed. The manual camera and sensors may be retained temporarily as comparisons; avoid simultaneous patrol commands or duplicate active streams. Reconfigure the camera webhook to the original test URL if rolling back. Removing the integration does not reset camera settings.

## Tests
Run `python -m unittest discover -s tests -v` and `python -m compileall -q custom_components`. Physical tests: setup, duplicate prevention, stream, snapshot, every control, webhook start, CGI end, disconnect/reconnect, restart, unload/reload and two independent cameras. Do not treat protocol tests as HA runtime tests.
