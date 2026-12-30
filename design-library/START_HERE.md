# Start here · Room for Coffee design library

Use these records to study the design of real spaces and learn how to explain a spatial decision with a photograph, sketch or diagram. The archive carries the evidence and reasoning between projects and agents.

## Choose the next laureate

[Open the rotation](spatial/rotation.md) before selecting the café. Study the newest unused Pritzker profile and work back to 1979. Read one exact view and describe a single architectural decision. Turn it into a question someone could answer over coffee. Find a real setting where the evidence makes that decision visible. Separate the architect of the reference from the designer of the coffee space. Verify both when they coincide.

Keep joint laureates together. The independent 1988 awards have separate entries. Earlier credits count. A proposal stays open until the finished case enters the archive. If evidence for the proposed café is thin, change the café and keep the same lesson. With each episode, add newly verified views, prioritising missing drawings and credits. Keep the accompanying graphic lesson distinct.

## Before storyboarding

Follow the [design brief](visual-brief.md) and inspect the [inspiration examples](https://github.com/wilsonweng-enwaken/coffee-editorial-portfolio/tree/main/coffee-scenery/inspiration/websites/examples) before choosing a visual treatment. Pair the architectural question with an explicit graphic decision. Check the actual panels against the seven visual categories and save the results with the existing spatial study.

## Read a case for the problem you have

1. Open the [principles index](principles.md) and name the spatial decision you are trying to make.
2. Choose a comparable case from the [case index](README.md). Read the built site evidence, the architectural precedent and any separate daily reference. A dated daily reference can help with the way you draw the idea.
3. Open the exact finished panel. Read **Transfer to another space**, **Try it** and **Evidence** together. Match conditions such as occupancy, climate, scale and operating hours before deciding what transfers.
4. Make a quick plan, section or mock-up for the new brief. Check it with a real route, seat, surface, light source or listening position. Record what would require a site survey or a performance test.
5. Verify local requirements, user needs and actual dimensions. Test assumptions that affect access, building performance and operations.

## Capture a new study

| Record | What to save |
| --- | --- |
| Site | Place, use, documented authorship, observation date, spatial question and source |
| Precedent | Architect or team, project, date, exact drawing or photograph, source link and what was learned |
| Daily reference | Exact link and frame or timestamp, creator, date checked, observed technique and relevance |
| Application | Finished panel number and file, principle, what the reader can see, what the case suggests and what needs checking |
| Review | Test in a second space, refinements from feedback, image credits, reuse terms and the verified portfolio revision |

Keep missing creator, date or daily-link attribution explicit. Link to original source images unless their reuse terms are documented. Use original analysis and credited episode artwork for examples.

## Read the structured catalog

[catalog.json](catalog.json) supplies stable category IDs, practice references and one record per episode. Each episode has daily, precedent and applications records. An application identifies the exact panel path, category IDs, evidence type, illustrated observation and its limits. Paths in the catalog are relative to the repository root. The galleries contain original captions and image credits.

## Posting format from episode 007

Prepare the carousel, caption, hashtags and per-panel alt text. Produce a photo essay on explicit request. The previous episodes retain their published photo essays.


## The spatial index

Use the [framework](spatial/framework.md) to compare two cases. [Daily studies](spatial/daily.md) carry a visual observation, panel and untested exercise for each category. Search the [source list](spatial/precedents.md) by reference ID or project. Portfolio studies are separate from documented influences.

### Adding a daily example

1. Record the date, venue, evidence and use rights in the story. Add the study and ordered panel paths to [the main catalog](catalog.json). Keep existing IDs stable.
2. Add a record in [daily.json](spatial/daily.json) using the Venice example. Note the key panel, related portfolio ID, the date and basis of the review and seven visual checks. Preserve earlier versions in Git history. Label later comparisons.
3. Check [framework.json](spatial/framework.json) for a relevant second case. Confirm the links in the story, the image credits and the evidence limits. Update editorial dates, featured drawing and overview counts as necessary.
4. From the repository root run `python3 design-library/spatial/refresh.py` and then repeat with `--check`. The build validates topic, panel, year and reference links and regenerates the daily pages and public reader from the JSON. Review a small screen and desktop before publishing. The public build uses the credited story panels and links to third-party sources. Keep any private study images outside the repository.
