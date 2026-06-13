# Workflow Overview

This harness is a research-use workflow template for PacBio full-length RNA isoform analysis.

## Stages

1. Input HiFi BAM

   The workflow starts from PacBio HiFi reads. QV > 20 is recommended. CLR reads should be converted to CCS/HiFi reads before using this harness.

2. Optional Kinnex skera split

   Kinnex concatenated reads can be split with `skera split` when `isoseq.run_skera_split` is enabled and a fragment adapter FASTA is provided.

3. lima

   `lima` uses the cDNA primer FASTA to identify primer/barcode sequences and generate Iso-Seq-ready reads.

4. isoseq refine

   `isoseq refine` generates refined full-length non-concatemer reads. The default configuration requires polyA evidence, matching the original workflow intent.

5. isoseq cluster2

   `isoseq cluster2` clusters refined reads into transcript consensus sequences.

6. FASTA conversion

   `bam2fasta` converts clustered transcript BAM output into FASTA output for review and downstream use.

7. Alignment

   `pbmm2 align` maps clustered transcripts to a user-provided reference genome using the `ISOSEQ` preset.

8. Collapse

   `isoseq collapse` collapses mapped reads into isoforms using configurable alignment coverage, identity, and fuzzy-junction parameters.

9. Pigeon prepare / classify / filter / report

   Pigeon prepares sorted annotation/reference inputs, classifies isoforms relative to annotation, filters classification output, and generates reporting files.

10. Optional cDNA_Cupcake chaining

   `chain_samples.py` can chain multiple collapsed sample outputs for cross-sample isoform comparison.

11. SQANTI3 QC / ML filtering / rescue

   SQANTI3 can generate isoform structural categories and quality-control reports. Optional ML filtering and rescue can be enabled when appropriate supporting files and models are available.

## Analysis Behavior

The refactored harness keeps the original core workflow order and tool choices. Analysis-affecting parameters are exposed in configuration rather than changed silently.

