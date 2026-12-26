# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Changed

- `tests/veribacnet/`: the VeriBACnet project fits version 2.0.0. The result is in its README.md; the outdated RESULTS.md is gone.

## [2.0.0] - 2026-12-25

The example runs on the package `cas-bacnet-stack` 6.4.0. On the network the device has the same objects, names and behaviour.
A client sees these differences from version 1.3.0, all from the package:

- Device: `APDU_Timeout` 4000 (was 10000), `Number_Of_APDU_Retries` 2 (was 3), `Max_Segments_Accepted` 44 (was 16), `Firmware_Revision` 6.4.0 (was 6.4.0.0).
- `COV_Increment` on the analog objects and `Reliability` on BI 1 and MSI 1 are served.

### Changed

- `main.py` creates a `Device` and sets its values. The callbacks, the UDP socket and the library load of version 1 are gone: the package does that.
- The stack is installed from a package file, not built from a git submodule. The submodule is removed.
- `--dcc-password` has the default `example`; before, there was no password.
- `--address` chooses the IPv4 address to use.
- `common/` 2.0.0.

## [Unreleased]

### Changed

- Updated to CAS BACnet Stack 6.x `1cafa459` (6.4.0, 2026-12-25); no example code
  changed. The PICS Firmware Revision is now 6.4.0.0.
- **VeriBACnet project** refreshed on stack 6.4.0: 52 tests selected, was 43. The run on 2026-12-25 (VeriBACnet 0.22.0, unattended): 35 PASS, 17 SKIP, 0 FAIL.
  `tests/veribacnet/RESULTS.md` still describes an earlier run.

## [1.3.0] - 2026-12-09

### Added

- **DeviceCommunicationControl (DM-DCC-B), an extra B-SS does not require.**
  `main.py` section 4 checks the optional password (empty = none required;
  the lengths, then every byte, the rule of the C++ edition's
  `PasswordMatches`) and accepts enable and disable-initiation; the service is
  enabled and the callback registered (its ctypes wrapper kept in
  `g_property_callbacks`). The README, PICS and VeriBACnet project files mark
  it "not required by B-SS".
- **`--dcc-password <string>`** sets that password at start-up (default empty:
  no password required). `--help` lists it, and the start-up says when a
  password is set.
- **`tests/dcc_test.py`** (copied from the C++ edition): a wrong or missing
  password is refused with `password-failure`, the deprecated `disable` with
  `service-request-denied`; disable-initiation and enable with the right
  password are accepted and the sensor keeps answering. Run by
  `run_wire_tests.py`; `configuration_test.py` now expects `--dcc-password` in
  `--help`.

### Changed

- Updated to CAS BACnet Stack 6.x `343774c8` (6.3.0, 2026-12-09). The PICS
  Firmware Revision is now 6.3.0.0, and the VeriBACnet project (device snapshot,
  EPICS and IUT description) is re-captured from the 6.3.0 build.
- The stack library is now found in the submodule's `dist/` folder, where 6.1.2's `cmake --install` puts it (it was `bin/`). The CI workflow, the run-time search and the build instructions all use `dist/`.
- **Links to the stack documentation on bacnetstack.com:** the profile and BIBB
  pages, building the examples and presets, the new-device checklist, serving
  property values, the property callbacks, the Network Port and the
  `BACnetStack_Tick()` lifecycle. The README's "What is BACnet?" now points to
  the BACnet primer, and its references list the documentation home.
- **The profile example table** links each profile to its bacnetstack.com page,
  and names the stack issues blocked examples wait on without linking them.
- **README in the series section order:** Windows and Linux prerequisites, the
  binding explained once under Build ("How the Python binding works"), a note
  that this port has no `--xml`, the Wire Tests defined; no history notes.
- **Shorter comments in `main.py`:** the property callback section explains the
  `error_code` argument and the stack's fallback in a few lines and links the
  tutorial; the section headers say what each section does; the
  Firmware_Revision and Object_Name comments are shorter. History notes and
  comparisons with the C++ edition are gone (the README makes it once).
