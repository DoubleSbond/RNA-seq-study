# Midgut RNA-seq methods for the P. hoenei manuscript

**Analysis version 1.0 · 15 December 2026**

This is the reference workflow for the dandelion versus mulberry comparison in *Perigrapha hoenei*. It defines the units and decisions used for new figures. The [CYP workflow](workflow.md) describes the history of family discovery and prioritization. Its earlier transcript-level screens remain separate from the gene-group analysis here.

## 1. Libraries and read provenance

The sequencing report specifies TruSeq Stranded mRNA libraries and paired-end sequencing on an Illumina NovaSeq X at 2 × 151 nt. The design comprises three paired-end larval midgut libraries per diet. Keep each library separate for quantification. Check the experimental record for pooling, biological independence and batch allocation before interpreting the diet coefficient. The fitted design contains only diet.

| Operation | Input | Checks and reporting |
| --- | --- | --- |
| Read QC | Raw and trimmed mate pairs | Check pair counts, mate IDs, sequence and quality lengths, and decoded gzip payloads against the current raw files. Report Q30 and GC from fastp 0.23.4 reports. Pool counts before calculating pooled percentages. |
| Joint assembly | Trimmed mates from both diets | Assemble with Trinity 2.15.1. Retain the complete final FASTA, including records below 200 nt, and the gene-to-transcript map. Compute lengths, GC and N50 on all transcripts. |
| Sample quantification | Raw mates for each library | Use the separate Salmon 1.10.2 quantifications against the common transcriptome. The saved commands specify automatic library type detection (`libType A`). Divide mapped fragments by Salmon-processed fragments. Check target names, lengths and index hashes for every library. |

The assembly and quantification branches use different read inputs. Report trimming retention and Salmon mapping independently. The historical Salmon filenames and processed counts support the input classification. The historical paths were unavailable during audit. The delivery report counts R1 and R2 separately. Match by sample ID, divide total reads by two for paired fragments and check that total bases equal 151 times the number of individual reads. Compare raw GC and Q30 at the precision reported by the provider. Report the provider Q20 separately.

For file-level verification use the original compressed mate files. Compare each byte count and MD5 with the provider list and each SHA-256 with the pinned input manifest. Record the result separately from the summary comparison. A match on present-day files does not establish the identity of unavailable historical input paths. Keep delivery links and per-file digests private.

## 2. Assembly completeness and units

Use BUSCO 5.4.3 in eukaryotic transcriptome mode with insecta_odb10 (2024-01-08). Count each marker once by its original BUSCO status. For duplicated markers, strip coordinates from the sequence labels and count the distinct Trinity groups they span. This secondary check preserves the original BUSCO classification.

A Trinity gene group is the expression unit. Validate transcript membership against the assembly map. For these identifiers, remove only the terminal `_i<number>` from a transcript ID. Keep each predicted peptide ID distinct, including its `.p<number>` suffix, until ORF evidence is joined. Assembly groups and BUSCO duplication do not establish genomic copy numbers.

## 3. Evidence for predicted functions

1. **Sequence checks.** Compare the TransDecoder peptide set and the InterProScan input by identifier and sequence after case and terminal-stop normalization. Check sequence checksums for Pfam hits. Report peptide, transcript and group coverage separately.
2. **Swiss-Prot hits.** Search proteins with DIAMOND BLASTP in sensitive mode, retaining up to ten targets per query at E ≤ 1e−5. Among saved hits require identity ≥30% and both query and subject coverage ≥50%. Compute each coverage from its own inclusive span, `(abs(end - start) + 1) / sequence_length`. Rank after filtering. Keep all eligible hits tied at the highest reported bit score. This rule reproduced the archived hit set.
3. **Direct GO assignments.** For each ORF take the intersection across all selected Swiss-Prot accessions. A selected accession without a local GO mapping contributes the empty set. Take the union across ORFs in a group and combine with InterPro-derived terms. Preserve accession, ORF and source support. Record whether dual-source evidence shares an ORF.
4. **GO screening.** Use go-basic dated 2025-10-10, computed taxon constraints, taxon groupings and the lineage of NCBI taxon 2979797. Set aside obsolete, do-not-annotate and taxon-conflicting direct annotations. Map eligible alternative IDs to primary IDs and deduplicate group–term pairs. Distinguish absence of a listed rule from a tested rule with no detected conflict. These direct sets do not include ancestor propagation.
5. **KEGG Orthology.** Run KOfamScan in detail format. Verify correspondence of profile IDs and the list parsed by the installed software, including the first data row. A missing header was restored without changing model rows. A control reproduced the original detail rows. Combine validated earlier chunks and repaired chunks, checking one occurrence per query across the input partitions. Retain only starred assignments and deduplicate ORF–KO pairs before group aggregation. Keep multiple KOs visible. Historical pathway links are excluded from inference until the mapping release is established.

