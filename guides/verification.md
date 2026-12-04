# Verification

If you've run the small law in the [crash course](formal_verification_crash_course.md), you have seen a **development proof attempt**. That is only one part of accepting a change to Hold Ledger. This guide names the required law groups, the evidence tied to a particular source revision, and the separate checks that must finish before the project can report full proof acceptance.

Lynx translates the compiled Elixir pure core into Lean and generates theorem statements from the laws. The supplied Lean proofs establish those statements. A separate export stage lets six checker configurations validate the proof objects. This is assurance about the **specified pure functions under their hypotheses**, not verification of the complete payment runtime.

## Choose the check you need

| Task | Check | What its result means |
|---|---|---|
| Discover what's required | `--supported-only --inspect-only` | Catalog structure and registration, not a proof |
| Learn from or debug one law | `--slug po_a4_duplicate --stage proofs` | The selected development proof attempt, without fresh export/checker acceptance |
| Review required proof acceptance | `--supported-only --stage full` | Fresh required proofs, exports, permitted axioms and all six checker configurations for the selected laws |

Run the full command only when you need full acceptance, and retain its results. A failure, timeout, skipped group or `supported` catalog status is not proof acceptance. Read [Run checks](#run-checks) for exact commands and prerequisites.

## Coverage and tools

[`verification/obligations.json`](../verification/obligations.json) records the required group identities and fully
qualified theorem names independently of execution results. The catalog in
[`verification/laws.json`](../verification/laws.json) lists the registered proof groups; the [inspection command](#run-checks) reports the inventory for this checkout.
`supported` means a proof implementation is available;
only a matching successful execution report establishes acceptance. Every declared proof obligation must be checked; the catalog is not a claim that the latest source has already passed. PO-B5/declined and
PO-B5/voided establish one-step terminal absorption; PO-C3 lifts identity,
terminal preservation, approval evidence and independent-oracle agreement to
proper finite event histories.

This checkout pins Lynx `0.1.0` from Hex with Lean 4.36.0. Local tooling applies
[`verification/patches/lynx-parallel-runner.patch`](../verification/patches/lynx-parallel-runner.patch) to the installed package.
The runner supplies exact
import plans and compiled artifacts to [`scripts/verify_modules.py`](../scripts/verify_modules.py), which
checks independent modules in isolated processes. The pinned upstream runner
can also elaborate non-law commands and preludes asynchronously inside those
processes; the maintained patch audits the resulting declarations only after
elaboration diagnostics are collected, before artifacts can be staged for
publication. Every module is cold-checked once in the run, with full transitive
import artifacts; failed modules prevent publication and the combined export.
Support-module proof dependencies are
audited before publication. Proof-only checks verify the supplied Lean proofs against their statements; full-stage
acceptance additionally requires fresh exports, all six checker acknowledgments,
and the permitted-axiom audit. A launched or partially completed run is not
acceptance. Retain the actual result when reporting a proof run.

The exported proof objects are checked by independent tasks under one shared
resource budget: five external configurations use the pinned Lake-equivalent
Bubblewrap setup, and pinned `lake check --from-export` supplies Lean default
checking plus the axiom audit. Every configuration must accept. Logs and
per-configuration results are retained under `tmp/verification/checkers/` in
the executing workspace. The narrow Nanoda worker-stack recovery remains
explicit in the report and requires a successful sandboxed serial retry.

The permitted foundational axioms are `propext`, `Quot.sound` and
`Classical.choice`. No admissions or custom axioms are permitted.

## Run checks

The canonical full formal acceptance command, including setup, is:

```sh
./scripts/check_full.sh
```

No arguments or prior shell exports are needed. Setup prepares the pinned tools
and dependencies, then the helper checks an isolated snapshot of the current
working tree. It requires existing Elixir/OTP, uv, Git and Bubblewrap; no system
packages are installed. See [Testing](testing.md#check-helpers) for all helpers,
resource controls, logging and the commands they run.

The printed run directory contains
`workers/full/tmp/verification/checked.json`. Full acceptance requires
`release_complete: true`. A failure, timeout or partial run is not acceptance.
`check_all.sh` includes this same full run and reuses its validated result as the
mutation baseline. It also runs the separate ordinary and Phoenix checks.

During verification, command output streams to the terminal and its log under
`tmp/verification/logs/` within the worker project. Each command announces its start and finish; a
15-second heartbeat reports elapsed time and the timeout limit while it runs.
Lynx returns module diagnostics when its batch completes, so those details may
arrive together even while heartbeats continue. Heartbeats report elapsed time,
not completed proof obligations.

The commands below run directly in the main checkout after setup; unlike the
helpers, they do not create a source snapshot. Do not edit their inputs while
they run. Their reports use the specified paths under the main checkout's `tmp/`.

**Uncached** means neither Lynx nor the shared-module development cache
supplies a previous proof result. **Fresh exports** are generated by the current
run.

First, validate the catalog without running BEAM or Lean:

```sh
uv run --locked python scripts/run_laws.py --supported-only --inspect-only
```

For an uncached proof-only run:

```sh
uv run --locked python scripts/run_laws.py --supported-only --stage proofs \
  --report tmp/verification/proofs.json
```

For fresh exports and all six checker configurations:

```sh
uv run --locked python scripts/run_laws.py --supported-only --stage full \
  --report tmp/verification/checked.json
```

The full stage already includes uncached proof verification: running proof-only
first is unnecessary when the full stage is the goal. Both are expensive.
To check just one group, use `--slug po_a4_duplicate` instead of `--supported-only`.
`--supported-only` requires every cataloged proof group; missing or unsupported groups fail the run.

For multiple groups, the runner submits one dependency-ordered uncached request:
shared theory is checked once within that request, followed by every selected
law. It exports one combined `suite.ndjson`, which the six checker configurations
check in full. Single-group commands retain their own group export. Lean default
and paranoid are configurations of Lean; the other checkers add implementation
diversity.

The runner removes prior exports, rejects missing or skipped theorem results,
checks qualified native theorem names with Lean, rejects orphan theory modules,
and requires the expected nonempty export and all checker acknowledgments.
Missing tools, timeouts, extra axioms and partial success fail acceptance. The
report separately records required, registered, supported, accepted and missing
groups. `release_complete` requires full uncached checker acceptance of the entire
inventory; subset runs cannot establish it. A preflight failure replaces a
requested prior report with an explicit incomplete result. Reports,
logs and exports stay under ignored `tmp/verification/`. Acceptance always disables
both Lynx caching and the shared-module development cache.

## Shared proof theory

For a guided route through the predicates and lemmas, use [Reading deeper proofs](reading_deeper_proofs.md). The reference below maps the maintained modules.

`test/support/lean/` contains the reusable shape, lookup, accounting, list-structure,
identity, terminal and authorization lemmas. The Step, Replay, Oracle and History
modules compose those results. Laws in `test/laws/` retain the executable
`requires:` and `expects:` contracts and cite checked theorems.

[`test/support/proof_case.ex`](../test/support/proof_case.ex) adapts the pinned Lynx translation/runner APIs. It
generates shared contract predicates directly from the law declarations,
translates Ledger, Spec, Composite, Outbox, Attempts, Environment and Exposure,
then loads the Lean theory before checking each
original law against its own predicates. This ordering matters: Lynx preludes
load before translated definitions and cannot directly contain concrete Ledger
lemmas. Induction support is generated once to avoid duplicate helper declarations
when sibling modules import recursive-function proofs.

The runner scans every shared `.lean` source for proof escapes and records its
hash, along with law sources and the adapter, in the execution report. Runtime
Ledger and Spec remain independent and unchanged by the proof library.

For development only, `HOLD_LEDGER_PROOF_CACHE=1` allows source/dependency-keyed
reuse during direct `mix test` proof attempts. Editing a shared source invalidates
its dependents. These attempts do not establish uncached acceptance; use
`scripts/run_laws.py` for that.

### Duplicate-law dependencies

The duplicate proof uses helper lemmas and generated contracts:

| Source | Role |
|---|---|
| [`test/support/lean/CoreLookup.lean`](../test/support/lean/CoreLookup.lean) | Relates the independently written `Ledger.find/2` and `Spec.lookup/2` by induction: prove the empty-list case, then each entry using the remaining list's result. |
| [`test/support/lean/Lookup.lean`](../test/support/lean/Lookup.lean) | Uses lookup compatibility and state shape to prove the duplicate and conflict contracts. |
| Generated [`ProofContracts`](../test/support/proof_case.ex#L49) | Supplies predicates derived from the law declarations; the shared theorem must establish those predicates. |
| [`test/laws/po_a4_duplicate_test.exs`](../test/laws/po_a4_duplicate_test.exs) | States the executable law and cites its shared theorem. |

`Spec.proper_entries?/1` establishes a list ending in `[]`, containing correctly shaped entries with integer keys, positive integer amounts and known statuses. That lets lookup proofs reason about list entries rather than arbitrary malformed terms. Uniqueness and accounting are additional parts of `Spec.valid?/1`.

Changing a reducer regenerates its Lean definition and may break helper lemmas before a top-level law is reached. Follow the first failing dependency, check the generated code, then repair the argument against the existing contract. Use the development cache and acceptance commands above for this workflow.

## Durable verification jobs

Run the full helper through the common command logger:

```sh
uv run --locked python scripts/logged_job.py --directory tmp/jobs/full-run -- ./scripts/check_full.sh
```

Use a new job directory for each invocation. Its `output.log` retains command
output and `status.json` records process IDs, final exit code and completion
time. The full helper creates an isolated working-source snapshot, including
current edits, and prints its evidence directory. Release acceptance still
requires `release_complete: true` in the actual formal report; command exit
alone does not establish that claim. Use your terminal's background-job manager
or `nohup` when the command must survive closing the launching terminal.

## Law catalog

| Group | Purpose | Proof implementation |
|---|---|---|
| L1 | proper unique list lookup compatibility | supported |
| L2 | status replacement retains all existing key/amount identities | supported |
| L3 | changing one holding status produces exact delta | supported |
| L4 | replacement by known status retains a well-formed unique list | supported |
| L5 | fresh positive entry contributes exactly one hold | supported |
| L6 | sent-to-unknown preserves both accounting totals | supported |
| PO-I | valid init at every nonnegative pair including zero | supported |
| PO-A1 | request preserves validity for arbitrary key and amount terms | supported |
| PO-A2 | obligatory positive admission including exact fit and exact counters | supported |
| PO-A3 | any not-applied operation returns input unchanged and no intents | supported |
| PO-A4 | all seen keys including terminal matching-amount requests duplicate | supported |
| PO-A4 | seen key different positive amount conflicts across all statuses | supported |
| PO-B1/dispatch | dispatch preserves validity for all valid states and arbitrary arguments | supported |
| PO-B1/timeout | timeout preserves validity for all valid states and arbitrary arguments | supported |
| PO-B1/restart | restart preserves validity for all valid states and arbitrary arguments | supported |
| PO-B1/retry | retry preserves validity for all valid states and arbitrary arguments | supported |
| PO-B1/processor_result | processor_result preserves validity for all valid states and arbitrary arguments | supported |
| PO-B1/void | void preserves validity for all valid states and arbitrary arguments | supported |
| PO-B1/void_confirmed | confirmation preserves validity and releases only voiding capacity | supported |
| PO-B2 | unknown key amount persists as holding (unknown/sent) until its valid result | supported |
| PO-B3 | all authorize and void intents match stored identity; rejected emits no intents | supported |
| PO-S | one arbitrary event preserves valid state | supported |
| PO-C1 | induct over every proper finite list of arbitrary event terms | supported |
| PO-C2 | validity of every modeled journal prefix from initial limits | supported |
| PO-B4 | no first authorization without approved result for that key | supported |
| PO-B5/declined | declined remains absorbing under arbitrary next event | supported |
| PO-B5/voided | voided remains absorbing under arbitrary next event | supported |
| PO-B6 | all previously seen identities and amounts remain recorded | supported |
| PO-B7 | restart removes all sent without reducing holding counters | supported |
| PO-ATTEMPT/poison | poisoned attempt state rejects new starts | supported |
| PO-ATTEMPT/retired | absent attempt IDs reject late result/DOWN/deadline/shutdown/commit | supported |
| PO-ATTEMPT/slot | occupied operation/key slot rejects a second start | supported |
| PO-ATTEMPT/history | typed finite lifecycle histories preserve unique IDs/slots and at-most-once retirement; committing ignores duplicate outcomes | supported |
| PO-ENV/fence | a terminal fence rejects delayed authorization | supported |
| PO-EXPOSURE/retain | an issued hold retains capacity without its own terminal release evidence | supported |
| PO-EXPOSURE/history | lift retention across a proper finite history of actual ledger transitions | supported |
| PO-EXPOSURE/bounds | derive remote live amount/count bounds under causal intent, truthful terminal evidence and identity deduplication | supported |
| PO-COMP/recovery | accepted live composite transitions replay to identical full durable state | supported |
| PO-C3 | finite histories retain terminal/identity and require independent approval evidence | supported |
| PO-COMP/init | initialized ledger and list of void obligations satisfy the full independent composite invariant | supported |
| PO-COMP/preservation | arbitrary events preserve exact key correspondence between voiding entries and void obligations, uniqueness and valid metadata | supported |
| PO-COMP/oracle | single-step agreement with the independent composite oracle | supported |
| PO-COMP/history | finite histories preserve coupling and agree with the independent composite oracle | supported |
| PO-COMP/confirmation | one confirmation atomically releases capacity/removes its void obligation; duplicates are stale | supported |
| PO-COMP/open | an authorized void opens exactly one new void obligation | supported |
| PO-COMP/recovery-valid | accepted composite histories retain full invariant validity | supported |
| PO-EXPOSURE/model | model initialization, arbitrary-event preservation and finite-history pair validity | supported |
| PO-EXPOSURE/model-bounds | pair validity implies remote live amount/count bounds | supported |
| PO-ATTEMPT/persist | at most one persist intent per attempt; retirement requires prior persistence | supported |

## Domains and limits

`Spec.valid?/1` is the preservation precondition. `step/2` accepts arbitrary
event terms on valid ledgers. `run/2` is specified for proper finite event
lists. Effects are pure descriptions of intended processor actions.
The precise executable `requires:` and `expects:` are in each law file.

The [pinned Lynx README](https://hex.pm/packages/lynx/0.1.0/files/README.md#disclaimer) describes human design and review of the Elixir code, translation layer and Erlang runtime model. It also states that coding agents produced the proofs and Lean deserialization layer with limited review. Kernel checking validates the resulting proof terms against their statements; it does not establish that deserialization and translation faithfully represent the source program. Review those boundaries separately from proof authorship.

Proofs do not establish the compiler/translator's correctness, authenticated
processor outcomes, receiver deduplication, durable hardware flushes, BEAM/OS
correctness, physical power-loss recovery, remote exactly-once execution,
key expiry or distributed ownership. OTP behavior is tested separately.
A failed proof can reflect resources or tactics rather than a false statement.

## Cost and interpretation

Full proof/export/checker runs are expensive. Use targeted groups during proof
development and ordinary executable properties for cheap mutation screening.
A proof-script failure or timeout on a mutant is inconclusive without a concrete
contract-violating trace. A full-suite survivor claim requires the complete
supported set, not only the mapped targeted law. Record unresolved budget-limited
cases separately. Measure the current model rather than reusing old run durations.

## CI acceptance gate

The workflow always runs change detection and a final formal gate on push/PR. Proof-relevant changes require an uncached full catalog run, fresh exports, all six checker configurations and allowed-axiom audit. Failed detection or a required skipped/cancelled/failed formal job fails the gate. Missing diff-base data conservatively requires verification. Documentation-only changes may pass without a new proof claim. Native mutation experiments remain dispatchable separately. Reports and exports are retained as CI artifacts, including failure diagnostics.

## Model boundaries

The catalog includes explicit attempt-poison, retired-ID, occupied-slot and
environment-fence proof obligations. These cover their declared operations. Runtime
scheduling, process monitoring and physical persistence remain separately tested.

`PO-EXPOSURE/retain` establishes one-step retention of an issued identity without
its own decline or void-confirmation event. `PO-EXPOSURE/history` composes this
across finite histories using the actual translated `Ledger.run/2`.
`PO-EXPOSURE/bounds` derives both remote live amount and count bounds. Its
`CausalLive` hypothesis requires an issued-intent witness with the same identity
and amount, followed by the actual ledger history with no truthful terminal
release evidence. Remote identity deduplication is a separate hypothesis.
Truthful declines and [permanent fencing](processors.md#terminal-attestation-and-retention) justify that exclusion for a
still-live processor authorization. These are external requirements, not facts
that a capability declaration can verify. The conclusion does not assume that
the final ledger already holds the remote authorization.

The coupled `Exposure` model separates local operations, authorization delivery,
observation, remote void and confirmation. `PO-EXPOSURE/model` establishes its
independent pair invariant at initialization, after arbitrary event terms, and
through proper finite histories. `PO-EXPOSURE/model-bounds` derives live remote
amount/count limits directly from that invariant. The invariant includes full
composite coupling, unique issued/remote identities, exact amounts and compatible
local/remote states. Its per-key characterization is proved equivalent in both
directions to the independent Spec predicate.

The processor environment assumes truthful observations, identity deduplication and the [permanent fencing contract](processors.md#terminal-attestation-and-retention). The theorem does not establish that a
real adapter implements those assumptions. The separate causal-history theorem
supports its own explicitly conditional claim. Neither model establishes
settlement correctness, account balances, eventual completion or storage durability.
For acceptance of a particular checkout, retain the complete fresh report rather
than treating catalog membership or a development proof pilot as acceptance.

## Composite recovery theorem

The native Lean group `PO-COMP/recovery` refers directly to the actual translated
`Composite.step/2` and `Composite.run/2`. Its `Committed` relation records a finite
sequence of successful individual live transitions. `committed_replay` proves by
induction that replay of those events yields the same complete composite state,
including pending void work and durable attempt counts. This abstract equality does
not cover frame decoding, capacity configuration, orphan-record checks or the
Server’s appended restart event. It does not assume replay
equality as a hypothesis and does not assert storage durability or progress.

Native groups are explicit catalog entries with named theorem sources and
modules. Their entire modules must typecheck and be included in the fresh export;
the runner rejects missing, skipped, cached or mismatched module results. The
source scan and six-checker/axiom acceptance requirements also apply. This is
separate from proving composite invariant preservation or independent-oracle
correspondence, which require their own proof obligations.

## Lifecycle history theorem

`PO-ATTEMPT/history` gives a typed finite-history model of the runtime's logical
attempt events. Its `step_bridge` establishes that every encoded transition
executes the actual translated `Attempts.step/2`; the safety proof is not about
an unconnected handwritten replacement. `translated_history_safety` preserves
unique operation/key slots, distinct positive IDs below the monotonically
increasing next ID, and a duplicate-free history of retirement intents.
A retired ID remains absent. `committing_quiet` establishes that result, DOWN,
deadline and shutdown-result events cannot emit another persistence intent while
an outcome is committing.

The history theorem starts at `Attempts.init/0`'s encoded state and concerns
well-typed logical runtime events. The separate poison, absent-ID and occupied-slot
laws retain their broader declared term domains. Actual process references,
message authentication, scheduling and journal writes remain runtime responsibilities;
one logical retirement does not itself prove a disk flush happened.

`PO-ATTEMPT/persist` additionally establishes at-most-once persistence intents and
that every retirement has a prior persistence intent in the typed history. Server
handlers execute exactly correlated persist, shutdown and retire instructions;
fault tests cover that integration. The theorem counts logical instructions,
not successful physical writes.

A fresh, complete report lets you say the specified laws were checked for a particular source revision. It does not replace [specification assurance](specification_assurance.md) or the [runtime and processor review](audit.md). Those questions need their own evidence.
