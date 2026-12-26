# SPDX-License-Identifier: CC0-1.0
# Public-domain example code (CC0) - see ../LICENSE.

# cas_example_helper.py
# =============================================================================
# Shared plumbing for the Python BACnet examples: the command line, the version
# banner, the interactive keys and the message for a missing CAS BACnet Stack.
# None of it is BACnet - the UDP socket, the callbacks and the I-Am that this
# module carried up to version 1.2.0 are inside the cas-bacnet-stack package now.
# =============================================================================

import os
import sys

COMMON_VERSION = "2.0.0"


def print_version(app_name, app_version):
    """Print the example's, the stack's and this helper's version - so a bug
    report always says which builds were running."""
    print(f"{app_name} v{app_version}")
    try:
        import cas_bacnet_stack
        print(f"CAS BACnet Stack version: {cas_bacnet_stack.__version__}")
    except ImportError:
        print("CAS BACnet Stack version: (not installed)")
    print(f"Common helper (common/) version: {COMMON_VERSION}")


def print_missing_stack_library():
    """The series' message for a run without the CAS BACnet Stack, to stderr.
    The caller then exits with code 1."""
    print(f"""ERROR: This example cannot run without the CAS BACnet Stack library.

  Missing package: cas-bacnet-stack
  Looked in:       {sys.prefix}

The CAS BACnet Stack is a commercially licensed (paid) library from Chipkin.
It is not included in this repository, so the example cannot start without it.

  - To license the CAS BACnet Stack: https://store.chipkin.com/contact-us
  - Licensed customers: install the package file (.whl) that Chipkin sent you
    (see README.md), with this Python:
        python -m pip install cas_bacnet_stack-<version>-<platform>.whl""", file=sys.stderr)


def print_interactive_commands():
    """Just the interactive key list, with no version banner - so the two
    callers that already printed one (print_help for the 'h' key, and the
    --help handler) do not print it twice."""
    print("Commands:")
    print("  h     - show this help (version + commands)")
    print("  q     - quit")
    print("  up    - increase Analog Input 1 by 1.1")
    print("  down  - decrease Analog Input 1 by 1.1")


def print_help(app_name, app_version):
    print_version(app_name, app_version)
    print_interactive_commands()


def handle_help_and_version_args(argv, app_name, app_version, show_device_name_cli_option=False):
    """--help / -h / /? print the version banner, the options and the keys;
    --version prints the version banner. Returns True if one was handled (the
    caller exits), False otherwise. show_device_name_cli_option lists
    --deviceName, for an example that reads it (parse_device_name_arg(); added
    in 1.2.0 - the default, False, prints exactly what 1.1.0 printed)."""
    for argument in argv[1:]:
        if argument in ("--help", "-h", "/?"):
            print_version(app_name, app_version)
            print()
            print("Usage: python main.py [options]")
            print()
            print("Options:")
            print("  --help, -h        Show this help and exit.")
            print("  --version         Show version information and exit.")
            print("  --deviceID <n>    BACnet device instance (0..4194302). Each example in")
            print("                    this series has its own default so several can run on")
            print("                    one subnet at once.")
            if show_device_name_cli_option:
                print("  --deviceName <text>")
                print(f"                    The Device object's Object_Name (1..{MAX_DEVICE_NAME_LENGTH} bytes, no")
                print("                    control characters). It must be unique across the BACnet")
                print("                    internetwork, so give every unit its own. Default: this")
                print("                    example's own name.")
            print("  --port <n>        BACnet/IP UDP port (1..65535). Default 47808 (0xBAC0).")
            print("                    Use a non-default port to avoid clashing with another")
            print("                    BACnet device already on 47808 on this host.")
            print("  --address <ip>    The IPv4 address of this computer to use. Needed when it has")
            print("                    several networks; 127.0.0.1 keeps all traffic on this")
            print("                    computer. Default: the address of the default route.")
            print("  --dcc-password <text>")
            print("                    The password (1..20 characters) that a management station")
            print("                    must send to silence or restart this device. It crosses the")
            print("                    network in plaintext: a guard against accidents, not security.")
            print()
            print_interactive_commands()  # version banner already printed above
            return True
        if argument == "--version":
            print_version(app_name, app_version)
            return True
    return False


