# holdup design doc

## Overview

holdup offers two distinct computational features: verify and reproduce

- **verify** generates artifacts for the user (or agent) to review and analyze. Three artifacts in early versions:
   1. graph of data flow from raw data all the way to the predictive target and evaluation metrics
   2. graph of steps of preprocessing pipeline (software, functions used, configurations, parameters)
   3. codebase and dependency maps (what packages does the code rely on, what are the versions, and how does the current codebase connect together)

- **reproduce** constructs an environment for a local agent to check the reproducibility of a target result specified by the user. Comes after verify. Specifics tbd

The main user of verify is the author of a model checking their own work. They have the code, the data and the context. Users of reproduce may be authors, internal reviewers or external reviewers.

## Two versions of verify

Both versions are frontends on one deterministic core, so their artifacts are comparable.

| | Agent version | Local version |
|---|---|---|
| Form | Skill for an existing agent harness, which calls the holdup CLI | holdup CLI alone |
| Input | Code only | Code and data |
| AI | The harness's agent | None at first |
| Produces | The three artifacts and code findings, plus the agent's labeled inferences | The three artifacts and code findings, plus data findings |
| Use when | Code can be shared with the agent's provider | Nothing may leave the machine, or the data itself needs checking |

### Core

- Traces the code **statically**: it parses the code and never runs it, so it needs no data or working environment. Runtime tracing may come later.
- Writes one language-neutral graph format (JSON). All artifacts are rendered from it.
- Every node and edge cites a file and line (or notebook cell). Anything the tracer cannot resolve, such as a step chosen at runtime, is marked **unknown**, never dropped or guessed.
- Reports problems visible in code alone, such as preprocessing fitted before the train/test split or tuning on the test set.
- Languages: Python scripts and Jupyter notebooks first, then MATLAB scripts. R and SQL are out of scope for now, so a graph starts at the files the code loads, not at the query that extracted them.
- Notebooks are traced in document order. If saved execution counts show the cells ran in another order, that is a finding.

### Agent version

- The skill tells the agent which artifacts to generate, when to call the tracer, and how to explain the results.
- The agent may fill gaps and add notes. Each addition is marked **inferred** and cites a file and line. It cannot change traced facts, and rendered artifacts show the two differently.
- **Data boundary:** supported only on a code-only checkout, where the data is not present. Code can still carry data through notebook outputs, logs and hardcoded values, so:
   - before the agent reads any code, holdup checks the checkout for data files, logs and notebook outputs, and the skill stops if it finds any
   - holdup never copies notebook outputs into its artifacts
   - hardcoded values cannot be detected reliably, so the author remains responsible for them
- Later: support machines where the data is present, with access blocked by a sandbox or harness deny rules. An instruction in the skill is not enough. The agent environments for reproduce should be designed with this in mind.

### Local version

- Makes no network calls. A local model may be added if we find something useful that rules and statistics cannot do.
- Needs to know column roles: patient ID, outcome, timestamps and split. holdup suggests them from the traced code and column names and writes a config file. The author confirms or corrects it before any data check runs.
- Data checks:
   - **Split contamination:** the same patient or duplicate rows in both train and test
   - **Target leakage:** features that nearly determine the outcome, or were recorded after it
   - **Missingness and quality:** missingness tied to the outcome, impossible values, unit mix-ups, placeholder codes such as -999
   - **Cohort shift and size:** train/test differences, subgroup counts, outcome prevalence, too few events for the number of features
- A check whose required columns are missing is reported as not run.
- Reports can contain patient information, such as small subgroup counts. They stay local and must not be given to the agent version.

## Findings

Each finding has a severity, its evidence (file and line, or columns and counts) and why it matters. Every report also lists what was not checked. holdup never declares a pipeline correct.

## Deployment model

Version 0 (MVP): cli only. The artifacts are generated into a user target directory as htmls, pngs, or ascii plots. Markdown files can be used to communicate potential risks / takeaways.

## Milestones

1. Core for Python scripts and notebooks: graph format, three artifacts, code findings
2. Agent version (skill)
3. Local version (column roles and data checks)
4. MATLAB in the core
5. reproduce

## Validation

In order, widening the scope each time:

1. **Seeded-error pipelines:** small synthetic projects with known mistakes, plus correct versions to measure false alarms. Built alongside milestone 1 and run as tests.
2. **Our own projects:** compare the artifacts with what we know the pipeline does.
3. **Published code:** public repositories from clinical prediction papers. Someone must establish the right answers by hand.

## Open questions

- Local version: how does it get the train and test sets when the split exists only in memory? Static tracing cannot recover the rows. Options are to require saved splits or a split column, or to add runtime tracing.
- Which libraries does the tracer need to know first? pandas and scikit-learn are the assumed start.
- Which agent harness does the skill target first?
- MATLAB: which parser, and do we need live scripts (`.mlx`) as well as `.m` files?
