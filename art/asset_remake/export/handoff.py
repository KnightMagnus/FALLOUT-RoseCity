import json,glob,os,re
H=os.path.dirname(os.path.abspath(__file__)); E=os.path.normpath(os.path.join(H,'..','..','export')); v=json.load(open(os.path.join(H,'verify.json'))); N=v['nifs']
rep={'Core/MemorialColiseum':'-1495 -1495 -420 / 1495 1495 2400','Core/RoseGardenArena':'-1450 -1590 -260 / 1450 1450 1610','Landmarks/FremontArch':'-3584 -1240 -417 / 3610 1240 1790','Landmarks/HawthorneBridgeTowers':'-1515 -610 -970 / 1515 610 3726','Landmarks/SteelBridgeTowers':'-1325 -1050 -752 / 1325 1050 3794','Landmarks/WhiteStagSign':'-762 -42 0 / 762 38 840','Landmarks/UnionStationSign':'-271 -26 0 / 271 40 210','Landmarks/GoByTrainSign':'-222 -26 0 / 222 40 226','Landmarks/PowellsSign':'-387 -42 0 / 387 26 265','North/StJohnsBridge':'-3 -1130 -774 / 8084 1130 3930','North/USSPortland':'-5200 -625 0 / 5200 625 3422','North/Vigilant':'-4140 -2322 -1888 / 3480 2322 1356','North/PaulBunyan':'-450 -450 0 / 469 450 1951','PDX/PDXHangar':'-910 -760 -200 / 910 760 962','Story/Portlandia':'-380 -288 -390 / 380 300 845','Story/BensonBubbler':'-26 -26 0 / 26 26 78','Backdrop/MtHood':'4120 -12360 -625 / 23360 6880 6500','Backdrop/MtStHelens':'-2658 2800 -625 / 13296 18752 4248','WestHills/RCTramCabin01':'-460 -220 -700 / 460 220 118'}
note={
'Backdrop/MtHood':'Origin and summit as installed. Wider skirt than before (real terrain), so check nothing playable sits inside the new radius.',
'Backdrop/MtStHelens':'As Hood. Crater rim is real terrain.',
'Landmarks/FremontArch':'Origin kept, arch axis X. Broken at 68% of the span. Our broken deck covers x 0 to 1325; west of x 0 the game I-405 stub still carries the road. Shorter than the old bounds at +X because the span is missing.',
'Landmarks/HawthorneBridgeTowers':'Normal state: the lift span is trusses only, the game deck stays. Raised and Destroyed carry their own span deck, so the game deck pieces between the towers must be disabled in those states.',
'Landmarks/SteelBridgeTowers':'Same states and same deck rule as Hawthorne.',
'Landmarks/WhiteStagSign':'Front -Y, origin bottom centre. Taller (1118) and deeper (support frame to y 203) than the old one, narrower. REMOVE the separate base-game radstag statue ref that stood on the old sign.',
'Landmarks/UnionStationSign':'Front -Y. Less tall than the old one. New wall brackets. No collision: thin, high on the tower.',
'Landmarks/GoByTrainSign':'Front -Y. As Union Station.',
'Landmarks/PowellsSign':'Front -Y. PowellsSignArms.nif stays in use as it is.',
'North/StJohnsBridge':'Origin at the west end, axis X. The game deck carries the road; towers fitted to the same two spots.',
'North/USSPortland':'Long axis X. Deck is now at z 880 to 896+, so the hidden deck blocks need moving to match (or removing, the hull has collision). Laser turret is at the stern.',
'North/Vigilant':'Bow -X. A single Prydwen-style envelope: NO top flight deck. The NPC, vertibird and winch positions and the 106 hidden collision cubes were laid out for the old ship and must be refitted before this goes in.',
'North/PaulBunyan':'Front +X, as installed. Plinth top is z 104; the old hidden plinth blocks reached z 248 and must go.',
'Story/Portlandia':'Front +Y, wall plane y -180, ledge top z 0. Narrower ledge than before, hand reaches to y 422.',
'Story/BensonBubbler':'Full height 78. _Water has running jets, _Steam adds steam. Very small: no LOD.',
'Core/MemorialColiseum':'Square, entrance kept on the installed side. REMOVE the base-game glass panes (and plywood-backed ones) and the hidden collision cubes. Footprint is now 1495 each way against about 1180 for the old podium, so check barricades close to it. Flood towers reach 2723.',
'Core/RoseGardenArena':'Entrance -Y with the collapsed section beside it. Old hidden collision blocks should go.',
'PDX/PDXHangar':'Scaled to the exact installed bounds, doors on the installed side. Door left open.',
'WestHills/RCTramCabin01':'NiNode root, BSX 130 and node flags 14 as installed, origin on the rope line, axis X, cabin floor depth kept. Cabin itself is slimmer.',
'New/BigPink':'Footprint 3468 x 2198, origin ground centre. Outside shell only, so the existing lobby door, service stair and mast refs of the placed Big Pink need keeping or refitting. Suggested: the superblock it stands on now (Broadway to Naito, Madison to Burnside).',
'New/MooringMast':'Same origin as BigPink.nif: place with identical position and rotation.',
'New/LloydCenter':'Footprint 5048 x 3120, origin ground centre, front -Y. Suggested: the Lloyd district over Vault 971, rink above the vault stair, and well spaced from the coliseum and arena.',
'New/VoodooDoughnuts':'Footprint 1035 x 914, origin at the ground near one front corner (not centred), front -Y. Suggested: the current Voodoo Rad Doughnut spot in Old Town.',
'New/VoodooDoughnuts_Sign':'Same origin as VoodooDoughnuts.nif.',
'New/VoodooPinkBox':'Hand prop, origin bottom centre.','New/VoodooPinkBox_Open':'As above, lid open.',
'New/WeatherMachine':'Origin base centre. Suggested: Pioneer Courthouse Square, at the current Weather Machine.',
'New/MAX/RCMaxCar01':'Long axis X, rail top at z 0. The base-game MonorailCarFront01 (00106A1B) and Mid01 (00106A17) it stands in for have their bottom at z -159, so a base swap needs +159 in z. Wrecks 00001B69 and 00001B6A can use _Derailed. Needs new STAT records.',
'New/MAX/RCMaxCar01_SectionA':'Half car, same origin as the full car.','New/MAX/RCMaxCar01_SectionB':'Other half, same origin.','New/MAX/RCMaxCar01_Derailed':'Whole wreck, ground at z 0.','New/MAX/RCMaxPole01':'Catenary pole, arm toward -Y.'}
def st(r):
    r=r.replace('\\','/'); m=re.match(r'(.*)_(Raised|Destroyed|Steam|Ash|PlumeSteam|PlumeAsh|Water)$',r); return (m[1],m[2]) if m else (r,'')
