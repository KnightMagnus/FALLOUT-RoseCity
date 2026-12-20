# FALLOUT: Rose City

![Fallout: Rose City](images/rosecity.jpg)

**[Download 0.6.7](https://github.com/KnightMagnus/FALLOUT-RoseCity/releases/download/v0.6.7/RoseCity-0.6.7.zip)** · [all releases](../../releases)

A Fallout 4 mod set in Portland, Oregon and the towns around it. New worldspace, a main quest in three acts
with six endings, about 75 side quests, three radio stations.

**Version 0.6.7, alpha.** Early build. Expect floating props and quests that jam. Dialogue is voiced with synthetic
voices and subtitled. NPCs mostly stand at their posts.

## What's in it

**The map.** Portland and its edges, built from real elevation and street data: downtown and the Pearl, the West
Hills and Forest Park, both banks of the Willamette, the east side out to Gresham and Troutdale, North Portland and
St Johns, Vancouver across the Columbia, Sauvie Island, Lake Oswego, and Oregon City at Willamette Falls. Mount Hood
on the skyline. About 120 places to find on the Pip-Boy map.

**Landmarks.** Pittock Mansion, Powell's City of Books, OMSI and the USS Blueback, Big Pink, the Hollywood Theatre,
Lone Fir Cemetery, the Witch's Castle, the Oregon Zoo, the Rose Test Garden, the Oaks Park roller rink, the Anchorage
Reclamation Coliseum, the Lloyd Center mall, the Steel and Hawthorne bridges, the White Stag sign, Paul Bunyan in Kenton, PDX.

**Story.** You start in Vault 503 under the zoo, with a questionnaire, a missing friend and a crate to deliver. The
main quest runs in three acts and ends six ways, depending on who you back.

**Factions.** The Rose Accord up in the West Hills. The Co-op at Powell's. The Bridgeburners, who toll the river
crossings. The Ghoul Quarter. The Brotherhood of Steel. The Children of the Loowit. The Eastside Compact. The Fort
Vancouver Republic. The NCR's Oregon Volunteers. Some others you'll have to find.

**Side content.** About 75 side quests, repeatable jobs for six factions, five companions, about 30 interiors
including several vaults, CLAUDE 6.7 (a talking robot who can follow you), traders in the hubs, roadside caravans, hostiles between towns and loot inside and out.

**Radio.** Radio Rosewood 92.7 (crooners and strings), Jumptown Radio 96.3 (swing and jump blues), KRSE 101.9 (rock
and roll). Music only. Track credits in [RADIO_CREDITS.md](RADIO_CREDITS.md).

## Changes

**0.6.7**
- Every line of dialogue is voiced. One of Pruitt's lines is still silent.
- CLAUDE 6.7, a robot companion with jokes. Console commands below.
- Highway and MAX tunnels you can walk through. Vault 503 now opens into the MAX tunnel.
- Lloyd Center is more ruined: fallen brick, broken roof, weathered walls.
- New signs at the Hollywood Theatre, Stark's Vacuums and OMSI.
- 26 murals and wall paintings, plus small posters, stencils and tags.
- Bridgeburner toll booths and gates, a Compact bell post, Loowit spore shrines, faction barricades.
- Mill Ends Park, Lan Su's scholar's rock, Umber's three easels, Sasquatch prints, derailed MAX cars, elephant skeletons.
- Props in Stark's Vacuums, the Hollywood Theatre, Voodoo Rad Doughnut, Vault 971 and the Hillsboro fab.
- The Willamette is harder to cross except by bridge. Freight rail added.
- Distant scenery rebuilt to match.

**0.2**
- New models: Mount Hood and Mount St. Helens, Big Pink with a mooring mast, the Vigilant (now docked to it), the USS
  Portland, the St Johns, Steel, Hawthorne and Fremont bridges, Portlandia, Paul Bunyan, the White Stag, Powell's, Union
  Station and Go By Train signs, the Rose Garden Arena, the aerial tram, MAX cars, the Weather Machine, murals.
- Lloyd Center is a real mall now. The way in is up the rubble at its collapsed north-east corner.
- The Memorial Coliseum is the Anchorage Reclamation Coliseum, open to the sky.
- Voodoo Rad Doughnut has its own building and pink boxes. Factions fly banners.
- Inner east side spread out. Lone Fir Cemetery fills two blocks with graves and firs. Alberta Street marker removed.
- Distant scenery rebuilt to match.

**0.1.3**
- Workbenches in the hubs.
- More hostiles patrol. Beasts roam.
- Caravans walk a stretch of road by their camp.
- Overseer gives a baton at the start.

**0.1.2**
- Random encounters on the road. Sometimes two packs fighting.
- Caravan camps have fire, bedroll, workbench.
- Harder further from the vault. Bands have bosses.
- New enemies: gunners, dogs, radscorpions, bloodbugs, roaches, deathclaws far out.
- Bodies with loot near some bands.

**0.1.1**
- Traders added. Hub folks and roadside caravans barter.
- More hostiles between towns. Stash where they camp. Some bands fight each other.
- Loot everywhere, inside and out.

**0.1** First alpha.

## Needs

- Fallout 4 on PC, current Steam version. No DLC.
- A few GB free.

## Install

1. Download `RoseCity-0.6.7.zip` from [Releases](../../releases).
2. Copy what is inside its `Data` folder into `Fallout 4\Data`.
3. Enable the plugins in this order: `RoseCity.esp`, `RoseCity_Slice.esp`, `RoseCity_Radio.esp`,
   `RoseCity_C67.esp`. Optional, last: `RoseCity_AssetTest.esp`, a map that shows every custom asset.
4. Optional: the `Optional - main menu` folder replaces the main menu video and music. Back up the two vanilla
   files first.

To remove the mod, delete the five plugins and the `RoseCity` folders the zip added.

## Starting

Load any save where you have a Pip-Boy, or start a new game and leave Vault 111. A box asks "Begin Act 1?".
Yes puts you in Vault 503 under the Oregon Zoo. To skip the box: `setstage RC_SliceStart 10`.

## Console codes

Open the console with `~`. Save before you use any of these.

### If you are stuck

| Problem | Type |
|---|---|
| Controls locked, screen black, stuck in a conversation | `startquest RC_SliceUnstick` (close any message box first) |
| Stuck in geometry | `tcl` to walk through it, `tcl` again to stop |
| A quest will not move on | `sqs <quest ID>` shows its stages, `setstage <quest ID> <stage>` jumps to one |
| Lost | `cow RoseCity -2 0` drops you downtown |

### CLAUDE 6.7 companion

| What | Type |
|---|---|
| Bring him to you and recruit him | `setstage RC_C67 10` |
| Bring him without recruiting | `setstage RC_C67 50` |
| Wait here | `setstage RC_C67 20` |
| Follow again | `setstage RC_C67 30` |
| Dismiss | `setstage RC_C67 40` |
| Spawn a copy of him, only if the codes above fail | `player.placeatme xx000800` |

`xx` is the load-order slot of `RoseCity_C67.esp`: 04 with the plugins in the order above, 05 with the HD texture pack loaded.

Talk to him and he tells a joke, then a menu opens: come with me, wait, trade, dismiss. He takes the companion slot,
so recruiting him dismisses your current companion. He cannot be killed for good.

### Asset test map

`coc RCAssetTest` takes you there. It is a flat map with no distant scenery (LOD) that shows every custom asset, sorted by type
from small to big. A model only appears within about two cells, so walk or `tcl` north. Back to the city: `cow RoseCity -2 0`.
Needs `RoseCity_AssetTest.esp`.

| Row | Type |
|---|---|
| Small props, ground props, faction pieces, signs on walls | `cow RCAssetTestWorld 0 0` |
| Signs | `cow RCAssetTestWorld 0 1` |
| Posters, stencils and tags | `cow RCAssetTestWorld 0 2` |
| Murals | `cow RCAssetTestWorld 0 3` |
| Extra street art and murals | `cow RCAssetTestWorld 0 4` |
| Street signs | `cow RCAssetTestWorld 0 5` |
| MAX station signs | `cow RCAssetTestWorld 0 7` |
| District signs | `cow RCAssetTestWorld 0 8` |
| Highway signs | `cow RCAssetTestWorld 0 9` |
| Vehicles and statues | `cow RCAssetTestWorld 0 13` |
| Buildings | `cow RCAssetTestWorld 0 15` |
| Lloyd Center, old and new | `cow RCAssetTestWorld 0 17` |
| Bridges | `cow RCAssetTestWorld 0 18` |
| Big Pink, the Vigilant, USS Portland | `cow RCAssetTestWorld 0 19` |
| PDX runways and paving | `cow RCAssetTestWorld 0 21` |
| Mountains, small copies | `cow RCAssetTestWorld 0 22` |
| Mountains, full size | `cow RCAssetTestWorld 0 26` |

### Getting around

Outdoors, `cow RoseCity <x> <y>`:

| Place | x y | | Place | x y |
|---|---|---|---|---|
| Downtown, the river | -2 0 | | PDX airport | 2 9 |
| East side | 9 -5 | | Vancouver | 0 17 |
| Gresham | 19 -1 | | Beaverton | -18 -8 |
| Troutdale | 25 2 | | Hillsboro | -36 2 |
| Lake Oswego | -5 -13 | | Oregon City | 5 -26 |

Indoors, `coc <cell>`:

`RC_Vault503` `RC_ZooServiceTunnels` `RC_ZooElephantHouse` `RC_RosewoodClinic` `RC_PittockMansion`
`RC_ShanghaiTunnels` `RC_Int_Powells` `RC_OHSUVaultTecWing` `RC_Int_HillsboroFab` `RC_MtTaborSeismoHut`
`RC_Int_Vault971` `RC_Int_BridgeburnerHQ` `RC_BigPinkLobby` `RC_OMSIHall` `RC_USSBlueback`
`RC_Int_Vault1980` `RC_Int_Vault1859` `RC_Int_Vault205` `RC_Int_VaultAirport` `RC_Int_GatewayHorde`
`RC_Int_NCRCampHQ` `RC_Int_LoneFirTunnel` `RC_Int_RobertsonTunnel` `RC_Int_RosewoodDrain`
`RC_Int_SmugglersTunnel` `RC_Int_SleeperDig` `RC_Int_DirectorateBunker` `RC_Int_GeothermalTunnel`
`RC_USSPortlandBelowDecks` `RC_VoodooRadDoughnut` `RC_StarksVacuums` `RC_HollywoodTheatre` `RC_OaksRollerRink`

To a person: `player.moveto RC_SliceA_<name>`, for example `player.moveto RC_SliceA_Voll`. If the name is not
accepted, `help <name> 4` lists what the game knows.

Flying: `tcl`, and `player.setav speedmult 500` to go faster (100 is normal). `tgm` for god mode. `tfc` for a free
camera, `tm` hides the HUD.

### Quests

`setstage <ID> <stage>`. Stage 10 starts a quest. On the main line the last stage listed finishes it and starts
the next, except The Sleeper, where the last six are the endings.

**Main line, in order**

| Quest | ID | Stages |
|---|---|---|
| Control Group | `RC_MQ01` | 10 12 13 15 20 30 35 40 42 50 60 62 90 100 |
| Welcome to Rose City | `RC_MQ02` | 10 20 25 30 35 40 42 47 60 70 80 100 |
| The Long Way Down | `RC_MQ03` | 10 20 25 30 40 45 50 60 100 |
| Pay the Span | `RC_MQ04` | 10 20 30 35 40 50 55 80 100 |
| Loose Threads | `RC_SliceLeads` | 10 20 |
| Rare Book Room | `RC_MQ05` | 10 20 21 22 23 25 30 40 45 50 80 100 |
| Tramway to Hell | `RC_MQ06` | 10 20 22 30 40 50 70 72 74 90 95 |
| Clean Room | `RC_MQ07` | 10 20 30 40 50 52 54 90 |
| Aftershocks | `RC_MQ08` | 10 15 22 24 30 40 42 44 50 90 |
| Referendum | `RC_MQ09` | 10 15 21 22 23 24 25 26 27 30 40 90 95 |
| Who Goes There | `RC_MQ10` | 10 15 31 32 33 40 51 52 53 54 55 80 90 |
| The Parley | `RC_MQ11` | 10 15 20 21 22 23 24 25 26 27 28 29 41 43 45 47 49 60 70 90 |
| Cold Storage | `RC_SQ_ColdStorage` | 10 20 25 40 45 50 60 61 90 |
| Above the Tree Line | `RC_MQ12` | 10 11 12 13 14 15 20 21 22 23 24 25 26 30 31 32 33 35 36 50 90 |
| Chain of Command | `RC_MQ13` | 10 15 20 25 40 50 60 61 70 80 90 |
| The Sleeper | `RC_MQ14` | 10 11 12 20 90 99 100 110 120 130 140 150 |
| Last Bridge North | `RC_MQ15_LastBridge` | 10 20 21 30 31 32 33 34 35 36 40 41 42 43 44 50 51 52 53 54 55 56 60 65 66 70 90 |

<details><summary>Side quests</summary>

| Quest | ID | Stages |
|---|---|---|
| 1980 Open House | `RC_SQ_OpenHouse` | 10 11 12 13 14 20 30 31 90 |
| A Vanport | `RC_SQ_Vanport` | 10 20 30 35 40 45 50 80 90 |
| Acknowledgments | `RC_SQ_Acknowledgments` | 10 20 30 31 32 40 45 90 |
| Baker's Dozen | `RC_SQ_BakersDozen` | 10 20 25 30 31 90 |
| Big Paul Says | `RC_SQ_BigPaul` | 10 20 25 30 31 32 35 90 |
| Blue Note | `RC_SQ_BlueNote` | 10 21 22 23 30 40 41 90 |
| Bridgeburners: Lost Tolls | `RC_Rad_Bridgeburners` | radiant job |
| Bridgehead | `RC_SQ_Bridgehead` | 10 20 30 50 60 70 90 |
| Broadside | `RC_SQ_Broadside` | 10 20 30 40 45 50 51 52 90 |
| Brotherhood: Salvage Rights | `RC_Rad_Brotherhood` | radiant job |
| Burn Notice | `RC_SQ_BurnNotice` | 10 11 12 20 30 31 32 90 |
| Ceasefire | `RC_SQ_Ceasefire` | 10 20 25 40 50 60 90 |
| Checked Out | `RC_SQ_CheckedOut` | 10 20 30 31 32 35 36 37 45 46 47 50 90 |
| Clearcut | `RC_SQ_Clearcut` | 10 30 31 32 33 34 90 |
| Co-op: Overdue Notices | `RC_Rad_Coop` | radiant job |
| Compact: Bell Duty | `RC_Rad_Compact` | radiant job |
| Couples Skate | `RC_SQ_CouplesSkate` | 10 15 20 25 30 40 90 |
| Deadheading | `RC_SQ_Deadheading` | 10 15 16 30 40 45 50 90 |
| Deep Station | `RC_SQ_DeepStation` | 10 20 90 |
| Dock Rats | `RC_SQ_DockRats` | 10 50 90 |
| Double Feature | `RC_SQ_DoubleFeature` | 10 20 30 40 90 |
| Eighty-Second | `RC_SQ_EightySecond` | 10 20 25 30 40 41 90 |
| Fallow | `RC_SQ_Fallow` | 5 10 20 25 30 31 32 33 34 35 36 90 |
| Falls Keeper | `RC_SQ_FallsKeeper` | 10 20 30 90 |
| Fight Night | `RC_SQ_FightNight` | 10 30 40 45 90 |
| Firebreak | `RC_SQ_Firebreak` | 10 20 21 22 23 24 30 40 45 50 55 56 57 60 65 90 |
| Fort Vancouver: Dead Letters | `RC_Rad_FortVancouver` | radiant job |
| Fountain Court | `RC_SQ_FountainCourt` | 10 20 21 22 25 30 31 32 90 |
| Go By Train | `RC_SQ_GoByTrain` | 10 20 90 |
| Good Behavior | `RC_SQ_GoodBehavior` | 10 15 30 31 32 90 |
| Good Fences | `RC_SQ_GoodFences` | 10 20 25 30 31 32 90 |
| Government Property | `RC_SQ_GovProperty` | 10 20 30 40 41 90 |
| Head Count | `RC_SQ_HeadCount` | 20 21 22 23 25 30 90 |
| House Calls | `RC_SQ_HouseCalls` | 10 30 35 40 90 |
| Knight of the Rose | `RC_SQ_KnightOfTheRose` | 10 20 25 30 80 100 |
| Lahar Drill | `RC_SQ_LaharDrill` | 10 21 22 30 40 90 |
| Last Toll | `RC_SQ_LastToll` | 10 30 31 32 90 |
| Late Fees | `RC_SQ_LateFees` | 10 25 30 31 32 40 90 |
| Lobby Duty | `RC_SQ_LobbyDuty` | 10 20 50 60 90 |
| Loowit: Seed Run | `RC_Rad_Loowit` | radiant job |
| Mail Call | `RC_SQ_MailCall` | 10 20 30 31 90 |
| Model Prisoners | `RC_SQ_ModelPrisoners` | 10 20 30 40 90 |
| Movement Orders | `RC_SQ_MoveOrders` | 10 21 22 23 31 32 40 50 90 |
| NCR: Supply Line | `RC_SQ_SupplyLine` | 10 20 30 35 40 50 90 |
| Our Lady of the Trident | `RC_SQ_Trident` | 10 20 30 40 50 90 |
| Papers | `RC_SQ_Papers` | 10 20 22 24 30 50 51 52 90 |
| Partly Cloudy | `RC_SQ_PartlyCloudy` | 10 20 25 30 31 32 50 90 |
| Perennial | `RC_SQ_Perennial` | 10 11 12 13 30 31 90 |
| Point of Order | `RC_SQ_PointOfOrder` | 10 20 30 31 90 |
| Pruning Season | `RC_SQ_PruningSeason` | 10 20 30 32 34 90 |
| Raked Gravel | `RC_SQ_RakedGravel` | 10 30 31 40 41 90 |
| Recall Notice | `RC_SQ_RecallNotice` | 10 20 30 40 41 42 45 90 |
| Recall | `RC_SQ_Recall` | 10 20 30 31 40 90 |
| Rest in Peace | `RC_SQ_RestInPeace` | 10 30 31 32 33 40 50 90 |
| Ring the Bells | `RC_SQ_RingBells` | 10 20 30 40 50 90 |
| Run Silent | `RC_SQ_RunSilent` | 10 20 30 40 90 |
| Second Opinion | `RC_SQ_SecondOpinion` | 10 20 40 45 50 60 65 75 90 |
| Siding Nine | `RC_SQ_SidingNine` | 10 30 31 90 |
| Signal Boost | `RC_SQ_SignalBoost` | 10 20 30 31 32 90 |
| Smallest Claim | `RC_SQ_SmallestClaim` | 10 11 12 13 14 15 16 17 50 |
| Suction | `RC_SQ_Suction` | 10 30 35 40 90 |
| Taking Root | `RC_SQ_TakingRoot` | 10 20 90 |
| Tall, Dark and Hairy | `RC_SQ_TallDarkHairy` | 10 15 20 30 31 32 90 |
| Term Limits | `RC_SQ_TermLimits` | 10 11 12 15 20 25 30 40 90 |
| Reclamation | `RC_SQ_GlassBox` | 10 20 30 50 60 61 90 |
| The Maid of Coe Circle | `RC_SQ_Gilding` | 10 30 31 32 40 90 |
| The Queen's Float | `RC_SQ_QueensFloat` | 10 20 25 30 31 32 90 |
| The Scholar's Rock | `RC_SQ_ScholarsRock` | 10 20 30 40 90 |
| Two Brothers | `RC_SQ_TwoBrothers` | 10 15 20 25 30 31 40 90 |
| Unclaimed Baggage | `RC_SQ_UnclaimedBaggage` | 10 90 |
| Victory Lap | `RC_SQ_VictoryLap` | 10 25 30 31 32 35 90 |
| Warm Water | `RC_SQ_WarmWater` | 10 11 12 13 20 30 90 |
| Water Rights | `RC_SQ_WaterRights` | 10 20 30 40 50 60 90 |
| Working the Span | `RC_SQ_WorkingSpan` | 10 20 30 31 40 41 42 90 |

</details>

Endings are stages of The Sleeper (`RC_MQ14`): 100 Dormant, 110 Ashfall, 120 Last Bridge North, 130 Payload,
140 Old Glory, 150 Small Charge. Ashfall and Last Bridge North end the game after the slides.

### Weather

`fw <ID>` changes it gradually, `sw <ID>` at once, `rw` goes back to the normal cycle. `xx` is the load-order
slot of `RoseCity.esp`: 01 if it is the first plugin after `Fallout4.esm`, 02 with the HD texture pack loaded.
`help RC_W 4` shows the full IDs.

| Weather | ID | | Weather | ID |
|---|---|---|---|---|
| Clear | xx02FCA2 | | Clear, light haze | xx02FCA7 |
| Overcast | xx02FC9D | | Clear, more haze | xx02FCA8 |
| Rain | xx02FC9F | | Overcast, light haze | xx02FCA9 |
| Misty and rainy | xx02FC9E | | Overcast, haze, steady rain | xx02FCAA |
| Misty | xx02FCA0 | | Grey morning, light haze | xx02FCAB |
| Foggy | xx02FCA1 | | Grey morning, drizzle | xx02FCAC |
| Radstorm | xx02FCA3 | | Rain clouds, haze, no rain | xx02FCAD |
| Light radstorm | xx02FCA4 | | Fog sky, haze only | xx02FCAE |
| Clear, light overcast and rain | xx02FCA5 | | Clear with drizzle | xx02FCAF |
| Overcast, haze, drizzle | xx02FCA6 | | Green storm sky, no storm | xx02FCB0 |

## Known issues

- The new buildings have new collision that has had no play time yet. If you get stuck, `tcl`.
- The deck of the USS Portland is walked on slightly above where it looks.
- Distant terrain changes need a full game restart to show, not a reload.
- Set view distance sliders to max, or distant hills pop.
- The new models placed in 0.6.7 have not been play tested yet.
- Most outdoor NPCs do not walk around yet.
- Caravans walk a loop near their camp, not town to town.
- Travel encounters off: `setstage RC_SliceWorld 90`. On: `91`. Force one: `20`.
- If the SPECIAL menu at the start leaves you stuck, see "If you are stuck" above.

## Credits

- Fallout 4 and its assets: Bethesda Game Studios. This mod ships none of the base game's
  files as they are. The Vigilant, Portlandia and Paul Bunyan are built from reworked base-game parts.
- Terrain from USGS 3DEP elevation data. Streets, rail and shoreline from OpenStreetMap contributors (ODbL).
- Trees: Fallout Coniferous Revival by Silverfox600; Boston Natural Surroundings (tree models credited to
  Impulseman45); Some Trees by El Ha, with trees by Tookiejones and from Commonwealth Conifers Redux.
- Diners, greenhouses and some clutter: Static Objects and Buildings by Lonnie667, placed unmodified.
- Mountain shapes: Terrarium elevation tiles (AWS open data). White Stag lettering: Yellowtail font, Apache License 2.0.
- Other lettering on signs and murals: DejaVu fonts, and Windows fonts baked into pictures. No font files are included.
- Voices: made with [VoiceStudio](https://github.com/debpalash/voicestudio) and the [OmniVoice](https://huggingface.co/k2-fsa/OmniVoice)
  model by Han Zhu and coauthors (CC BY-NC). Synthetic voices made from descriptions, not copies of real people. Non-commercial use only.
  Built with Higgs Materials licensed from Boson AI USA, Inc., Copyright Boson AI USA, Inc., All Rights Reserved and Meta Llama 3
  licensed under the Meta Llama 3 Community License, Copyright Meta Platforms, Inc., All Right Reserved.
- Radio music: see [RADIO_CREDITS.md](RADIO_CREDITS.md).

The scripts that made the new models are in [art/asset_remake](art/asset_remake).

Not affiliated with Bethesda Softworks or ZeniMax.
