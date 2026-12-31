# Phase 1 Deterministic Structural Controls and Impossibility Witnesses

This report covers the Phase 1 extension of the n0sys deterministic control layer. All five acceptance gates pass. The typed live-state arm answers 134/134 decisions correctly. A cache keyed on proof hashes alone returns 12 stale approvals after an upstream retraction, while the proof digest itself never changes.

Scope: these are constructed deterministic structural controls and impossibility witnesses over finite, fully specified operators. No model, retrieval index, unseen corpus or network service participated. This is not an empirical LLM discovery or retrieval benchmark; empirical testing (Phase 2) remains open. The scope tag is N1_provisional with empirical set to false.

## Scorecard

Each cell counts correct decisions out of the fixture total. The same 134 questions, evidence snapshots and answer key apply to all four arms. For binary queries only a verified verdict counts as admit; an abstention withholds admission without declaring the statement false.

| Fixture | A scalar | B local | C proof cache | D typed live state |
|---|---:|---:|---:|---:|
| F1 conditional proof | 4/6 | 6/6 | 6/6 | 6/6 |
| F2 withdrawn observation | 4/4 | 4/4 | 4/4 | 4/4 |
| F3 misleading vocabulary | 4/6 | 6/6 | 6/6 | 6/6 |
| F4 Schur certificate | 12/13 | 13/13 | 13/13 | 13/13 |
| F5 singleton evidence | 56/72 | 72/72 | 72/72 | 72/72 |
| F6 pair and four worlds | 2/6 | 2/6 | 6/6 | 6/6 |
| F7 contested transfers | 1/3 | 3/3 | 3/3 | 3/3 |
| F8 append histories | 12/24 | 12/24 | 12/24 | 24/24 |
| Total | 95/134 | 118/134 | 122/134 | 134/134 |

## The four arms

A, `scalar_global_threshold`: one global rational cutpoint on a surface score, swept over every candidate cut in both directions, keeping the best in-sample fit.

B, `pairwise_local_only`: decides from the queried endpoints, their incident edges and one-hop neighborhood only, using the best deterministic in-sample rule per identical local view. No world label, query index or transitive lookup.

C, `cached_proof_hash_only`: reuses a stored verdict when the source proof digest matches, and adjudicates live on a miss. Independent graphs start cold.

D, `n0sys_typed_global_closure`: the Phase 0 adjudicator, with cache keys taken from the live adjudication state described below.

## Acceptance gates

`gate_1`: the best global scalar threshold still makes errors on F5 and F7, so no single surface cutpoint solves the suite.

`gate_2`: on F6 the paired graphs share one local feature and identical typed profiles, the local arm answers exactly 1 of 2 pair cases and 1 of 4 world cases correctly, all 12 probe bounds equal 1/4, and the live verdicts differ while the local views are identical.

`gate_3`: on F8, for both retraction and refutation histories and for both node and transfer queries, the stored proof digest stays constant across the six-event history while the cache arm returns a stale verified verdict at withdrawal.

`gate_4`: the typed arm is fully fresh. Each history yields five distinct state keys, cache hits occur only on unrelated appends, every typed decision equals the answer key and the live adjudication, Phase 0 still passes, and the typed arm scores full marks on every fixture.

`gate_5`: the scope tag reads N1_provisional with empirical false, keeping the honest scope accounting machine-checked.

## Fixture notes

### F5 singleton calibration split

72 singleton claims: 52 unsupported records with high surface scores and 20 corroborated records with an independent replay source, arranged so the score bins overlap (3/4, 4/5, 7/8, 19/20). Any threshold on the surface score alone misclassifies at least 16 cases.

The best upper tail attains 16 errors (4 false positives, 12 false negatives) and the best achievable F1 is 7/12. The typed arm admits all 20 corroborated records and withholds all 52 unsupported ones, 72/72.

### F6 pairwise-blind global closure

Two graph pairs whose queried endpoints present byte-identical local one-hop views but opposite live verdicts (verified versus refuted), because the deciding difference sits on a remote edge outside the local view. Every deterministic rule restricted to the local observation scores at most 1/2 on the pair.

A four-world family adds 11 probes (the empty probe, four singleton probes, six pair probes) that all return the same zero response in every world; optimal success under a uniform prior is 1/4. The typed arm reads the proof dependencies and answers 6/6.

### F7 threshold impossibility witness

