# Handoff: remade Rose City models

Everything here is laid out like `Data`. Nothing has been installed and nothing in `Data`, `_cache\stage` or `esp\phases.json` was touched.
Units are game units, Z up. Counts below come from reloading the finished files (`work\export_pipe\verify.json`).

**158 NIFs (61 models and states, 97 LOD files), 482 textures, 358 MB.** Every material and texture a NIF names exists here or in the base game.

## Read this before installing

1. **Collision is new and has never been in the game.** 46 models carry it. Each one decodes back correctly with PyNifly, but only a playtest shows whether Fallout 4 accepts it. If a model crashes or misbehaves, the same model without collision is in `work\nocollision` (same paths); pair it with hidden blocks as before.
2. **Do not drop in the Vigilant, USS Portland, Coliseum, Paul Bunyan or White Stag on their own.** Each has old blocks, statues or NPC spots placed around the previous shape. See their notes.
3. **LOD files are ready but not built into the game LOD.** That needs the xLODGen/packing pass on the install side.

## Docking the Vigilant at Big Pink

| What | Value |
|---|---|
| Mast docking point, from `BigPink.nif` origin | -910, 0, 10199 |
| Ring centre, from `Vigilant.nif` origin | -3838, 0, -16 |
| Ship heading | 160 degrees counter-clockwise from its file orientation (bow -X), seen from above. In a Fallout 4 reference, where Z rotation runs clockwise, that is **Z = 200 degrees**. |
| Vigilant origin, from BigPink origin | -4517, 1313, 10215 |

This is for a Big Pink placed unrotated. If it is turned, turn the offset by the same angle and add it to the heading. The art file says yaw 70; the exported ship was turned 90 to keep the installed bow direction, which gives the 160.


## Replacements and their states

