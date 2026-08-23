# P. hoenei detox-family final curation v2

This directory converts the 136-gene broad discovery pool into a conservative,
auditable working set. No source row or TPM value was altered.

## Final counts

| Family | Broad | Tier 1 core | Tier 2 partial | Tier 2 non-transporter | Tier 3 special | Excluded | Working set | Canonical detox set |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| CarE | 20 | 20 | 0 | 0 | 0 | 0 | 20 | 20 |
| GST | 20 | 10 | 2 | 0 | 0 | 8 | 12 | 12 |
| UGT | 36 | 13 | 7 | 0 | 3 | 13 | 20 | 20 |
| SULT | 11 | 6 | 2 | 0 | 0 | 3 | 8 | 8 |
| ABC | 49 | 30 | 4 | 1 | 0 | 14 | 35 | 34 |
| **Total** | **136** | **79** | **15** | **1** | **3** | **38** | **95** | **94** |

## Tier definitions

- `T1_core_canonical`: complete family-defining architecture and concordant
  sequence/homology evidence without a major functional conflict.
- `T2_valid_partial`: valid family evidence, but the de novo gene model is
  incomplete; retain with an explicit partial flag.
- `T2_valid_nontransporter`: legitimate ABC-family member that is not a membrane
  transporter; currently one ABCF soluble ATPase.
- `T3_special_origin`: UGT-domain sequences whose strongest annotation is a
  baculovirus ecdysteroid UDP-glucosyltransferase; exclude from the host canonical
  set until contamination or horizontal-transfer testing is performed.
- `EX_*`: alternative families, conflicting fusion architectures, or isolated
  short ABC fragments excluded from gene-level interpretation.

## Files

- `final_curation_master.tsv`: all 136 genes, original evidence, transparent TPM
  recalculation, final tier, decision, class, score, and rationale.
- `family_final_summary.tsv`: family-level counts.
- `noncore_decision_audit.tsv`: every non-Tier-1 decision for manual review.
- `decision_rules.tsv`: machine-readable definitions.
- `*_canonical_ids.txt`: canonical detox/transporter lists.
- `*_working_ids.txt`: working lists including valid partial/non-transporter
  members where appropriate.
- `run_summary.json`: input checksum and output QC.

## Interpretation boundary

This completes evidence-based family membership curation, not official gene
nomenclature or one-to-one orthology assignment. Tier 2 members should not be
used for full-length motif or topology claims. Tier 3 members require read-level
and genomic-context validation before biological interpretation.
