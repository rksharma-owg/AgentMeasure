# Verify an Intercom-style resolution bill locally

This walkthrough uses only the synthetic fixtures shipped with AgentMeasure.
It does not upload data, contact a provider, or require an Intercom account.
Replace the fixture path with a sanitized counts-only export only after reading
the column-alignment report.

## 1. Start from a checkout

From the repository root:

```bash
python3 healthcheck/agentmeasure --version
```

The same commands work after installing the `agentmeasure` command; remove the
`python3 healthcheck/agentmeasure` prefix in that case.

## 2. Check the export columns before reading a number

The example export contains the seven fields used by the local recount:

```bash
python3 healthcheck/agentmeasure recount \
  --export healthcheck/am_healthcheck/fixtures/vendor-export-intercom.csv \
  --vendor intercom \
  --inspect
```

The report should say that all required columns matched. The required fields
are the conversation id, human participation, whether the issue was addressed,
whether the customer returned inside the vendor window, and whether the vendor
marked the conversation as billed. Missing evidence is reported as
`cannot_settle`; it is never treated as `no`.

## 3. Recount the vendor's own line

```bash
python3 healthcheck/agentmeasure recount \
  --export healthcheck/am_healthcheck/fixtures/vendor-export-intercom.csv \
  --vendor intercom
```

For the bundled ten-row fixture, the reproducible shape is:

| Result | Rows |
| --- | ---: |
| billed but not billable under the published rule | 4 |
| billable but not billed | 2 |
| cannot settle because evidence is missing | 2 |
| agrees with the vendor rule | 2 |
| net finding | `+2` |

The two `cannot_settle` rows are deliberately retained as a coverage gap. The
tool does not infer a resolution from an empty field.

## 4. Produce the AMS-1 one-page statement

The settlement command consumes effect-confirmed JSONL. The repository includes
a synthetic Intercom-style case that separates confirmed resolutions from
assumed resolutions:

```bash
out="$(mktemp -d)"
python3 healthcheck/agentmeasure settle \
  --effects conformance/evidence/assumed-resolution/fixture.jsonl \
  --output "$out/bundle.json" \
  --provider intercom \
  --offering fin \
  --period-start 2025-03-01 \
  --period-end 2025-03-31 \
  --format md \
  --statement \
  --price 0.99
```

This writes `$out/bundle.json` and `$out/bundle-statement.md`. The statement
must keep these lines separate:

- Tier 1: the provider's own count, including `resolved` and
  `assumed_resolved` records — 7 of 10 in the fixture.
- Tier 2: settlement-grade `resolved` records confirmed by the affected party
  — 4 of 10.
- The disputed class is the difference between those lines; `assumed_resolved`
  is not silently promoted to `resolved`.

At `$0.99` per unit, the fixture's Tier 1 amount is `$6.93` and its
settlement-grade amount is `$3.96`. The remaining outcome classes are shown as
excluded or unprovable rather than folded into either claim.

## 5. Read before sharing

Open the generated Markdown locally:

```bash
less "$out/bundle-statement.md"
```

The document includes the input hash, the evidence limitations, both billing
directions, and the records that cannot support a settlement claim. Keep raw
exports, bundles, and statements local unless you have intentionally removed
customer data and authorized sharing.

## What this proves — and what it does not

This run proves that the same synthetic inputs produce a replayable, line-level
recount and a two-line settlement statement. It does not prove that a vendor's
export is complete, that a vendor's published rule was applied to every invoice
line, or that an outcome influenced the customer's next action. Those claims
remain `UNPROVABLE` without the corresponding evidence.