| Model (under `Meshes\RoseCity`) | Triangles | Bounds now | Bounds before | Collision triangles | LOD (level: triangles) |
|---|---|---|---|---|---|
| Backdrop/MtHood.nif | 59472 | 1726 -14888 -625 / 25888 9272 6500 | 4120 -12360 -625 / 23360 6880 6500 | none | 4: 17840, 8: 7136, 16: 2140 |
| Backdrop/MtHood_Ash.nif | 59536 | 1726 -14888 -625 / 29408 9272 26496 | state of MtHood | none | none |
| Backdrop/MtHood_PlumeAsh.nif | 64 | 11848 -8552 5696 / 29408 4452 26496 | state of MtHood | none | none |
| Backdrop/MtHood_PlumeSteam.nif | 64 | 13272 -4856 5696 / 23392 96 16752 | state of MtHood | none | none |
| Backdrop/MtHood_Steam.nif | 59536 | 1726 -14888 -625 / 25888 9272 16752 | state of MtHood | none | none |
| Backdrop/MtStHelens.nif | 59472 | -4728 621 -625 / 15472 20816 4248 | -2658 2800 -625 / 13296 18752 4248 | none | 4: 17840, 8: 7135, 16: 2139 |
| Backdrop/MtStHelens_Ash.nif | 59536 | -4728 621 -625 / 15568 20816 16864 | state of MtStHelens | none | none |
| Backdrop/MtStHelens_PlumeAsh.nif | 64 | 4092 6856 3272 / 15568 15352 16864 | state of MtStHelens | none | none |
| Backdrop/MtStHelens_PlumeSteam.nif | 64 | 5020 9272 3272 / 11640 12512 10496 | state of MtStHelens | none | none |
| Backdrop/MtStHelens_Steam.nif | 59536 | -4728 621 -625 / 15472 20816 10496 | state of MtStHelens | none | none |
| Core/MemorialColiseum.nif | 24746 | -1520 -1542 -420 / 1520 1513 2724 | -1495 -1495 -420 / 1495 1495 2400 | 5165 | 4: 6180, 8: 2466, 16: 896 |
| Core/RoseGardenArena.nif | 5400 | -1519 -1645 -260 / 1427 1421 1657 | -1450 -1590 -260 / 1450 1450 1610 | 2110 | 4: 1339, 8: 892, 16: 892 |
| Landmarks/FremontArch.nif | 1968 | -3522 -1235 -417 / 2192 1235 1778 | -3584 -1240 -417 / 3610 1240 1790 | 1368 | 4: 900, 8: 900, 16: 900, 32: 900 |
| Landmarks/GoByTrainSign.nif | 1976 | -219 -27 0 / 217 37 132 | -222 -26 0 / 222 40 226 | none | none |
| Landmarks/HawthorneBridgeTowers.nif | 6224 | -1527 -676 -970 / 1527 676 3726 | -1515 -610 -970 / 1515 610 3726 | 4592 | 4: 1554, 8: 892, 16: 892, 32: 892 |
| Landmarks/HawthorneBridgeTowers_Destroyed.nif | 4804 | -1527 -676 -970 / 1615 676 3726 | state of HawthorneBridgeTowers | 3736 | 4: 1190, 8: 896, 16: 896, 32: 896 |
| Landmarks/HawthorneBridgeTowers_Raised.nif | 6236 | -1527 -676 -970 / 1527 676 3726 | state of HawthorneBridgeTowers | 4604 | 4: 1554, 8: 892, 16: 892, 32: 892 |
| Landmarks/PowellsSign.nif | 10348 | -385 -51 0 / 385 35 266 | -387 -42 0 / 387 26 265 | 1386 | 4: 24, 8: 24, 16: 24, 32: 24 |
| Landmarks/SteelBridgeTowers.nif | 7024 | -1387 -1134 -752 / 1387 1134 3790 | -1325 -1050 -752 / 1325 1050 3794 | 4960 | 4: 1748, 8: 898, 16: 898, 32: 898 |
| Landmarks/SteelBridgeTowers_Destroyed.nif | 4916 | -1387 -1134 -752 / 1474 1134 3790 | state of SteelBridgeTowers | 3848 | 4: 1228, 8: 900, 16: 900, 32: 900 |
| Landmarks/SteelBridgeTowers_Raised.nif | 7036 | -1387 -1134 -752 / 1387 1134 3790 | state of SteelBridgeTowers | 4972 | 4: 1748, 8: 898, 16: 898, 32: 898 |
| Landmarks/UnionStationSign.nif | 2072 | -268 -27 0 / 266 37 132 | -271 -26 0 / 271 40 210 | none | none |
| Landmarks/WhiteStagSign.nif | 21221 | -578 -58 -1 / 578 203 1118 | -762 -42 0 / 762 38 840 | 2996 | 4: 5301, 8: 900, 16: 500, 32: 300 |
| North/PaulBunyan.nif | 33993 | -378 -453 0 / 451 453 1863 | -450 -450 0 / 469 450 1951 | 3798 | 4: 8498, 8: 3398, 16: 1018 |
| North/StJohnsBridge.nif | 10216 | -9 -1194 -774 / 8100 1194 3928 | -3 -1130 -774 / 8084 1130 3930 | 3600 | 4: 5152, 8: 5152, 16: 5152, 32: 5152 |
| North/USSPortland.nif | 7668 | -5204 -697 0 / 5200 697 3282 | -5200 -625 0 / 5200 625 3422 | 4252 | 4: 1912, 8: 890, 16: 890 |
| North/Vigilant.nif | 46224 | -3900 -1168 -1900 / 3854 1168 1025 | -4140 -2322 -1888 / 3480 2322 1356 | 10644 | 4: 11550, 8: 3918, 16: 3318, 32: 3318 |
| PDX/PDXHangar.nif | 3718 | -910 -760 -200 / 910 760 962 | -910 -760 -200 / 910 760 962 | 3824 | 4: 923, 8: 897, 16: 897 |
| Story/BensonBubbler.nif | 4722 | -25 -25 0 / 25 25 78 | -26 -26 0 / 26 26 78 | 2362 | none |
| Story/BensonBubbler_Steam.nif | 5026 | -25 -25 0 / 25 25 100 | state of BensonBubbler | 2362 | none |
| Story/BensonBubbler_Water.nif | 5010 | -25 -25 0 / 25 25 78 | state of BensonBubbler | 2362 | none |
| Story/Portlandia.nif | 37991 | -282 -180 -390 / 282 422 845 | -380 -288 -390 / 380 300 845 | 2296 | 4: 9497, 8: 3799, 16: 1138 |
| WestHills/RCTramCabin01.nif | 1868 | -364 -185 -700 / 364 185 56 | -460 -220 -700 / 460 220 118 | 1360 | none |

## New models

