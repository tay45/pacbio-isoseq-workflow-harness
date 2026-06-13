# QC Checkpoints

This harness produces intermediate outputs that should be reviewed before downstream interpretation.

## HiFi Read Quality

Confirm input read count, read length distribution, and read quality. QV > 20 is recommended for the HiFi BAM input.

## Primer and Barcode Detection

Review `lima` logs and removed-read output. Unexpectedly low primer or barcode detection may indicate an incorrect primer FASTA, library design mismatch, or input orientation issue.

## FLNC Yield

Review `lima.refine.filter_summary.json` and `lima.refine.report.csv`. Low FLNC yield can reflect input quality, primer mismatch, polyA requirements, or library preparation effects.

## Clustering Output

Confirm `isoseq cluster2` completed and generated the expected clustered BAM. Review transcript counts and size distribution.

## Mapping Rate

Review `mapping_stats.report.json` from `pbmm2`. Low mapping rate can reflect the wrong reference, sample/reference mismatch, contamination, poor read quality, or overly stringent alignment settings.

## Collapsed Isoform Count

Review collapsed isoform counts and abundance distribution. Extremely low or high counts may indicate upstream failure, annotation/reference mismatch, or parameter choices requiring review.

## Pigeon Categories

Review Pigeon classification categories and filtered classification output. Confirm expected proportions of known and novel transcript classes for the biological system.

## SQANTI3 Categories

Review SQANTI3 FSM, ISM, NIC, and NNC categories. These categories support research QC and should be interpreted with the analysis design and annotation version in mind.

## ML Filter and Rescue Summary

When SQANTI3 ML filtering or rescue is enabled, review the number and categories of isoforms retained, filtered, and rescued. Confirm the training configuration and supporting files are appropriate for the project.

