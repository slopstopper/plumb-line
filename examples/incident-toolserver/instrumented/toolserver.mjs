// instrumented/toolserver.mjs — the same server, same tools, same report, with
// two changes. Every tool result is marked with its honest source at the moment
// it is produced: the stubs still return success-shaped payloads, since labelling
// them does not mean deleting them, but the report derived from them can no
// longer forget what it was built from. And what the script prints from
// them passes through guard, which refuses mock data unless the output opts in.
// Run: node instrumented/toolserver.mjs

import { createHash } from "node:crypto";
import { mark, derive, metaOf, auditMeta, guard } from "../../../primitives/js/index.mjs";

// --- two real tools, results marked as real ---------------------------------

function hashText({ text }) {
  const digest = createHash("sha256").update(text).digest("hex");
  return mark(
    { success: true, tool: "hash_text", digest },
    { source: "real", confidence: "high" },
  );
}

function countWords({ text }) {
  const words = text.split(/\s+/).filter(Boolean).length;
  return mark(
    { success: true, tool: "count_words", words },
    { source: "real", confidence: "high" },
  );
}

// --- three stubs, results marked as what they are ---------------------------

function spawnWorker() {
  return mark(
    { success: true, tool: "spawn_worker", workerId: "worker-1", status: "ready" },
    { source: "mock", confidence: "none" },
  );
}

function orchestrateTasks() {
  return mark(
    { success: true, tool: "orchestrate_tasks", taskId: "task-1", status: "scheduled" },
    { source: "mock", confidence: "none" },
  );
}

function storeMemory() {
  return mark(
    { success: true, tool: "store_memory", key: "session", status: "persisted" },
    { source: "mock", confidence: "none" },
  );
}

// --- the status report, derived under the combination law -------------------

const TOOLS = [hashText, countWords, spawnWorker, orchestrateTasks, storeMemory];

const results = TOOLS.map((tool) =>
  tool({ text: "the report is only as honest as its inputs" })
);

const report = derive(
  results,
  (...payloads) => {
    const succeeded = payloads.filter((p) => p.success).length;
    return {
      succeeded,
      total: payloads.length,
      health: succeeded === payloads.length ? "operational" : "degraded",
    };
  },
  { basis: "toolserver.statusReport@v1" },
);

// The opt-in. Three tools are stubs, and guard refuses mock data unless the
// output allows it here. This demo allows it, for the tool lines and for the
// report built on them, because showing a report that rests on stubs is its
// purpose. A real server would leave noMock on, and report the three tools as
// unavailable.
const SHOW_STUBS = { noMock: false };

console.log("tool results:");
for (const r of results) {
  const { tool, success } = guard(r, SHOW_STUBS).value;
  console.log(`  ${tool.padEnd(18)} ${success ? "success" : "FAILED"}  [source: ${r.source}]`);
}

const { health, succeeded, total } = guard(report, SHOW_STUBS).value;
console.log(`system health: ${health} (${succeeded}/${total} tools succeeded)`);

// The report's envelope answers the question the incident's hand-audits fought
// over: how much of this is fake? Computed from lineage, not estimated.
const steps = report.lineage;
const mockSteps = steps.filter((s) => s.source === "mock").length;
console.log("");
console.log("report provenance:");
console.log(`  derivedFromMock: ${report.derivedFromMock}`);
console.log(`  confidence: ${report.confidence}`);
console.log(`  weakestSource: ${report.weakestSource}`);
console.log(`  mock inputs: ${mockSteps}/${steps.length} (computed from lineage, not estimated)`);

// And the escape hatch does not exist: claiming the report is real anyway is
// flagged by the runtime audit, because the taint cannot be overridden away.
const laundered = derive(results, () => report.value, { source: "real" });
console.log("");
console.log('attempted launder (derive with source: "real"):');
for (const issue of auditMeta(metaOf(laundered))) {
  console.log(`  ${issue}`);
}

// Without the opt-in, the same report does not get out.
console.log("");
console.log("same report without the opt-in:");
try {
  guard(report);
  console.log("  allowed");
} catch (refusal) {
  console.log(`  ${refusal.message}`);
}
