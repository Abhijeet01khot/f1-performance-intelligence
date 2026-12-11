# What decided the 2025 Formula 1 championships?

Lando Norris won the drivers’ title by two points. McLaren won the constructors’ title by 364. The difference between those margins is the story of the season. Max Verstappen nearly matched Norris individually, while Oscar Piastri contributed another 410 points to McLaren and led the drivers’ standings for 15 consecutive weekends.

This report covers 24 Grands Prix and six sprints, with 21 drivers and 10 constructors. Points include the final classifications used in the verified standings. A round ends after its Grand Prix. The SQL views, notebook and Power BI report use the same underlying results, so their agreement checks the calculations across tools. [MySQL view definitions](../sql/03_analytical_views.sql) · [Executed EDA notebook](../notebooks/f1_2025_exploratory_analysis.ipynb) · [Power BI dashboard](../F1_Performance_Intelligence_2025.pbix)

## How the drivers’ title changed hands

**1. Mexico reversed the lead between the McLaren drivers.** After round 19, Piastri led Norris 346–332. After round 20 in Mexico City, Norris led 357–356. Norris gained 25 points to Piastri’s 10 that weekend, enough to erase a 14-point deficit and take a one-point lead. Piastri had led after every round from 5 through 19. These are end-of-weekend standings, so they cannot show a lead change during a race.

**2. Verstappen gained 86 points on Norris after Hungary.** At round 14, Norris had 275 points to Verstappen’s 187. Over the final ten weekends Verstappen scored 234 to Norris’s 148, reducing their gap from 88 to two. Piastri was ahead of both on 284 in Hungary. The 88-point figure therefore describes Verstappen’s deficit to the eventual champion, not his deficit to the leader, which was 97.

**3. The two largest swings between Norris and Verstappen cancelled each other out.** Austria moved their gap 25 points toward Norris. Las Vegas moved it 25 toward Verstappen. Both swings exceeded the eventual title margin more than twelvefold. Their equal size illustrates why assigning the title to either weekend alone would be misleading. The swing measures the change in points gap, without attributing that change to pace, reliability or strategy.

**4. Norris’s podium frequency helped offset Verstappen’s extra win.** Verstappen won eight GPs to Norris’s seven. Norris reached the podium 18 times in 24 starts (75.0%), compared with Verstappen’s 15 in 24 (62.5%). That translates into 11 non-winning podiums for Norris and seven for Verstappen. Norris ultimately scored five more GP points. Podium counts alone cannot explain the entire difference because finishes outside the top three also score.

*Evidence for findings 1–4:* `vw_championship_progression`, `vw_driver_performance` and the notebook’s weekend-gap analysis. Use **Championship Progression** for the running totals and **Driver Performance** for wins and podiums.

## Where the constructors earned their points

**5. McLaren’s two drivers contributed almost equally to its 364-point margin.** Norris earned 423 of McLaren’s 833 points (50.8%), and Piastri earned 410 (49.2%). Each driver individually exceeded fourth-placed Ferrari’s entire 398-point total. McLaren’s margin over Mercedes was 351 points in GPs (775–424) and another 13 in sprints (58–45). This measures the scoring depth of the two entries. It cannot separate car performance from driver performance.

**6. Red Bull had the drivers’ runner-up but finished third as a constructor.** Verstappen supplied 421 of Red Bull’s 451 points (93.3%). Its other entries contributed 30, all scored by Yuki Tsunoda. Mercedes reached 469 through George Russell’s 319 and Kimi Antonelli’s 150, finishing 18 ahead of Red Bull. Team attribution matters here: Tsunoda scored a further three points for Racing Bulls, which belong in his personal total of 33. The contribution comparison reflects each driver’s actual time with the team.

*Evidence for findings 5–6:* `vw_constructor_standings` and GP and sprint points grouped by the constructor recorded for each session. Use the **Constructor Championship** contribution table to inspect the team splits.