| Model (under `Meshes\RoseCity`) | Triangles | Bounds now | Bounds before | Collision triangles | LOD (level: triangles) |
|---|---|---|---|---|---|
| New/BigPink.nif | 5882 | -1734 -1099 0 / 1734 1099 8816 | new | 1486 | 4: 1490, 8: 890, 16: 890, 32: 890 |
| New/Factions/BannerPole_Bridgeburners.nif | 356 | -19 -22 -1 / 66 22 322 | new | 88 | none |
| New/Factions/BannerPole_Compact.nif | 356 | -19 -22 -1 / 66 22 322 | new | 88 | none |
| New/Factions/BannerPole_FortVancouver.nif | 356 | -19 -22 -1 / 66 22 322 | new | 88 | none |
| New/Factions/BannerPole_FreeCoop.nif | 356 | -19 -22 -1 / 66 22 322 | new | 88 | none |
| New/Factions/BannerPole_Loowit.nif | 356 | -19 -22 -1 / 66 22 322 | new | 88 | none |
| New/Factions/BannerPole_RoseAccord.nif | 356 | -19 -22 -1 / 66 22 322 | new | 88 | none |
| New/Factions/Barricade_Bridgeburners.nif | 540 | -137 -25 0 / 186 25 132 | new | 432 | none |
| New/Factions/Barricade_Compact.nif | 540 | -137 -25 0 / 186 25 132 | new | 432 | none |
| New/Factions/Barricade_FortVancouver.nif | 540 | -137 -25 0 / 186 25 132 | new | 432 | none |
| New/Factions/Barricade_FreeCoop.nif | 540 | -137 -25 0 / 186 25 132 | new | 432 | none |
| New/Factions/Barricade_Loowit.nif | 540 | -137 -25 0 / 186 25 132 | new | 432 | none |
| New/Factions/Barricade_RoseAccord.nif | 540 | -137 -25 0 / 186 25 132 | new | 432 | none |
| New/LloydCenter.nif | 9406 | -2524 -1770 -23 / 2524 1350 1317 | new | 7383 | 4: 2347, 8: 932, 16: 896 |
| New/MAX/RCMaxCar01.nif | 8724 | -948 -92 1 / 948 92 410 | new | 2416 | 4: 2144, 8: 864, 16: 260 |
| New/MAX/RCMaxCar01_Derailed.nif | 8724 | -876 -454 -8 / 848 561 507 | new | 2906 | 4: 2144, 8: 868, 16: 260 |
| New/MAX/RCMaxCar01_SectionA.nif | 4420 | -948 -92 1 / -2 92 410 | new | 1214 | 4: 1078, 8: 436, 16: 122 |
| New/MAX/RCMaxCar01_SectionB.nif | 4304 | -70 -92 1 / 948 92 289 | new | 1202 | 4: 1066, 8: 408, 16: 126 |
| New/MAX/RCMaxPole01.nif | 156 | -32 -252 0 / 32 32 578 | new | 144 | none |
| New/MooringMast.nif | 488 | -2120 -738 8400 / -173 738 10224 | new | 248 | 4: 488, 8: 488, 16: 488, 32: 488 |
| New/Murals/RCMural01.nif | 2 | -350 0 0 / 350 0 350 | new | none | none |
| New/Murals/RCMural02.nif | 2 | -350 0 0 / 350 0 350 | new | none | none |
| New/Murals/RCMural03.nif | 2 | -350 0 0 / 350 0 350 | new | none | none |
| New/VoodooDoughnuts.nif | 3154 | -194 -208 0 / 1014 780 651 | new | 772 | 4: 782, 8: 312, 16: 84 |
| New/VoodooDoughnuts_Sign.nif | 14632 | 94 -291 340 / 875 72 904 | new | 60 | 4: 3656, 8: 1444, 16: 414 |
| New/VoodooPinkBox.nif | 355 | -13 -11 0 / 13 10 7 | new | 36 | none |
| New/VoodooPinkBox_Open.nif | 472 | -13 -11 0 / 13 32 9 | new | 60 | none |
| New/WeatherMachine.nif | 4246 | -87 -91 0 / 116 104 807 | new | 2964 | none |

LOD files are `<group>\LOD\<name>_LOD4/8/16(/32).nif`, using `<name>_LOD_d` or `<name>_LODCard_d` textures.

## Notes per model

