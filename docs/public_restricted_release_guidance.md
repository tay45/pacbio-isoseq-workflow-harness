# Public vs Restricted Release Guidance

## Public GitHub Content

Recommended public content:

- README
- Workflow overview
- Input and output documentation
- Example config files
- Example commands
- Research-use template scripts
- Dependency preflight and output manifest utilities
- Toy/example dataset, if a small redistributable dataset is available
- QC checkpoint descriptions
- Troubleshooting guidance that uses generic paths and project-neutral language

## Restricted Content

Recommended restricted content:

- Restricted project report templates
- Non-public troubleshooting playbooks
- Restricted reference resource locations
- Project-specific parameter presets
- Unpublished project-specific logic
- Restricted QC decision frameworks
- Any credentialed, licensed, controlled, or non-redistributable resource

## Release Checklist

- Confirm no restricted paths or hostnames are present.
- Confirm all examples use generic placeholders.
- Confirm dependency installation guidance is portable.
- Confirm README includes the research-use disclaimer.
- Confirm no diagnostic, treatment, reporting, or patient-care claims are made.
- Confirm scripts fail clearly when required files or tools are missing.
