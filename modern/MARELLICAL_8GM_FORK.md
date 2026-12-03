# MarelliCal 8GM fork notice

MarelliCal 8GM is a modified GPL-3.0 work based on ZedSuite by LeZed97/ZedPerf.
The modifications in this branch began 2026-09-23 and focus on Magneti Marelli
8GM ECU support.

Upstream repository: https://github.com/LeZed97/ZedSuite
Pinned base for this branch: v1.2.4 / 8c2fa7de9664f7d0c6a68cf33708bde958579b8f

This fork does not use the ZedSuite trademark, logo, mascot or official product
identifier as its distributed product identity.

## Step 2 detector milestone

Version 0.2.0 adds the native Rust `MM8GMC` ECU type, strict HW550/55236518
identification, SmartDetector routing, and the 46-object REV14 built-in map set.
Frontend enablement remains a separate Step 3 change.
