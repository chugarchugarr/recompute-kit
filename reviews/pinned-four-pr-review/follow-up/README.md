# Follow-up review — PRs 99, 100, 89

Joseph Angel Lerma (@chugarchugarr), AI-assisted engineering review, 2026-12-03 (Austin).

## Scope and coordination

This is additive to the historical review at e95137a; do not modify or relabel that evidence. No upstream branch, PR or approval changed. The current review heads were checked against the group discussion before preparing the candidates.

- [#99 at a237a83](https://github.com/trustless-ai/recompute-kit/pull/99): Merlini's nonce and size/mtime controls resolve the two original counterexamples. Pavlo and Federico identified the historical digest incompatibility; preserve the v0 serialization exactly. The compact preview at 77e14ee/a237a83 must remain verifiable under its actual producer/encoding provenance, not silently relabeled. ref describes the tested tree, not the producer. Missing provenance leaves the historical interpretation unresolved.
- [Candidate #99 diff](https://github.com/chugarchugarr/recompute-kit/compare/a237a83dacf88c1fb3934673884e39c50c9cb6bf...bce702d215b9d67fc70f01b15cf1f742bf7c9e8f): a complete record, not a substring, identifies the witness. Candidate recognizes a standalone token line or the existing Python AssertionError line. It inserts a stream separator, rejects multiline witnesses, restores the historical v0 digest encoding and adds an independent expected-digest control and witness-prefix fixture. Thirteen guard entries are present, two declared probes remain. Suite manifest pins updated. A longer witness, embedded log, split-stream record and trailing whitespace cannot substitute for the declared witness. This is a candidate framing contract; suite adapters emitting other wrappers must explicitly adapt to it. No assertion-level authority or general tracing implied.
- Observation means sensitivity to the chosen destructive control, not proof of all reads, execution or assertion causality. Green control is absence of demonstrated sensitivity, not absence of reads. Exact current-run token on an unrelated path and hash/content reads without execution remain acknowledged trust boundaries; no new verdict or execution adapter proposed.
- [#100 at f10a65f](https://github.com/trustless-ai/recompute-kit/pull/100): align remaining PR-description language with demonstrated sensitivity to exact-value substitution, not proof of a field/comparison. [Candidate wording diff](https://github.com/chugarchugarr/recompute-kit/compare/f10a65fb26d4e8466efef672ca57953add1a4fbf...911d870217f8173305cecc3b58cdccb20f138ef8) changes four diagnostic/docstring lines only. Suggested description: "A previously passing declared check returns SUITE after exact-token substitution and manifest repinning. PINNED establishes sensitivity to that replacement, not which field, comparison or failure path caused the red." Historical exploratory five-hash claim not independently verified; keep Pavlo's documented selection-revert survivor and scoped approval, not a production sign-off.
- [#89 at ab476e1](https://github.com/trustless-ai/recompute-kit/pull/89): do not reopen accepted hardening; Merlini's current CI and smoke evidence are scoped to that head. Foundry release/checksum and base-image digest remain separate follow-up, not this patch.

## Recompute

The logged local executions used normalized executable source fetched by GitHub connector, with comments, blank lines and docstrings removed (old length 8392 chars FNV-1a 8a582fc4; candidate 8876 chars FNV-1a 56c32ffe; SHA-256 of those local normalized copies also recorded in replay.py). This is targeted subprocess reproduction, not a full checkout, not hosted CI. Initial combined run timed out; all cases were subsequently completed across separate batches with no mismatches. observed.tsv consolidates the actual 28 outcomes; applied-row digests were checked against the respective compact/legacy rules. Legacy expected digest for the load-bearing fixture was independently recomputed in Python: 88c2e140ff68b93fcc569cb5a3266b5b98c803107a7e5a5978c318d6e43ccc41.

Use a disposable clone of the fork; fetch the candidate branch and the exact original parent, and run the portable fixture replay with both exact executable files (blob identity is enforced). For example:

```sh
git clone https://github.com/chugarchugarr/recompute-kit.git /tmp/recompute-review
cd /tmp/recompute-review
git fetch origin pinned-four-pr-review pr99-exact-witness-and-history pr100-scoped-pinned-wording
git show a237a83dacf88c1fb3934673884e39c50c9cb6bf:bin/recompute-mutation-survival > /tmp/pr99-original.py
git show bce702d215b9d67fc70f01b15cf1f742bf7c9e8f:bin/recompute-mutation-survival > /tmp/pr99-candidate.py
git show origin/pinned-four-pr-review:reviews/pinned-four-pr-review/follow-up/replay.py > /tmp/pr99-replay.py
python3 /tmp/pr99-replay.py /tmp/pr99-original.py /tmp/pr99-candidate.py
git checkout --detach bce702d215b9d67fc70f01b15cf1f742bf7c9e8f
python3 conformance/mutation-survival-v0/check.py
bash conformance/mutation-survival-v0/self-check
python3 tools/test_mutation_survival_self_check.py
python3 tools/test_mutation_survival_cache_precondition.py
python3 tools/test_mutation_inventory_nonempty.py
git checkout --detach 911d870217f8173305cecc3b58cdccb20f138ef8
python3 tools/test_documented_identifiers.py
```

The candidate native suite/self-check and full hosted CI have not been run here. Require them before merge, including a negative run using the original tool against the new vectors, and preserve existing MCP restrictions when integrating with main. No sign-off implied by the publication.

Credit: original findings, reproductions, exact witness collision and candidate correction: Joseph Angel Lerma; original #99/#100 repairs: Echo-Merlini; historical digest and scope evidence: Pavlo; serialization and whole-token review: Federico. Keep historical credit unchanged.
