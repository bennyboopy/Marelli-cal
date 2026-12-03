# MarelliCal 8GM v0.5.0 Release Notes

v0.5.0 is an MM8GMC usability release. It makes the verified HW550 / 55236518 workflow explicit in the editor instead of relying on small checksum indicators or inherited ZedSuite controls whose semantics are not MM8GMC-specific.

### User-facing changes

- New **8GMC Tools** panel.
- Labeled checksum Verify and Correct actions.
- One-step checksum-verified **Export Flash BIN**.
- Direct Compare to Ori.
- Dedicated exact-record **DTC Mask Manager**.
- Rear O2 + Catalyst shortcut.
- In-app workflow help.
- Compact equivalents when the sidebar is collapsed.

### Integrity correction

The MM8GMC checksum frontend previously treated `correctMM8GMCChecksum()` as though a valid image had been modified because the function always returned `fixed=1`. v0.5.0 now returns `fixed=0` for an already-valid image and `fixed=1` only after actual integrity-byte correction.

### Local MM8GMC access

The verified MM8GMC/REV14 workflow no longer depends on the inherited upstream mappack-account unlock state for map browsing/editing/version/export operations.

### Deferred

Effect Tuner remains visibly reserved but disabled until its backend is ported into the native map/version model. Physical MPPS V18 transport also remains disabled pending device-protocol validation.
