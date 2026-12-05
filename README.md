# BACnet B-SS (Smart Sensor) - Python example

A minimal, copy-paste-friendly example showing how to implement the BACnet
**B-SS (BACnet Smart Sensor)** device profile in Python, using the
[CAS BACnet Stack](https://store.chipkin.com/services/stacks/bacnet-stack). It
listens on **BACnet/IP (UDP 47808)**, answers **ReadProperty** requests, and is
discoverable via **Who-Is / I-Am**. Its three sensor readings change over time
the way real ones do, and a broken sensor shows up as a **fault** a client can
read. The sensors themselves are [simulated](#the-sensor-simulation);
everything BACnet does with their readings is real.

It is the Python edition of
[BACnetProfileExample-B-SS-CPP](https://github.com/chipkin/BACnetProfileExample-B-SS-CPP):
the same device, checked by the same [Wire Tests](#wire-tests). It talks to the
CAS BACnet Stack through the standard library's **`ctypes`**, using the stack's
own Python adapter (see
[How the Python binding works](#how-the-python-binding-works)).

- **[TUTORIAL.md](TUTORIAL.md)** - how to extend this example and how to review
  it for conformance. Read it when you start turning this into your own device.
- **[docs/PICS.md](docs/PICS.md)** - the Protocol Implementation Conformance
  Statement: every object, every property, and who answers it.

> **Versions:** this document describes **example v1.2.1**, built and verified
> against **CAS BACnet Stack 6.0.23** (`6.x` @ `1e7dffe2b`), at
> **Protocol_Revision 30**, with the vendored Python `common/` helper at
> **v1.2.0**. Running the example prints all three - if what it prints
> disagrees with this line, trust the program and check `CHANGELOG.md`.

## What is the B-SS (Smart Sensor) profile?

**B-SS (BACnet Smart Sensor)**, defined in Annex L of ANSI/ASHRAE 135, is the
simplest BACnet device profile - the standard describes it as *"a simple
sensing device with very limited resources."* It is meant for inexpensive,
fixed-function sensors (temperature, humidity, occupancy, a contact, ...) that
mostly just need to **report what they measure** when asked.

A B-SS device answers **ReadProperty** and is discoverable. It does not have
to support **WriteProperty** (a smart sensor is read-only), **alarming /
event reporting**, **scheduling**, or **trending**, and this example
implements none of them on purpose.

**But it is still a full BACnet device.** Even the simplest profile must
present the standard object model - a **Device** object, a **Network Port**
object (every device needs one), and its sensor objects - and each object
must expose all of its **required properties**. The CAS BACnet Stack
generates most of those automatically (Object_Identifier, Object_Type,
Status_Flags, Object_List, Protocol_*, ...); this example supplies the
handful that are application-specific. The result is conformant for
**Protocol_Revision 30**. [docs/PICS.md](docs/PICS.md) lists every property
and who answers it.

More: [the B-SS profile](https://bacnetstack.com/documentation/profiles/b-ss/) on
bacnetstack.com, and [all the profiles](https://bacnetstack.com/profiles/).

## The device this example creates

```
Device 389001  "Chipkin Example B-SS"   (Vendor 389 - Chipkin Automation Systems)
    │
    ├── Analog Input 1       "Bronze"      Present_Value  21.5 -> ramps 18.0 .. 26.0  (REAL, degrees Celsius)
    ├── Binary Input 1       "Emerald"     Present_Value  toggles every 3 s     (0 = inactive / 1 = active)
    ├── Multi-State Input 1  "Hot Pink"    Present_Value  1 -> 2 -> 3 every 4 s (state, 1..3)
    └── Network Port 1       "Vermilion"   the BACnet/IP port     (required on every device)
```

## The scenario: a sensor a controller reads

What a B-SS is for, in one sentence, from Annex L.4.5 of ANSI/ASHRAE 135-2024:
*"Ability to provide values for any of its BACnet objects upon request."* A
controller or workstation (any BACnet client, or the Python client in
[`tests/`](tests/README.md)) reads the sensor and gets what it is measuring
**now**:

1. The client finds the sensor with **Who-Is** and reads its `Object_List`.
2. It reads Analog Input 1 `Present_Value` - say `22.0` - and again a few
   seconds later - `23.5`. The reading follows the (simulated) room
   temperature, 0.5 C a second. Binary Input 1 and Multi-State Input 1 change
   too.
3. **When it fails - a broken sensor.** When the sensor wire breaks, the device
   does not keep handing out a number as if nothing happened: Analog Input 1
   `Reliability` reads `open-loop` (4) and the **FAULT** bit of `Status_Flags`
   is TRUE - clause 12.2.7: FAULT is *"Logical TRUE (1) if the Reliability
   property is present and does not have a value of NO_FAULT_DETECTED"*. The
   reading stops changing. Repair the wire and `Reliability` returns to
   `no-fault-detected`, FAULT clears, and the reading moves again.
4. **When it fails - a request it cannot serve.** Reading an object or property
   the sensor does not have, or an array element past the end, gets the error
   clause 15.5.1.3.1 names (`unknown-object`, `unknown-property`,
   `invalid-array-index`); a WriteProperty gets a **Reject**
   `unrecognized-service`, because a B-SS is read-only.

### The sensor simulation

A real smart sensor samples a thermistor, a contact and a selector switch. This
example has none of them, so it **simulates** them - scaffolding that is not
BACnet code, in section 2 of [`main.py`](main.py)
(`sensor_simulation_tick()`, called beside `BACnetStack_Tick()`). Once a
second:

- the **temperature** (Analog Input 1) moves 0.5 C, ramping up to 26.0 and back
  down to 18.0;
- the **contact** (Binary Input 1) toggles every 3 s;
- the **selector** (Multi-State Input 1) steps 1 -> 2 -> 3 -> 1 every 4 s.

The **broken wire** is a test-only hook, not a feature: if the environment
variable `CAS_EXAMPLE_TEST_SENSOR_FAULT_FILE` names a file, the wire counts as
broken for as long as that file exists. The [Wire Tests](#wire-tests) create and
delete it.
Nothing on the network can break the sensor.

To port the example to hardware, replace `sensor_simulation_tick()` with your
own sampling (on a timer - never block the BACnet callbacks on slow I/O), and
set `Reliability` from your hardware's own diagnostics.

## What this example supports

The example implements the capabilities below: what the B-SS profile requires,
plus one extra, marked as such, that the profile does not require.

### BIBBs (BACnet Interoperability Building Blocks)

The first three are what the B-SS profile requires. DS-RP-B is the profile's defining BIBB; the two DM BIBBs make the
device discoverable.

| BIBB | Description | Supported |
|------|-------------|:---------:|
| [DS-RP-B](https://bacnetstack.com/documentation/bibbs/ds-rp-b/) | Data Sharing - ReadProperty - B | ✅ |
| [DM-DDB-B](https://bacnetstack.com/documentation/bibbs/dm-ddb-b/) | Device Management - Dynamic Device Binding - B | ✅ |
| [DM-DOB-B](https://bacnetstack.com/documentation/bibbs/dm-dob-b/) | Device Management - Dynamic Object Binding - B | ✅ |
| [DM-DCC-B](https://bacnetstack.com/documentation/bibbs/dm-dcc-b/) | Device Management - DeviceCommunicationControl - B (extra, not required by B-SS) | ✅ |

The extra, DM-DCC-B, lets a management station tell the device to stop and
resume initiating messages
([DeviceCommunicationControl](https://bacnetstack.com/documentation/using-the-stack/device-communication-control/)).
A B-SS does not have to support it. Section 4 of [`main.py`](main.py) is
all of it, so you can drop it if your device does not want it.

### Services (executed / B-side)

| Service | Notes |
|---------|-------|
| ReadProperty | Responds to property reads (DS-RP-B). |
| Who-Is / I-Am | Answers Who-Is with I-Am, and broadcasts an I-Am on start-up (DM-DDB-B). |
| Who-Has / I-Have | Answers Who-Has with I-Have (DM-DOB-B). |
| DeviceCommunicationControl | Stops/resumes initiating messages, with an optional password (DM-DCC-B, extra). |

### Object types

| Object type | Instance | Name |
|-------------|:--------:|------|
| Device | 389001 | Chipkin Example B-SS |
| Analog Input | 1 | Bronze |
| Binary Input | 1 | Emerald |
| Multi-State Input | 1 | Hot Pink |
| Network Port | 1 | Vermilion |

Every required property of every object, and who answers it, is in
[docs/PICS.md](docs/PICS.md).

## Requires the CAS BACnet Stack (licensed product)

This example **runs on the CAS BACnet Stack, which is a commercial Chipkin
product** - it is not free or open source, and there is no public/trial build.
The stack is referenced here as the **private** git submodule
`submodules/cas-bacnet-stack`; you can only fetch it, and build the stack
library this example loads, once you have a CAS BACnet Stack license and access
to that repository. Neither the stack library nor the stack's adapter is part
of this repository or of its releases.

**To get the CAS BACnet Stack (and access to build this example), contact
Chipkin:** <https://store.chipkin.com/services/stacks/bacnet-stack> or
sales@chipkin.com.

## What's in this repository

This is a **self-contained** project. It ships:

- `main.py` - the example device. Run it directly with `python main.py`.
- `common/` - the shared Python helper (UDP, callbacks, CLI, keyboard)
  vendored in.
- `TODO.md` - known gaps and what is not implemented on purpose.
- `docs/PICS.md` - the conformance statement, and `docs/objects.json`, the
  input to its objects-and-properties generator.
- `tests/` - the Wire Tests (see [Wire Tests](#wire-tests)), and `wiretest/`,
  the series' shared Python harness they are written against (vendored, like
  `common/`).
- `submodules/cas-bacnet-stack/` - the **CAS BACnet Stack as a git submodule**
  (private; requires a license - see above). `main.py` uses two things from it,
  **in place**:
  - its **Python adapter**, `adapters/python/`: `CASBACnetStackAdapter.py`
    (the library name for this platform, and the BACnet enumerations) and
    `CASBACnetStackAdapterBindings.py` (`bind()` and every `BACnetStack_*`
    call, generated by the stack's `_ci_scripts/generate-python-adapter.js`).
    `main.py` puts that folder on `sys.path`; nothing of it is copied into this
    repository.
  - the **stack library** you build into its `dist/` folder (below).

## Prerequisites

- **Python 3.8+** (`python --version`). No third-party packages - standard
  library only (`ctypes`, `socket`, `signal`; `msvcrt` on Windows or
  `termios`/`tty`/`fcntl` on POSIX for interactive keys).
- Git (to fetch the stack submodule).
- **To build the stack library** (below): **CMake 3.25 or later** (4.2 or
  later for the stack's Visual Studio 2026 presets) - the stack's only build.

### Windows

- Visual Studio 2026 (or 2022) or its Build Tools with the C++ workload.

### Linux

- A C++17 toolchain (g++/clang++) and Ninja.

## Build

```bash
git clone --recursive https://github.com/chipkin/BACnetProfileExample-B-SS-Python.git
cd BACnetProfileExample-B-SS-Python
```

Already cloned without `--recursive`? Run `git submodule update --init --recursive`
first.

There is **no compile step** for `main.py` itself - Python is interpreted.
What you do have to build, once, is the **CAS BACnet Stack library** that
`main.py` loads with `ctypes`.

More: [Building the examples](https://bacnetstack.com/documentation/getting-started/building-the-examples/)
and [stack presets](https://bacnetstack.com/documentation/configuration/presets/)
on bacnetstack.com. This example uses a library built with the stack's default
options. For a smaller library, the `STACK_OPTION_PROFILE_B_SS` preset turns on
the services this example uses; choose its object types (Analog, Binary and
Multi-State Input, Network Port) yourself.

### Build the CAS BACnet Stack library

`main.py` looks for the library - `CASBACnetStack_x64_Release.dll` on Windows,
`libCASBACnetStack_x64_Release.so` on Linux - in two places, in this order:

1. the **run directory**, the folder that holds `main.py`;
2. a development checkout's `submodules/cas-bacnet-stack/dist/`, where building
   the stack puts it.

In a checkout, build it into the submodule's `dist/`. The stack has **one
build, CMake** (`CMakeLists.txt` and `CMakePresets.json` in the submodule; its
README's "Building and testing" and AGENTS.md "Building" list the presets).
Each preset builds into `submodules/cas-bacnet-stack/build-<preset>/`, and
`cmake --install build-<preset>` copies the library into the submodule's
`dist/`, under exactly the name `main.py` loads. It is a customer-interface
build (no test-tool exports). Run the commands from the submodule's folder,
because `cmake --preset` reads `CMakePresets.json` from the current directory.

**Windows** - the `windows-x64-dll` preset (Visual Studio 2026, CMake 4.2 or
later; use `windows-x64-dll-vs2022` / `windows-x64-dll-vs2022-release` with
Visual Studio 2022). PowerShell or a Developer Prompt:

```powershell
cd submodules\cas-bacnet-stack
cmake --preset windows-x64-dll
cmake --build --preset windows-x64-dll-release
cmake --install build-windows-x64-dll --config Release   # -> dist\CASBACnetStack_x64_Release.dll
cd ..\..
```

The install step copies the DLL only: its import library has the stack's
static-library name and stays in the build tree; `main.py` does not need it.

**Linux** - the `linux-x64-release-shared` preset (Ninja):

```bash
cd submodules/cas-bacnet-stack
cmake --preset linux-x64-release-shared
cmake --build --preset linux-x64-release-shared
cmake --install build-linux-x64-release-shared   # -> dist/libCASBACnetStack_x64_Release.so
cd ../..
```

The stack's own `.gitignore` already ignores `build-*/` and `dist/`, so the
submodule stays clean.

Do not commit the library to this repository: it is part of the licensed
stack, this repository's `.gitignore` refuses every library file name, and CI
never puts it into a release.

### Releases do not include the stack

A [release](https://github.com/chipkin/BACnetProfileExample-B-SS-Python/releases)
is the example's source (`BACnetProfileExampleBSSPython.zip`) **without** the
CAS BACnet Stack. Run on its own, it stops before any BACnet call, prints this
to stderr and exits with code 1 (`--help` and `--version` still work):

```
ERROR: This example cannot run without the CAS BACnet Stack library.

  Missing file: CASBACnetStack_x64_Release.dll
  Looked in:    C:\...\BACnetProfileExample-B-SS-Python
                C:\...\BACnetProfileExample-B-SS-Python\submodules\cas-bacnet-stack\dist

The CAS BACnet Stack is a commercially licensed (paid) library from Chipkin.
It is not included in this release, so the example cannot start without it.

  - To license the CAS BACnet Stack: https://store.chipkin.com/contact-us
  - Licensed customers: build the library from the cas-bacnet-stack submodule
    (see README.md) and place CASBACnetStack_x64_Release.dll next to this executable.
```

A licensed customer running a release puts the stack next to `main.py`: the
library built from the submodule (above), and the stack's two Python adapter
files from the submodule's `adapters/python/` (`CASBACnetStackAdapter.py`,
`CASBACnetStackAdapterBindings.py`) - `main.py` looks for those in its own
folder first, too. CI checks the message on every build.

### How the Python binding works

The object model, the callbacks and what goes over the wire are the same as in
the C++ edition. What differs is how Python reaches the stack, through
`ctypes`:

- **The adapter is used in place.** `main.py` puts
  `submodules/cas-bacnet-stack/adapters/python/` on `sys.path` and imports the
  stack's own adapter from there. It is generated from the stack's C headers;
  a fix to it belongs in the stack, never in a copy here.
- **An explicit load step.** `main.py` calls
  `ctypes.CDLL(<run directory or submodule dist>/<libname>)` then `bind()`
  itself, before any `BACnetStack_*` call (the C++ edition's
  `LoadBACnetFunctions()`). A missing or unloadable library stops it there with
  the missing-library message above, never a traceback.
- **A separately built stack library.** There is no "compile the stack into the
  executable" mode for Python. You build the shared library once, from the
  submodule (above).
- **`ctypes` POINTER out-parameters, indexed like a list.** Every
  `Get*Property` callback receives `ctypes.POINTER` objects it writes with
  `value[0] = ...`.
- **Callbacks must be kept alive**: ctypes keeps no reference to a
  `ctypes.CFUNCTYPE` wrapper, so one that nothing else references can be freed
  while the stack still calls it. `main.py` keeps its property callbacks in the
  module-level list `g_property_callbacks`, and `common/cas_example_helper.py`
  does the same for the transport callbacks.

## Run

```bash
python main.py
python main.py --port 47824 --deviceID 12345 --deviceName "Chipkin Example B-SS Unit 2"
```

(`python3` on Linux.) Expected output:

```
BACnet B-SS (Smart Sensor) Example - Python v1.2.1
CAS BACnet Stack version: 6.0.23.0
Common helper (common/) version: 1.2.0
FYI: Listening for BACnet/IP on UDP port 47808 (Network Port 1).
TX 21 bytes to <subnet-broadcast>:47808 (broadcast) (Network Port 1)
FYI: Device 389001 ("Chipkin Example B-SS") ready. Vendor ID 389. Press 'h' for help.
```

The `TX` line is the start-up I-Am the device broadcasts to announce itself. It
goes to the **local subnet broadcast** address (computed from the Network Port's interface), not the global broadcast address. As
clients talk to the device you'll see `RX ... bytes from ...` and
`TX ... bytes to ...` lines showing the traffic.

The device listens on UDP **47808** (BACnet/IP). Allow that port through your
firewall. To use a different port, pass `--port` (see below).

### Command-line options

| Option | Default | Meaning |
|--------|---------|---------|
| `--port <n>` | `47808` | UDP port to listen on (BACnet/IP), 1..65535. An invalid value prints a warning and the default is used. |
| `--deviceID <n>` | `389001` | The device's BACnet instance number, 0..4194302 (BACnet requires this to be configurable). An invalid value prints a warning and the default is used. |
| `--deviceName <text>` | `Chipkin Example B-SS` | The Device object's `Object_Name`, 1..255 bytes, no control characters. It must be unique across the BACnet internetwork, so give every unit its own (BACnet requires it to be configurable, like the instance). An invalid value prints a warning and keeps the default. |
| `--dcc-password <string>` | `""` (none) | The password DeviceCommunicationControl requires. Empty accepts any request. It crosses the wire in plaintext: a guard against accidents, not security. |
| `--help`, `-h` | - | Show usage and exit. |
| `--version` | - | Print the example, stack, and `common/` helper versions, then exit. |

The C++ edition's `--xml` option (XML output) is not in this port.

### Interactive commands

While the example runs, these keys are available:

| Key | Action |
|-----|--------|
| `h` | Show the version information and this command list. |
| `q` | Quit. |
| up arrow | Nudge the simulated Analog Input 1 (`Bronze`) reading up by 1.1. |
| down arrow | Nudge the simulated Analog Input 1 (`Bronze`) reading down by 1.1. |

The up/down keys move the simulated temperature; the simulation carries on
ramping from the new value, and a client re-reading it sees the change. With
stdin redirected (a pipe) only `h` and `q` arrive - that is how the Wire Tests
stop the example. Ctrl+C also shuts it down cleanly.

## Verify

Use a BACnet client such as the
[**CAS BACnet Explorer**](https://store.chipkin.com/products/tools/cas-bacnet-explorer):

1. **Discover** - send a **Who-Is**. The device replies with **I-Am** from
   instance **389001** (vendor **389**). It also broadcasts an I-Am at
   start-up.
2. **Browse the object model** - the device shows five objects: the Device
   (`Chipkin Example B-SS`), the three sensors, and the Network Port
   (`Vermilion`). Reading the Device's `Object_List` returns all five. The
   Network Port reports BACnet/IP addressing - `IP_Address`,
   `IP_Subnet_Mask`, `BACnet_IP_UDP_Port`, and a `MAC_Address` the stack
   builds from them.
3. **Read the Device** - ReadProperty `389001` -> `Object_Name` returns
   `"Chipkin Example B-SS"`; `Protocol_Revision` returns `30`; `Description`
   returns the profile description string.
4. **Read a sensor** - ReadProperty Analog Input `1` -> `Present_Value`
   returns the current simulated temperature (`21.5` at start-up, then 0.5
   higher each second); read it again and it has moved. `Units` returns
   `degrees-Celsius`; `Reliability` returns `no-fault-detected`;
   `Status_Flags` returns all FALSE; `Out_Of_Service` returns `false`;
   `Object_Name` returns `"Bronze"`. Repeat for Binary Input `1`
   (`"Emerald"`, has `Polarity`) and Multi-State Input `1` (`"Hot Pink"`, has
   `Number_Of_States` = 3). Every required property of every object is
   readable.
5. **Confirm the profile boundary** - a **WriteProperty** to any object is
   rejected. That is correct: a B-SS Smart Sensor is read-only.
6. **DeviceCommunicationControl** (the extra) `disable-initiation` -> accepted;
   the device still answers reads. (The plain `disable` is answered
   `service-request-denied` at Protocol_Revision >= 20 - a deprecation the
   stack applies, not a quirk of this example.)

For a property-by-property review against the conformance statement, see
[TUTORIAL.md](TUTORIAL.md).

## Wire Tests

The **Wire Tests** are the checks above, automated: Python scripts that start the
example and act as a BACnet client, talking to it over BACnet/IP (UDP) from
outside, as a real controller would. Python 3 standard library only.
The scripts are the C++ reference's, with one change in how they start the
example (`tests/bss_setup.py`'s `launch_command()`). `configuration_test.py`
starts the example through that, and its `--help` check names the options this
port reads (it has no `--xml`).

| Script | What it proves |
|---|---|
| `discovery_test.py` | Who-Is, the Device's `Object_List`, then for every object its `Property_List` and a ReadProperty of every property it lists - every read comes back as a value. |
| `configuration_test.py` | The Device's identity is configurable at start-up: with `--deviceID 389901 --deviceName "Chipkin Example B-SS Unit 2"`, Who-Is, ReadProperty `Object_Name` and Who-Has by name all see the configured instance and name (and 389001 is gone); without them, the defaults; an empty or 256-byte name keeps the default with a warning, a 255-byte one is kept whole. `--help` lists exactly the options the example reads. |
| `sensing_test.py` | **What a B-SS is for.** Reads the three sensors again and again for 12 s; the readings follow the simulation (0.5 C steps, a toggle every 3 s, states in order). Fails against a sensor that serves constants. |
| `failure_modes_test.py` | **When it fails.** Breaks the simulated sensor wire: `Reliability` `open-loop`, `Status_Flags` FAULT, a frozen reading; repairs it: all clear, the reading moves. Then the errors for an unknown object / property / array index, and the Reject for a WriteProperty. |
| `dcc_test.py` | **The extra, DM-DCC-B.** Started with `--dcc-password`: a wrong or missing password is refused with `password-failure`, the deprecated `disable` with `service-request-denied`; `disable-initiation` and `enable` with the right password are accepted, and the sensor keeps answering reads and Who-Is. Started without it, no password is needed. |

With the stack library built (above), run them all:

```bash
python tests/run_wire_tests.py
python tests/run_wire_tests.py --port 47824 --exe "python3.10 main.py"
```

`--exe` defaults to `main.py`, run with the Python that runs the tests; it may
also be a whole command line. It ends with `ALL WIRE TESTS PASSED` (exit 0).
CI runs it on Linux after the smoke test. [tests/README.md](tests/README.md)
says what each check proves.

## The BACnet profile example series

<!-- PROFILE-TABLE:BEGIN (the same table is in every example repository: change them all together) -->
There is one example repository per standardized device profile in ASHRAE 135-2024 Annex L. An example marked ⛔ is blocked: the stack cannot yet perform that profile's function through its public API, and the example's README says what it does today. Pick the profile your device claims, then the language you build in. "Ask" means the example hasn't been built yet for that language - [contact Chipkin](https://store.chipkin.com/contact-us) if you need one.

### Controllers (Annex L.4)

| Profile | C++ | Node.js | C# | Rust | Python | Go |
|---|---|---|---|---|---|---|
| [**B-SS**](https://bacnetstack.com/documentation/profiles/b-ss/) Smart Sensor | [B-SS-CPP](https://github.com/chipkin/BACnetProfileExample-B-SS-CPP) | [B-SS-Node](https://github.com/chipkin/BACnetProfileExample-B-SS-Node) | [B-SS-CS](https://github.com/chipkin/BACnetProfileExample-B-SS-CS) | [B-SS-Rust](https://github.com/chipkin/BACnetProfileExample-B-SS-Rust) | [B-SS-Python](https://github.com/chipkin/BACnetProfileExample-B-SS-Python) | [B-SS-Go](https://github.com/chipkin/BACnetProfileExample-B-SS-Go) |
| [**B-SA**](https://bacnetstack.com/documentation/profiles/b-sa/) Smart Actuator | [B-SA-CPP](https://github.com/chipkin/BACnetProfileExample-B-SA-CPP) | Ask | Ask | Ask | Ask | Ask |
| [**B-ASC**](https://bacnetstack.com/documentation/profiles/b-asc/) Application Specific Controller | [B-ASC-CPP](https://github.com/chipkin/BACnetProfileExample-B-ASC-CPP) | [B-ASC-Node](https://github.com/chipkin/BACnetProfileExample-B-ASC-Node) | Ask | Ask | Ask | Ask |
| [**B-AAC**](https://bacnetstack.com/documentation/profiles/b-aac/) Advanced Application Controller | [B-AAC-CPP](https://github.com/chipkin/BACnetProfileExample-B-AAC-CPP) | Ask | Ask | Ask | Ask | Ask |
| [**B-BC**](https://bacnetstack.com/documentation/profiles/b-bc/) Building Controller | [B-BC-CPP](https://github.com/chipkin/BACnetProfileExample-B-BC-CPP) | Ask | Ask | Ask | Ask | Ask |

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
| [**B-ACCR**](https://bacnetstack.com/documentation/profiles/b-accr/) Access Control Credential Reader | [B-ACCR-CPP](https://github.com/chipkin/BACnetProfileExample-B-ACCR-CPP) ⛔ blocked on stack #3934 | Ask | Ask | Ask | Ask | Ask |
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

- **ANSI/ASHRAE Standard 135** (BACnet) - the protocol standard. Object model
  (Clause 12), services (Clause 15), BACnet/IP (Annex J), device profiles
  (Annex L). Purchase / preview via the [ASHRAE store](https://www.ashrae.org/technical-resources/standards-and-guidelines).
- **What is BACnet?** - the BACnet primer:
  <https://bacnetstack.com/documentation/getting-started/bacnet-primer/>.
- **CAS BACnet Stack documentation** - <https://bacnetstack.com/documentation/>.
- **CAS BACnet Stack** - product page:
  <https://store.chipkin.com/services/stacks/bacnet-stack>.
- **CAS BACnet Explorer** - client for testing this device:
  <https://store.chipkin.com/products/tools/cas-bacnet-explorer>.
- **Shared helper used by this example** - [`common/README.md`](common/README.md).
- **The stack's language adapters** - `submodules/cas-bacnet-stack/adapters/README.md`.

See also [TUTORIAL.md](TUTORIAL.md), [docs/PICS.md](docs/PICS.md),
[CHANGELOG.md](CHANGELOG.md) and [TODO.md](TODO.md) (known gaps).