rows={}; 
for k,n in N.items():
    r=k[len('Meshes\\RoseCity\\'):-4].replace('\\','/')
    if '/LOD/' in r: continue
    rows[r]=n
L=lambda r:sorted((int(re.search(r'_LOD(\d+)\.nif$',k)[1]),N[k]['tris']) for k in N if re.fullmatch(re.escape('Meshes\\RoseCity\\'+os.path.dirname(r).replace('/','\\')+'\\LOD\\'+os.path.basename(r))+r'_LOD\d+\.nif',k))
def b(x): return '%d %d %d / %d %d %d'%tuple(x)
o=[]; w=o.append
w('''# Handoff: remade Rose City models

Everything here is laid out like `Data`. Nothing has been installed and nothing in `Data`, `_cache\\stage` or `esp\\phases.json` was touched.
Units are game units, Z up. Counts below come from reloading the finished files (`work\\export_pipe\\verify.json`).

**%d NIFs (%d models and states, %d LOD files), %d textures, %d MB.** Every material and texture a NIF names exists here or in the base game.

## Read this before installing

1. **Collision is new and has never been in the game.** %d models carry it. Each one decodes back correctly with PyNifly, but only a playtest shows whether Fallout 4 accepts it. If a model crashes or misbehaves, the same model without collision is in `work\\nocollision` (same paths); pair it with hidden blocks as before.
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

''' % (len(N),len(rows),len(N)-len(rows),len(v['tex']),sum(t[4] for t in v['tex'].values())/2**20, sum(1 for r in rows.values() if r['col'])))
def table(t,f):
    w('## '+t+'\n'); w('| Model (under `Meshes\\RoseCity`) | Triangles | Bounds now | Bounds before | Collision triangles | LOD (level: triangles) |'); w('|---|---|---|---|---|---|')
    for r in sorted(rows):
        if not f(r): continue
        n=rows[r]; l=L(r); base,s=st(r)
        w('| %s.nif | %d | %s | %s | %s | %s |'%(r,n['tris'],b(n['bounds']),rep.get(base,'new') if not s else 'state of '+os.path.basename(base),n['col']['tris'] if n['col'] else 'none',', '.join('%d: %d'%x for x in l) or 'none'))
    w('')
