// Share the Python checkpoint format and rendering implementation across entry points.
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
const root = fileURLToPath(new URL("../", import.meta.url));
const child = spawnSync(process.env.PYTHON || "python3", ["-m", "python.render_review", ...process.argv.slice(2)], { cwd: root, stdio: "inherit" });
if (child.error) throw child.error;
process.exitCode = child.status ?? 1;
