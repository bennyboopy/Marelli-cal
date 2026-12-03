import fs from 'node:fs';
import path from 'node:path';
import process from 'node:process';

const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const read = p => fs.readFileSync(path.join(root, p), 'utf8');
const pkg = JSON.parse(read('package.json'));
const tauri = JSON.parse(read('src-tauri/tauri.conf.json'));
const cargo = read('src-tauri/Cargo.toml');
const lib = read('src-tauri/src/lib.rs');
const flash = read('src-tauri/src/flash/mod.rs');
const checksum = read('src-tauri/src/flash/mm8gmc_checksum.rs');
const modal = read('src/components/flash-manager-modal.tsx');
const toolbar = read('src/components/editor-toolbar.tsx');
const editor = read('src/app/editor/page.tsx');

const checks = [];
function check(name, ok, detail='') { checks.push({name, ok, detail}); if (!ok) process.exitCode = 1; }
check('package/tauri version match', pkg.version === tauri.version, `${pkg.version} / ${tauri.version}`);
check('cargo version matches package', cargo.includes(`version = \"${pkg.version}\"`), pkg.version);
check('flash module registered', lib.includes('pub mod flash;') && lib.includes('.manage(flash::FlashManagerState::default())'));
for (const cmd of ['flash_manager_capabilities','flash_simulator_connect','flash_read_micro','flash_get_original_backup','flash_preflight_write','flash_simulate_write','flash_get_log','flash_real_mpps_v18_connect']) {
  check(`command ${cmd}`, lib.includes(`flash::${cmd}`));
}
check('physical MPPS remains disabled', flash.includes('real_mpps_v18_usb_transport: false') && flash.includes('No physical ECU write can occur'));
check('write requires backup', flash.includes('Original Micro backup captured in this session') && flash.includes('perform Read Micro before write'));
check('voltage guard', flash.includes('MIN_WRITE_VOLTAGE') && flash.includes('12.2'));
check('readback verify', flash.includes('Byte-for-byte read-back verification passed') && flash.includes('readback_verified'));
check('checksum field', checksum.includes('0x001F_0016') && checksum.includes('0x01FE'));
check('frontend modal', modal.includes('MPPS V18 Flash Manager') && modal.includes('Simulate Write Micro'));
check('toolbar button', toolbar.includes('MPPS V18 Flash Manager') && toolbar.includes('onFlashClick'));
check('editor wiring', editor.includes('<FlashManagerModal') && editor.includes('setIsFlashManagerOpen(true)'));
check('MM8GMC checksum frontend route', read('src/lib/ecu/bosch/checksums/index.ts').includes('correctMM8GMCChecksum'));
check('MPPS Windows diagnostics helper', fs.existsSync(path.join(root, 'MPPS_DIAG_WINDOWS.bat')) && fs.existsSync(path.join(root, 'scripts/mpps-diagnostics-windows.ps1')));
check('MPPS discovery helper', fs.existsSync(path.join(root, 'MPPS_DISCOVERY_WINDOWS.bat')) && fs.existsSync(path.join(root, 'scripts/mpps-discovery-windows.ps1')));
check('MPPS package analysis', fs.existsSync(path.join(root, 'MPPS_V18_PACKAGE_ANALYSIS_18.12.3.8.md')));

for (const c of checks) console.log(`${c.ok ? 'PASS' : 'FAIL'}  ${c.name}${c.detail ? ` — ${c.detail}` : ''}`);
if (process.exitCode) process.exit(process.exitCode);
