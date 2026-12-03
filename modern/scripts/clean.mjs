import { rmSync } from "node:fs";
for (const path of [".next", "out", "node_modules/.cache", "src-tauri/target"]) {
  rmSync(path, { recursive: true, force: true });
  console.log(`removed ${path}`);
}
