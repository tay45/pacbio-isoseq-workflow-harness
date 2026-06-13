# PacBio Iso-Seq / Kinnex Iso-Seq Analysis Harness

A research-use bioinformatics workflow harness for processing PacBio bulk Iso-Seq and Kinnex bulk Iso-Seq data using PacBio Iso-Seq3, Pigeon, SQANTI3, and cDNA_Cupcake.

This harness is a structured, research-use workflow package designed to make PacBio Iso-Seq analysis more reproducible, reviewable, and easier to adapt to real research projects.

## What This Harness Does

This harness organizes full-length transcript isoform analysis from PacBio HiFi BAM input through:

- Optional Kinnex `skera split`
- `lima` primer/barcode processing
- `isoseq refine` and `isoseq cluster2`
- `pbmm2` alignment
- `isoseq collapse`
- Pigeon prepare, classify, filter, and report
- Optional SQANTI3 QC, ML filtering, and rescue
- Optional multi-sample cDNA_Cupcake chaining

## Who It Is For

This harness is intended for researchers who want a reusable, documented starting point for PacBio full-length RNA isoform analysis.

Supported use cases include:

- Conventional PacBio bulk Iso-Seq analysis
- PacBio Kinnex bulk Iso-Seq analysis
- Isoform collapse and annotation-aware classification
- Research QC review using Pigeon and SQANTI3 outputs
- Multi-sample isoform chaining

## Required Inputs

Core Iso-Seq inputs:

- PacBio HiFi BAM, with QV > 20 recommended
- cDNA primer FASTA
- Reference genome FASTA
- Annotation GTF

Additional Kinnex input:

- Fragment adapter FASTA for `skera split`

Optional SQANTI3 inputs may include tappAS GFF3, CAGE peaks, polyA peaks, polyA motifs, coverage/junction files, short-read FOFNs, and rescue/filtering support files.

See [docs/input_requirements.md](docs/input_requirements.md) for details.

## Quick Start

Copy and edit the example configuration:

```bash
cp configs/config.example.yaml configs/config.yaml
```

Run a dependency preflight:

```bash
python scripts/check_dependencies.py \
  --output-dir /path/to/project/preflight \
  --include-skera \
  --include-sqanti3 \
  --include-chain
```

Run the Iso-Seq / Pigeon workflow:

```bash
python scripts/run_isoseq.py \
  --config configs/config.yaml \
  --output-dir /path/to/project/isoseq_results \
  --threads 8
```

Run SQANTI3 QC, if enabled for the project:

```bash
python scripts/run_sqanti3.py \
  --config configs/config.yaml \
  --output-dir /path/to/project/sqanti3_results \
  --threads 8
```

Generate a post-run manifest and review checklist:

```bash
python scripts/summarize_outputs.py \
  --output-dir /path/to/project/isoseq_results \
  --hashes
```

Use `--dry-run` to preview workflow commands and `--resume` to skip existing expected outputs.

## Key Outputs

Typical outputs include:

- Segmented BAM for Kinnex runs
- `lima` BAM and PBI files
- Refined FLNC BAM
- Clustered transcript BAM and FASTA
- Mapped BAM and mapping report JSON
- Collapsed isoform GFF/GTF/FASTA and abundance files
- Pigeon classification, filtered classification, saturation, and report files
- SQANTI3 classification and filtered/rescue outputs when enabled
- Dependency preflight reports, logs, output manifest, run summary, and review checklist

See [docs/output_files.md](docs/output_files.md) for a fuller output guide.

## Reviewing Results

Recommended review checkpoints include:

- HiFi read quality
- Primer/barcode detection
- FLNC yield
- Clustering output
- Mapping rate
- Collapsed isoform count
- Pigeon classification categories
- SQANTI3 FSM/ISM/NIC/NNC categories
- SQANTI3 ML filter and rescue summaries, when used

See [docs/qc_checkpoints.md](docs/qc_checkpoints.md) and [docs/preflight_and_run_review.md](docs/preflight_and_run_review.md).

## Limitations

This harness is a reusable workflow template, not a turnkey analysis guarantee. Project-specific use may require modification based on sample type, PacBio chemistry, library preparation method, reference files, annotation version, sequencing depth, and biological question.

The harness does not include reference datasets, project-specific parameter presets, workflow-engine orchestration, container images, or automated biological interpretation.

See [docs/limitations.md](docs/limitations.md).

## Research-Use Disclaimer

This workflow is intended for research-use analysis only. It does not provide diagnostic testing, clinical reporting, treatment recommendations, or patient-care interpretation.

## References

- PacBio Iso-Seq: https://github.com/PacificBiosciences/IsoSeq
- PacBio Pigeon documentation: https://isoseq.how/
- pbmm2: https://github.com/PacificBiosciences/pbmm2
- SQANTI3: https://github.com/ConesaLab/SQANTI3
- cDNA_Cupcake: https://github.com/Magdoll/cDNA_Cupcake

## Author

Tae Hyuk Kang, Ph.D.

## Portfolio Purpose

This public portfolio demonstrates workflow-development, QC, validation, documentation, and reproducibility practices in research bioinformatics.

