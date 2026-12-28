# Sun2468 Research Checkpoint Protocol

**Schema:** 1.0  
**Source baseline:** `research/baseline.json` (dual-path V2)  
**Progress ledger:** `research/progress.json` (dual-path V2)  
**Status:** Protocol specification only; automated persistence and resume are **not yet implemented**.

## 1. Purpose and scope

This directory defines how Sun2468 computational search checkpoints are created, validated, preserved, and resumed. It does **not** certify a search merely because a file exists. A checkpoint becomes an accepted continuation point only after its code version, canonical definition, completed work, exit status, and supporting artifacts have been verified.

Two independent research paths must remain separate:

- **Path A — V48 exact contiguous counting:** C++17 exact canonical `R(n)` counts over complete, closed integer windows. The archived V48.12–V48.17 record reports a contiguous zero-free post-`N*` interval `[896315812331400, 896316933331399]`, comprising **1,121,000,000** integers. The next proposed start is **896316933331400**, conditional on importing and verifying the frozen evidence in the execution environment. A separate low-tail chain `[1, 120000000]` is recorded independently.
- **Path B — V44z25 multi-strategy research:** Python targeted, randomized, CRT, neighborhood, and structural searches. The historical log reports **4,271,766** new evaluations, but the original engine/checkpoint/results have not been imported and reconciled. The continuation cursor remains **unknown (`null`)**. `V44z25d` is a summary, not a new independently measured run.

Do **not** add Path B evaluation counts to Path A contiguous coverage, infer continuous coverage from sparse evaluations, or rank version numbers across paths.

## 2. Canonical mathematical contract

For positive integers `n`, count admissible ordered tuples `(W,X,Y,Z)` satisfying:

`n = C(W,2) + C(X,4) + C(Y,6) + C(Z,8)`

with `W >= 2`, `X >= 3`, `Y >= 5`, and `Z >= 7`. Each legal zero-valued boundary term is included **once**. All counting and triangular-square checks must use exact integer arithmetic. Do not mix canonical, extended, permuted, or narrower subproblem counts.

Mandatory regression anchors: `R(1)=1`, `R(N*-1)=89`, `R(N*)=0`, `R(N*+1)=67`, where `N*=896315812331399`. A failed or unexecuted regression blocks new certified progress. A passing repository test is not a formal proof or external independent reproduction.

## 3. Directory and naming convention

Suggested layout (create only as files become available):

```text
research/
  baseline.json
  progress.json
  checkpoints/
    README.md
    path_A/
      <run-id>.checkpoint.json
      <run-id>.manifest.json
    path_B/
      <run-id>.checkpoint.json
      <run-id>.manifest.json
  reports/
    <run-id>.md
```

Never overwrite an accepted checkpoint in place. Use a unique run ID, stage new files separately, and retain the preceding accepted checkpoint for rollback. Do not place secrets or Slack webhook URLs in these files.

## 4. Required checkpoint fields

Each checkpoint must contain, at minimum:

| Field | Requirement |
|---|---|
| `schema_version`, `path_id`, `run_id` | Identify format, A/B path, and unique run. |
| `baseline_id`, `definition_id` | Pin the canonical mathematical contract. |
| `code_commit_sha`, `engine_version` | Identify the actual code, not only a paper version. |
| `started_at_utc`, `finished_at_utc`, `exit_code` | Record execution provenance. |
| `method`, `parameters`, `environment` | Include compiler/Python versions, command and deterministic seed where applicable. |
| `completed_closed_intervals` | Only fully counted, verified intervals; endpoints inclusive. |
| `partial_work` | Separately record unfinished blocks, never mark them complete. |
| `tested_integer_count`, `tested_tuple_count`, `representation_additions` | Keep these three counting units distinct. |
| `candidate_records` | Include evidence class and independent-review status. |
| `last_completed_unit`, `next_unit` | Resume state with explicit semantics. |
| `log_path`, `result_path`, `report_path` | Point to preserved artifacts. |
| `sha256_manifest_path`, `verification_status` | Integrity and acceptance status. |

A SHA-256 manifest should list hashes of the **source code, frozen inputs, checkpoint, result, and logs**. Avoid a circular self-hash: the manifest should not require hashing itself. Store the manifest alongside immutable evidence.

## 5. Path A: exact-window acceptance and continuation

The archived next-start anchor is `896316933331400`. Before a new certified run:

