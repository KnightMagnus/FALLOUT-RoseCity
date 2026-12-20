"""World step: the approved murals (RCMural04-09) and street art (RCPoster_*, RCStencil_*, RCTag_*) on walls in the city.
Reads placements\\street_art_plan.json. Adds records only; nothing existing is moved. Run through stage_run.bat. --undo removes the step."""
import json, math, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import espio
STEP = 'street_art'; plugin = espio.Plugin(); man = espio.load_manifest(); sid = espio.StableIds(plugin, man, STEP); old = man.get(STEP, {}).get('fids', []) + man.get(STEP, {}).get('stats', [])
if old: print('removed', plugin.remove_fids(old))
if '--undo' in sys.argv: man.pop(STEP, None); plugin.save(); espio.save_manifest(man); sys.exit()
L = json.load(open(os.path.join(espio.ROOT, 'placements', 'street_art_plan.json'))); g = next(i for i in plugin.items if isinstance(i, espio.Grp) and i.gtype == 0 and i.label == b'STAT'); base = {}; used = plugin.all_fids(); n = plugin.next_fid() & 0xFFFFFF
for m in sorted({q['model'] for q in L}):
    ed = 'RC_New_' + m[2:]; f = sid.get(ed)
    if not f or f in used:
        while (0x01000000 | n) in used: n += 1
        f = 0x01000000 | n
    used.add(f); w, h = (350, 350) if 'Mural' in m else (22, 45) if 'Poster' in m else (35, 70) if 'Stencil' in m else (49, 98); r = espio.Rec('STAT', 0, f, 0, espio.FORM_VER, 0, b'')
    r.set_subs([('EDID', ed.encode() + b'\0'), ('OBND', struct.pack('<6h', -w, -1, 0, w, 1, h)), ('MODL', ('RoseCity\\New\\%s\\%s.nif' % ('Murals' if 'Mural' in m else 'StreetArt', m)).encode() + b'\0'), ('DNAM', struct.pack('<fIff', 90.0, 0, 1.0, 1.0))]); g.items.append(r); base[m] = f
plugin._recount(max(used) + 1 if max(used) >> 24 == 1 else plugin.hedr()[2])
fids, sk = plugin.add_refs([dict(base=base[q['model']], pos=tuple(q['pos']), rot=(0, 0, math.radians(q['rz'])), scale=q['scale']) for q in L]); assert not sk, sk
man[STEP] = dict(fids=fids, stats=sorted(base.values()), stable_ids=sid.save({'RC_New_' + m[2:]: f for m, f in base.items()})); plugin.save(); espio.save_manifest(man); print(STEP, len(base), 'models', len(fids), 'refs')
