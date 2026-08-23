# P. hoenei detoxification-family final curation (2026-08-23)

## Outcome

The broad CarE, GST, UGT, SULT and ABC screen contained 136 Trinity genes. Evidence-tiered curation retained 95 genes in the final working set and 94 in the canonical detoxification set.

| Family | Broad | T1 core | T2 partial | T2 non-transporter | T3 special origin | Excluded | Working | Canonical detox |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| CarE | 20 | 20 | 0 | 0 | 0 | 0 | 20 | 20 |
| GST | 20 | 10 | 2 | 0 | 0 | 8 | 12 | 12 |
| UGT | 36 | 13 | 7 | 0 | 3 | 13 | 20 | 20 |
| SULT | 11 | 6 | 2 | 0 | 0 | 3 | 8 | 8 |
| ABC | 49 | 30 | 4 | 1 | 0 | 14 | 35 | 34 |

The three baculovirus EGT-like UGT candidates are preserved as `T3_special_origin` for contamination or horizontal-transfer follow-up. ABCF is a legitimate soluble ABC-family ATPase and is retained in the working set but excluded from the canonical transporter/detox count.

## Reproducible workflow

1. Start from `detox_gene_tpm_annotation_master.tsv`, which joins six-sample TPM values to domain, family-reference, profile-HMM, Swiss-Prot and motif evidence.
2. Run `scripts/python/finalize_detox_gene_families.py` into a new versioned output directory. The program refuses an existing output directory.
3. Review `noncore_decision_audit.tsv`; every non-T1 candidate has an explicit tier, decision and rationale.
4. Use the generated family canonical/working ID lists with `scripts/python/extract_fasta_by_gene_ids.py` to export peptides, CDS and transcripts. The extractor refuses existing outputs and reports requested, represented and missing gene counts plus SHA256.
5. Build the final audit workbook with `scripts/js/build_final_curation_workbook.mjs`. Its expression summaries are formulas calculated directly from the six TPM columns.

## Interpretation limits

- The refinement establishes defensible family membership; it does not claim official orthology-based gene names.
- `T2_valid_partial` genes are biologically supported family members with incomplete representative models.
- Excluded GST candidates include other GST-fold proteins rather than canonical detoxification GSTs.
- UGT and ABC broad screens deliberately favored sensitivity, so their exclusion rates are expected.
- Final subfamily nomenclature should be assigned only after reference-augmented phylogenetic analysis and manual topology review.

The full row-level tables, sequence exports, workbook, QC summaries and checksums are stored in the private analysis archive rather than the public methods repository.
