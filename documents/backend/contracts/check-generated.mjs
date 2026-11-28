import { readFile, mkdtemp, rm } from "node:fs/promises";
import { spawnSync } from "node:child_process";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import assert from "node:assert/strict";

const root = fileURLToPath(new URL("./", import.meta.url));
const temp = await mkdtemp(join(tmpdir(), "dacn2-types-"));
try {
  const result = spawnSync(process.execPath, [join(root, "node_modules/openapi-typescript/bin/cli.js"),
    join(root, "openapi.json"), "-o", join(temp, "generated.ts")], { cwd: root, encoding: "utf8" });
  assert.equal(result.status, 0, result.stderr || result.stdout);
  const normalize = (text) => text.replaceAll("\r\n", "\n");
  assert.equal(normalize(await readFile(join(root, "openapi.generated.ts"), "utf8")),
    normalize(await readFile(join(temp, "generated.ts"), "utf8")),
    "Generated types are stale. Run npm.cmd run generate and review the change.");
  console.log("PASS: committed TypeScript matches OpenAPI generation exactly.");
} finally {
  await rm(temp, { recursive: true, force: true });
}
