import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import SwaggerParser from "@apidevtools/swagger-parser";
import Ajv from "ajv";
import addFormats from "ajv-formats";

const root = new URL("./", import.meta.url);
const spec = JSON.parse(readFileSync(new URL("openapi.json", root), "utf8"));
function withoutImplementationNotes(value) {
  if (Array.isArray(value)) return value.map(withoutImplementationNotes);
  if (value && typeof value === "object") return Object.fromEntries(Object.entries(value)
    .filter(([key]) => !["description", "x-implementation-status"].includes(key))
    .map(([key, entry]) => [key, withoutImplementationNotes(entry)]));
  return value;
}
// The additive restore release must preserve every previously handed-off operation and schema.
if (spec.info.version === "1.1.0") {
  const old = JSON.parse(readFileSync(new URL("releases/openapi-1.0.0.json", root), "utf8"));
  for (const [path, methods] of Object.entries(old.paths)) {
    for (const [method, operation] of Object.entries(methods)) assert.deepEqual(withoutImplementationNotes(spec.paths[path]?.[method]), withoutImplementationNotes(operation), `Changed v1.0.0 operation: ${method} ${path}`);
  }
  assert.deepEqual(withoutImplementationNotes(spec.components), withoutImplementationNotes(old.components), "Existing schemas/security/parameters changed");
  assert.deepEqual(spec.security, old.security);
}
await SwaggerParser.validate(structuredClone(spec), {
  resolve: { external: false },
  dereference: { circular: false },
});
assert.equal(spec.openapi, "3.0.3");
const releases = { "1.0.0-rc.1": "review-candidate", "1.0.0": "frozen", "1.1.0": "frozen" };
assert(Object.hasOwn(releases, spec.info.version), "Unknown version; review release metadata.");
assert.equal(spec["x-release-status"], releases[spec.info.version]);
if (spec["x-release-status"] === "frozen") {
  assert.equal(typeof spec["x-freeze-approval"], "string", "Frozen spec must record explicit user approval.");
  assert(spec["x-freeze-approval"].trim().length > 0, "Missing approval record.");
}

// OpenAPI 3.0 nullable is supported by Ajv. No boolean exclusiveMinimum/Maximum
// or other draft-04-only keywords are used by this contract.
const ajv = new Ajv({ strict: false, allErrors: true, validateFormats: true });
addFormats(ajv);
ajv.addFormat("binary", { type: "string", validate: () => true });
ajv.addFormat("password", { type: "string", validate: () => true });
const validators = new Map();
function validator(schema) {
  const key = JSON.stringify(schema);
  if (!validators.has(key)) {
    validators.set(key, ajv.compile({ $id: `urn:dacn2:check:${validators.size}`, ...expand(schema) }));
  }
  return validators.get(key);
}
// Resolve local references to the shared schema container without rewriting
// nullable/oneOf into weaker schemas. External references are forbidden.
function expand(value) {
  if (Array.isArray(value)) return value.map(expand);
  if (value && typeof value === "object") {
    if (value.$ref) {
      assert(value.$ref.startsWith("#/"), `External ref: ${value.$ref}`);
      return { ...value, $ref: `urn:dacn2:contract${value.$ref}` };
    }
    return Object.fromEntries(Object.entries(value).map(([k, v]) => [k, expand(v)]));
  }
  return value;
}
// Make references *within* the shared container absolute as well.
ajv.addSchema({ $id: "urn:dacn2:contract", components: expand(spec.components) });
function resolve(value) {
  if (!value?.$ref) return value;
  assert(value.$ref.startsWith("#/"));
  return value.$ref.slice(2).split("/").reduce((node, key) => node[key], spec);
}
let examples = 0;
function valid(schema, data, label) {
  const check = validator(schema);
  assert(check(data), `${label}: ${ajv.errorsText(check.errors)}`);
  examples++;
}
const schemaRef = (name) => ({ $ref: `#/components/schemas/${name}` });
for (const [name, schema] of Object.entries(spec.components.schemas)) {
  assert(Object.hasOwn(schema, "example"), `Missing schema example: ${name}`);
  valid(schemaRef(name), schema.example, name);
}
const catalog = readFileSync(new URL("../API_CONTRACT.md", root), "utf8");
const expected = [...catalog.matchAll(/^\| \w+ \| (GET|POST|PATCH|DELETE) (\/[^ |?]+)(?:\?[^ |]*)? \|/gm)]
  .map((m) => `${m[1].toLowerCase()} /api/v1${m[2]}`);
