# JS Payments Service — Domain-Neutral Fixture

This directory is a **domain-neutral fixture** that demonstrates the plumb-line
layering discipline applied to a payments-style service. It contains two variants:

- `clean/` — follows the principles it adopts; a calibrated audit finds **zero
  violations** (it may note as an advisory that output contracts (P7) and a
  golden baseline (P9) are not adopted — an adoption gap, not a violation; see
  **Scope** below).
- `broken/` — identical structure with exactly **three planted violations**; an
  audit should find exactly the three findings listed in `broken/VIOLATIONS.md`.

This is not a real payment system. There is no real payment logic, no network
calls, and no runtime dependencies (ESLint and its import plugin are dev
dependencies, for the boundary check). It is a minimal shape-demonstrator.

---

## Layer structure

Both variants share the same four-layer structure with one-way imports:

```
ui → services → engine → data
```

| Layer      | File                      | Role                                                                                |
| ---------- | ------------------------- | ----------------------------------------------------------------------------------- |
| `ui`       | `src/ui/checkout.js`      | Display only; imports engine (downward skip past services)                          |
| `services` | `src/services/gateway.js` | Fetch/persist boundary; imports engine; returns values with provenance + confidence |
| `engine`   | `src/engine/pricing.js`   | Pure calculation; imports data; reads priors from injected config                   |
| `data`     | `src/data/rates.js`       | Static mappings; imports nothing                                                    |
| config     | `config/priors.json`      | Versioned priors injected into engine                                               |

---

## Key principles demonstrated

- **One-way imports:** each layer only imports from the layer below it. `data` imports nothing.
- **Provenance + confidence on outputs:** every output object carries `provenance` (a string describing how the value was derived) and `confidence` (a 0–1 score). Mock/stub data must be labelled as such, not laundered as clean truth.
- **A stand-in reaches an output only on a recorded opt-in:** in `clean/`, the gateway is a stub, so its labelled response is returned only while `allowSimulatedOutput` is `true` in `config/priors.json`; without it the charge is refused.
- **Priors are injected config, not hardcoded constants:** the fee rate lives in `config/priors.json` and is passed into the engine — never declared as a constant inside a function body.
- **Lineage propagates:** the engine records `weightsVersion` (which priors produced the result) and the service carries it through on its response, so a charge can be traced back to the config that produced it.

---

## Scope — what this fixture adopts

This is a minimal **shape-demonstrator**, not a full application. It adopts only
the principles it teaches: **P2** one-way layering, **P3** provenance +
confidence on outputs, **P4** labelled stand-ins, **P5** named assumptions, and
the **P8** lineage thread (`weightsVersion`) end-to-end.

It deliberately does **not** adopt **P7** (a versioned, validated output
contract module) or **P9** (a pinned golden baseline) — both would bloat a
four-file demo without teaching anything new. A calibrated `plumb-line-audit`
reports their absence at most **once, as an advisory adoption gap** (a P6
maturity note), never as a per-output violation. "Clean audits to zero
violations" means zero violations of the adopted principles above. The
`ui → engine` import is an intentional downward skip past `services` (a layer
below is still one-way), documented in `src/ui/checkout.js`.

---

## The three planted violations in `broken/`

See `broken/VIOLATIONS.md` for the answer key. In brief:

| ID  | File                      | Violation                                                                |
| --- | ------------------------- | ------------------------------------------------------------------------ |
| P2  | `src/data/rates.js`       | Upward import — data layer imports ui layer                              |
| P5  | `src/engine/pricing.js`   | Hardcoded assumption — `const FEE = 0.029` instead of reading config     |
| P3  | `src/services/gateway.js` | Laundered uncertainty — mock amount with no `provenance` or `confidence` |

---

## Running the boundary check

Each tree carries its own ESLint boundary config (`eslint-boundary.config.cjs`,
the shape `plumb-line-bootstrap` installs) and pins ESLint in its
`package.json`. Run it from this directory; each line enters one tree:

```sh
(cd clean  && npm ci && npx eslint -c eslint-boundary.config.cjs src)   # exit 0
(cd broken && npm ci && npx eslint -c eslint-boundary.config.cjs src)   # exit 1
```

`broken/` fails on exactly the planted P2 violation, the upward import in
`src/data/rates.js`. The P5 and P3 violations are not lint-detectable; the
audit skill finds them. CI runs the same config through the GitHub Action
(`.plumb-line/enforcement.json` in each tree).
