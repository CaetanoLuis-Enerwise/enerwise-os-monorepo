# OT integration

Decision code meets a device at `BatteryAdapter` (`app/operations/adapters.py`). The snapshot, command, and receipt are the dataclasses in `app/operations/models.py`. The safety checks are `evaluate_command_safety`. Positive battery power is discharge. SoC is a fraction from 0 to 1. Idempotent simulator dispatch is covered by `tests/test_operations_runtime.py`.

A vendor adapter is a second limit check. It does not replace the safety supervisor.

## Before any physical setpoint

1. Read-only telemetry, with units and timestamps checked on the site.
2. Shadow mode on live data. Shadow records a command and does not apply it.
3. Authenticated acknowledgement. The same command id must not apply twice.
4. Stale data, network loss, emergency stop, restart, and local handback tried on the device.
5. Written customer approval for a restricted envelope.

NIST SP 800-82, SunSpec Modbus, and MQTT 5 are references for the adapter author. They are not a certification of this repository.