assert.equal(expected.length, 30, "Endpoint table unexpectedly changed; review catalog parsing/count.");
const seen = new Set();
const operationIds = new Set();
const publicPaths = new Set(["/api/v1/auth/register", "/api/v1/auth/login", "/api/v1/auth/refresh", "/actuator/health"]);
const idempotentPaths = new Set(["/api/v1/wallets", "/api/v1/transactions", "/api/v1/transfers", "/api/v1/goals", "/api/v1/goals/{id}/entries"]);
for (const [path, methods] of Object.entries(spec.paths)) {
  for (const [method, operation] of Object.entries(methods)) {
    const label = `${method} ${path}`;
    seen.add(label);
    assert(!operationIds.has(operation.operationId), `Duplicate operationId: ${label}`);
    operationIds.add(operation.operationId);
    assert.deepEqual(operation.security ?? spec.security,
      publicPaths.has(path) ? [] : [{ bearerAuth: [] }], `Wrong security: ${label}`);
    const parameters = (operation.parameters ?? []).map(resolve);
    for (const match of path.matchAll(/\{([^}]+)\}/g)) {
      assert(parameters.some((p) => p.in === "path" && p.name === match[1] && p.required), `Missing path param: ${label}`);
    }
    if (method === "post" && idempotentPaths.has(path)) {
      assert(parameters.some((p) => p.name === "Idempotency-Key" && p.required), `Missing idempotency: ${label}`);
    }
    for (const p of parameters) valid(p.schema, p.example, `${label} param ${p.name}`);
    const body = resolve(operation.requestBody);
    if (body) {
      assert(body.required, `Request body must be required: ${label}`);
      for (const media of Object.values(body.content)) {
        assert(Object.hasOwn(media, "example"), `Missing request example: ${label}`);
        valid(media.schema, media.example, `${label} request`);
      }
    }
    for (const [status, rawResponse] of Object.entries(operation.responses)) {
      const response = resolve(rawResponse);
      assert(response.headers?.["X-Trace-Id"], `Missing trace header: ${label}/${status}`);
      if (status === "204") assert(!response.content, `204 must have no content: ${label}`);
      if (status === "429") assert(response.headers?.["Retry-After"], `Missing retry hint: ${label}`);
      for (const media of Object.values(response.content ?? {})) {
        if (Object.hasOwn(media, "example")) valid(media.schema, media.example, `${label}/${status}`);
        for (const [key, entry] of Object.entries(media.examples ?? {})) valid(media.schema, resolve(entry).value, `${label}/${status}/${key}`);
      }
    }
  }
}
assert.deepEqual([...seen].sort(), [...expected, "get /actuator/health"].sort(), "OpenAPI paths differ from endpoint catalog");

const fixtures = JSON.parse(readFileSync(new URL("examples.json", root), "utf8"));
assert.equal(fixtures._meta.contractVersion, spec.info.version, "Fixture version differs from spec.");
const manifest = JSON.parse(readFileSync(new URL("package.json", root), "utf8"));
assert.equal(manifest.version, spec.info.version, "Package version differs from spec.");
for (const [key, schema] of Object.entries({ initialOverview: "OverviewResponse", insufficientFundsError: "ApiError", unknownVoiceDraft: "VoiceDraft", transferVoiceDraft: "VoiceDraft" })) {
  valid(schemaRef(schema), fixtures[key], `fixture ${key}`);
}
for (const [key, schema] of Object.entries({ createExpense: "TransactionInput", transfer: "TransferInput" })) {
  valid(schemaRef(schema), fixtures[key].body, `fixture ${key}`);
  valid(spec.components.parameters.IdempotencyKey.schema, fixtures[key].headers["Idempotency-Key"], `${key} idempotency`);
}
assert.equal(fixtures.initialOverview.wallets.reduce((sum, w) => sum + BigInt(w.balance), 0n).toString(), fixtures.initialOverview.totals.balance);

