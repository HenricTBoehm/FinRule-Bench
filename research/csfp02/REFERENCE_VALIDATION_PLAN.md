# CSFP-02 reference-validation plan

Reference validation is a release gate, not a model result.

## Required checks

For each of 100 cases:

1. Parse the bounded statement and schedule without unparsed rows or duplicate
   IDs.
2. Verify scope, date, units, section topology, arithmetic identities, and all
   C5 identity/coverage disclosures required by RSF-01-r3.
3. Independently determine BS01–BS05 as `PASS`, `VIOLATED`, or
   `NOT_ASSESSED`, then derive the violation code set.
4. Require the complete five-membership record, rationale, and row/schedule
   evidence for every rule.
5. Require that every code is independently supported and that no
   underdetermined case is released.

This produces exactly 500 frozen reference memberships. A case is
rejected, not forced to a label, if either validator cannot reach the same
determinate result from the frozen rule and bounded statement.

## Independence and adjudication

The generator author prepares the blueprint, but a separate validator performs
the first reference pass from the rendered statement and frozen RSF-01-r3.
A second validator independently repeats all five memberships without seeing
the first verdicts. Thus 100 cases × 5 rules × 2 passes produces 1,000
independent validator assessments before adjudication, while the released
reference contains 500 frozen memberships. Each validator may access only the
rendered stimulus, frozen RSF-01-r3, and validation instructions; neither may
access model responses, the paired arm, the other assessment, or aggregates.
Disagreements are recorded by case/rule, resolved against the frozen rule text
by a designated adjudicator, and retained in an audit log. The adjudicator may
reject a case but may not alter RSF-01-r3.

Validation software separately checks arithmetic, rule predicates, evidence
references, case allocation, duplicate signatures, and manifest hashes.
Human-readable validation output and machine-readable references must agree.

## Freeze and blinding

After agreement, the reference manifest, stimuli, prompt hashes, generation
metadata, and validator outputs are hashed into a new CSFP-02 approval bundle.
The reference directory is custodian/scorer-only and is never supplied to the
model or client. Reference codes and strata are withheld from model-facing
requests and from any unblinded execution log available to the transport
layer.

No full stimulus or reference bundle is generated in this checkpoint. This
plan must be accepted before stimulus preparation begins.
