# CSFP-02 case-generation specification

## Target frame and limitations

The target frame is deliberately constructed, finite synthetic consolidated
balance-sheet presentations that exercise the five frozen RSF-01-r3 rules.
It is not sampled from public-company filings or a probability sample of
accounting statements. Results can be affected by the chosen notation,
disclosure style, rule coverage, generator, and allocation. No external
validity claim is planned.

## Generation stages

1. **Latent blueprint:** create a case-level ledger with section topology,
   row identities, amounts, signs, period/unit/scope, disclosure coverage,
   labels, and intended rule memberships. The blueprint is not sent to the
   model.
2. **Accounting construction:** make every clean case reconcile and make each
   violation isolate only its assigned rule(s). Combined cases must be checked
   against all five rules so that interactions are intentional.
3. **Presentation rendering:** render a bounded statement with independently
   checkable row IDs and an attached schedule where needed. Vary layout and
   disclosure placement without changing the latent truth.
4. **Diversity filters:** enforce diversity across topology, line-item
   decomposition, sign patterns, terminology, disclosure placement, row order,
   and presentation style. A numerical perturbation of an existing template is
   not a new structural family.
5. **Deduplication and leakage review:** canonicalize whitespace, labels,
   row/order signatures, arithmetic fingerprints, and rule/disclosure
   signatures. Reject exact, near-exact, and template-family duplicates.
6. **Independent validation:** validate the rendered artifact and its complete
   five-code reference before assigning a final case ID or hash.

## Diversity requirements

The 100 cases must include multiple independently authored/rendered families
within every applicable stratum. Variation must include, where compatible with
the stratum:

- alternative current/non-current section layouts and subtotal topology;
- positive, negative, zero, and mixed-sign equity structures;
- explicit versus distributed subtotals and valid consolidated/NCI scopes;
- accepted and non-accepted terminology, with identity disclosures separated
   from labels;
- schedule-present, schedule-absent, and schedule-disambiguated structures;
- reordered rows and nonuniform but bounded presentation styles; and
- valid misleading structures that look unusual but satisfy the rule.

No case may rely on an unannounced interpretation, arithmetic tolerance, or
reference-only fact unavailable under the frozen protocol. Cases whose
membership is not uniquely determined by the frozen rule and model-facing
statement are rejected.

## Matched controls and allocation

Each violation family has clean matched counterexamples sharing broad
presentation families but differing in the single latent property under test.
The clean standard and structurally complex strata are reserved for valid
controls, including unusual-but-valid accounting structures. Combined strata
are constructed from independently validated rule components and then
revalidated jointly; membership counts are not inferred by addition.

## Reproducibility and leakage controls

The generator version, seed, source blueprints, renderer version, stratum
assignment, canonical signatures, and rejection log will be recorded before
reference freeze. Model-facing prompts will contain only the frozen prompt,
operative rule text, and statement; they will not contain case IDs, strata,
reference codes, hashes, seeds, or generator metadata. CSFP-01 files and
archive are read-only inputs and are not copied as CSFP-02 cases.

Every case also records a structural-family identifier, matched-control-group
identifier, stratum, generator version/identifier, renderer
version/identifier, and generation seed. These are custodian metadata and are
excluded from model-facing materials.

## Structural-family sensitivity analysis

The primary analysis pools all cases as specified in the protocol. A
prespecified sensitivity analysis aggregates exact-match outcomes by
structural family and computes family-weighted arm rates and paired
differences, giving each family equal weight rather than allowing a large
family to dominate. It reports the range and direction of family-level
differences and matched-control-group results separately. Families with fewer
than two complete pairs are listed but not assigned a standalone inferential
test. This is exploratory and does not replace the primary case-level
analysis.
