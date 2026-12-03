const fs = require('fs');
const path = require('path');
const root = path.resolve(__dirname, '..');
const pkg = JSON.parse(fs.readFileSync(path.join(root, 'package.json'), 'utf8'));
const lock = JSON.parse(fs.readFileSync(path.join(root, 'package-lock.json'), 'utf8'));
const lockRoot = (lock.packages && lock.packages['']) || {};
let bad = [];
for (const section of ['dependencies','devDependencies','optionalDependencies']) {
  const a = pkg[section] || {};
  const b = lockRoot[section] || {};
  for (const name of new Set([...Object.keys(a), ...Object.keys(b)])) {
    if (a[name] !== b[name]) bad.push({section,name,package_json:a[name],package_lock:b[name]});
  }
}
if (bad.length) {
  console.error('package.json and package-lock.json are inconsistent:');
  for (const x of bad) console.error(`  ${x.section}.${x.name}: package.json=${x.package_json} lock=${x.package_lock}`);
  process.exit(2);
}
console.log('npm manifest/lock direct-dependency check: PASS');
