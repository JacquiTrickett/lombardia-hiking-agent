# Hiking agent plan

## Question

For a specified location, hiking date, and set of limits on hike length, difficulty, and ascent, which trails in the Lombardia catalogue are eligible? When forecast evidence is available, how does it affect the recommendation? Can the agent retain the original constraints when the hiker changes one preference?

For the guided Bergamo request, *nearby* means at most 25 km by road from Bergamo railway station to the hike's trailhead. Use a car-routing result and show both the road distance and the estimated driving time. Use a documented trailhead coordinate or corroborate a mapped starting point with the source record. A starting village or a straight-line measurement can provide context for a secondary option. If the trailhead or the driving route cannot be established, the road limit remains unconfirmed. Hike length and ascent limits apply to the whole outing, including any return.

- For a confirmed mapped loop, use the route's recorded length and ascent once.
- For an out-and-back whose return follows the same trail, double the mapped one-way length. Add the outbound ascent and descent to get the whole hike's ascent.
- When the route type, return path, or a required measurement is unknown, explain which whole-hike limit cannot be confirmed. Count a hike as eligible only when its required limits can be checked.

## Theory

Filtering the catalogue by the hiker’s stated limits before ranking should produce fewer recommendations that violate those limits than ranking by proximity alone. Using source records should also help the agent report trail attributes accurately.

The theory would be challenged if the constraint-based agent returned the same or a higher share of trails that violate a limit. I’ll also check how often it returns a trail when an eligible match exists, so an empty result only counts as correct when the evidence supports it.

## Test

1. Inspect the raw catalogue and verify three claims from the first data report by hand. Confirm the units, difficulty scale, and route information needed for whole-hike totals before building the filters.
2. Before formal evaluation, define ten requests covering ordinary matches, no matches, missing inputs, an exact limit, a follow-up that changes one preference, whole-hike limits for a loop or an out-and-back, incomplete trail records, and unavailable weather. Include a case where the outbound leg fits the limits but the full outing exceeds a limit.
3. For each complete request, count eligible trails before limiting the shortlist. Check the shortlist against the stated limits and source records. When forecast evidence is available, check that it matches the date and location. Record how the agent handles gaps and which evidence it cites.
4. Save the prompt, model identifier, tool calls, output, and recommendations. Run the same task once with step-by-step approval and once autonomously, using the same catalogue, saved routing results, and saved weather evidence.
5. Recalculate one eligible-trail count by hand or in a spreadsheet. Repeat the same task in a fresh Codex chat and explain any differences. Record errors, how they were found, and any retests in `mistakes.md`.

## Status

The original Lombardia trail files, initial inspection, hand checks, and data dictionary are in place. The straight-line guided filter run is saved. The revised road-distance limit and estimated driving time have been approved. The road-based filter run is pending.
