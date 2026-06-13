# Recommended Improvements Beyond the Original Code

## A. Implemented Now

| Issue found | Why it matters | Suggested improvement | Implemented | Result impact |
| --- | --- | --- | --- | --- |
| Legacy README content and non-public paths | Public repositories should use generic examples and reusable project language | Rewrite all public documentation with generic examples and n2n Genomics positioning | Yes | Usability/reproducibility only |
| Fixed output names embedded throughout scripts | Hard-coded names make reuse and review harder | Centralize prefixes and output paths in config-driven runners | Yes | Usability/reproducibility only unless users change exposed parameters |
| Shell-string command execution | Shell strings are harder to quote safely and debug | Use `subprocess.run` with argument lists | Yes | Usability/reproducibility only |
| Minimal input validation | Failures happen late and can be difficult to interpret | Validate required files and tools before running major steps | Yes | Usability/reproducibility only |
| Limited output checks | Missing intermediate outputs may cascade into unclear errors | Check expected outputs after major steps | Yes | Usability/reproducibility only |
| No dry-run mode | Users cannot easily inspect commands before execution | Add `--dry-run` | Yes | Usability/reproducibility only |
| No resume behavior | Partial reruns can waste compute and increase operator burden | Add `--resume` for predictable expected outputs | Yes | Usability/reproducibility only |
| SQANTI3 config was flat and mixed with chaining | Configuration was harder to review | Add structured `project`, `inputs`, `isoseq`, `pigeon`, `sqanti3`, and `chain` sections | Yes | Usability/reproducibility only |
| Chaining helper used `os.system` and weak validation | Chaining failures could pass silently | Validate sample files and use `subprocess.run` | Yes | Usability/reproducibility only |
| No dependency preflight report | Missing tools or version drift can waste compute time | Add `scripts/check_dependencies.py` with TSV and JSON reports | Yes | Usability/reproducibility only |
| No standardized output manifest | Review and handoff are harder without a file inventory | Add `scripts/summarize_outputs.py` to generate `output_manifest.tsv` and `run_summary.json` | Yes | Usability/reproducibility only |
| No run-review checklist artifact | Review steps can vary across runs | Generate `run_review_checklist.md` as a research-use review aid | Yes | Usability/reproducibility only |
| No public CI smoke check | Public examples can drift as scripts evolve | Add GitHub Actions static help-output check | Yes | Usability/reproducibility only |

## B. Recommended But Not Implemented

| Recommendation | Why it matters | Result impact |
| --- | --- | --- |
| HTML report generation for the whole harness | Gives users one reviewable run artifact | Usability/reproducibility only |
| MultiQC-style summary | Helps compare sample-level metrics | Usability/reproducibility only |
| Docker or Apptainer containerization | Reduces dependency drift across compute environments | Usability/reproducibility only |
| Nextflow or Snakemake conversion | Adds formal workflow scheduling, caching, and provenance | Usability/reproducibility only if defaults remain unchanged |
| Toy test dataset | Enables public CI without large data | Usability/reproducibility only |
| CI command validation with toy data | Prevents workflow examples from drifting beyond help-output checks | Usability/reproducibility only |
| Minimum supported version policy | Helps users decide when tool-version differences require review | Usability/reproducibility only unless enforced defaults change |
| Sample-level QC dashboard | Improves review of multi-sample studies | Usability/reproducibility only |
| Publication-ready summary table | Helps users report methods and high-level counts consistently | Usability/reproducibility only |
| Optional parameter presets for specific library preparations | Could make common workflows easier, but presets may affect results | Analysis-affecting; recommend only as opt-in profiles with documentation |

## C. Should Remain Restricted For n2n Genomics Service Use

| Item | Why it should remain restricted |
| --- | --- |
| Restricted project report templates | They may encode delivery formats and review processes that are not part of the public harness |
| Non-public troubleshooting playbooks | They may contain procedures not intended as public documentation |
| Restricted reference resource locations | Public users should provide or configure their own reference files |
| Project-specific parameter presets | These may depend on confidential study context |
| Unpublished project-specific logic | Public harness behavior should stay transparent and general |
| Restricted QC decision frameworks | Public docs can describe checkpoints without exposing non-public review frameworks |

## Notes On Analysis Behavior

The implemented changes do not intentionally alter core analysis behavior. The original command sequence and default key parameters are preserved, while parameters are now configurable. Analysis results can differ if users intentionally modify configuration values such as polyA requirements, collapse thresholds, skera splitting, or SQANTI3 filtering/rescue settings.