def _parse_whole_number(text):
    """The value of `text` if the WHOLE token is a non-negative decimal
    integer, else None. int() alone would accept " 12", "+12" and "1_2"; the
    C++ edition's strtol + end-pointer check accepts none of them, and a typo
    must be rejected rather than silently obeyed as a different number."""
    if not text or not text.isdigit() or not text.isascii():
        return None
    return int(text)


def parse_text_arg(argv, name, default):
    """The text after the option `name` (--address, --dcc-password), or the default."""
    for i in range(1, len(argv) - 1):
        if argv[i] == name:
            return argv[i + 1]
    return default


def parse_port_arg(argv, default_port):
    """--port <n>: 1..65535. An invalid value prints a warning and the default
    is used (the C++ edition's ParsePortArg)."""
    for i in range(1, len(argv) - 1):
        if argv[i] == "--port":
            port = _parse_whole_number(argv[i + 1])
            if port is not None and 0 < port <= 65535:
                return port
            print(f'Warning: ignoring invalid --port "{argv[i + 1]}" (want 1..65535); using {default_port}.')
    return default_port


def parse_device_id_arg(argv, default_device_id):
    """--deviceID <n>: 0..4194302 (4194303 is the "unconfigured" wildcard and
    is not a usable instance). An invalid value prints a warning and the
    default is used (the C++ edition's ParseDeviceIdArg)."""
    for i in range(1, len(argv) - 1):
        if argv[i] == "--deviceID":
            device_id = _parse_whole_number(argv[i + 1])
            if device_id is not None and device_id < 4194303:
                return device_id
            print(f'Warning: ignoring invalid --deviceID "{argv[i + 1]}" (want 0..4194302); '
                  f"using {default_device_id}.")
    return default_device_id


# The longest Device Object_Name --deviceName accepts, in UTF-8 bytes.
MAX_DEVICE_NAME_LENGTH = 255


def parse_device_name_arg(argv, default_device_name):
    """--deviceName <text>: the Device object's Object_Name. Object_Name must be
    unique across the BACnet internetwork (cl. 12.1.1.4, 12.11), so two units
    that share a compile-time name are non-conformant the moment both are
    installed; this makes it per-unit configurable at start-up, the way
    --deviceID makes the instance configurable. Valid = 1..MAX_DEVICE_NAME_LENGTH
    bytes of UTF-8 and no control characters (a name must be printable);
    anything else prints a warning and the default is used. The same rules as
    the C++ edition's ParseDeviceNameArg()."""
    for i in range(1, len(argv) - 1):
        if argv[i] != "--deviceName":
            continue
        name = argv[i + 1]
        try:
            length = len(name.encode("utf-8"))
        except UnicodeEncodeError:  # an undecodable command-line byte (a lone surrogate)
            length = 0
        printable = 0 < length <= MAX_DEVICE_NAME_LENGTH and not any(
            ord(character) < 0x20 or ord(character) == 0x7F for character in name)
        if printable:
            return name
        print(f"Warning: ignoring invalid --deviceName (want 1..{MAX_DEVICE_NAME_LENGTH} bytes, "
              f'no control characters); using "{default_device_name}".')
    return default_device_name


# -----------------------------------------------------------------------------
# Interactive keys
#
# poll_key() returns the key pressed since the last call, or KeyCommand.NONE -
# it never blocks, so the main loop keeps running:
#
#   - Windows console: msvcrt.kbhit() / getch() (the C++ edition's
#     _kbhit() / _getch()).
#   - POSIX: stdin is made non-blocking and, when it is a terminal, put into
#     cbreak mode (no line buffering, no echo); each call read()s what is
#     waiting (the C++ edition's EnableRawInput() + read()). A pipe works the
#     same way, which is how a test harness writes 'q' to stop the example.
#   - Windows, stdin redirected (a pipe): a pipe has no non-blocking "is a key
#     waiting" check there, so a daemon thread reads it and queues 'q' / 'h'
#     for poll_key(). The thread touches nothing but that queue - never the
#     stack, never the socket. (The C++ edition does not read a redirected
#     stdin on Windows at all; this lets the Wire Tests' harness stop the
#     example with 'q' on every platform.)
# -----------------------------------------------------------------------------

