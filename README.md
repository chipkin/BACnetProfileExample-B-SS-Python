# BACnet B-SS (Smart Sensor) - Python example

How to implement the BACnet **B-SS** device profile in Python with the
[CAS BACnet Stack](https://store.chipkin.com/services/stacks/bacnet-stack). It is written to be read as a tutorial and copied from.

> **You need the CAS BACnet Stack to run it.** The stack is a commercial product from Chipkin, and it is **not** in this repository.
> To license it: <https://store.chipkin.com/contact-us> or sales@chipkin.com. You can read everything here without it.

- **[TUTORIAL.md](TUTORIAL.md)** - how to turn this example into your own device.
- **[docs/PICS.md](docs/PICS.md)** - the conformance statement: every object and property.

> **Versions:** example **v2.0.0** with **CAS BACnet Stack 6.4.0** (the package `cas-bacnet-stack`), Protocol_Revision 30.

## What is the B-SS profile?

A **B-SS (BACnet Smart Sensor)** is the simplest BACnet device profile: a small device that measures something and reports it when it
is asked. It answers **ReadProperty** and it can be discovered. It need not take writes, raise alarms, run schedules or keep
logs, and this example does none of that on purpose.

More: [the B-SS profile](https://bacnetstack.com/documentation/profiles/b-ss/) and
[all the profiles](https://bacnetstack.com/profiles/) on bacnetstack.com.

## The device this example creates

```
Device 389001  "Chipkin Example B-SS"
    |-- Analog Input 1       "Bronze"      21.5, then ramps 18.0 .. 26.0  (degrees Celsius)
    |-- Binary Input 1       "Emerald"     toggles every 3 s
    |-- Multi-State Input 1  "Hot Pink"    On -> Off -> Auto, every 4 s
    `-- Network Port 1       "Vermilion"   the BACnet/IP port (every device has one)
```

The colour names are a convention of this example series.

## The scenario

A controller or a workstation finds the sensor with **Who-Is**, reads its `Object_List`, and reads the present values again and
again. They follow the (simulated) room.

**When the sensor breaks**, the device does not keep handing out a number as if nothing had happened: `Reliability` of
Analog Input 1 becomes `open-loop`, the FAULT bit of `Status_Flags` is set, and the last good value stays. Repair the
wire and all three return to normal.

### What is simulated

This example has no sensor, so section 2 of `main.py`, `SensorSimulation`, plays one. It is not BACnet code. On real
hardware you replace that class: sample your sensor on a timer and set `point.value`.

The broken wire is a test hook, not a feature: while the file named by the environment variable
`CAS_EXAMPLE_TEST_SENSOR_FAULT_FILE` exists, the wire counts as broken. Nothing on the network can do it.

## What this example supports

### BIBBs (BACnet Interoperability Building Blocks)

| BIBB | Description |
|---|---|
| [DS-RP-B](https://bacnetstack.com/documentation/bibbs/ds-rp-b/) | Answers ReadProperty |
| [DM-DDB-B](https://bacnetstack.com/documentation/bibbs/dm-ddb-b/) | Answers Who-Is with I-Am |
| [DM-DOB-B](https://bacnetstack.com/documentation/bibbs/dm-dob-b/) | Answers Who-Has with I-Have |
| [DM-DCC-B](https://bacnetstack.com/documentation/bibbs/dm-dcc-b/) | DeviceCommunicationControl: an **extra** that a B-SS does not need |

### Services

| Service | Notes |
|---|---|
| ReadProperty | |
| Who-Is / I-Am | Also broadcasts one I-Am at start-up. |
| Who-Has / I-Have | |
| DeviceCommunicationControl | The extra. It requires the password. |

Every other confirmed service, WriteProperty included, is rejected as unrecognized: a B-SS is read-only.

## How it is built

The package `cas-bacnet-stack` contains the CAS BACnet Stack, compiled. There is no C++ to build and no callback to write for a simple
device: you create a `Device`, add its objects, and set their values. The package opens the UDP port, answers clients on a
thread of its own, and serves every required property.

## Prerequisites

- **Python 3.11 or later**, 64-bit on Windows (`python --version`).
- **The package file** for your computer, from Chipkin: `cas_bacnet_stack-6.4.0-py3-none-win_amd64.whl` for Windows,
  `...manylinux_2_17_x86_64.whl` for Linux on a PC, `...manylinux_2_17_aarch64.whl` for 64-bit ARM.

Nothing else: no compiler, and no other package.

## Install and run

```bash
git clone https://github.com/chipkin/BACnetProfileExample-B-SS-Python.git
cd BACnetProfileExample-B-SS-Python
python -m venv .venv
.venv\Scripts\activate            # Linux: source .venv/bin/activate
python -m pip install C:\path\to\cas_bacnet_stack-6.4.0-py3-none-win_amd64.whl
python main.py
```

Do not copy the package file into this repository and commit it: it is a licensed product. `.gitignore` refuses it.

It prints:

```
BACnet B-SS (Smart Sensor) Example - Python v2.0.0
CAS BACnet Stack version: 6.4.0
Common helper (common/) version: 2.0.0
Warning: the password is the example's default, which everyone can read. Set your own with --dcc-password.
FYI: DeviceCommunicationControl requires a password (--dcc-password).
Device 389001 ("Chipkin Example B-SS") ready on 192.168.1.10:47808. Press h for help, q to quit.
```

Allow UDP port 47808 through the firewall, or clients will not find the device.

Without the package you get this instead:

```
ERROR: This example cannot run without the CAS BACnet Stack library.

  Missing package: cas-bacnet-stack
```

`--help` and `--version` work without it.

### Command-line options

`python main.py --port 47809 --deviceID 12345`

| Option | Default | Meaning |
|---|---|---|
| `--port <n>` | `47808` | The UDP port. |
| `--address <ip>` | the address of the default route | The IPv4 address of this computer to use. Give it when the computer has several networks. `127.0.0.1` keeps all traffic on this computer. |
| `--deviceID <n>` | `389001` | The device instance, 0..4194302. It must be unique on the whole BACnet network. |
| `--deviceName <text>` | `Chipkin Example B-SS` | The device's name. It must be unique too. |
| `--dcc-password <text>` | `example` | What a management station must send to silence the device. It crosses the network in plaintext: a guard against accidents, not security. |
| `--help`, `--version` | | |

### Keys

`h` help, `q` quit, up and down move Analog Input 1 by 1.1. Ctrl+C also stops the example.

## Verify

Use a BACnet client such as the [CAS BACnet Explorer](https://store.chipkin.com/products/tools/cas-bacnet-explorer).

1. **Discover.** Send a Who-Is: device 389001 answers, vendor 389.
2. **Browse.** The `Object_List` names the objects above, and every property reads.
3. **Read a sensor.** Analog Input 1 `Present_Value` moves 0.5 a second.
4. **Try to write it.** The device rejects WriteProperty: a B-SS is read-only.
5. **DeviceCommunicationControl** `disable-initiation` with the password `example` is accepted; with another one it is refused.

## Wire Tests

The **Wire Tests** do this automatically. They are Python scripts (standard library only) that start the example on `127.0.0.1` and
talk to it as a BACnet client.

```bash
python tests/run_wire_tests.py
```

| Script | What it proves |
|---|---|
| `discovery_test.py` | Who-Is, `Object_List`, then every property that every object lists reads as a value. |
| `configuration_test.py` | `--deviceID` and `--deviceName` change the identity; a bad name keeps the default; `--help` lists every option. |
| `sensing_test.py` | **What a B-SS is for.** The three readings follow the simulation for 12 s. |
| `failure_modes_test.py` | **When it fails.** The broken wire; then the errors for an unknown object, property and array index, and the Reject of a write. |
| `dcc_test.py` | DeviceCommunicationControl: a wrong or missing password is refused, the right one accepted; the sensor keeps answering. |

It ends with `ALL WIRE TESTS PASSED` after about a minute.

## The BACnet profile example series

This is the Python edition of [BACnetProfileExample-B-SS-CPP](https://github.com/chipkin/BACnetProfileExample-B-SS-CPP). The C# edition is
[BACnetProfileExample-B-SS-CS](https://github.com/chipkin/BACnetProfileExample-B-SS-CS). All of them are the same device on the network.

<!-- PROFILE-TABLE:BEGIN (the same table is in every example repository: change them all together) -->
There is one example repository per standardized device profile in ASHRAE 135-2024 Annex L. An example marked ⛔ is blocked: the stack cannot yet perform that profile's function through its public API, and the example's README says what it does today. Pick the profile your device claims, then the language you build in. "Ask" means the example hasn't been built yet for that language - [contact Chipkin](https://store.chipkin.com/contact-us) if you need one.

### Controllers (Annex L.4)

| Profile | C++ | Node.js | C# | Rust | Python | Go |
|---|---|---|---|---|---|---|
| [**B-SS**](https://bacnetstack.com/documentation/profiles/b-ss/) Smart Sensor | [B-SS-CPP](https://github.com/chipkin/BACnetProfileExample-B-SS-CPP) | [B-SS-Node](https://github.com/chipkin/BACnetProfileExample-B-SS-Node) | [B-SS-CS](https://github.com/chipkin/BACnetProfileExample-B-SS-CS) | [B-SS-Rust](https://github.com/chipkin/BACnetProfileExample-B-SS-Rust) | [B-SS-Python](https://github.com/chipkin/BACnetProfileExample-B-SS-Python) | [B-SS-Go](https://github.com/chipkin/BACnetProfileExample-B-SS-Go) |
| [**B-SA**](https://bacnetstack.com/documentation/profiles/b-sa/) Smart Actuator | [B-SA-CPP](https://github.com/chipkin/BACnetProfileExample-B-SA-CPP) | Ask | Ask | Ask | Ask | Ask |
| [**B-ASC**](https://bacnetstack.com/documentation/profiles/b-asc/) Application Specific Controller | [B-ASC-CPP](https://github.com/chipkin/BACnetProfileExample-B-ASC-CPP) | [B-ASC-Node](https://github.com/chipkin/BACnetProfileExample-B-ASC-Node) | [B-ASC-CS](https://github.com/chipkin/BACnetProfileExample-B-ASC-CS) | Ask | [B-ASC-Python](https://github.com/chipkin/BACnetProfileExample-B-ASC-Python) | Ask |
| [**B-AAC**](https://bacnetstack.com/documentation/profiles/b-aac/) Advanced Application Controller | [B-AAC-CPP](https://github.com/chipkin/BACnetProfileExample-B-AAC-CPP) | Ask | Ask | Ask | Ask | Ask |
| [**B-BC**](https://bacnetstack.com/documentation/profiles/b-bc/) Building Controller | [B-BC-CPP](https://github.com/chipkin/BACnetProfileExample-B-BC-CPP) | Ask | [B-BC-CS](https://github.com/chipkin/BACnetProfileExample-B-BC-CS) | Ask | [B-BC-Python](https://github.com/chipkin/BACnetProfileExample-B-BC-Python) | Ask |

### Life safety controllers (Annex L.5)

| Profile | C++ | Node.js | C# | Rust | Python | Go |
|---|---|---|---|---|---|---|
| [**B-LSC**](https://bacnetstack.com/documentation/profiles/b-lsc/) Life Safety Controller | [B-LSC-CPP](https://github.com/chipkin/BACnetProfileExample-B-LSC-CPP) | Ask | Ask | Ask | Ask | Ask |
| [**B-ALSC**](https://bacnetstack.com/documentation/profiles/b-alsc/) Advanced Life Safety Controller | [B-ALSC-CPP](https://github.com/chipkin/BACnetProfileExample-B-ALSC-CPP) | Ask | Ask | Ask | Ask | Ask |

### Access control controllers (Annex L.6)

| Profile | C++ | Node.js | C# | Rust | Python | Go |
|---|---|---|---|---|---|---|
| [**B-ACC**](https://bacnetstack.com/documentation/profiles/b-acc/) Access Control Controller | [B-ACC-CPP](https://github.com/chipkin/BACnetProfileExample-B-ACC-CPP) ⛔ blocked on stack #2150, #2044 | Ask | Ask | Ask | Ask | Ask |
| [**B-AACC**](https://bacnetstack.com/documentation/profiles/b-aacc/) Advanced Access Control Controller | [B-AACC-CPP](https://github.com/chipkin/BACnetProfileExample-B-AACC-CPP) ⛔ blocked on stack #2150, #2044 | Ask | Ask | Ask | Ask | Ask |

### Lighting controllers (Annex L.11)

| Profile | C++ | Node.js | C# | Rust | Python | Go |
|---|---|---|---|---|---|---|
| [**B-LD**](https://bacnetstack.com/documentation/profiles/b-ld/) Lighting Device | [B-LD-CPP](https://github.com/chipkin/BACnetProfileExample-B-LD-CPP) | Ask | Ask | Ask | Ask | Ask |
| [**B-LS**](https://bacnetstack.com/documentation/profiles/b-ls/) Lighting Supervisor | [B-LS-CPP](https://github.com/chipkin/BACnetProfileExample-B-LS-CPP) | Ask | Ask | Ask | Ask | Ask |

### Elevator controllers (Annex L.13)

| Profile | C++ | Node.js | C# | Rust | Python | Go |
|---|---|---|---|---|---|---|
| [**B-EM**](https://bacnetstack.com/documentation/profiles/b-em/) Elevator Monitor | [B-EM-CPP](https://github.com/chipkin/BACnetProfileExample-B-EM-CPP) | Ask | Ask | Ask | Ask | Ask |
| [**B-EC**](https://bacnetstack.com/documentation/profiles/b-ec/) Elevator Controller | [B-EC-CPP](https://github.com/chipkin/BACnetProfileExample-B-EC-CPP) | Ask | Ask | Ask | Ask | Ask |
| [**B-AEC**](https://bacnetstack.com/documentation/profiles/b-aec/) Advanced Elevator Controller | [B-AEC-CPP](https://github.com/chipkin/BACnetProfileExample-B-AEC-CPP) | Ask | Ask | Ask | Ask | Ask |

### Authentication and authorization (Annex L.14)

| Profile | C++ | Node.js | C# | Rust | Python | Go |
|---|---|---|---|---|---|---|
| [**B-AS**](https://bacnetstack.com/documentation/profiles/b-as/) Authorization Server | [B-AS-CPP](https://github.com/chipkin/BACnetProfileExample-B-AS-CPP) ⛔ blocked on stack #2043 | Ask | Ask | Ask | Ask | Ask |

### Miscellaneous (Annex L.7, combinable with any one family)

| Profile | C++ | Node.js | C# | Rust | Python | Go |
|---|---|---|---|---|---|---|
| [**B-BBMD**](https://bacnetstack.com/documentation/profiles/b-bbmd/) Broadcast Management Device | [B-BBMD-CPP](https://github.com/chipkin/BACnetProfileExample-B-BBMD-CPP) | Ask | Ask | Ask | Ask | Ask |
| [**B-ACDC**](https://bacnetstack.com/documentation/profiles/b-acdc/) Access Control Door Controller | [B-ACDC-CPP](https://github.com/chipkin/BACnetProfileExample-B-ACDC-CPP) | Ask | Ask | Ask | Ask | Ask |
| [**B-ACCR**](https://bacnetstack.com/documentation/profiles/b-accr/) Access Control Credential Reader | [B-ACCR-CPP](https://github.com/chipkin/BACnetProfileExample-B-ACCR-CPP) | Ask | Ask | Ask | Ask | Ask |
| [**B-RTR**](https://bacnetstack.com/documentation/profiles/b-rtr/) Router | [B-RTR-CPP](https://github.com/chipkin/BACnetProfileExample-B-RTR-CPP) | Ask | Ask | Ask | Ask | Ask |
| [**B-GW**](https://bacnetstack.com/documentation/profiles/b-gw/) Gateway | [B-GW-CPP](https://github.com/chipkin/BACnetProfileExample-B-GW-CPP) | Ask | Ask | Ask | Ask | Ask |
| [**B-DAP**](https://bacnetstack.com/documentation/profiles/b-dap/) Device Address Proxy | [B-DAP-CPP](https://github.com/chipkin/BACnetProfileExample-B-DAP-CPP) ⛔ blocked on stack #2032 | Ask | Ask | Ask | Ask | Ask |
| [**B-SCHUB**](https://bacnetstack.com/documentation/profiles/b-schub/) BACnet/SC Hub | [B-SCHUB-CPP](https://github.com/chipkin/BACnetProfileExample-B-SCHUB-CPP) | Ask | Ask | Ask | Ask | Ask |
| [**B-GENERAL**](https://bacnetstack.com/documentation/profiles/b-general/) General device (Annex L.8) | *(satisfied by every example above)* | — | — | — | — | — |

### Operator interfaces and workstations (Annex L.1–L.3, L.9–L.10, L.12)

Client-side profiles.

| Profile | C++ | Node.js | C# | Rust | Python | Go |
|---|---|---|---|---|---|---|
| [**B-OD**](https://bacnetstack.com/documentation/profiles/b-od/) Operator Display | [B-OD-CPP](https://github.com/chipkin/BACnetProfileExample-B-OD-CPP) | Ask | Ask | Ask | Ask | Ask |
| [**B-OWS**](https://bacnetstack.com/documentation/profiles/b-ows/) Operator Workstation | planned | — | — | — | — | — |
| [**B-AWS**](https://bacnetstack.com/documentation/profiles/b-aws/) Advanced Operator Workstation | planned | — | — | — | — | — |
| [**B-XAWS**](https://bacnetstack.com/documentation/profiles/b-xaws/) Extended Advanced Operator Workstation | planned | — | — | — | — | — |
| [**B-LSAP**](https://bacnetstack.com/documentation/profiles/b-lsap/) Life Safety Annunciator Panel | planned | — | — | — | — | — |
| [**B-LSWS**](https://bacnetstack.com/documentation/profiles/b-lsws/) Life Safety Workstation | planned | — | — | — | — | — |
| [**B-ALSWS**](https://bacnetstack.com/documentation/profiles/b-alsws/) Advanced Life Safety Workstation | planned | — | — | — | — | — |
| [**B-ACSD**](https://bacnetstack.com/documentation/profiles/b-acsd/) Access Control Security Display | planned | — | — | — | — | — |
| [**B-ACWS**](https://bacnetstack.com/documentation/profiles/b-acws/) Access Control Workstation | planned | — | — | — | — | — |
| [**B-AACWS**](https://bacnetstack.com/documentation/profiles/b-aacws/) Advanced Access Control Workstation | planned | — | — | — | — | — |
| [**B-LOD**](https://bacnetstack.com/documentation/profiles/b-lod/) Lighting Operator Display | planned | — | — | — | — | — |
| [**B-ALWS**](https://bacnetstack.com/documentation/profiles/b-alws/) Advanced Lighting Workstation | planned | — | — | — | — | — |
| [**B-LCS**](https://bacnetstack.com/documentation/profiles/b-lcs/) Lighting Control Station | planned | — | — | — | — | — |
| [**B-ALCS**](https://bacnetstack.com/documentation/profiles/b-alcs/) Advanced Lighting Control Station | planned | — | — | — | — | — |
| [**B-ED**](https://bacnetstack.com/documentation/profiles/b-ed/) Elevator Display | planned | — | — | — | — | — |
| [**B-EWS**](https://bacnetstack.com/documentation/profiles/b-ews/) Elevator Workstation | planned | — | — | — | — | — |
| [**B-AEWS**](https://bacnetstack.com/documentation/profiles/b-aews/) Advanced Elevator Workstation | planned | — | — | — | — | — |

⛔ = Blocked Example (blocked on the named stack gap). "Ask" = not yet built for that language; contact Chipkin if you need it. Profile definitions: ANSI/ASHRAE 135-2024 Annex L, and each profile's page on <https://bacnetstack.com/profiles/>. BIBB definitions: Annex K. Get the stack: <https://store.chipkin.com/services/stacks/bacnet-stack>.
<!-- PROFILE-TABLE:END -->

## References

- **What is BACnet?** - <https://bacnetstack.com/documentation/getting-started/bacnet-primer/>
- **CAS BACnet Stack documentation** - <https://bacnetstack.com/documentation/>
- **ANSI/ASHRAE Standard 135**, the BACnet standard: device profiles are in Annex L.

See also [CHANGELOG.md](CHANGELOG.md) and [TODO.md](TODO.md). The example is public domain ([LICENSE](LICENSE)); the CAS BACnet
Stack is a separate, licensed product.
