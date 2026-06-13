# Input Requirements

## Required Inputs

- PacBio HiFi BAM, with QV > 20 recommended
- cDNA primers FASTA
- Reference genome FASTA
- Annotation GTF

Example placeholders:

```text
/path/to/input.hifi.bam
/path/to/cdna_primers.fasta
/path/to/reference.fa
/path/to/annotation.gtf
```

## Read Type

This harness expects PacBio HiFi reads. CLR input must first be converted to CCS/HiFi reads before using this harness.

## Kinnex Input

For Kinnex bulk Iso-Seq workflows, provide a fragment adapter FASTA and set:

```yaml
isoseq:
  run_skera_split: true
```

Example:

```text
/path/to/fragment_adapters.fasta
```

## SQANTI3 Supporting Files

Optional SQANTI3 files may include:

- tappAS-compatible GFF3 annotation
- CAGE peak BED
- polyA peak BED
- polyA motif list
- Coverage or junction support file
- Short-read FOFN
- Reference classification file for rescue
- RandomForest model for rescue

Use project-specific files supplied by the user or selected for the analysis design.

