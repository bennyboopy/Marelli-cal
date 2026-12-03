# npm ETARGET hotfix

The previous MarelliCal 8GM source requested `react-plotly.js ^2.6.3`.
That release does not exist. The upstream ZedSuite lockfile correctly pins
`react-plotly.js 2.6.0`, with the root dependency range `^2.6.0`.

This hotfix:
- changes package.json back to `react-plotly.js ^2.6.0`;
- verifies every direct package.json dependency range matches package-lock.json;
- adds `scripts/verify-npm-lock.js`;
- runs that verifier before npm ci in Windows bootstrap/build scripts;
- makes the Windows artifact version come from package.json rather than a stale hard-coded string.

No REV14, detector, Flash Manager, or MPPS discovery logic is changed.
