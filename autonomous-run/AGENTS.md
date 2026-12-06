# AGENTS.md — Standing Instructions

Operating rules for the agent working in this repository.

## Project layout

```
my-analysis/
├── AGENTS.md      standing instructions for the agent (this file)
├── plan.md        question, theory, and the test that will be run
├── data/raw/      the dataset exactly as given; never edited
├── data/derived/  everything the code makes from the raw data
├── src/           data-processing scripts and reusable tool modules
├── results/       every table and figure, each made by one script
└── mistakes.md    where the agent went wrong, and how it was found out
```

## Data reference

See `data/README.md` for source files, field definitions, units, and missing values.

## Rules

## Required starter rules

1. Never modify anything in data/raw/.
2. After every filter, merge or drop, print the number of rows and the reason.
3. Every number in a write-up comes from a file in results/; name the script that made it.
4. Follow plan.md. Ask before changing anything in it, and list every analysis choice you make.
5. Fix random seeds, and log the prompt, output and model name of every model call.
6. No causal claims unless the design supports them. Say "I am not sure" when you are not.

## Additional project rules
