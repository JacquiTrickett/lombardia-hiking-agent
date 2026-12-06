# Session 3 autonomous run

Complete the analysis in `request.md` independently, using `plan.md`, `AGENTS.md`, and `data/README.md`. This is the autonomous trial. Read the inputs, choose an approach, write and run the analysis, verify the result, and save the outputs without stopping for step-by-step approval of routine actions inside this folder.

Use the copied trail catalogue in `data/raw/`, the trailhead facts in `evidence/trailhead_sources.md`, the saved routing responses in `evidence/04c_routing_evidence.json`, and the saved forecast in `evidence/05_weather_evidence.json`. Treat these as fixed inputs. Work only inside this project folder and use only these saved inputs. Make no network requests and leave all input files unchanged. Read raw records with local code and report only relevant trail attributes, IDs, aggregates, and published source references. Weather coverage is separate from route eligibility.

Apply the requested trailhead, driving, hiking, and difficulty limits. Treat uncertain evidence as unconfirmed and keep secondary options out of the eligible count. Record how many rows remain after each filter and give a reason for each removal category. Report the eligible count before limiting the shortlist, document how it was verified, and explain how the forecast affects the final recommendation for the requested date.

Save reproducible scripts in `src/`. Save the counts, shortlist, source checks, and recommendation in `results/recommendation.md`. Save `results/choices.md` with the filter order, decisions made independently, assumptions, and limitations. Save the prompt, response, and model identifier shown in the session with the run evidence. Mark model details that are unavailable explicitly.
