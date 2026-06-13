# Limitations

This harness is a research-use workflow template for structuring PacBio Iso-Seq and Kinnex Iso-Seq analysis. It is not a substitute for project-specific experimental design, reference selection, parameter review, or biological interpretation.

## Practical Limitations

- Input files, reference FASTA, annotation GTF, and optional SQANTI3 support files must be provided by the user.
- Tool installation and version compatibility depend on the user's Linux/HPC or workstation environment.
- Large Iso-Seq projects may require scheduler integration, storage planning, and runtime tuning.
- The example configuration uses generic defaults and must be reviewed for each project.
- The harness does not currently include a toy dataset, container image, or workflow-engine implementation.

## Analysis Limitations

- Results depend on PacBio chemistry, library preparation, sequencing depth, sample quality, and reference/annotation choice.
- Kinnex runs require correct fragment adapter configuration before skera splitting.
- SQANTI3 ML filtering and rescue require appropriate support files and careful parameter review.
- Multi-sample chaining assumes compatible collapsed outputs across samples.
- Novel isoform categories and filtered outputs require expert research interpretation.

## Not Intended For

This workflow is not intended for diagnostic testing, clinical reporting, treatment recommendations, or patient-care interpretation.

## n2n Genomics Adaptation Support

n2n Genomics can help adapt this harness to real research projects by reviewing study goals, library design, reference resources, analysis parameters, QC outputs, and downstream reporting needs.

