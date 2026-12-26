# Tutorial - from the B-SS example to your own device

[README.md](README.md) says what this example is. This document says how to change it. Read `main.py` first: it is short.

- [1. Make it yours](#1-make-it-yours)
- [2. Connect your hardware](#2-connect-your-hardware)
- [3. Add an object](#3-add-an-object)
- [4. Report a fault](#4-report-a-fault)
- [5. What the package does for you](#5-what-the-package-does-for-you)
- [6. Review your device](#6-review-your-device)
- [7. Troubleshooting](#7-troubleshooting)

## 1. Make it yours

Change the whole block `CHANGE ALL OF THIS BEFORE YOU SHIP` at the top of `main.py`. Chipkin's vendor identifier, 389, must not leave your
building in a product: [request your own](https://bacnet.org/assigned-vendor-ids/), it is free.

## 2. Connect your hardware

Section 2 of `main.py` is the simulation. Replace it. Sample on a timer and set `point.value`; you may do that from any thread:

```python
temperature.value = read_my_sensor()
```

A client that reads the object gets the last value you set. Nothing else is needed.

## 3. Add an object

One line. The name must be unique in the device; in this series a second object of a type is called "Bronze 2".

```python
humidity = device.add_analog_input(2, "Bronze 2", units=Units.PERCENT_RELATIVE_HUMIDITY, value=45.0)
```

The package serves all its required properties. Then set its value, as in step 2. There are the same methods for binary and multi-state
objects, for outputs and for values.

## 4. Report a fault

When a value cannot be trusted, say so instead of showing an old number as if it were new:

```python
temperature.update(temperature.value, Reliability.OPEN_LOOP)      # keep the last good value
temperature.update(new_value)                                     # good again
```

The FAULT bit of `Status_Flags` follows by itself.

## 5. What the package does for you

`Device` answers Who-Is and Who-Has, serves every required property of every object you add, keeps the priority slots, and checks
the password. It also executes services that a B-SS does not need; `keep_to_the_profile()` switches those off. **A product may keep them.** ReadPropertyMultiple and
SubscribeCOV make a device much cheaper to talk to, and a profile is a minimum. This example switches them off to show exactly the profile.

## 6. Review your device

- Your own vendor identifier, vendor name, model name and description: the block `CHANGE ALL OF THIS BEFORE YOU SHIP`.
- Instance and name can be set for every unit. The password too, and it is not `example`.
- The test hook (`CAS_EXAMPLE_TEST_...`) is gone.
- `Units` of every analog object is right. Nothing can check that for you.
- Every value that can fail reports it in `Reliability`.
- [docs/PICS.md](docs/PICS.md) describes your device, not this one. Read your `Object_List` and `Property_List` with a client and compare.
- The Wire Tests, changed to your objects, pass.

Then see the [checklist for a new device](https://bacnetstack.com/documentation/getting-started/new-device-checklist/).

## 7. Troubleshooting

| What you see | Why |
|---|---|
| No client finds the device | The firewall blocks UDP 47808, or the computer has several networks and the device uses another one: give `--address`. |
| "address already in use" | Another BACnet program has the port. Stop it, or give `--port`. |
| A client on the same computer does not find it | Two programs on one computer cannot share port 47808. Give one of them another port, and the client the device's address. |
| A write is refused | The answer says why: `write-access-denied` for something read-only, `value-out-of-range` for your own check. |
| The device stops answering for a while | Your code blocks a callback: `on_write` or `read` must return at once. |
