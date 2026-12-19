# Export log

Decisions made while turning the remade art into game files. Dates: 18 December 2026. Scripts: `art\asset_remake\work\export_pipe`.

## General
- Source of truth is the scene scripts, rerun here. Render-only objects (ground, cameras, scale figures) are stripped.
- 70 units per metre. Origin, name and front follow the installed file; where the art faced another way it was rotated (Vigilant, Paul Bunyan, hangar, Go By Train).
- Big hard-surface models use shared wrapping textures (`Textures\RoseCity\Shared`) with shading in vertex colour. Statues, small props, tram and MAX use their own baked textures. 2048 for large pieces, 1024 or less for props.
- Formats: BC1/BC3 diffuse, BC5 normal, BC5 smoothness/spec, FO4 BGSM version 2. Open sheets use a two-sided copy of the material.
- Collision: boxes and convex pieces merged into one static mesh; thin rails, lettering and cables left out. Every blob was decoded again and compared with the mesh bounds and triangle count.
- Files no NIF uses (142) were moved to `work\unused`. Nothing was deleted.

## Triangle budgets
- White Stag 21k, Coliseum 25k, statues 34k and 38k, all inside hero range. Voodoo sign cut from 22.5k to 14.6k, still over the building range because of the neon lettering. Vigilant 46k (from 219k), a little over the 30 to 40k goal, since going lower tore the open hull plates. Mountains 59k.

## LOD
- First pass at 25/10/3% was rendered and rejected for landmarks: letters vanished, hull plates scattered, bridge cables and the hangar roof disappeared.
- White Stag and Powell's: far levels are simple panels wearing a straight-on picture of the finished sign.
- Vigilant LOD8 to 32: a closed skin wrapped around the hull, then simplified. The painted name is not on those levels.
- St Johns: one set of pieces for all levels (5152 triangles) so the arches and main cables stay. Suspender wires and the deck truss are left out.
- Other landmarks keep at least about 900 triangles at every level. These are single objects, so the cost is small.
- Big Pink's LOD is a solid ribbed prism; the Coliseum's uses plain masts.

## Per model
- Mountains: real terrain, exaggerated to reach the installed summit heights. States for steam and ash, plus plume-only files.
- Lift bridges: towers matched to the installed deck height, pier depth and top. Parts that crossed the roadway removed. Raised and Destroyed states made.
- St Johns: towers and cables refitted to the game bridge's spacing; its own deck removed.
- Fremont: broken at 68% of the span; own broken deck only from x 0.
- USS Portland: hull, superstructure and guns kept, scaled to the installed length.
- Hangar: turned 90 degrees and scaled to the installed bounds; floor slab extended, closed foundation added.
- Arena: entrance portal moved 3 m closer and barricades pulled in, to stay near the installed footprint.
- Portlandia: scaled to 0.737 and given a tapered stone bracket so she hangs on the wall like the old one.
- Paul Bunyan: shifted 80 units so the statue sits over the old origin.
- Vigilant: keeps the Prydwen's own texture layout, base-game normal and gloss maps, with our tinted colour maps. Name and emblem are painted decals.
- Powell's: the sign's own brackets dropped, because PowellsSignArms.nif already does that job.
- Vault doors: number decal material found on the base meshes, so only textures and materials were made.