- **Backdrop/MtHood:** Origin and summit as installed. Wider skirt than before (real terrain), so check nothing playable sits inside the new radius.
- **Backdrop/MtStHelens:** As Hood. Crater rim is real terrain.
- **Core/MemorialColiseum:** Square, entrance kept on the installed side. REMOVE the base-game glass panes (and plywood-backed ones) and the hidden collision cubes. Footprint is now 1495 each way against about 1180 for the old podium, so check barricades close to it. Flood towers reach 2723.
- **Core/RoseGardenArena:** Entrance -Y with the collapsed section beside it. Old hidden collision blocks should go.
- **Landmarks/FremontArch:** Origin kept, arch axis X. Broken at 68% of the span. Our broken deck covers x 0 to 1325; west of x 0 the game I-405 stub still carries the road. Shorter than the old bounds at +X because the span is missing.
- **Landmarks/GoByTrainSign:** Front -Y. As Union Station.
- **Landmarks/HawthorneBridgeTowers:** Normal state: the lift span is trusses only, the game deck stays. Raised and Destroyed carry their own span deck, so the game deck pieces between the towers must be disabled in those states.
- **Landmarks/PowellsSign:** Front -Y. PowellsSignArms.nif stays in use as it is.
- **Landmarks/SteelBridgeTowers:** Same states and same deck rule as Hawthorne.
- **Landmarks/UnionStationSign:** Front -Y. Less tall than the old one. New wall brackets. No collision: thin, high on the tower.
- **Landmarks/WhiteStagSign:** Front -Y, origin bottom centre. Taller (1118) and deeper (support frame to y 203) than the old one, narrower. REMOVE the separate base-game radstag statue ref that stood on the old sign.
- **New/BigPink:** Footprint 3468 x 2198, origin ground centre. Outside shell only, so the existing lobby door, service stair and mast refs of the placed Big Pink need keeping or refitting. Suggested: the superblock it stands on now (Broadway to Naito, Madison to Burnside).
- **New/LloydCenter:** Footprint 5048 x 3120, origin ground centre, front -Y. Suggested: the Lloyd district over Vault 971, rink above the vault stair, and well spaced from the coliseum and arena.
- **New/MAX/RCMaxCar01:** Long axis X, rail top at z 0. The base-game MonorailCarFront01 (00106A1B) and Mid01 (00106A17) it stands in for have their bottom at z -159, so a base swap needs +159 in z. Wrecks 00001B69 and 00001B6A can use _Derailed. Needs new STAT records.
- **New/MAX/RCMaxCar01_Derailed:** Whole wreck, ground at z 0.
- **New/MAX/RCMaxCar01_SectionA:** Half car, same origin as the full car.
- **New/MAX/RCMaxCar01_SectionB:** Other half, same origin.
- **New/MAX/RCMaxPole01:** Catenary pole, arm toward -Y.
- **New/MooringMast:** Same origin as BigPink.nif: place with identical position and rotation.
- **New/VoodooDoughnuts:** Footprint 1035 x 914, origin at the ground near one front corner (not centred), front -Y. Suggested: the current Voodoo Rad Doughnut spot in Old Town.
- **New/VoodooDoughnuts_Sign:** Same origin as VoodooDoughnuts.nif.
- **New/VoodooPinkBox:** Hand prop, origin bottom centre.
- **New/VoodooPinkBox_Open:** As above, lid open.
- **New/WeatherMachine:** Origin base centre. Suggested: Pioneer Courthouse Square, at the current Weather Machine.
- **North/PaulBunyan:** Front +X, as installed. Plinth top is z 104; the old hidden plinth blocks reached z 248 and must go.
- **North/StJohnsBridge:** Origin at the west end, axis X. The game deck carries the road; towers fitted to the same two spots.
- **North/USSPortland:** Long axis X. Deck is now at z 880 to 896+, so the hidden deck blocks need moving to match (or removing, the hull has collision). Laser turret is at the stern.
- **North/Vigilant:** Bow -X. A single Prydwen-style envelope: NO top flight deck. The NPC, vertibird and winch positions and the 106 hidden collision cubes were laid out for the old ship and must be refitted before this goes in.
- **PDX/PDXHangar:** Scaled to the exact installed bounds, doors on the installed side. Door left open.
- **Story/BensonBubbler:** Full height 78. _Water has running jets, _Steam adds steam. Very small: no LOD.
- **Story/Portlandia:** Front +Y, wall plane y -180, ledge top z 0. Narrower ledge than before, hand reaches to y 422.
- **WestHills/RCTramCabin01:** NiNode root, BSX 130 and node flags 14 as installed, origin on the rope line, axis X, cabin floor depth kept. Cabin itself is slimmer.
- **New/Factions:** six factions (Bridgeburners, Compact, FortVancouver, FreeCoop, Loowit, RoseAccord), each a banner pole (origin base centre, cloth toward +X) and a barricade (front -Y, ground at z 0). Place at each faction's own camps.
- **New/Murals/RCMural01 to 03:** flat worn decals 700 x 350, facing -Y, origin bottom centre. Place 1 unit off a wall. No collision on purpose.
- **Mountain steam and ash:** `_Steam` and `_Ash` are whole mountains with the plume. `_PlumeSteam` and `_PlumeAsh` are only the plume, with the same origin. Distant LOD cannot change state, so the safe way is to keep the plain mountain and enable a plume NIF on top as a full-LOD reference. The ash plume on Hood reaches z 26496.

