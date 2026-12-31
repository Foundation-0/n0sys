# n0sys

A persistent research graph that identifies where knowledge is incomplete and directs proof and counterexample searches towards those boundaries.

`n0sys` works across a research domain; [Verge](https://github.com/Foundation-0/verge) works on individual mathematical frontiers. The graph is the durable research state, neural weights supply interpretation and propose connections, and exact checkers decide which claims survive.

The objective is to discover new, falsifiable mathematical statements and accumulate reusable evidence rather than repeatedly reconstruct context from an ever-growing transcript.

```mermaid
flowchart LR
    A["Pinned mathematical studies"] --> B["Typed evidence graph"]
    B --> C["Retrieve and adjudicate claims"]
    C --> D["Propose a mathematical connection"]
    D --> E["Scoped proof / counterexample task"]
    E --> F["Verge or independent checker"]
    F --> G["Evidence and uncertainty update"]
    G --> B
```

## Status

Phase 0 and Phase 1, the deterministic control layers for the first experiment, are implemented on this branch. The matched-budget comparison on a frozen Math0 corpus remains a research proposal; the deterministic known-answer and misleading-connection controls now exist and pass. See [experiment design](#first-experiment-can-it-discover-a-connection-we-did-not-explicitly-give-it).

## Phase 0 deterministic controls

Phase 0 adds the deterministic controls only: no model calls, no network access, no corpus code execution, no weights. Pure Python standard library with exact rational arithmetic.

- `n0sys/schema.py`, `n0sys/graph.py`: versioned, append-only, content-addressed evidence graph with tamper detection.

- `n0sys/adjudicate.py`: query-time adjudication over the full transitive proof and retraction DAG, fail-closed by default.

- `n0sys/verge_adapter.py`: exact-rational pencil certificate verifier (LDL^T reconstruction, sharpness ray, certified interval, assumption compatibility).

- `n0sys/runner.py`: bounded runner; corpus text is inert data and is never executed.

- `n0sys/verify_phase0.py`, `n0sys/mutate_phase0.py`, `n0sys/run_r4.py`: independent verifier, in-memory mutation suite, and the R4 parity harness with AST lint and receipt generation.

- `fixtures/`: four known-answer fixtures as canonical JSON (conditional vs unconditional claims, a withdrawn numerical observation, misleading vocabulary, and the Verge Schur optimum 9/2 with valid and forged certificates) plus a loader.

- `docs/PHASE0_SCHEMA.md`, `docs/INTERFACE_CONTRACT.md`: the authoritative schema spec and the locked wire contract.

- `R4_RECEIPT.json`, `SHA256SUMS.txt`: reproducible receipts covering every deliverable file.

Verify from the repository root:

```bash
sha256sum -c SHA256SUMS.txt
python3 -I -B n0sys/verify_phase0.py
python3 -I -B n0sys/mutate_phase0.py
python3 -I -B n0sys/run_r4.py --check
```

Current results: 65/65 independent checks pass, 79/79 in-memory mutants are killed with zero survivors, 15/15 forged exact-rational Q_Schur certificates are rejected, and the R4 harness reproduces byte-identical output across three isolated interpreter modes.

Three adversarial edge cases found during review are fixed and covered by regression checks: a fail-open transfer gate, caller-data aliasing in stored records, and malformed certificate fields bypassing pre-checks.

## Phase 1 deterministic controls

Phase 1 adds constructed deterministic structural controls and impossibility witnesses on top of Phase 0. These are known-answer engineering controls over finite specified operators, not an empirical model or retrieval benchmark; the matched-budget discovery experiment above remains open.

- `n0sys/state.py`, `n0sys/controls.py`: live adjudication state hashes (`adjudication_state_hash`, `adjudication_transfer_state_hash`) for use as cache keys, plus the typed global-closure control arm.

- `fixtures_phase1/`: four known-answer fixtures (F5 singleton calibration split, F6 pairwise-blind global closure, F7 threshold impossibility witness, F8 retraction cache invalidation).

- `benchmark_phase1.py`, `verify_phase1.py`, `mutate_phase1.py`, `run_r4.py`: a four-arm deterministic benchmark over all eight fixtures, an independent audit that shares no code with the package, an in-memory mutation suite, and the combined receipt harness.

- Receipts split into `R4_PHASE0_RECEIPT.json` with `SHA256SUMS_PHASE0.txt` (legacy Phase 0 harness) and `R4_RECEIPT.json` with `SHA256SUMS.txt` (combined harness).

Verify from the repository root:

```bash
sha256sum -c SHA256SUMS.txt
python3 -I -B run_r4.py --check
```

Current results: the typed live-state arm answers 134/134 decisions correctly. The best scalar threshold arm answers 95/134, the local-only arm 118/134, and the proof-hash cache arm 122/134 with 12 stale approvals after an upstream retraction.

Phase 0 remains at 65/65 checks and 79/79 mutants killed; Phase 1 adds 2,539/2,539 independent comparisons and 91/91 mutants killed. See [PHASE1_REPORT.md](PHASE1_REPORT.md) for the full scorecard, the cache-invalidation witness and the scope limits.

## Research architecture

1. **Append-only evidence graph.** Ingest pinned public Math0 studies into typed, content-addressed artifacts. Distinguish a claimed statement, a proven statement under assumptions, a numerical observation and a refutation. Every edge carries source, exact scope, time and dependency identifiers. Preserve conflicting claims and corrections rather than overwriting them.

2. **Query-time adjudication.** Retrieve claim neighborhoods and relevant conflicting evidence, then resolve applicability for a particular question; abstain when evidence or scope is insufficient. A conjecture, draft or quote never becomes an established fact merely because a model says so. Keep proof status independent from semantic classification.

3. **Cross-study inference.** Propose connections using shared structures (e.g. a symmetry quotient, polynomial identity, extremal bound or certificate format), not just topical similarity. Produce a candidate conjecture, exact assumptions, a falsifier and a measurable next step. Typed proof dependencies are explicit and acyclic; the broader hypothesis graph need not be.

4. **Verge adapter.** For suitable candidate optimization problems, maintain certified lower and upper bounds and allocate proof or counterexample search according to expected information gain per unit compute. For other problems use scoped proof, counterexample or experiment tasks. A narrow interval or repeated numerical agreement is not a proof.

5. **Bounded research coordinator.** Run only math/research tasks in an isolated, allowlisted workspace with fixed time, compute and concurrency budgets; workers return proposals and artifacts, never execute instructions extracted from corpus material.

   No autonomous public posting, credential access, external actions or recursive agent spawning. Independent verification and researcher review gate promotion; failed experiments remain informative.

## First experiment: Can it discover a connection we did not explicitly give it?

Freeze Math0 at a recorded commit. Curate a small, cross-domain corpus of 30 to 50 studies with exact source references, known related pairs and a held-out set of later connections/results. Include deliberately misleading pairs that share vocabulary but not assumptions.

Compare under identical model, token and compute budgets:

- ordinary embedding retrieval + neural reasoning;

- typed research graph + same neural model;

- evidence graph with competing claims and query-time adjudication;

- graph + bounded Verge proof/counterexample adapters.

The task is to generate a small number of precise, falsifiable transfer conjectures with supporting references and a first runnable verification or counterexample test. Keep held-out answers outside the search corpus and evaluate with blind human/expert review plus a separate checker.

Measure valid new connections, exact scope, nontriviality, evidence precision, false promotions, cost per accepted connection, time to first independently reproduced result and uncertainty reduction on the Verge-eligible subset. Report negative outcomes.

Start with deterministic fixtures (Verge Schur optimum 9/2; conflicting conditional/unconditional claims; two studies sharing an invalid inference); advance to unseen studies only once source attribution and falsification gates pass.

## Dependencies & starting points

- Verge, particularly the exact rational boundary loop and certificate audit; use an adapter rather than copying the proof machinery.

- [Kernels #110](https://github.com/Moissanite-Labs/kernels/pull/110): append-only candidate graph and delayed adjudication. Clean synthetic retrieval improves 0/72 to 62/72 at 512K, but discourse scope fails.

- [Kernels #112](https://github.com/Moissanite-Labs/kernels/pull/112): isolated competing-edge decisions improve to 72/72, end-to-end 50/72. This argues for explicit typed evidence and careful upstream dependency handling.

- [Math0](https://github.com/Foundation-0/math0): first corpus and source of known-answer controls.

- [Verge #38](https://github.com/Foundation-0/verge/issues/38): allocation by certified information refinement.

## Initial deliverables

Delivered in Phase 0 and Phase 1: the versioned graph schema, deterministic fixtures, the bounded research runner with pluggable retrieval and Verge interfaces, live adjudication state hashes, and reproducible receipts. Remaining: the preregistered matched-budget experiment. Start CPU-only with no external service credentials. No claim of general intelligence or discovery until evidence supports it.

## Project origin

Developed in discussion with Ahraz Arifuddin; initial research brief at [Verge #42](https://github.com/Foundation-0/verge/issues/42). The graph-memory results motivate this application but do not establish general inference or autonomous discovery capability.