// Negative probes protect rules that are easy to weaken accidentally while
// editing schemas. They validate contract boundaries, not backend behavior.
let rejected = 0;
function invalid(name, value, label) {
  assert(!validator(schemaRef(name))(value), `Unexpectedly accepted ${label}`);
  rejected++;
}
for (const money of [0, "-1", "01", "1.5", "1,000", " 100", "1000000000000000"]) invalid("InputMoney", money, `input money ${money}`);
invalid("PositiveInputMoney", "0", "zero financial movement");
valid(schemaRef("InputMoney"), "999999999999999", "max input money");
valid(schemaRef("Money"), "9999999999999999999", "19-digit response money");
valid(schemaRef("SignedMoney"), "-50000", "negative report net");
for (const id of [1, "0", "01", "-1"]) invalid("Id", id, `id ${id}`);
invalid("LocalDate", "2026-02-30", "invalid calendar day");
invalid("Instant", "2026-11-15T09:00:00+07:00", "non-UTC timestamp");
invalid("TransactionInput", { ...fixtures.createExpense.body, type: "UNKNOWN" }, "UNKNOWN ledger type");
invalid("TransactionInput", { ...fixtures.createExpense.body, userId: "2" }, "client owner injection");
invalid("TransactionInput", { ...fixtures.createExpense.body, amount: null }, "null required amount");
const update = spec.components.schemas.TransactionUpdateInput.example;
const { note, ...withoutNote } = update;
invalid("TransactionUpdateInput", withoutNote, "missing PATCH note");
invalid("TransactionUpdateInput", { ...update, source: "VOICE" }, "immutable transaction source");
invalid("WalletUpdateInput", { name: "Cash", version: 0, openingBalance: "100" }, "opening balance edit");
invalid("GoalUpdateInput", { ...spec.components.schemas.GoalUpdateInput.example, walletId: "2" }, "goal wallet edit");
invalid("GoalEntryInput", { type: "ALLOCATE", amount: "100", walletId: "2" }, "entry wallet injection");
invalid("VoiceDraft", { ...fixtures.unknownVoiceDraft, status: "READY" }, "UNKNOWN READY draft");
invalid("VoiceDraft", { ...fixtures.transferVoiceDraft, transfer: null }, "READY transfer missing payload");
invalid("VoiceDraft", { ...fixtures.transferVoiceDraft, transfer: { ...fixtures.transferVoiceDraft.transfer, amount: null } }, "READY missing amount");
invalid("VoiceDraft", { ...fixtures.transferVoiceDraft, missingFields: ["amount"] }, "READY missingFields");
invalid("ActivityResponse", { kind: "TRANSFER", record: spec.components.schemas.TransactionResponse.example }, "mismatched activity shape");
valid(schemaRef("TransactionInput"), withoutOptionalNote(fixtures.createExpense.body), "optional create note");
valid(schemaRef("VoiceDraft"), spec.components.schemas.IncompleteTransactionVoiceDraft.example, "nullable incomplete draft");
function withoutOptionalNote(value) { const { note, ...rest } = value; return rest; }

// Prevent accidentally presenting unimplemented business paths as running APIs.
assert.equal(spec.paths["/actuator/health"].get["x-implementation-status"], "implemented-t01");
const t04Implemented = new Set(["register", "login", "refresh", "logout", "getMe"]);
const t05Implemented = new Set(["createWallet", "listWallets", "getWallet", "updateWallet", "closeWallet", "listCategories"]);
const t06Implemented = new Set(["createTransaction", "listTransactions", "getTransaction", "updateTransaction", "deleteTransaction"]);
const t07Implemented = new Set(["createTransfer", "listTransfers", "listActivities"]);
const t08Implemented = new Set(["createGoal", "listGoals", "getGoal", "updateGoal", "archiveGoal", "restoreGoal", "createGoalEntry", "listGoalEntries"]);
const t09Implemented = new Set(["getOverview", "getMonthlyReport"]);
const t10Implemented = new Set(["parseVoice"]);
for (const [path, methods] of Object.entries(spec.paths)) {
  if (path.startsWith("/api/v1")) for (const operation of Object.values(methods)) {
    assert.equal(operation["x-implementation-status"], t04Implemented.has(operation.operationId) ? "implemented-t04"
      : t05Implemented.has(operation.operationId) ? "implemented-t05"
      : t06Implemented.has(operation.operationId) ? "implemented-t06"
      : t07Implemented.has(operation.operationId) ? "implemented-t07"
      : t08Implemented.has(operation.operationId) ? "implemented-t08"
      : t09Implemented.has(operation.operationId) ? "implemented-t09"
      : t10Implemented.has(operation.operationId) ? "implemented-t10" : "planned");
  }
}
console.log(`PASS: OpenAPI 3.0.3; ${seen.size} operations match catalog; local references/security/headers/idempotency; ${examples} valid examples/probes; ${rejected} invalid payloads rejected.`);
console.log(`NOT VERIFIED BY THIS COMMAND: live response shapes (use check:auth-runtime), service invariants, byte/file-content checks or mobile integration. Release: ${spec["x-release-status"]}.`);
