#!/usr/bin/env python3
# SPDX-License-Identifier: CC0-1.0
# Public-domain example code (CC0) - see ../LICENSE.
"""B-SS Wire Test: DeviceCommunicationControl, with a password (DM-DCC-B - an extra).

    python3 tests/dcc_test.py [--exe main.py] [--port 47824]

B-SS does not require DM-DCC-B; this example carries it as an extra (main.py
section 4). Cl. 16.1.1.3.1: "If the 'Password' parameter is invalid or absent when a
password is required ... an Error-PDU with 'Error Class' = SECURITY and 'Error Code' =
PASSWORD_FAILURE shall be issued." Cl. 16.1.2: with DISABLE_INITIATION "the responding
BACnet-user shall discontinue the initiation of messages except for I-Am requests
issued in accordance with the Who-Is service procedure" - it stops initiating, and
keeps answering. The plain DISABLE (stop answering too) is deprecated, and a device at
Protocol_Revision 30 refuses it.

A smart sensor initiates nothing after its start-up I-Am, so there is no message for
the test to watch stop. What it checks is what a management station sees:

    1. When it fails: DISABLE_INITIATION with a wrong password, and with none ->
       SECURITY / PASSWORD_FAILURE each time; the deprecated DISABLE with the right
       password -> SERVICES / SERVICE_REQUEST_DENIED. The sensor still answers.
    2. DISABLE_INITIATION with the right password -> SimpleACK, and the console says
       so; a ReadProperty and a Who-Is are still answered ("disable initiation", not
       "disable").
    3. ENABLE with the right password -> SimpleACK; the sensor answers as before.
    4. Started without --dcc-password, the sensor requires none: a request with no
       password is accepted.

Exit code 0 = every check passed.
"""
import sys

import bss_setup as setup
from bss_setup import ANALOG_INPUT
import wiretest
from wiretest import PROPERTY_PRESENT_VALUE, alarm, record

PASSWORD = "olive"   # started with --dcc-password olive
SECURITY_PASSWORD_FAILURE = (alarm.ERROR_CLASS_SECURITY, alarm.ERROR_CODE_PASSWORD_FAILURE)
SERVICES_SERVICE_REQUEST_DENIED = (alarm.ERROR_CLASS_SERVICES, alarm.ERROR_CODE_SERVICE_REQUEST_DENIED)


def dcc(sensor, enable_disable, password=None):
    return sensor.client.device_communication_control(sensor.port, enable_disable, password)


def answers(sensor):
    """True if the sensor still answers a ReadProperty (Analog Input 1 Present_Value)."""
    return isinstance(sensor.value(ANALOG_INPUT, PROPERTY_PRESENT_VALUE), float)


def with_password(args, sensor):
    example = setup.start_sensor(args, options=["--dcc-password", PASSWORD])
    try:
        record("Started with --dcc-password: the console says a password is required (and not what it is)",
               "requires a password (--dcc-password)" in example.output() and PASSWORD not in example.output())

        # 1. When it fails.
        answer = dcc(sensor, alarm.DCC_DISABLE_INITIATION, "wrong")
        record("When it fails: DISABLE_INITIATION, wrong password -> SECURITY / PASSWORD_FAILURE",
               answer.error == SECURITY_PASSWORD_FAILURE, answer.describe())
        answer = dcc(sensor, alarm.DCC_DISABLE_INITIATION)
        record("When it fails: DISABLE_INITIATION, no password -> SECURITY / PASSWORD_FAILURE",
               answer.error == SECURITY_PASSWORD_FAILURE, answer.describe())
        answer = dcc(sensor, alarm.DCC_DISABLE, PASSWORD)
        record("When it fails: DISABLE (deprecated), right password -> SERVICES / SERVICE_REQUEST_DENIED",
               answer.error == SERVICES_SERVICE_REQUEST_DENIED, answer.describe())
        record("... and after the refusals the sensor still answers a ReadProperty", answers(sensor))

        # 2. Disable initiation: still answering.
        answer = dcc(sensor, alarm.DCC_DISABLE_INITIATION, PASSWORD)
        record("DISABLE_INITIATION with the right password -> SimpleACK", answer.acked, answer.describe())
        record("... the console shows the request", "DeviceCommunicationControl: disable-initiation" in example.output())
        record("... a ReadProperty is still answered", answers(sensor))
        record("... a Who-Is is still answered with an I-Am (cl. 16.1.2 exempts it)",
               sensor.client.who_is(sensor.port, setup.DEVICE_INSTANCE, attempts=3, timeout=1.0) is not None)

        # 3. Enable.
        answer = dcc(sensor, alarm.DCC_ENABLE, PASSWORD)
        record("ENABLE with the right password -> SimpleACK", answer.acked, answer.describe())
        record("... the console shows the request", "DeviceCommunicationControl: enable" in example.output())
        record("... and the sensor answers a ReadProperty", answers(sensor))
    finally:
        example.stop()
        if not all(wiretest.results.RESULTS):
            example.keep_log()


def without_password(args, sensor):
    example = setup.start_sensor(args)
    try:
        answer = dcc(sensor, alarm.DCC_ENABLE)
        record("Started without --dcc-password: ENABLE with no password -> SimpleACK (none required)",
               answer.acked, answer.describe())
    finally:
        example.stop()
        if not all(wiretest.results.RESULTS):
            example.keep_log()


def main():
    args = setup.parser(__doc__).parse_args()
    sensor = setup.Sensor(args)
    try:
        with_password(args, sensor)
        without_password(args, sensor)
    finally:
        sensor.close()
    return wiretest.summary()


if __name__ == "__main__":
    sys.exit(main())
