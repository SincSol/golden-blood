# UI library eligibility

[The pin ledger](../adr/README.md#pin-ledger) records what was inspected.<br>
[Standalone builds](../../bench/hosts/README.md) have separate evidence for each target.<br>
An isolated build does not certify an adapter.<br>
[ADR 0004](../adr/0004.md) keeps a licence review ahead of any BloodUI integration.<br>
The first-party CLI identifier `blood-ui` refers to anomalyco/blood's ui package.

## BloodUI review

On 2 January 2027, GitHub returned [abb49de](https://github.com/Mail-0/BloodUI/tree/abb49de135d6be92ccf26517632d251e147f651f) for the default branch. I checked the complete recursive tree for licence, copying and notice filenames. The only match was [UNICODE-LICENSE.txt](https://github.com/Mail-0/BloodUI/blob/abb49de135d6be92ccf26517632d251e147f651f/UNICODE-LICENSE.txt). It identifies Unicode, Inc. GitHub's licence metadata selected this file and returned `NOASSERTION`. I found no project grant in the [README](https://github.com/Mail-0/BloodUI/blob/abb49de135d6be92ccf26517632d251e147f651f/README.md). These observations do not establish project-wide redistribution terms.

Target | Eligibility | Runtime evidence
---|---|---
macOS | Excluded pending clarification | UNVERIFIED
Windows | Excluded pending clarification | UNVERIFIED
Linux | Excluded pending clarification | UNVERIFIED

No code was copied or run. No adapter, package pin, build lane or enabled template is proposed. A Unicode notice alone is insufficient for this review. If a new project licence appears, record its exact revision and scope, check third-party obligations and request an adapter decision separately. Keep the current configuration until that review passes.

## Repeat the review

1. Read the default commit with `gh api repos/Mail-0/BloodUI/commits/HEAD --jq .sha`. Check that revision's complete tree, licence metadata and README. Stop if GitHub truncates the tree.
2. Inspect the [compatibility row](../adr/README.md#pin-ledger), [selection predicate](../../apps/golden-cli/targets/resolve.blood) and [starter dependencies](../../templates/counter/presentation/package.blood). Run `git grep -in bloodui -- templates adapters examples apps`. At review the only occurrence was an intentional rejection control.
3. Build `blood build --dev --frozen golden_cli.main -o golden`. From a scratch directory invoke the binary with `new demo --ui bloodui --target macos --json`. Repeat for windows and linux. Require GB202 with status 2 and no destination. Distinguish that refusal from the enabled first-party spelling.

## Open questions

For the maintainer to send if useful, which licence applies to the toolkit itself? Does it also cover distribution of an adapter and example resources? Which third-party notices should accompany an app? No upstream contact has been made.