## Qualifying, recovery and consistency

**7. Qualifying was a strong guide to finishing order, with substantial movement still possible.** Across 418 matched entries, the Spearman rank correlation between qualifying and finishing position was **0.775**. **58.9%** finished within two places of qualifying, leaving roughly four in ten who moved at least three places. The sample requires a numeric qualifying position and a GP status of Finished or Lapped. It excludes retirements and other non-completions. Shared car performance can influence both results, and grid penalties can change where a driver actually starts.

**8. Nico Hülkenberg gained the most places from the starting grid on average.** He gained **3.65 places** per eligible finish across 20 completed GPs. Oliver Bearman averaged 3.48 across 21 and Alexander Albon 3.25 across 20. Hülkenberg’s average finish was P11.40, with nine top-ten results across those 20 finishes. The calculation uses grid position minus finish and excludes non-completions. It also gives drivers starting further back more room to improve. A place gained is not necessarily an on-track overtake.

**9. Norris had the tightest spread of completed finishes.** Among drivers with at least 12 completed GPs, his finishing positions had a sample standard deviation of **1.45 places** around an average of P2.24. Piastri’s corresponding figures were 1.97 and P2.77. Norris sustained a narrow range near the front in the 21 races he completed, but three of his 24 starts fall outside this statistic. The 12-finish threshold excludes short campaigns from the comparison.

**10. Russell paired a full season of completed races with nine podiums.** He completed **24 of 24 starts**, averaged P4.54, and earned 319 points. Antonelli completed 20 of 24, averaged P8.20 in those finishes, and earned 150 points. Russell therefore supplied 68.0% of Mercedes’s points. The averages use different numbers of finishes, while championship points cover both GPs and sprints. Neither measure identifies the cause of a teammate’s non-completion.

*Evidence for findings 7–10:* `vw_race_performance`, `vw_qualifying_performance`, `vw_driver_performance` and the notebook’s matched-pair and consistency analyses. **Qualifying Performance** plots driver averages. The 0.775 correlation comes from individual driver–race pairs in the notebook, a different level of detail. **Driver Performance** shows grid recovery and podiums.

## What the six sprints changed

**11. Sprint scoring cut Norris’s advantage over Verstappen from five points to two.** The six sprints awarded 216 of the season’s 2,640 points (8.2%). Norris led Verstappen 394–389 on GP points, while Verstappen led 32–29 in sprints. Piastri also earned 29 sprint points, so the entire 13-point gap between the McLaren drivers came from GPs. This decomposition holds actual GP results fixed. It cannot predict how teams would have raced under a different scoring format.

**12. Sprints narrowed the race for sixth place on constructors’ points.** Aston Martin outscored Racing Bulls 9–4 in sprints, reducing Racing Bulls’ eight-point GP advantage (88–80) to three in the final standings (92–89). Sprints widened the margin between eighth and ninth: Haas and Sauber finished nine points apart (79–70), six of which came from Haas’s sprint scoring. These comparisons describe how the margins formed. The finishing order of both pairs was already the same on GP points alone.

*Evidence for findings 11–12:* `vw_driver_standings`, `vw_constructor_standings`, `vw_sprint_performance` and the notebook’s sprint reconciliation. Use **Sprint Performance** for driver contributions and **Season Overview** for the constructor GP/sprint split.

## Scope of the conclusions

The 479 GP results represent 476 starts under the project’s status definition. The 479 qualifying entries cover a slightly different set of drivers and races. Stroll qualified in Spain and withdrew before the GP. Bortoleto raced in São Paulo after missing qualifying. Tsunoda’s Imola NC remains a qualifying entry with no numeric rank. The notebook preserves those distinctions before calculating its 418 eligible comparisons. Lap-level pace, tyre stints and pit-stop durations were outside the verified analytical dataset, so this report makes no claims about which strategies or pit crews caused the observed results.