- **`main.py` keeps its property callbacks alive in its own module-level list,
  `g_property_callbacks`**, instead of appending to the private
  `_callback_refs` list of `common/cas_example_helper.py`.
- **Plain words instead of undefined terms** ("Simulation", "BACnet Surface",
  "Failure Mode", "Peer", "Profile Function").
- **TUTORIAL.md** lists what the Network Port and `Reliability` need you to
  serve, and links the new-device checklist and the Network Port page.
- **`tests/discovery_test.py`** describes its three named Network Port reads
  instead of citing issue numbers, in its comments and check messages.
- **TODO.md** no longer has a section about an internal test tool, and names a
  stack issue without a link the reader cannot open.
- CI: the checkout no longer leaves the access token in `.git/config`
  (`persist-credentials: false`). The Wire Tests step's comment no longer uses
  internal terms.
- docs/PICS.md gives Firmware Revision 6.1.2.0, the stack this example is built
  on.

### Fixed

- A declined `Object_Name` reads back as `"Object <type>,<instance>"`, not
  `"undefined"`: `main.py` and TUTORIAL.md now say so.
- `get_property_unsigned_integer` no longer has a branch for the Network Port's
  `APDU_Length`: the stack answers it for a BACnet/IP port and never asks.
- `return_character_string` cuts a too-long string to `max_element_count - 1`
  octets; the stack refuses a string that fills the whole buffer.
- **The VeriBACnet project matches this build again**, so its 7.1.1 and 7.1.3
  pass (they failed). The device snapshot is re-captured; the EPICS and IUT
  description give Firmware_Revision 6.1.2.0 (they had 6.0.23.0), and the EPICS
  lists the Network Port's BBMD_Accept_FD_Registrations,
  BBMD_Broadcast_Distribution_Table and BBMD_Foreign_Device_Table, which stack
  6.1.2 lists on every BACnet/IP port it can make a BBMD (Table 12-71.3,
  footnote 4).

## [1.2.1] - 2026-11-02

Built on CAS BACnet Stack 6.x (`1e7dffe2b`).

### Changed

