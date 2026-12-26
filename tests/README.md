# B-SS Wire Tests

Python scripts that start the example on `127.0.0.1` and talk to it as a BACnet client. They use the series' shared harness in
[`../wiretest/`](../wiretest/README.md). They are the tests of `BACnetProfileExample-B-SS-CPP`, started in another way.

```bash
python tests/run_wire_tests.py [--port 47821] [--exe main.py]
```

They need the example to run, so they need the licensed package. The run takes about a minute.

| Script | What it proves |
|---|---|
| `discovery_test.py` | Who-Is, `Object_List`, then every property that every object lists reads as a value. |
| `configuration_test.py` | `--deviceID` and `--deviceName` change the identity; a bad name keeps the default; `--help` lists every option. |
| `sensing_test.py` | **What a B-SS is for.** The three readings follow the simulation for 12 s. |
| `failure_modes_test.py` | **When it fails.** The broken wire; then the errors for an unknown object, property and array index, and the Reject of a write. |
| `dcc_test.py` | DeviceCommunicationControl: a wrong or missing password is refused, the right one accepted; the sensor keeps answering. |

One script alone: `python tests/discovery_test.py`. Each check prints `[PASS]` or `[FAIL]` with what it saw; the exit code is 0
when all passed.
