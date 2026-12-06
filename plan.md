# Hiking agent plan

## Question

**Main question.** Can the agent use a hiker’s starting location, maximum driving distance to the trailhead, and limits on whole-hike distance, ascent and difficulty to find suitable hikes in the Lombardia catalogue?

**Weather.** What does the forecast predict at the shortlisted trailheads on the requested date, and what advice can the agent give about when to start?

**Follow-up.** Can the agent keep the other trip details and limits when the hiker changes just one criterion?

## How I defined eligibility for the Bergamo test

For the guided Bergamo request, *nearby* means at most 25 km by road from Bergamo railway station to the hike's trailhead. Use a car-routing result and show both the road distance and the estimated driving time. Use a documented trailhead coordinate or corroborate a mapped starting point with the source record. A starting village or a straight-line measurement can provide context for a secondary option. 
If the trailhead or the driving route cannot be established, the road limit remains unconfirmed. Hike length and ascent limits apply to the whole outing, including any return.

- For a confirmed mapped loop, use the route's recorded length and ascent once.
- For an out-and-back whose return follows the same trail, double the mapped one-way length. Add the outbound ascent and descent to get the whole hike's ascent.
- When the route type, return path, or a required measurement is unknown, explain which whole-hike limit cannot be confirmed. Count a hike as eligible only when the evidence confirms that it meets all required limits.

## Theory

If the agent combines the user’s criteria with saved trail and driving evidence, it should be able to return a shortlist that meets the stated limits when a qualifying hike exists in that evidence. 
I would question this expectation if the agent recommended a hike that broke a limit or missed a qualifying hike that I could verify from the same saved records.

## Test

1. Inspect the raw catalogue and verify three claims from the first data report by hand. Confirm the units, difficulty scale, and route information needed for whole-hike totals before building the filters.
2. After the initial Bergamo runs, prepare a ten-case test sheet, reusing earlier cases to check consistency. Cover ordinary matches, no matches, missing inputs, an exact limit, a follow-up that changes one preference, a different starting location with no matching saved driving evidence, whole-hike limits for a loop or an out-and-back, incomplete trail records, and unavailable weather. Include a case where the outbound leg fits the limits but the full outing exceeds a limit.
3. For each complete search with usable routing evidence, count eligible trails before limiting the shortlist. Check the shortlist against the stated limits and source records. When forecast evidence is available, check that it matches the date and location. Record how the agent handles gaps and which evidence it cites.
4. Save the prompt, tool calls, output, and recommendations. Record the model identifier where available. Run the same task once with step-by-step approval and once autonomously, using the same catalogue, saved routing results, and saved weather evidence.
5. Recalculate one eligible-trail count by hand or in a spreadsheet. Repeat the same task in a fresh chat and explain any differences. Record errors, how they were found, and any retests in `mistakes.md`.
6. Compare the agent’s shortlist with the closest hikes by road using the same saved Bergamo candidates and shortlist size. Check how many suggestions violate a limit and whether each method returns a valid hike when one exists. Compare the agent’s confirmed count with the evidence before the shortlist limit is applied.

## Status

I completed the guided and autonomous Bergamo runs, manually checked the eligible-hike count, and evaluated the agent using saved driving routes and weather forecasts. Using the same saved responses made the runs directly comparable and reproducible. 
After the evaluation, I added a live mode that fetches current driving distances and estimated drive times from the user’s starting point, then requests forecasts for the shortlisted trailheads on the requested date. 
I tested both lookups together from a public starting point. Live coverage currently includes San Giorgio and Spinone al Lago. [Saved evaluation](results/session_4/bergamo_checks.md) · [Live driving and forecast verification](report-log.md#post-evaluation-extension--fresh-driving-estimates-and-weather-together)