For CYP, distinguish any KO in a candidate group from a KO on an ORF carrying Pfam PF00067. A group may contain distinct predicted proteins. A homology label alone cannot establish substrate specificity or a detoxification mechanism.

## 4. Differential expression

Import the six Salmon `quant.sf` files with tximport using the validated transcript-to-group map, `countsFromAbundance = "lengthScaledTPM"` and `dropInfReps = TRUE`. Use `DESeqDataSetFromTximport` with design `~ condition`. The following extract fixes the direction and the primary selection rule. The input metadata rows must match the count columns.

```r
stopifnot(identical(colnames(txi$counts), rownames(meta)))
meta$condition <- factor(meta$condition, levels = c("Mul", "Dan"))
dds <- DESeq2::DESeqDataSetFromTximport(txi, meta, ~ condition)
dds <- dds[rowSums(DESeq2::counts(dds)) >= 10, ]
dds <- DESeq2::DESeq(dds)
res <- DESeq2::results(dds, contrast = c("condition", "Dan", "Mul"),
                       alpha = 0.05, pAdjustMethod = "BH")
eligible <- !is.na(res$padj)
significant <- eligible & res$padj < 0.05
primary <- significant & abs(res$log2FoldChange) >= 1
```

Positive log2 fold changes indicate higher expression on dandelion. Test against zero change. Apply the effect-size screen to unshrunk estimates after transcriptome-wide FDR control. Preserve exclusions, missing raw P values and missing adjusted P values separately. Use the transcriptome-wide adjusted P values for family subsets. Keep any alternative alpha extraction separate from the primary results.

## 5. Figure and table conventions

- **Abundance.** Sum isoform TPM within each group and check against imported abundance. Keep the individual library values. For each diet report the arithmetic mean and sample SD. CV is SD divided by the mean, undefined for a zero mean. Label percentages and specify any abundance gate. Inspect individual values alongside group means.
- **Sample PCA.** Use log2(normalized counts + 1) for the fitted groups, select the 500 highest row variances, then center features without scaling for PCA of libraries. Record other transforms or feature sets as separate analyses.
- **Heatmaps.** Record sample order, expression transform, row scaling, distance and linkage. A row-standardized display shows relative patterns. Use a separate scale for absolute abundance.
- **Functional comparisons.** Start with groups having adjusted P values. Apply identical database or namespace coverage rules to the foreground and universe. State the resulting denominators before testing. Cross-species analyses require their own reference versions, tissue and diet metadata, and comparable annotation rules.
- **Reproducibility.** Refit from archived quantifications and compare sample design, mappings, group membership, six TPM columns, missingness, statistics and directional exports. The independent refit used R 4.3.3. The reported comparison used relative tolerance 1e−7 and absolute tolerance 1e−12. Record a source digest, input paths, plotting code revision and figure data for each output. Write derivatives outside the frozen source tree.

The private snapshot contains original model exports, a refit, annotation evidence and a checksum manifest. Raw reads remain external. The [data policy](external_archive_policy.md) describes public archive boundaries.
