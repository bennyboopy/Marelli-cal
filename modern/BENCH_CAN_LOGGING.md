# Bench CAN logging on Windows

The bench logger uses an installed J2534-1 04.04 driver to receive classic CAN
frames and write a candump log for CANExplorer. It runs independently of the
Modern GUI and installer. Use a Windows Python 3 interpreter with the same
bitness as the DLL.

From the `modern` directory in PowerShell:

```powershell
py -3 scripts/bench_can_log.py --dll "C:\OBDLinkJ2534\obdstn64.dll" --com-port COM5 --bitrate 500000 --seconds 30 --output bench.log
```

Replace the DLL path, COM port and bitrate with the values for your setup. With
Mini-VCI, use its installed vendor DLL and omit the OBDLink-specific COM override.
Use matching 32-bit Python if the driver DLL is 32-bit. The logger defaults to
11-bit identifiers. Use `--ids extended` for 29-bit frames, or `--ids both` if
the driver supports mixed identifiers.

Start with a bench bus producing known traffic. Compare the received IDs,
payloads and timing with a reference trace. Open the resulting `.log` in
CANExplorer. Ctrl+C stops the capture early. Each capture needs a fresh output
filename. A driver failure can leave an empty or partial log.

The logger opens a raw CAN channel and receive filters. It makes no frame
transmit calls. Whether the adapter acknowledges frames or supports hardware
silent mode depends on its firmware and driver. Verify electrical listen-only
behavior separately if required. The OBDLink J2534 wrapper documents hardware
testing on the EX. SX and Mini-VCI capture still need bench verification.

- [OBDLink J2534 driver](https://github.com/jonepet/obdlink-j2534)
- [CANExplorer recording and replay](https://akj7.github.io/CANExplorer/user-guide/recording-and-replay/)