R=lambda r: st(r)[0] in rep
table('Replacements and their states',R); table('New models',lambda r:not R(r))
w('LOD files are `<group>\\LOD\\<name>_LOD4/8/16(/32).nif`, using `<name>_LOD_d` or `<name>_LODCard_d` textures.\n')
w('## Notes per model\n')
for r in sorted(rows):
    if r in note: w('- **%s:** %s'%(r,note[r]))
w('- **New/Factions:** six factions (Bridgeburners, Compact, FortVancouver, FreeCoop, Loowit, RoseAccord), each a banner pole (origin base centre, cloth toward +X) and a barricade (front -Y, ground at z 0). Place at each faction\'s own camps.\n- **New/Murals/RCMural01 to 03:** flat worn decals 700 x 350, facing -Y, origin bottom centre. Place 1 unit off a wall. No collision on purpose.')
w('''- **Mountain steam and ash:** `_Steam` and `_Ash` are whole mountains with the plume. `_PlumeSteam` and `_PlumeAsh` are only the plume, with the same origin. Distant LOD cannot change state, so the safe way is to keep the plain mountain and enable a plume NIF on top as a full-LOD reference. The ash plume on Hood reaches z 26496.

## Vault doors

No new mesh. The base-game doors `VltGearDoor01`, `VltGearDoor02` and `VltGearDoorStatic01` all show their number through one material, so a material swap record per door is enough:

| Vault | Swap `Interiors\\Vault\\Vault111\\VaultNumber111.BGSM` for |
|---|---|''')
for n in (503,971,205,1845,1859,1980): w('| %d | `RoseCity\\New\\VaultNumber%d.BGSM` |'%(n,n))
w('''
`VltGearDoor081` (the one phase 7 uses) shares the `VltGearDoor02` mesh. Check whether its base record already has a swap (it should read 81), because a reference swap has to start from the material it ends up showing. The four-digit numbers are condensed to fit the same plate.

## Materials per model
''')
for r in sorted(rows): w('- `%s`: %s'%(r,', '.join(m.replace('Materials\\RoseCity\\','') for m in rows[r]['mats'])))
w('''
## Left out, and why

- **Collision on the mountains, the two station signs and the murals:** backdrop, out of reach, or flat decals.
- **LOD for props under 900 units** (bubbler, boxes, banners, barricades, weather machine, catenary pole): too small to show. The tram cabin is a moving object, so it has none either.
- **The plain ~25/10/3% LOD split on landmarks:** 3% of these shapes fell apart when rendered, so the far levels keep more triangles. See EXPORT_LOG.md.
- **Not checked in game.** All pictures were rendered in Blender, where FO4 lighting, glow and wetness look different.
''')
open(os.path.join(E,'HANDOFF.md'),'w',encoding='utf8').write('\n'.join(o))
log='''# Export log

Decisions made while turning the remade art into game files. Dates: 18 December 2026. Scripts: `art\\asset_remake\\work\\export_pipe`.

## General
- Source of truth is the scene scripts, rerun here. Render-only objects (ground, cameras, scale figures) are stripped.
- 70 units per metre. Origin, name and front follow the installed file; where the art faced another way it was rotated (Vigilant, Paul Bunyan, hangar, Go By Train).
- Big hard-surface models use shared wrapping textures (`Textures\\RoseCity\\Shared`) with shading in vertex colour. Statues, small props, tram and MAX use their own baked textures. 2048 for large pieces, 1024 or less for props.
- Formats: BC1/BC3 diffuse, BC5 normal, BC5 smoothness/spec, FO4 BGSM version 2. Open sheets use a two-sided copy of the material.
- Collision: boxes and convex pieces merged into one static mesh; thin rails, lettering and cables left out. Every blob was decoded again and compared with the mesh bounds and triangle count.
- Files no NIF uses (142) were moved to `work\\unused`. Nothing was deleted.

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
'''
open(os.path.join(E,'EXPORT_LOG.md'),'w',encoding='utf8').write(log)
