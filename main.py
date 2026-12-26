#!/usr/bin/env python3
# SPDX-License-Identifier: CC0-1.0
# Public-domain example code (CC0) - see LICENSE. The CAS BACnet Stack itself is
# a separate, commercially licensed product and is not covered by CC0.
# =============================================================================
# BACnet Profile Example - B-SS (BACnet Smart Sensor) - Python
#
# This example shows the *minimum* needed to implement the BACnet "B-SS"
# (Smart Sensor) device profile with the CAS BACnet Stack for Python, the
# package `cas-bacnet-stack`.
#
# A B-SS is a simple sensing device (ANSI/ASHRAE 135-2024, Annex L.4.5). A client
# reads the sensor and gets what it is measuring NOW. Its only mandatory service:
#
#     DS-RP-B  - respond to ReadProperty requests
#
# plus the ability to be discovered: it answers Who-Is with I-Am and announces
# itself with an I-Am on start-up. The package does both by itself.
#
# ONE EXTRA, NOT REQUIRED BY B-SS. The example also executes
# DeviceCommunicationControl (DM-DCC-B): a management station can tell it to stop
# and resume initiating messages.
#
# The device:
#
#     Device 389001          "Chipkin Example B-SS"
#     Analog Input  1        "Bronze"     (degrees Celsius; ramps 18.0 .. 26.0)
#     Binary Input  1        "Emerald"    (active / inactive; toggles every 3 s)
#     Multi-State Input 1    "Hot Pink"   (On / Off / Auto; steps every 4 s)
#     Network Port 1         "Vermilion"  (the BACnet/IP port - every device has one)
#
# Each object has a colour name, a convention shared across this example series.
#
# WHAT THE PACKAGE DOES FOR YOU. `Device` opens the UDP port, runs the stack on a
# thread of its own, and serves every property BACnet requires of each object. This
# file only says what the device IS (sections 1 and 3) and what it MEASURES
# (section 2). Set `point.value` from any thread, whenever your data changes.
#
# Keys: h = help, q = quit, up/down = change the Analog Input by +/-1.1.
# Options: python main.py --help
# =============================================================================

import os
import sys
import time

from common import cas_example_helper as helper

# The CAS BACnet Stack is a licensed product that this repository does not contain.
# --help and --version work without it; main() says what is missing.
try:
    from cas_bacnet_stack import Device, ObjectType, Property, Reliability, TransportError, Units, raw
    STACK_INSTALLED = True
except ModuleNotFoundError:
    STACK_INSTALLED = False

# Show print() output immediately, also when it goes to a file or a pipe.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(line_buffering=True)

# -----------------------------------------------------------------------------
# 1. Configuration: CHANGE ALL OF THIS BEFORE YOU SHIP
#
# Clients read everything in this block, and every discovery tool shows it to the
# operator. Left as it is, your product announces itself as a Chipkin demo.
# The full checklist for a new device:
#   https://bacnetstack.com/documentation/getting-started/new-device-checklist/
# -----------------------------------------------------------------------------
APP_NAME = "BACnet B-SS (Smart Sensor) Example - Python"
APP_VERSION = "2.0.0"

# The device instance and name must both be unique on the whole BACnet internetwork,
# so they must be configurable per unit: here with --deviceID and --deviceName.
DEVICE_INSTANCE = 389001
DEVICE_NAME = "Chipkin Example B-SS"

# Your BACnet Vendor Identifier. 389 is Chipkin's: request your own (free) at
# https://bacnet.org/assigned-vendor-ids/ and change VENDOR_NAME to match it.
VENDOR_IDENTIFIER = 389
VENDOR_NAME = "Chipkin Automation Systems"
MODEL_NAME = "CAS BACnet Stack Example - B-SS"
DEVICE_DESCRIPTION = ("Chipkin CAS BACnet Stack example - B-SS (Smart Sensor) profile. "
                      "Demonstrates DS-RP-B: ReadProperty plus Who-Is/I-Am with read-only sensor objects.")

# What a management station must send with DeviceCommunicationControl. Everyone can read
# this default here, so give every unit its own with --dcc-password.
DEFAULT_DCC_PASSWORD = "example"

STATES = ["On", "Off", "Auto"]


