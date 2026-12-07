"""Capture classic CAN on Windows through an installed J2534-1 04.04 DLL."""

import argparse
import ctypes
from contextlib import ExitStack
import os
from pathlib import Path
import sys
import time

CAN = 5
CAN_29BIT_ID = 0x100
CAN_ID_BOTH = 0x800
PASS_FILTER = 1
READ_IDLE = {0x09, 0x10}  # ERR_TIMEOUT, ERR_BUFFER_EMPTY
NON_FRAME_STATUS = 0x01 | 0x02 | 0x08  # TX echo, start indication, TX indication
ULONG = ctypes.c_uint32


class Message(ctypes.Structure):
    _fields_ = [
        ("protocol", ULONG),
        ("rx_status", ULONG),
        ("tx_flags", ULONG),
        ("timestamp", ULONG),
        ("size", ULONG),
        ("extra_index", ULONG),
        ("data", ctypes.c_ubyte * 4128),
    ]


def bind_driver(path):
    driver = ctypes.WinDLL(str(path))
    message_pointer = ctypes.POINTER(Message)
    ulong_pointer = ctypes.POINTER(ULONG)
    signatures = {
        "Open": (ctypes.c_char_p, ulong_pointer),
        "Close": (ULONG,),
        "Connect": (ULONG, ULONG, ULONG, ULONG, ulong_pointer),
        "Disconnect": (ULONG,),
        "StartMsgFilter": (ULONG, ULONG, message_pointer, message_pointer,
                           message_pointer, ulong_pointer),
        "StopMsgFilter": (ULONG, ULONG),
        "ReadMsgs": (ULONG, message_pointer, ulong_pointer, ULONG),
    }
    for name, arguments in signatures.items():
        function = getattr(driver, "PassThru" + name)
        function.argtypes = arguments
        function.restype = ctypes.c_int32
    return driver


def check(status, operation):
    if status:
        raise RuntimeError(f"{operation} failed (J2534 status 0x{status & 0xffffffff:02X})")


def decode_frame(message):
    if message.protocol != CAN or message.rx_status & NON_FRAME_STATUS:
        return None
    if not 4 <= message.size <= 12:
        return None
    extended = bool(message.rx_status & CAN_29BIT_ID)
    identifier = int.from_bytes(message.data[:4], "big")
    if identifier > (0x1FFFFFFF if extended else 0x7FF):
        return None
    return identifier, extended, bytes(message.data[4:message.size])


class CaptureClock:
    def __init__(self):
        self.epoch_us = time.time_ns() // 1000
        self.previous = None
        self.elapsed_us = 0

    def format(self, timestamp, frame):
        if self.previous is not None:
            delta = (timestamp - self.previous) & 0xFFFFFFFF
            if delta < 0x80000000:
                self.elapsed_us += delta
                self.previous = timestamp
        else:
            self.previous = timestamp
        seconds, micros = divmod(self.epoch_us + self.elapsed_us, 1_000_000)
        identifier, extended, payload = frame
        width = 8 if extended else 3
        return f"({seconds}.{micros:06d}) can0 {identifier:0{width}X}#{payload.hex().upper()}\n"


def capture(driver, options, output, cleanup):
    device, channel = ULONG(), ULONG()
    name = options.com_port.encode("ascii") if options.com_port else None
    check(driver.PassThruOpen(name, ctypes.byref(device)), "PassThruOpen")
    cleanup.callback(lambda: driver.PassThruClose(device))
    flags = {"standard": 0, "extended": CAN_29BIT_ID, "both": CAN_ID_BOTH}[options.ids]
    check(driver.PassThruConnect(device, CAN, flags, options.bitrate,
                                 ctypes.byref(channel)), "PassThruConnect")
    cleanup.callback(lambda: driver.PassThruDisconnect(channel))

    filter_modes = [0, CAN_29BIT_ID] if options.ids == "both" else [flags]
    for mode in filter_modes:
        mask = Message(protocol=CAN, tx_flags=mode, size=4)
        pattern = Message(protocol=CAN, tx_flags=mode, size=4)
        filter_id = ULONG()
        check(driver.PassThruStartMsgFilter(channel, PASS_FILTER, ctypes.byref(mask),
                                           ctypes.byref(pattern), None,
                                           ctypes.byref(filter_id)), "PassThruStartMsgFilter")
        cleanup.callback(driver.PassThruStopMsgFilter, channel, filter_id)

    clock = CaptureClock()
    deadline = time.monotonic() + options.seconds
    messages = (Message * 32)()
    frames = 0
    try:
        while time.monotonic() < deadline:
            count = ULONG(len(messages))
            status = driver.PassThruReadMsgs(channel, messages, ctypes.byref(count), 100)
            if status not in READ_IDLE:
                check(status, "PassThruReadMsgs")
            if count.value > len(messages):
                raise RuntimeError("J2534 driver returned an invalid message count")
            for index in range(count.value):
                message = messages[index]
                frame = decode_frame(message)
                if frame is not None:
                    output.write(clock.format(message.timestamp, frame))
                    frames += 1
            if status in READ_IDLE and not count.value:
                time.sleep(0.01)
    except KeyboardInterrupt:
        pass
    return frames


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dll", type=Path, required=True, help="Installed vendor PassThru DLL")
    parser.add_argument("--bitrate", type=int, required=True, help="Bench CAN bitrate in bit/s")
    parser.add_argument("--seconds", type=int, default=30, help="Capture duration (1–1800 seconds)")
    parser.add_argument("--ids", choices=("standard", "extended", "both"), default="standard")
    parser.add_argument("--com-port", help="Optional COM override for the OBDLink wrapper")
    parser.add_argument("--output", type=Path, required=True, help="New candump .log file")
    options = parser.parse_args()
    if sys.platform != "win32":
        parser.error("live capture requires Windows and an installed J2534 driver")
    if not (1 <= options.seconds <= 1800 and 1 <= options.bitrate <= 1_000_000):
        parser.error("specify a duration of 1–1800 seconds and a valid classic CAN bitrate")
    if options.output.suffix.lower() != ".log":
        parser.error("--output must end in .log")

    try:
        dll = options.dll.resolve(strict=True)
        if not dll.is_file() or dll.suffix.lower() != ".dll":
            parser.error("--dll must identify a vendor DLL file")
        with os.add_dll_directory(str(dll.parent)):
            driver = bind_driver(dll)
            with options.output.open("x", encoding="ascii", newline="\n") as output:
                with ExitStack() as cleanup:
                    frames = capture(driver, options, output, cleanup)
    except (OSError, RuntimeError, AttributeError, UnicodeError) as error:
        print(f"CAN capture failed: {error}", file=sys.stderr)
        return 1

    print(f"Captured {frames} frames to {options.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