1. Import the frozen V48.17 C++ source, input hashes, raw JSON, verifier, and V48.12 search certificate.
2. Verify their SHA-256 values against the source memorandum and run a small exact-integer smoke test.
3. Confirm the previous post-`N*` interval ends at `896316933331399`, with no gap or overlap.
4. Freeze a new closed window `[L,U]` **before** execution. The V48.17 backend's documented constraints are `1 <= L <= U <= 10^15` and at most `10^7` integers per window; do not silently exceed them.
5. Record the full `R(n)` histogram, zero count, processed triples, representation additions, timing, exit code, and result hashes.
6. Independently check endpoint arithmetic, histogram mass, and consistency of the raw result. Distinguish validation of summary arithmetic from a genuinely separate pointwise implementation.
7. Advance `path_A.next_start` to `U+1` **only** if the entire window was processed successfully and accepted with preserved evidence. On a partial, failed, or unverified run, keep the previous accepted next-start unchanged.

If any `R(n)=0` candidate appears, retain the raw result, run a complete exact recount with a different enumeration implementation, and perform a nontriviality review. A candidate is not confirmed merely because one window program reported zero. A distant confirmed zero cannot be called the *least* subsequent zero if intervening integers remain unsearched.

## 6. Path B: import and reconciliation gate

Do **not** start `V44z26` from a guessed endpoint or the log's proposed `[11.5M,30M]` extension. First import the original `sun2468_v44z25c_engine.py`, `v44z25c_checkpoint.json`, `v44z25c_results.json`, and `v44z25c_run.log`, together with earlier relevant files. Then:

1. Verify hashes, code version, canonical index minima, zero-boundary handling, and counting units.
2. Reconcile the reported approximately `86,392,406` cumulative evaluations with the conflicting approximately `90,192,406` summary; do not treat either as distinct-integer coverage.
3. Reconcile low-`n` counts, reported `R=2` labels, neighborhood claims, and the pure `S46` modulo-7 image. Pure `C(X,4)+C(Y,6)` has image `{0,1,2,5,6}` modulo 7, not the full set.
4. Reconstruct exact block boundaries, open/closed interval conventions, random seeds, deduplication, and the meaning of each checkpoint cursor.
5. Set `path_B.next_cursor` only after reconciliation and a successful resume smoke test; otherwise leave it `null`.

Random, directed, repeated, and CRT evaluations remain separate from complete interval certificates.

## 7. Atomic persistence and resume protocol

1. Write new results and checkpoint to temporary files.
2. Flush and close all outputs; calculate SHA-256 for immutable evidence files.
3. Validate JSON syntax, schema, numeric invariants, logs, and exit status.
4. Write a manifest with file hashes and the code SHA.
5. Publish the accepted checkpoint as a new immutable version; preserve the previous version.
6. Update `research/progress.json` only after acceptance, using a reviewed change or a controlled atomic publication mechanism.
7. On resume, verify hashes, path, baseline ID, code compatibility, last-completed and next-unit semantics, and absence of gaps/overlaps.
8. If any check fails, **stop**, report the discrepancy, and resume only from the last accepted checkpoint.

GitHub Actions runners are ephemeral. An Actions artifact is useful for downloading evidence but is **not by itself** a durable next-run cursor. A future automated continuation must explicitly retrieve and validate the accepted prior checkpoint from a controlled persistent location. Never assume the next run can see yesterday's workspace.

## 8. Evidence classes and reporting

- `HISTORICAL_LOG_CLAIM`: reported in a log; underlying evidence not yet reconciled.
- `REPOSITORY_REGRESSION`: reproduced by the checked-in implementation.
- `COMP_VERIF`: completed exact computational verification with reproducible evidence.
- `INDEPENDENT_REPRODUCTION`: separate implementation and evidence reviewed.
- `FORMAL_VERIF`: complete machine-checked proof without unresolved gaps.
- `CANDIDATE`: potential new zero awaiting complete checks.

Each daily report must state the path, code SHA, closed ranges actually completed, counts by unit, new candidates, limitations, artifact references, and next **accepted** cursor. Do not invent results or promote evidence classes without supporting artifacts.

## 9. Initial handoff state

| Path | Accepted historical position from memorandum | Operational readiness |
|---|---|---|
| A | Post-`N*` zero-free through `896316933331399`; next `896316933331400` | Import and hash-verify frozen files before automation. |
| B | V44z25c latest logged engine; cursor not established | Import original checkpoint and reconcile conflicts before resume. |

**No new search or independent proof is asserted by this README.**