# -----------------------------------------------------------------------------
# 2. The sensor simulation (not BACnet code)
#
# This example has no real sensor. ON REAL HARDWARE, replace this class: sample
# your sensor on a timer, and set the points' values as step() does.
#
# The simulated sensor can also break. While the file named by the environment
# variable CAS_EXAMPLE_TEST_SENSOR_FAULT_FILE exists, the sensor's wire counts as
# broken; tests/failure_modes_test.py uses it. Nothing on the network can do it.
# -----------------------------------------------------------------------------
class SensorSimulation:
    def __init__(self, temperature, contact, mode):
        self.temperature, self.contact, self.mode = temperature, contact, mode
        self.fault_file = os.environ.get("CAS_EXAMPLE_TEST_SENSOR_FAULT_FILE", "")
        self.seconds = 0
        self.direction = 0.5

    def step(self):
        """Called once a second."""
        self.seconds += 1
        broken = bool(self.fault_file) and os.path.exists(self.fault_file)
        if broken != (self.temperature.reliability != Reliability.NO_FAULT_DETECTED):
            print(f"Simulation: Analog Input 1 (Bronze) sensor wire {'broken' if broken else 'repaired'}")
        reading = self.temperature.value
        if broken:
            # A broken sensor measures nothing new: keep the last good value, and say why it
            # cannot be trusted. Status_Flags then shows FAULT by itself.
            self.temperature.update(reading, Reliability.OPEN_LOOP)
        else:
            if reading >= 26.0:
                self.direction = -0.5
            elif reading <= 18.0:
                self.direction = 0.5
            self.temperature.update(reading + self.direction)
        if self.seconds % 3 == 0:
            self.contact.value = not self.contact.value
        if self.seconds % 4 == 0:
            self.mode.value = self.mode.value % len(STATES) + 1


# -----------------------------------------------------------------------------
# 3. The device and its objects
# -----------------------------------------------------------------------------
def add_objects(device):
    """Add the three sensor objects. The Network Port object is there already."""
    temperature = device.add_analog_input(1, "Bronze", units=Units.DEGREES_CELSIUS, value=21.5)
    contact = device.add_binary_input(1, "Emerald")
    mode = device.add_multi_state_input(1, "Hot Pink", states=STATES)
    device.serve((ObjectType.NETWORK_PORT, 1), Property.OBJECT_NAME, "Vermilion")
    return temperature, contact, mode


def keep_to_the_profile(device):
    """Switch off what a B-SS does not need.

    `Device` also executes WriteProperty, ReadPropertyMultiple, WritePropertyMultiple and
    SubscribeCOV. A product may well keep them: a profile is a minimum. This example is
    about the profile, so a client that tries one is told that this device does not have it.
    `raw` is the whole CAS BACnet Stack, function by function; on_stack_thread() calls it.
    """
    subscribe_cov, confirmed_cov, read_multiple, write, write_multiple, unconfirmed_cov, subscribe_property = 5, 1, 14, 15, 16, 28, 38
    for service in (subscribe_cov, confirmed_cov, read_multiple, write, write_multiple, unconfirmed_cov, subscribe_property):
        device.on_stack_thread(raw.BACnetStack_SetServiceEnabled, device.instance, service, False)


# -----------------------------------------------------------------------------
# 4. main(): read the options, create the device, then keep the sensor going
# -----------------------------------------------------------------------------
def main(argv):
    if helper.handle_help_and_version_args(argv, APP_NAME, APP_VERSION, show_device_name_cli_option=True):
        return 0
    if not STACK_INSTALLED:
        helper.print_missing_stack_library()
        return 1
    helper.print_version(APP_NAME, APP_VERSION)

    instance = helper.parse_device_id_arg(argv, DEVICE_INSTANCE)
    name = helper.parse_device_name_arg(argv, DEVICE_NAME)
    port = helper.parse_port_arg(argv, 47808)
    address = helper.parse_text_arg(argv, "--address", None)
    password = helper.parse_text_arg(argv, "--dcc-password", DEFAULT_DCC_PASSWORD)
    if password == DEFAULT_DCC_PASSWORD:
        print("Warning: the password is the example's default, which everyone can read. Set your own with --dcc-password.")
    print("FYI: DeviceCommunicationControl requires a password (--dcc-password).")

    try:
        device = Device(instance, name, vendor_id=VENDOR_IDENTIFIER, vendor_name=VENDOR_NAME, model_name=MODEL_NAME,
                        description=DEVICE_DESCRIPTION, software_version=APP_VERSION, address=address, port=port,
                        password=password)
    except (TransportError, ValueError) as error:  # the port is in use, or an option is wrong; the text says which
        print(f"Error: {error}", file=sys.stderr)
        return 1

    with device:  # leaves the network at the end, whatever happens
        keep_to_the_profile(device)
        temperature, contact, mode = add_objects(device)
        simulation = SensorSimulation(temperature, contact, mode)
        print(f'Device {instance} ("{name}") ready on {device.address}. Press h for help, q to quit.')

        # The device answers clients on its own thread. This loop is the application.
        next_step = time.monotonic() + 1
        while device.wait(0.2):  # False: Ctrl+C
            if time.monotonic() >= next_step:
                next_step += 1
                simulation.step()
            key = helper.poll_key()
            if key == helper.KeyCommand.QUIT:
                break
            if key == helper.KeyCommand.HELP:
                helper.print_help(APP_NAME, APP_VERSION)
            elif key in (helper.KeyCommand.ARROW_UP, helper.KeyCommand.ARROW_DOWN):
                temperature.value += 1.1 if key == helper.KeyCommand.ARROW_UP else -1.1
                print(f"Analog Input 1 (Bronze) = {temperature.value:.1f}")
    print("Goodbye.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv))
    finally:
        helper.restore_input()