- **Updated to CAS BACnet Stack 6.x `1e7dffe2b`.** The README and PICS name the
  new version. In this stack a router's BACnet/IP port no longer acts on its own
  broadcast looped back by the host (cas-bacnet-stack#4604); this sensor is not a
  router, and still hears its own start-up I-Am, which is harmless.
- **A BACnet client on the same computer still hears the device's I-Am and
  I-Have** (`common/cas_example_helper.py`). This stack version leaves the address of a
  broadcast it chooses itself, such as the I-Am that answers a Who-Is, to the
  application, and the example sends it to the local subnet broadcast address.
  That reaches only the device's own UDP port, so the example also sends the same
  frame as a unicast to the last client that wrote to it from another UDP port.
- **README:** the profile example table is the same in every example. The five
  blocked examples (B-ACC, B-AACC, B-AS, B-ACCR, B-DAP) name the stack issue they
  wait on, and B-LSC is no longer marked in progress.

## [1.2.0] - 2026-10-27

Built on CAS BACnet Stack 6.x (`69b6249f`).

### Added

- **`--deviceName <text>`** sets the Device's Object_Name at start-up, like
  `--deviceID` sets its instance (ASHRAE 135-2024 cl. 12.1.1.3, 12.1.1.4).
  Object_Name must be unique on the internetwork, so two units could not share
  the compile-time name. The default is unchanged (`Chipkin Example B-SS`). A name
  must be 1..255 bytes with no control characters, otherwise the example warns and
  keeps the default. The name is not writable over the network. Documented in the
  README, PICS and TUTORIAL.
- **Wire Test** `tests/configuration_test.py` checks `--deviceID` and `--deviceName`
  over Who-Is, ReadProperty and Who-Has, and that `--help` lists exactly the
  options the example reads.

### Changed

- **Updated to CAS BACnet Stack 6.x `69b6249f`.** No change to `main.py`.
- **Wire Tests default to this example's own port, 47824.** Runs that pass `--port`
  are unchanged.
- **PICS** now cites the CAS BACnet Stack's property profiles for the
  objects-and-properties tables.

### Fixed

- **PICS: Database_Revision is 5**, not 0. The stack adds one per object created at
  start-up (cl. 12.11): the Device and its four objects.

### Compatibility

- **The stack library is built with the stack's CMake presets.** The stack no
  longer ships Visual Studio or Linux makefile projects. On Windows use
  `cmake --preset windows-x64-dll`, `cmake --build --preset windows-x64-dll-release`
  and `cmake --install build-windows-x64-dll --config Release` (the `-vs2022`
  presets for Visual Studio 2022); on Linux use `linux-x64-release-shared`. The
  install step puts the library in the submodule's `bin/`, where `main.py`
  looks for it. CMake is now a prerequisite. See the README.

## [1.1.0] - 2026-10-16

Built on CAS BACnet Stack 6.x (`64b2cfac`, 6.0.23). This is the first tagged
release; it includes everything from the earlier 1.0.x development builds.

The sensor performs the B-SS Profile Function (ANSI/ASHRAE 135-2024 Annex L.4.5,
"Ability to provide values for any of its BACnet objects upon request") with live
readings and a failure mode. The BACnet surface is DS-RP-B, DM-DDB-B and DM-DOB-B
over five objects, matching the C++ example 1.3.0.

### Added

- **First Python B-SS (Smart Sensor) example** for the CAS BACnet Stack, ported
  from the C++ and C# examples. It has a Device (instance 389001), Analog Input 1,
  Binary Input 1, Multi-State Input 1 and Network Port 1; ReadProperty, Who-Is /
  I-Am and Who-Has / I-Have; an unsolicited I-Am at start-up; options `--help`,
  `--version`, `--deviceID` and `--port`; and interactive keys `h`, `q` and
  up/down. The device is read-only: WriteProperty is rejected. It uses only the
  Python standard library and binds the stack library with `ctypes`.
- **Sensor simulation.** Once a second Analog Input 1 moves 0.5 C between 18.0 and
  26.0, Binary Input 1 toggles every 3 s and Multi-State Input 1 steps 1, 2, 3
  every 4 s. The up/down keys nudge Analog Input 1.
- **Analog Input 1 `Reliability`** reads `no-fault-detected`, or `open-loop` while
  a simulated sensor wire is broken, and the FAULT bit of `Status_Flags` follows
  (cl. 12.2.7, 12.2.9). The TUTORIAL explains how to report a sensor fault from
  real hardware.
- **Wire Tests** under `tests/` (discovery, sensing, failure modes), run against
  `main.py` on Windows and Linux.
- **Missing-library error.** If the stack library is not found next to `main.py` or
  in `submodules/cas-bacnet-stack/bin/`, the example prints a clear message (the
  file name, every folder searched, how to license or build the stack) and exits
  with code 1, with no traceback. `--help` and `--version` work without the library.
- README, TUTORIAL and PICS (`docs/PICS.md`).

### Changed

- **Protocol_Revision 30** and **segmentation supported** (`segmented-both`,
  `Max_Segments_Accepted` 16, `APDU_Segment_Timeout` 5000 ms), from the stack.
- **The Device is named "Chipkin Example B-SS"** (was "Rainbow") so examples on
  the same network can be told apart.
- **The stack's Python adapter is used in place** from
  `submodules/cas-bacnet-stack/adapters/python/`; no copy is vendored.
- **Releases ship the application without the stack library.** Build it from the
  submodule (see the README) or place your licensed copy next to `main.py`.
- **Command line matches the C++ example.** `--help` / `-h` print the banner,
  options and keys; an invalid `--port` or `--deviceID` prints a warning and uses
  the default instead of exiting with an `argparse` error.
- `common/` 1.1.0 (see `common/CHANGELOG.md`).

### Fixed

- **Network Port 1 properties a client could not read** (`IP_DNS_Server`,
  `FD_BBMD_Address`, `FD_Subscription_Lifetime`) now return values. Fixed by the
  stack update.
- **`Application_Software_Version` and `Firmware_Revision` were stale.** The first
  now follows the example's version, the second is built from the running stack's
  version.

### Compatibility

- Requires Python 3.8 or later (see the README).
