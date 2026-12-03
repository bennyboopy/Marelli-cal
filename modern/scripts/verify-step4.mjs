import fs from "node:fs";
import path from "node:path";
const root = process.cwd();
const pkg = JSON.parse(fs.readFileSync(path.join(root,"package.json"),"utf8"));
const lock = JSON.parse(fs.readFileSync(path.join(root,"package-lock.json"),"utf8"));
const tauri = JSON.parse(fs.readFileSync(path.join(root,"src-tauri","tauri.conf.json"),"utf8"));
const cargo = fs.readFileSync(path.join(root,"src-tauri","Cargo.toml"),"utf8");
const required = [
  "scripts/doctor-windows.ps1","scripts/bootstrap-windows.ps1","scripts/dev-windows.ps1","scripts/build-windows.ps1",
  "scripts/bootstrap-unix.sh","scripts/build-unix.sh","scripts/test-windows.ps1","scripts/probe-mm8gmc-windows.ps1","DOCTOR_WINDOWS.bat","BOOTSTRAP_WINDOWS.bat","RUN_DEV_WINDOWS.bat","BUILD_WINDOWS.bat","TEST_WINDOWS.bat","PROBE_MM8GMC_WINDOWS.bat",
  ".nvmrc","rust-toolchain.toml","BUILDING.md"
];
const failures=[];
if(lock.version!==pkg.version || lock.packages?.[""]?.version!==pkg.version) failures.push("package-lock version mismatch");
if(tauri.version!==pkg.version) failures.push(`tauri version ${tauri.version} != package ${pkg.version}`);
const cargoVersion = cargo.match(/name = "zedsuite"[\s\S]*?version = "([^"]+)"/)?.[1];
if(cargoVersion!==pkg.version) failures.push(`Cargo.toml root version ${cargoVersion} != package ${pkg.version}`);
for(const f of required) if(!fs.existsSync(path.join(root,f))) failures.push(`missing ${f}`);
if(pkg.scripts.clean?.includes("rm -rf")) failures.push("clean script is not cross-platform");
if(failures.length){ console.error("STEP4 VERIFY FAIL"); for(const f of failures) console.error(` - ${f}`); process.exit(1); }
console.log("STEP4 VERIFY PASS");
console.log(`MarelliCal 8GM ${pkg.version}`);
console.log("Windows doctor/bootstrap/dev/release scripts present");
console.log("Unix bootstrap/build helpers present");
