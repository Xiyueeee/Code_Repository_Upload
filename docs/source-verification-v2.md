# Source verification for the frozen D11 corpus

The experiment used the official PC 1.6 changelog, released on 19 March 2024. It supplies both values for ten version transitions and one value each for four 1.6 controls. Each frozen record contains a source locator. On 7 December 2026, a source check compared all ten old values against timestamped Stardew Valley Wiki revisions published before 1.6. Each snapshot already presents the old value as a current rule. This is contemporaneous corroboration from a separate source. The comparison does not include a second independently constructed retrieval corpus or a run of the historical game binary. [Official PC 1.6 changelog](https://www.stardewvalley.net/stardew-valley-1-6-update-full-changelog/)

| Frozen old record | Pre-1.6 → 1.6 | Snapshot date (UTC) | Where the old value appears | Fixed revision |
|---|---|---|---|---|
| `kiln_pre-1.6` | Foraging 4 → 2 | 2022-12-16 | Crafting infobox, Recipe Source | [Charcoal Kiln 144245](https://stardewvalleywiki.com/mediawiki/index.php?title=Charcoal_Kiln&oldid=144245) |
| `cookout_pre-1.6` | Foraging 9 → 3 | 2023-01-07 | Crafting infobox, Recipe Source | [Cookout Kit 144750](https://stardewvalleywiki.com/mediawiki/index.php?title=Cookout_Kit&oldid=144750) |
| `burger_pre-1.6` | Foraging 2 → 8 | 2022-05-15 | Recipe Source(s) | [Survival Burger 137960](https://stardewvalleywiki.com/mediawiki/index.php?title=Survival_Burger&oldid=137960) |
| `tapper_pre-1.6` | Foraging 3 → 4 | 2023-03-08 | Regular Tapper row, recipe source | [Tapper 146569](https://stardewvalleywiki.com/mediawiki/index.php?title=Tapper&oldid=146569) |
| `hutch_pre-1.6` | 11 × 6 → 7 × 4 tiles | 2024-02-09 | Size field. The figure's caption uses the reverse order | [Slime Hutch 153239](https://stardewvalleywiki.com/mediawiki/index.php?title=Slime_Hutch&oldid=153239) |
| `shard_pre-1.6` | 4% → 3.5% | 2024-03-15 | Sources, Iridium Node bullet. The Omni Geode has a separate rate | [Prismatic Shard 154082](https://stardewvalleywiki.com/mediawiki/index.php?title=Prismatic_Shard&oldid=154082) |
| `bugs_pre-1.6` | 125 → 80 | 2023-09-23 | Monster Eradication Goals, Cave Insects row | [Adventurer’s Guild 150477](https://stardewvalleywiki.com/mediawiki/index.php?title=Adventurer%27s_Guild&oldid=150477) |
| `speedgro_pre-1.6` | 1 clam → 5 moss | 2023-08-31 | Crafting infobox, Ingredients. The question concerns the replaced ingredient | [Speed-Gro 150047](https://stardewvalleywiki.com/mediawiki/index.php?title=Speed-Gro&oldid=150047) |
| `deluxe_pre-1.6` | 1 coral → 5 bone fragments | 2023-03-21 | Crafting infobox, Ingredients. The question concerns the replaced ingredient | [Deluxe Speed-Gro 147020](https://stardewvalleywiki.com/mediawiki/index.php?title=Deluxe_Speed-Gro&oldid=147020) |
| `fertilizer_pre-1.6` | 2 → 4 sap per craft | 2022-07-24 | Crafting infobox, Ingredients. The 1.6 patch also changes the output quantity | [Quality Fertilizer 140310](https://stardewvalleywiki.com/mediawiki/index.php?title=Quality_Fertilizer&oldid=140310) |

The four 1.6-only records cover the Tent Kit, Golden Joja Parrot, Trout Derby and Meadowlands Farm. For those controls the fixture includes a fact for 1.6 and indexes no contrasting fact. This operational definition makes no claim about every other game version.

## Rights and upload scope

- All ten archived pages display the Wiki's CC BY-NC-SA 3.0 license notice, unless indicated otherwise. The records above give the value, a locator and attribution to Stardew Valley Wiki contributors. The Wiki serves its own prose, tables and assets at those links. [Wiki text license](https://creativecommons.org/licenses/by-nc-sa/3.0/)
- No open reuse license was identified for the developer’s full changelog. The public upload bundle contains project code, structured game facts written in the project’s own format, item names and brief source locators, synthetic questions, experiment traces and an offline replay. The official article and the Wiki's pages, tables, screenshots and artwork stay on their source sites.
- The bundle makes no claim to license third-party source material. This record documents which material the project packaged and the rights information visible at the sources. Posting is a separate action by the group.

The Wiki checks were added after the run and recorded by document ID. The source passed to the model was the frozen changelog-based corpus. See the [data card](data-card-v2.md) for the intended use and limits.
