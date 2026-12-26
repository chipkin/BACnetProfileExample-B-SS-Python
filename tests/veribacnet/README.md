# VeriBACnet Project

The **VeriBACnet Project** of the BACnet B-SS example in Python. VeriBACnet is Chipkin's BACnet conformance tool; it runs the BTL test
plan (ANSI/ASHRAE 135.1) against a running device. Nothing in here is needed to build or run the example.

| File | What it is |
|---|---|
| `b-ss-python.project.json` | The project: the device to test, the profile and the selected tests. |
| `b-ss-python.iut-description.json` | What the tests expect of the device, its claimed BIBBs and options, and the password `example`, the example's public default. |
| `b-ss-python.device-model.json` | The desktop app's view of the same device. |
| `b-ss-python.tpi` | The EPICS, consistent with `docs/PICS.md`. |
| `b-ss-python.device-snapshot.json` | What VeriBACnet read from the running example. |

If you change what the example does, change these files to match.

## How to run it

1. Start the example from the root of this repository:

   ```
   python main.py --port 47824 --deviceID 389001 --address 127.0.0.2
   ```

2. In a second terminal, from the root of this repository:

   ```
   VeriBACnet.exe --cli run --listen-port 47824 --project tests/veribacnet/b-ss-python.project.json
   ```

3. Stop the example when the run has finished. VeriBACnet does not start or stop it.

**The address and the port matter.** The example broadcasts to its own UDP port. VeriBACnet on the same computer hears that only on the
same port, so the example uses `127.0.0.2` and VeriBACnet listens on port 47824. Without this, every test that waits for a broadcast,
such as an I-Am, fails.

Each run writes a results folder under `tests/veribacnet/veribacnet-output/`. It holds packet captures, so do not commit it.

## Last result

VeriBACnet 0.22.0, CAS BACnet Stack 6.4.0, 2026-12-25: 54 tests, 37 PASS, 17 SKIP, 0 FAIL.

This is a test run with this tool. It is not BTL certification.
