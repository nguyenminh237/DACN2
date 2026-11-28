import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import SwaggerParser from "@apidevtools/swagger-parser";
import Ajv from "ajv";
import addFormats from "ajv-formats";

const root = new URL("./", import.meta.url);
const wallet = process.argv.includes("--wallet");
const transaction = process.argv.includes("--transaction");
const transfer = process.argv.includes("--transfer");
const saving = process.argv.includes("--saving");
const report = process.argv.includes("--report");
const voice = process.argv.includes("--voice");
const voiceStub = process.argv.includes("--voice-stub");
const voiceGroq = process.argv.includes("--voice-groq");
const demo = process.argv.includes("--demo");
const phase = demo ? "t11" : voiceGroq ? "t10-groq" : voiceStub ? "t10-stub" : voice ? "t10" : report ? "t09" : saving ? "t08" : transfer ? "t07" : transaction ? "t06" : wallet ? "t05" : "t04";
const evidence = JSON.parse(readFileSync(new URL(`../../../backend_app/target/${phase}-http-examples.json`, root), "utf8"));
const api = await SwaggerParser.dereference(JSON.parse(readFileSync(new URL("openapi.json", root), "utf8")), { resolve: { external: false } });
assert.equal(evidence.contractVersion, api.info.version);
assert.equal(evidence.tokensRedacted, true);
const ajv = new Ajv({ strict: false, allErrors: true });
addFormats(ajv);
const covered = new Set();
let count = 0;
for (const sample of evidence.samples) {
  const operation = api.paths[sample.path]?.[sample.method];
  assert(operation, `No operation: ${sample.method} ${sample.path}`);
  const response = operation.responses[String(sample.status)];
  assert(response, `Undocumented status: ${operation.operationId}/${sample.status}`);
  const schema = response.content?.["application/json"]?.schema;
  if (schema) {
    const check = ajv.compile(schema);
    assert(check(sample.body), `${operation.operationId}/${sample.status}: ${ajv.errorsText(check.errors)}`);
    if (operation.operationId === "listActivities" && sample.status === 200) {
      for (const item of sample.body.items) {
        if (item.kind !== "TRANSFER") assert.equal(item.kind, item.record.type, "Activity kind must equal transaction type");
      }
    }
  } else {
    assert.equal(sample.status, 204);
    assert.equal(sample.body, null);
  }
  covered.add(operation.operationId);
  count++;
}
const required = demo ? Object.values(api.paths).flatMap(methods => Object.values(methods).filter(op => op?.operationId).map(op => op.operationId))
  : voice || voiceStub || voiceGroq ? ["parseVoice"] : report ? ["getOverview", "getMonthlyReport"]
  : saving ? ["createGoal", "listGoals", "getGoal", "updateGoal", "archiveGoal", "restoreGoal", "createGoalEntry", "listGoalEntries"]
  : transfer ? ["createTransfer", "listTransfers", "listActivities"]
  : transaction ? ["createTransaction", "listTransactions", "getTransaction", "updateTransaction", "deleteTransaction"]
  : wallet ? ["createWallet", "listWallets", "getWallet", "updateWallet", "closeWallet", "listCategories"]
  : ["register", "login", "refresh", "logout", "getMe"];
for (const name of required) assert(covered.has(name), `Missing runtime evidence: ${name}`);
console.log(`PASS: ${count} sanitized real HTTP responses match frozen ${api.info.version}; all ${required.length} ${phase.toUpperCase()} operations covered.`);
console.log("Tokens are redacted; execute mvnw.cmd verify first. This validates recorded response shapes, not every possible response or mobile integration.");
