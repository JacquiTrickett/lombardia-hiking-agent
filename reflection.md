# Reflection on building and checking my hiking agent

I have always enjoyed hiking, but choosing a new route can be very time-consuming. 
I often find a trail that looks good and then realise it’s too far away, there’s more climbing than I want, or the weather doesn’t suit the day I’m free. 
I built an agent that could save people planning a hike some time. 
Someone enters their starting location, hike date, maximum driving distance, whole-hike distance and ascent limits, and preferred difficulty. The agent returns a short list of trails matching these criteria, as well as weather advice when a forecast is available. 
I tested the agent with trail data from the Lombardia region (SDA4 trail records from the public OSM2CAI API), however, the agent could easily be adapted to include other regions. 

During my initial guided run, I found that I had to be more precise about defining hike distance, ascent, driving distance, and difficulty levels. 
Initially the agent used hike distance and ascent as the measurements recorded in the dataset, but did not account for whether the route was a loop or out-and-back, in which case distance would need to be doubled and descent added to the ascent measure on the return journey. 
Additionally, the initial proximity check measured straight-line distance from the starting location to the trail head, which can underestimate the actual driving distance. I switched to road distance and used straight-line estimates only as a secondary measure. 
Difficulty scale was defined in the data by the CAI's grading system (T: easy, E: harder). I needed to create difficulty bands that would account for a numeric (1-10) or qualitative (easy, moderate, hard) inputs. 

My hand check agreed with the final Bergamo recommendation, but comparing the two runs showed mistakes in how they decided which hikes qualified.
After the autonomous run and further tests, I found a further four mistakes that had not been obvious in the initial guided and manual check:

1. The guided run treated a trail as a loop because the catalogue marked it as a round trip and the first and last points in the file matched. Once the pieces were joined in walking order, the saved path showed no return. (Listing B → C before A → B makes the file start and end at B, even though the walk runs from A to C).
2. The autonomous run rejected the Monte Magno trail because its filter expected a simple ring. Monte Magno is more of a lollipop-shaped route (with a path into the loop and the same path back out), and the filter rejected that shared approach. 
3. The agent called two trails disconnected because it only looked for joins at the ends of the mapped pieces. In both cases, the end of one piece joined a point in the middle of another. The trails were connected, but their branches made the route unclear to the agent.
4. When the initial prompt's 25 km distance to hike parameter was raised to 26 km, and everything else kept the same, Spinone al Lago (25.2108 km away), now qualified alongside San Giorgio. The saved list sorted by file number so put Spinone first. The displayed shortlist, however, put San Giorgio first because it was closer. Both lists contained the same two hikes, but the check read the different order as an error. The fix was to check which hikes qualified and then check the display order separately. 

Due to these errors, I would be wary of using the agent for trails that are more complicated than a simple loop or an out-and-back. However, when the route was clear and the measurements were available, the agent returned hikes that met my distance and ascent criteria.
Verification showed that driving distances matched the saved evidence, however, if I were using public transport, I would check the routes and timetables separately, as the agent currently only uses car routes.
Overall, I’d still use the agent to save time by narrowing down my options and checking the forecast. I’d take a closer look at a recommendation if the hiking route were complicated or if I planned to reach the trail head by public transport.