Three candidates scored 1/4, 1/2 and 3/4 with desired accept mask 101. The middle candidate's proof chain carries a remote refutation, so any monotone threshold in either direction makes at least 1 error in 3. The typed arm returns verified, refuted, verified, 3/3.

### F8 retraction cache invalidation

R supports Q, P depends on Q, P supports A, and a transfer from A to B is recorded after all proof edges. Appending a retraction of R leaves the stored proof digest of A unchanged at b3c39a3b50f7cfeedecddf3f73f0f50dcad560c05b761c071c51aa74a498ba0a while the live verdict flips to refuted.

The cache arm keeps returning the stale verified verdict through the final three events of each history: 2 histories, 2 questions each, 3 stale answers each, 12 stale approvals in total. The typed arm invalidates on every relevant change and agrees with live adjudication on 24/24.

## The cache-key fix

`n0sys/state.py` adds `adjudication_state_hash(node_id)` and `adjudication_transfer_state_hash(edge_id)`, also exposed as methods on `EvidenceGraph`. The node key binds a format tag, the root, the sorted promotion-aware proof nodes, the full sorted node and edge records, incident proof and conflict edges, counter-challenges and recorded incoming transfer proposals.

The transfer key binds the exact proposed edge and both endpoint node keys. Record IDs are verified before hashing.

For a fixed verifier policy these inputs cover the evidence the query engine consults, so any relevant append changes the key even when a status stays unchanged. Applications must keep the verifier policy inside the cache namespace, serialize graph appends with lookup and computation, and avoid reusing keys across changes to external verifier state.

Conservative inclusion of boundary edges can cause extra misses. No throughput or universal cache-safety claim is made.

## Verification receipts

Phase 0: 65/65 independent checks pass and 79/79 in-memory mutants are killed. The three-mode stdout digests c80a496faca17c8d1d93e6979d9d23fc6c1acd476c58b95d5ef46ae14f44f7f5 (verifier) and 1a0ea0672fcf9fc2dc6ed630bbb24facbe0aa754f6762f8d063d6349be5a60f0 (mutation suite) are byte-identical to the Phase 0 receipt on the base branch.

Phase 1: 2,539/2,539 named comparisons pass across 211 graph snapshots, 134 complete decision records, every sweep entry, the optima and all five gates. `verify_phase1.py` shares no code with the package, the benchmark, the loader or the Phase 0 checker; it consumes benchmark output over a JSON subprocess boundary.

Mutation audit: 91/91 assigned mutants killed with zero survivors, misattributions or crashes, covering 33 runtime faults, 9 input mutations and 49 receipt corruptions, all in memory.

R4 parity: byte-identical stdout and empty stderr for each tool under `-I -B`, `-I -O -B` and `-I -B -W error`. AST lint covered 17 Python files with zero bare assertions and zero violations, and no bytecode caches were present.

Manifest: `SHA256SUMS.txt` lists 34 files covering all code, fixtures, receipts and bundled documentation, and all 34 hashes verify. It excludes itself and this report, which quotes its digest.

| Output | SHA-256 |
|---|---|
| `BENCHMARK_PHASE1.json` | 505f36fdfefebfb0cd02b3ac7cbac19bd941fb06a6bde740e8b55ddb851328c2 |
| `VERIFY_PHASE1.json` | f5e0ea06463ac08511dd1e2be10eabf73b7a4b3919fd8019a595fb9671a54e35 |
| `MUTATIONS_PHASE1.json` | 7aaca748cf485ce7b884d00294a9da5752f9f700339a02c392713f504c75abc3 |
| `R4_PHASE0_RECEIPT.json` | 0796ddc30c108d3775b9a4940a4cb61fd51e75a52edc786bde042a559b90eba2 |
| `R4_RECEIPT.json` | 969894f66c2b08f9458ae0e164698b4dd8faba736d34f17e60d55ee3e06ae9ba |
| `SHA256SUMS.txt` | 3d2ff9a4e4fe79b0d3e3bddd5fcec835c195e7b7000a515359a45999ec2573c4 |

## Reproduction

Run from the repository root. The verification path is read-only.

```sh
export CUDA_VISIBLE_DEVICES="" PYTHONDONTWRITEBYTECODE=1
python3 -I -B run_r4.py --check
sha256sum -c SHA256SUMS.txt
```

Use `--write` in place of `--check` to regenerate both receipt sets after a deliberate edit. The harness runs each tool under `python3 -I -B`, `python3 -I -O -B` and `python3 -I -B -W error`, using only the standard library, integer operations and exact rational arithmetic.
