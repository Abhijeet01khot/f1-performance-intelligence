# 2025 pipeline acceptance test

**Passed on 11 December 2026.** A fresh API extraction, a clean database build, a second load, a notebook execution and a full refresh of a copy of the saved Power BI report reproduced the verified season results.

| Check | Evidence |
|---|---|
| Live extraction | All four Jolpica endpoints completed. Comparing by round and driver (round alone for the schedule) found zero missing keys, extra keys or changed field values against the project CSVs. |
| Clean build and reload | Both Python loaders ran twice against a newly created MySQL schema using the fresh CSVs. Sorted rows from every table and all seven views matched between runs and against the project database. The standalone championship query also produced identical output. |
| Coverage and points | 24 races, 479 GP results, 479 qualifying entries and 120 sprint results. The 21 drivers and 10 constructors each reconcile to 2,424 GP points plus 216 sprint points. All 738 progression rows reproduce the previously FIA-verified baseline. |
| Snapshot failure handling | Incomplete row counts, duplicate keys and missing keys each raised an error and preserved the previous snapshot. |
| EDA | Executing every notebook cell reproduced the saved printed results and table values. All four charts rendered. The qualifying sample remained 418 pairs, with rank correlation 0.775 and 58.9% of finishes within two places. |
| Power BI | Compared 16 performance measures for 21 drivers and 10 constructors, plus three cumulative measures for 498 driver-rounds and 240 constructor-rounds. All comparisons passed in the project model and after a full refresh of an independently opened copy. |
| Written findings | Reconciled the 12 findings with the rerun notebook and SQL results, including the two-point drivers’ margin, McLaren’s 364-point margin, Tsunoda’s team split, finishing consistency, grid recovery and sprint contributions. Clarified the eighth-versus-ninth comparison in finding 12. |

## Failures corrected

The original per-round extractors encountered HTTP 429 during the GP fetch. The revised scripts paginate season results and retry transient HTTP failures, including rate limits. They validate the fixed 2025 snapshot size and keys before replacing a CSV. Future source revisions that change the expected size require review.

The saved DDL assumed an existing database and omitted the sprint fact table. It now creates both on a clean install. The loaders support an alternate database, input directory and user for isolated testing, while retaining the original interactive defaults.

## Test boundaries

The test used the project database as a comparison baseline and removed the temporary MySQL schema and test account after use. Rankings were compared to the results verified against FIA standings in Phase 4.3. The Power BI check exercised data refresh and measure evaluation; the seven-page UI interaction checks were performed in Phase 8. Lap and pit-stop tables remain empty and outside the analytical scope.
