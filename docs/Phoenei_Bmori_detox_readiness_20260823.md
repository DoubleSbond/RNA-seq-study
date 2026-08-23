# P. hoenei and B. mori detoxification-data readiness (2026-08-23)

Both species now have auditable CarE, GST, UGT, SULT and ABC membership tables linked to six-sample midgut TPM data.

| Species | Analysis basis | Selected genes | Working genes | Canonical detox genes | Expression level |
|---|---|---:|---:|---:|---|
| *P. hoenei* | de novo transcriptome; domain, HMM, homology, motif and Swiss-Prot evidence | 136 | 95 | 94 | Trinity gene TPM |
| *B. mori* | RefSeq GCF_ASM3026992v2 gene/product annotation | 152 | 139 | 123 | gene TPM summed from RefSeq transcript TPM |

## B. mori family counts

| Family | Annotated genes | Working genes | Canonical detox genes | Excluded genes |
|---|---:|---:|---:|---:|
| CarE | 42 | 42 | 29 | 0 |
| GST | 25 | 25 | 25 | 0 |
| UGT | 30 | 30 | 30 | 0 |
| SULT | 21 | 8 | 8 | 13 |
| ABC | 34 | 34 | 31 | 0 |

CarE cholinesterases and ABCF soluble ATPases remain valid family members in the working set but are not counted as canonical detoxification genes. Thirteen non-cytosolic or extracellular-pathway SULT annotations are excluded from the detox SULT set.

## Comparison boundary

The two datasets are ready for family-level expression ranks, distributions and candidate prioritization. Raw TPM ratios must not be interpreted directly as species or feeding-habit effects because the reference types, aggregation units and experimental designs differ. A matched reprocessing design is required for formal cross-species differential inference.

The complete row-level B. mori tables, audit records, input checksums and workbook are archived in the private repository. Public GitHub retains the reproducible classification script, workbook builder and this methods summary.