## Vault doors

No new mesh. The base-game doors `VltGearDoor01`, `VltGearDoor02` and `VltGearDoorStatic01` all show their number through one material, so a material swap record per door is enough:

| Vault | Swap `Interiors\Vault\Vault111\VaultNumber111.BGSM` for |
|---|---|
| 503 | `RoseCity\New\VaultNumber503.BGSM` |
| 971 | `RoseCity\New\VaultNumber971.BGSM` |
| 205 | `RoseCity\New\VaultNumber205.BGSM` |
| 1845 | `RoseCity\New\VaultNumber1845.BGSM` |
| 1859 | `RoseCity\New\VaultNumber1859.BGSM` |
| 1980 | `RoseCity\New\VaultNumber1980.BGSM` |

`VltGearDoor081` (the one phase 7 uses) shares the `VltGearDoor02` mesh. Check whether its base record already has a swap (it should read 81), because a reference swap has to start from the material it ends up showing. The four-digit numbers are condensed to fit the same plate.

## Materials per model

- `Backdrop/MtHood`: Backdrop\MtHood.BGSM
- `Backdrop/MtHood_Ash`: Backdrop\MtHood.BGSM, Backdrop\Plume_ash.BGSM
- `Backdrop/MtHood_PlumeAsh`: Backdrop\Plume_ash.BGSM
- `Backdrop/MtHood_PlumeSteam`: Backdrop\Plume_steam.BGSM
- `Backdrop/MtHood_Steam`: Backdrop\MtHood.BGSM, Backdrop\Plume_steam.BGSM
- `Backdrop/MtStHelens`: Backdrop\MtStHelens.BGSM
- `Backdrop/MtStHelens_Ash`: Backdrop\MtStHelens.BGSM, Backdrop\Plume_ash.BGSM
- `Backdrop/MtStHelens_PlumeAsh`: Backdrop\Plume_ash.BGSM
- `Backdrop/MtStHelens_PlumeSteam`: Backdrop\Plume_steam.BGSM
- `Backdrop/MtStHelens_Steam`: Backdrop\MtStHelens.BGSM, Backdrop\Plume_steam.BGSM
- `Core/MemorialColiseum`: Shared\BoardFace_8e26f4.BGSM, Shared\Concrete_0957ad.BGSM, Shared\Concrete_0957ad_2S.BGSM, Shared\FieldGrass_226fab_2S.BGSM, Shared\GlassDirty_669ce9.BGSM, Shared\Infield_9fb05a_2S.BGSM, Shared\LampLens_ca1303.BGSM, Shared\Mullion_837fe9.BGSM, Shared\PaintCream_c93fbb.BGSM, Shared\PaintCream_c93fbb_2S.BGSM, Shared\Planks_420bf3.BGSM, Shared\ScrapSheet_f1484c.BGSM, Shared\SeatsFadedGreen_4b3e10_2S.BGSM, Shared\SteelRust_585658.BGSM, Shared\WallGreen_f0f871.BGSM, Shared\WallGreen_f0f871_2S.BGSM
- `Core/RoseGardenArena`: Shared\Concrete_db28c4.BGSM, Shared\Concrete_db28c4_2S.BGSM, Shared\DarkPanel_e7caf4.BGSM, Shared\Glass_4708ad.BGSM, Shared\Glass_4708ad_2S.BGSM, Shared\MetalPanel_f55d86.BGSM, Shared\MetalPanel_f55d86_2S.BGSM, Shared\Planks_449e60.BGSM, Shared\Steel_3dfbeb.BGSM
- `Landmarks/FremontArch`: Shared\Concrete_a66c05.BGSM, Shared\Deck_2c61fa.BGSM, Shared\PaintGrey_8a9c60.BGSM, Shared\RustRaw_5b27ad.BGSM, Shared\Steel_629b23.BGSM
- `Landmarks/GoByTrainSign`: Shared\NeonRedDead_f8cca9.BGSM, Shared\NeonRed_f99a5a.BGSM, Shared\Steel_e4385f.BGSM
- `Landmarks/HawthorneBridgeTowers`: Shared\Concrete_a66c05.BGSM, Shared\Glass_5f69f2.BGSM, Shared\Paint_9fa16e.BGSM, Shared\Steel_410fcf.BGSM, Shared\Trim_7d2939.BGSM
- `Landmarks/HawthorneBridgeTowers_Destroyed`: Shared\Concrete_a66c05.BGSM, Shared\Deck_2c61fa.BGSM, Shared\Glass_5f69f2.BGSM, Shared\Paint_9fa16e.BGSM, Shared\Steel_410fcf.BGSM, Shared\Trim_7d2939.BGSM
- `Landmarks/HawthorneBridgeTowers_Raised`: Shared\Concrete_a66c05.BGSM, Shared\Deck_2c61fa.BGSM, Shared\Glass_5f69f2.BGSM, Shared\Paint_9fa16e.BGSM, Shared\Steel_410fcf.BGSM, Shared\Trim_7d2939.BGSM
- `Landmarks/PowellsSign`: Shared\BulbDead_2e55e9.BGSM, Shared\Bulb_6a9461.BGSM, Shared\LetterRed_5977b5_2S.BGSM, Shared\MarqueeBox_b7921d.BGSM, Shared\MarqueeFace_d66797.BGSM, Shared\NeonRed_f99a5a.BGSM, Shared\NeonYellow_ab3b81.BGSM
- `Landmarks/SteelBridgeTowers`: Shared\Concrete_a66c05.BGSM, Shared\Glass_5f69f2.BGSM, Shared\Paint_d4c362.BGSM, Shared\Steel_410fcf.BGSM, Shared\Trim_d687bd.BGSM
- `Landmarks/SteelBridgeTowers_Destroyed`: Shared\Concrete_a66c05.BGSM, Shared\Deck_2c61fa.BGSM, Shared\Glass_5f69f2.BGSM, Shared\Paint_d4c362.BGSM, Shared\Steel_410fcf.BGSM, Shared\Trim_d687bd.BGSM
- `Landmarks/SteelBridgeTowers_Raised`: Shared\Concrete_a66c05.BGSM, Shared\Deck_2c61fa.BGSM, Shared\Glass_5f69f2.BGSM, Shared\Paint_d4c362.BGSM, Shared\Steel_410fcf.BGSM, Shared\Trim_d687bd.BGSM
- `Landmarks/UnionStationSign`: Shared\NeonRedDead_f8cca9.BGSM, Shared\NeonRed_f99a5a.BGSM, Shared\Steel_e4385f.BGSM
- `Landmarks/WhiteStagSign`: Shared\BulbDead_2e55e9.BGSM, Shared\BulbOn_f52e34.BGSM, Shared\CabinetRed_268d20.BGSM, Shared\FaceCream_1c7805.BGSM, Shared\GhostPaint_8493c1_2S.BGSM, Shared\LetterGreen_3f8c60_2S.BGSM, Shared\NeonDeadWhite_c9bd4f_2S.BGSM, Shared\NeonGreenDead_521fed.BGSM, Shared\NeonGreen_6a5b42.BGSM, Shared\NeonRed_74711d.BGSM, Shared\NeonWhite_2095d0.BGSM, Shared\NeonWhite_2095d0_2S.BGSM, Shared\NeonYellow_fc8cd0.BGSM, Shared\OldTownFace_f20226_2S.BGSM, Shared\RimRed_72f56c.BGSM, Shared\Socket_47f339.BGSM, Shared\StagWhite_c4105a.BGSM, Shared\SteelRust_ec8aec.BGSM
- `New/BigPink`: Shared\Concrete_5d34ff_2S.BGSM, Shared\DarkInterior_753b97_2S.BGSM, Shared\PinkGlass_c1e55d_2S.BGSM, Shared\PinkGranite_243759.BGSM
- `New/Factions/BannerPole_Bridgeburners`: New\Factions\BannerPole.BGSM, New\Factions\Banner_Bridgeburners.BGSM
- `New/Factions/BannerPole_Compact`: New\Factions\BannerPole.BGSM, New\Factions\Banner_Compact.BGSM
- `New/Factions/BannerPole_FortVancouver`: New\Factions\BannerPole.BGSM, New\Factions\Banner_FortVancouver.BGSM
- `New/Factions/BannerPole_FreeCoop`: New\Factions\BannerPole.BGSM, New\Factions\Banner_FreeCoop.BGSM
- `New/Factions/BannerPole_Loowit`: New\Factions\BannerPole.BGSM, New\Factions\Banner_Loowit.BGSM
- `New/Factions/BannerPole_RoseAccord`: New\Factions\BannerPole.BGSM, New\Factions\Banner_RoseAccord.BGSM
- `New/Factions/Barricade_Bridgeburners`: New\Factions\Barricade.BGSM, New\Factions\Stripe_Bridgeburners.BGSM
- `New/Factions/Barricade_Compact`: New\Factions\Barricade.BGSM, New\Factions\Stripe_Compact.BGSM
- `New/Factions/Barricade_FortVancouver`: New\Factions\Barricade.BGSM, New\Factions\Stripe_FortVancouver.BGSM
- `New/Factions/Barricade_FreeCoop`: New\Factions\Barricade.BGSM, New\Factions\Stripe_FreeCoop.BGSM
- `New/Factions/Barricade_Loowit`: New\Factions\Barricade.BGSM, New\Factions\Stripe_Loowit.BGSM
- `New/Factions/Barricade_RoseAccord`: New\Factions\Barricade.BGSM, New\Factions\Stripe_RoseAccord.BGSM
- `New/LloydCenter`: Shared\BrickTan_53f72c.BGSM, Shared\Concrete_4cbf90.BGSM, Shared\FloorTile_5254f5.BGSM, Shared\GlassDirty_e75693.BGSM, Shared\IceDirty_cf4636_2S.BGSM, Shared\Marquee_7541e9.BGSM, Shared\Marquee_7541e9_2S.BGSM, Shared\RinkBoards_b68d60.BGSM, Shared\Rubble_045dd2.BGSM, Shared\ShopDark_65826b.BGSM, Shared\Shutter_58f1ed.BGSM, Shared\SignCream_469c1d.BGSM, Shared\SignOrange_e42668.BGSM, Shared\SignRed_a22a65.BGSM, Shared\SignTeal_c03357.BGSM, Shared\SteelRust_5f63d3.BGSM
- `New/MAX/RCMaxCar01`: New\MAX\RCMaxCar01.BGSM
- `New/MAX/RCMaxCar01_Derailed`: New\MAX\RCMaxCar01_Derailed.BGSM
- `New/MAX/RCMaxCar01_SectionA`: New\MAX\RCMaxCar01.BGSM
- `New/MAX/RCMaxCar01_SectionB`: New\MAX\RCMaxCar01.BGSM
- `New/MAX/RCMaxPole01`: New\MAX\RCMaxPole01.BGSM
- `New/MooringMast`: Shared\BoSRed_f235b3.BGSM, Shared\Steel_99f0d4.BGSM
- `New/Murals/RCMural01`: New\Murals\Mural01.BGSM
- `New/Murals/RCMural02`: New\Murals\Mural02.BGSM
- `New/Murals/RCMural03`: New\Murals\Mural03.BGSM
- `New/VoodooDoughnuts`: Shared\Awning_b6a3f7_2S.BGSM, Shared\Glass_46022d.BGSM, Shared\Interior_9f298f.BGSM, Shared\NeonRadGreen_555893.BGSM, Shared\PinkBox_92a784.BGSM, Shared\PinkBox_92a784_2S.BGSM, Shared\PinkPaint_602029.BGSM, Shared\Plywood_6f8fd1.BGSM, Shared\PurplePaintBrick_0a935b.BGSM, Shared\Sidewalk_f5dac8.BGSM, Shared\Steel_5e7f0f.BGSM, Shared\Trim_578225.BGSM
- `New/VoodooDoughnuts_Sign`: Shared\BulbDead_6614a8.BGSM, Shared\Bulb_454e6e.BGSM, Shared\NeonDead_20ab17_2S.BGSM, Shared\NeonPink_3213f2.BGSM, Shared\NeonPink_3213f2_2S.BGSM, Shared\NeonPurple_61ba58.BGSM, Shared\NeonPurple_61ba58_2S.BGSM, Shared\NeonRadGreen_555893_2S.BGSM, Shared\NeonYellow_9dc0d3.BGSM, Shared\NeonYellow_9dc0d3_2S.BGSM, Shared\SignCab_db7df0.BGSM, Shared\Steel_5e7f0f.BGSM
- `New/VoodooPinkBox`: New\VoodooPinkBox.BGSM, New\VoodooPinkBox_2S.BGSM
- `New/VoodooPinkBox_Open`: New\VoodooPinkBox_Open.BGSM, New\VoodooPinkBox_Open_Glow.BGSM
- `New/WeatherMachine`: New\WeatherMachine.BGSM, New\WeatherMachine_2S.BGSM, New\WeatherMachine_Glass.BGSM, New\WeatherMachine_Glow.BGSM
- `North/PaulBunyan`: North\PaulBunyan.BGSM, North\PaulBunyan_2S.BGSM
- `North/StJohnsBridge`: Shared\Concrete_a66c05.BGSM, Shared\PaintGreen_0ec899.BGSM, Shared\Steel_629b23.BGSM
- `North/USSPortland`: Shared\AntiFoul_94aeaf.BGSM, Shared\DarkSteel_9f12aa.BGSM, Shared\DeckPlanks_f5942d.BGSM, Shared\FunnelTop_aa6aa9.BGSM, Shared\Glass_5a71a4.BGSM, Shared\HullGrey_998b8b.BGSM, Shared\LaserCoil_176255.BGSM, Shared\LaserLens_f5dcc2.BGSM, Shared\SuperGrey_7808c1.BGSM
- `North/Vigilant`: North\Vigilant_Paint.BGSM, North\Vigilant_pryarm01_plain_2S.BGSM, North\Vigilant_prycanvas_canvas_2S.BGSM, North\Vigilant_pryceiling01_plain_2S.BGSM, North\Vigilant_prydetails01_hull_2S.BGSM, North\Vigilant_pryengine01_plain_2S.BGSM, North\Vigilant_pryfloor01_plain_2S.BGSM, North\Vigilant_prygasbag01_hull_2S.BGSM, North\Vigilant_prygasbag02_hull_2S.BGSM, North\Vigilant_prygasbag03_hull_2S.BGSM, North\Vigilant_pryhull01_hull_2S.BGSM, North\Vigilant_pryhull03_hull_2S.BGSM, North\Vigilant_pryhull04_hull_2S.BGSM, North\Vigilant_pryhull05_hull_2S.BGSM, North\Vigilant_pryhull06_hull_2S.BGSM, North\Vigilant_pryhull07_hull_2S.BGSM, North\Vigilant_pryhull08_hull_2S.BGSM, North\Vigilant_pryhull09_hull_2S.BGSM, North\Vigilant_pryhull11_hull_2S.BGSM, North\Vigilant_pryhull12_hull_2S.BGSM, North\Vigilant_pryramp01_plain_2S.BGSM, North\Vigilant_prystairs01_plain_2S.BGSM, North\Vigilant_prytail01_hull_2S.BGSM, North\Vigilant_prywalkway01_plain_2S.BGSM, North\Vigilant_prywall01_plain_2S.BGSM, North\Vigilant_prywall02_plain_2S.BGSM, North\Vigilant_prywall03_plain_2S.BGSM, North\Vigilant_prywall04_plain_2S.BGSM, North\Vigilant_prywall06_plain_2S.BGSM, North\Vigilant_prywindows01_plain_2S.BGSM, Shared\coneorange_05407e.BGSM, Shared\conesteel_fd3b01.BGSM, Shared\conesteel_fd3b01_2S.BGSM, Shared\conewhite_4da6d9.BGSM
- `PDX/PDXHangar`: Shared\Concrete_db28c4.BGSM, Shared\Interior_65826b.BGSM, Shared\PaintRed_706fd1.BGSM, Shared\RibbedCladding_194be4.BGSM, Shared\RibbedCladding_194be4_2S.BGSM, Shared\Steel_3dfbeb.BGSM
- `Story/BensonBubbler`: Story\BensonBubbler.BGSM, Story\BensonBubbler_2S.BGSM
- `Story/BensonBubbler_Steam`: Backdrop\Plume_steam.BGSM, Story\BensonBubbler.BGSM, Story\BensonBubbler_2S.BGSM, Story\BubblerWater.BGSM
- `Story/BensonBubbler_Water`: Story\BensonBubbler.BGSM, Story\BensonBubbler_2S.BGSM, Story\BubblerWater.BGSM
- `Story/Portlandia`: Story\Portlandia.BGSM, Story\Portlandia_2S.BGSM
- `WestHills/RCTramCabin01`: WestHills\RCTramCabin01.BGSM, WestHills\RCTramCabin01_2S.BGSM

## Left out, and why

- **Collision on the mountains, the two station signs and the murals:** backdrop, out of reach, or flat decals.
- **LOD for props under 900 units** (bubbler, boxes, banners, barricades, weather machine, catenary pole): too small to show. The tram cabin is a moving object, so it has none either.
- **The plain ~25/10/3% LOD split on landmarks:** 3% of these shapes fell apart when rendered, so the far levels keep more triangles. See EXPORT_LOG.md.
- **Not checked in game.** All pictures were rendered in Blender, where FO4 lighting, glow and wetness look different.