class KeyCommand:
    NONE = "none"
    HELP = "help"         # 'h' - show version + commands
    QUIT = "quit"         # 'q' - exit
    ARROW_UP = "up"       # up arrow
    ARROW_DOWN = "down"   # down arrow


_LETTER_KEYS = {"h": KeyCommand.HELP, "q": KeyCommand.QUIT}
_input_configured = False
_restore_actions = []
_piped_keys = None


def _configure_input():
    global _input_configured, _piped_keys
    _input_configured = True
    if sys.stdin is None:
        return
    if os.name == "nt":
        if not sys.stdin.isatty():
            import queue
            import threading
            _piped_keys = queue.SimpleQueue()
            descriptor = sys.stdin.fileno()

            # os.read() on the raw descriptor, not sys.stdin.buffer: the
            # buffered reader holds a lock while it waits, and a daemon thread
            # still holding it when the interpreter exits is a fatal error.
            def read_piped_keys():
                try:
                    while True:
                        character = os.read(descriptor, 1)
                        if not character:
                            return  # end of input
                        key = _LETTER_KEYS.get(character.decode("ascii", "replace").lower())
                        if key is not None:
                            _piped_keys.put(key)
                except (OSError, ValueError):
                    return

            threading.Thread(target=read_piped_keys, daemon=True).start()
        return

    # POSIX. Non-blocking FIRST and unconditionally (a pipe with no data yet
    # must never block the main loop), then cbreak mode only for a terminal.
    import fcntl
    import termios
    import tty
    descriptor = sys.stdin.fileno()
    flags = fcntl.fcntl(descriptor, fcntl.F_GETFL)
    fcntl.fcntl(descriptor, fcntl.F_SETFL, flags | os.O_NONBLOCK)
    _restore_actions.append(lambda: fcntl.fcntl(descriptor, fcntl.F_SETFL, flags))
    if os.isatty(descriptor):
        original = termios.tcgetattr(descriptor)
        tty.setcbreak(descriptor)
        _restore_actions.append(lambda: termios.tcsetattr(descriptor, termios.TCSADRAIN, original))


def poll_key():
    """The key pressed since the last call, or KeyCommand.NONE. Never blocks."""
    if not _input_configured:
        _configure_input()
    if sys.stdin is None:
        return KeyCommand.NONE
    if os.name == "nt":
        if _piped_keys is not None:
            return KeyCommand.NONE if _piped_keys.empty() else _piped_keys.get()
        import msvcrt
        if not msvcrt.kbhit():
            return KeyCommand.NONE
        character = msvcrt.getch()
        if character in (b"\x00", b"\xe0"):  # arrow / function key prefix
            second = msvcrt.getch()
            if second == b"H":
                return KeyCommand.ARROW_UP
            if second == b"P":
                return KeyCommand.ARROW_DOWN
            return KeyCommand.NONE
        return _LETTER_KEYS.get(character.decode("ascii", "replace").lower(), KeyCommand.NONE)

    try:
        typed = os.read(sys.stdin.fileno(), 3)
    except (BlockingIOError, InterruptedError):
        return KeyCommand.NONE
    except OSError:
        return KeyCommand.NONE
    if not typed:
        return KeyCommand.NONE  # end of input
    if len(typed) >= 3 and typed[0] == 27 and typed[1] == ord("["):  # ESC [ A/B = arrow keys
        return {ord("A"): KeyCommand.ARROW_UP, ord("B"): KeyCommand.ARROW_DOWN}.get(typed[2], KeyCommand.NONE)
    return _LETTER_KEYS.get(chr(typed[0]).lower(), KeyCommand.NONE)


def restore_input():
    """Put the terminal back the way it was (POSIX); nothing to do on Windows.
    Call once before the program exits."""
    while _restore_actions:
        try:
            _restore_actions.pop()()
        except (OSError, ValueError):
            pass
