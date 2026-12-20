r"""World step "asset_place" (owner approved 2026-12-20): the remaining new models go into the city.
Signs, 20 extra murals and street art, Umber's easels, Sasquatch prints, toll booths and gates, the bell post, Lan Su's rock,
Mill Ends Park and its notes, the spore shrines, faction barricades, MAX wrecks, shop and interior props, Lloyd Center v2.
Spots: placements\asset_place_plan.json, measured on the installed meshes by work\v021\wallfind3.py and spotfind.py.
Runs after tunnels_open and touches none of its records, so those keep their FormIDs. Every removed or edited record is kept whole.
Run through stage_run.bat. Usage: asset_place.py [--dry] [--undo]"""
import json, math, os, struct, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import espio
import fix_common as FC
import fix_hw_deck_terrain as HW
import phase11_backdrop as P11
STEP = "asset_place"; PI = math.pi; R_ = math.radians
PLAN = os.path.join(espio.ROOT, "placements", "asset_place_plan.json")
LODOUT = os.path.join(espio.ROOT, "_cache", "work", "zz_asset_remake", "Data", "lod_own_asset_remake_2.json")
GAME = r"C:\Program Files (x86)\Steam\steamapps\common\Fallout 4\Data\Meshes"
N = "RoseCity\\New\\"
MODELS = {"HollywoodMarquee": r"RoseCity\Landmarks\HollywoodMarquee", "StarksVacuumsSign": r"RoseCity\Landmarks\StarksVacuumsSign", "OMSISign": r"RoseCity\Landmarks\OMSISign",
          "MaxCar01_Derailed": N + r"MAX\RCMaxCar01_Derailed", "MaxCar01_SectionA": N + r"MAX\RCMaxCar01_SectionA", "MaxCar01_SectionB": N + r"MAX\RCMaxCar01_SectionB",
          "VoodooPinkBox": N + "VoodooPinkBox", "VoodooPinkBox_Open": N + "VoodooPinkBox_Open"}
for k in ("AmbroseRadioCabinet", "TomorrowShopPlinth", "TomorrowShopPriceTag", "UnionStationPAHorn", "HollywoodProjectorLens", "ForemanPortableCore", "ArchiveTapeReels"): MODELS[k] = N + "C67\\" + k
for k in ("SasquatchPrint_Mud", "SasquatchPrint_Partial", "UmberEasel", "UmberPalette", "UmberCanvas_Calm", "UmberCanvas_Steaming", "UmberCanvas_Unfinished", "BridgeburnerTollBooth",
          "BridgeburnerTollGate", "CompactBellPost", "LoowitSporeShrine", "LanSuScholarRock", "MillEndsPark", "LeprechaunNote"): MODELS[k] = N + "V021\\" + k
zs = lambda s: s.encode("latin1") + b"\0"


def edid(rec): return dict(rec.subs()).get("EDID", b"").rstrip(b"\0").decode("latin1")


def undo(plugin, man, e):
    plugin.remove_fids(set(e.get("fids", [])) | set(e.get("int_fids", [])) | set(e.get("recs", [])))
    back = {int(k, 16): v for k, v in e.get("inplace", {}).items()}
    def w(items):
        for k, it in enumerate(items):
            if isinstance(it, espio.Grp): w(it.items)
            elif it.fid in back: items[k] = espio._parse(bytes.fromhex(back[it.fid]), 0, len(back[it.fid]) // 2)[0]
    w(plugin.items); FC.restore_originals(plugin, man, e); man.pop(STEP, None)


def main():
    plugin = espio.Plugin(); man = espio.load_manifest(); old = man.get(STEP, {}); ids = dict(old.get("stable_ids", {})); oldf = list(old.get("fids", [])); oldi = list(old.get("int_fids", []))
    if old: undo(plugin, man, old)
    if "--undo" in sys.argv: plugin._recount(plugin.hedr()[2]); plugin.save(); espio.save_manifest(man); print(STEP, "undone"); return
    T = espio.Terrain(); H = lambda x, y: float(HW.bil(T, T.units, x, y)); plan = json.load(open(PLAN)); S, WALL = plan["spots"], plan["walls"]
    bj = json.load(open(os.path.join(espio.HERE, "asset_test_bounds.json"))); BN = {}
    for k, v in bj.items(): BN[k.split("|", 1)[1].lower()] = v[0]                                    # later sets (export, v021) win
    for k in WALL: MODELS[k] = N + "Murals\\RC" + k
    idx = FC.refs_index(plugin); refs, ints, gone = [], [], set(); e = {"inplace": {}}; byname = {edid(r): f for f, (r, _, _) in idx.items() if edid(r)}
    tunnels = set(man["tunnels_open"]["fids"]) | {int(k, 16) for k in man["tunnels_open"].get("inplace", {})}
    def keep(r): assert r.fid not in tunnels; e["inplace"].setdefault("%08X" % r.fid, r.pack().hex())
    def add(m, x, y, z, rz=0.0, rx=0.0, ry=0.0, sc=1.0): refs.append(dict(m=m, pos=(float(x), float(y), float(z)), rot=(rx, ry, rz % (2 * PI)), scale=sc))
    def seat(m, x, y, hd, dz=0.0, box=(-40, -40, 40, 40), nose=0.0):                                             # level with the slope under the footprint, hd in degrees
        a = R_(hd); c, s = math.cos(a), math.sin(a); P = []
        for u in np.linspace(box[0], box[2], 7):
            for v in np.linspace(box[1], box[3], 7): P.append((u, v, H(x + u * c + v * s, y - u * s + v * c)))
        P = np.array(P); k = np.linalg.lstsq(np.c_[P[:, :2], np.ones(len(P))], P[:, 2], rcond=None)[0] + [nose, 0, 0]        # z = k0*u + k1*v + k2
        up = np.array([-k[0], -k[1], 1.0]); up /= np.linalg.norm(up); X = np.array([1.0, 0, k[0]]); X /= np.linalg.norm(X); Y = np.cross(up, X)
        L = np.c_[X, Y, up]; M = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]) @ L                              # local slope frame, then the heading (clockwise)
        b = -math.asin(M[2, 0]); g = math.atan2(M[2, 1], M[2, 2]); z = math.atan2(M[1, 0], M[0, 0]); add(m, x, y, k[2] + dz, -z, -g, -b)

    # signs
    add("HollywoodMarquee", 12740, 12933, 1023, R_(359.1)); add("StarksVacuumsSign", 331, 3411, 797, R_(175.4)); add("OMSISign", -2950, -9500, S["omsi"]["pos"][2])
    # murals and street art
    for k, v in sorted(WALL.items()): add(k, *v["pos"], R_(v["rz"]))
    # Umber: three easels facing the painter, the old frames, planks and paint strokes go
    for i, (f, cv) in enumerate(((0x01067F14, "Calm"), (0x01067F1B, "Steaming"), (0x01067F22, "Unfinished"))):
        r = idx[f][0]; keep(r); p = FC.ref_data(r)[1]; x, y = p[0], p[1]; z = min(H(x + a, y + b) for a in (-50, 0, 50) for b in (-50, 0, 50)) + 6
        e.setdefault("easels", {})["%08X" % f] = "UmberEasel"; FC.set_data(r, (x, y, z, 0, 0, PI / 2)); add("UmberCanvas_" + cv, x, y, z, PI / 2)
    gone |= {0x0107D5CB, *range(0x0107D5CC, 0x0107D5DD)}; seat("UmberPalette", -48650, 16735, 70, box=(-30, -20, 30, 20))
    # Sasquatch prints: the foot points along the trail
    for tr in (list(range(0x0106EC00, 0x0106EC07)), [f for f in range(0x0105DD17, 0x0105DD25) if f not in (0x0105DD1A, 0x0105DD20)]):
        P = [FC.ref_data(idx[f][0])[1][:2] for f in tr]; gone |= set(tr); k = 0
        for i, (x, y) in enumerate(P):
            a, b = P[max(i - 1, 0)], P[min(i + 1, len(P) - 1)]; L = math.hypot(b[0] - a[0], b[1] - a[1]); dx, dy = (b[0] - a[0]) / L, (b[1] - a[1]) / L; hd = math.degrees(math.atan2(dx, dy))
            for j in (-1, 0, 1):
                o = 14 if k % 2 else -14; seat("SasquatchPrint_Partial" if k % 4 == 3 else "SasquatchPrint_Mud", x + dx * 105 * j + dy * o, y + dy * 105 * j - dx * o, hd, .5, (-20, -22, 20, 22)); k += 1
    # tolls
    q = S["booth_haw"]["pos"]; add("BridgeburnerTollBooth", q[0], q[1], S["booth_haw"]["lo"] + 2); q = S["gate_haw"]["pos"]; add("BridgeburnerTollGate", *q); gone.add(0x0107A901)
    add("BridgeburnerTollBooth", -6575, 8430, 771); q = S["gate_steel"]["pos"]; add("BridgeburnerTollGate", *q); gone.add(0x0107A8E7)
    q = S["bellpost"]["pos"]; add("CompactBellPost", q[0], q[1], S["bellpost"]["lo"] + 2)
    # Lan Su, Mill Ends, Loowit shrines
    add("LanSuScholarRock", -15036, 5733, S["rock"]["lo"] + 1, R_(56)); gone.add(0x0107B031)
    add("MillEndsPark", *S["millends"]["pos"]); gone |= {0x0107A8DA, 0x0107A8DB, 0x0107A8DC}
    for k, v in S.items():
        if k.startswith("note_"): add("LeprechaunNote", v["pos"][0], v["pos"][1], v["pos"][2] + .7, R_(v["rz"] + 37 * len(refs)))
    for i, (a, b) in enumerate(((0x0106938F, 0x01069390), (0x0106939F, 0x010693A0), (0x010693AF, 0x010693B0), (0x010693BF, 0x010693C0)), 1):
        p = FC.ref_data(idx[a][0])[1]; hd = math.degrees(FC.ref_data(idx[byname["RC_BO_LoowitOffering%d" % i]][0])[1][5]); seat("LoowitSporeShrine", p[0], p[1], hd, -4, (-55, -50, 55, 50)); gone |= {a, b}
    # faction barricades (their records are already in the plugin), MAX wrecks, station horn
    for k, fa in (("FreeCoop", "FreeCoop"), ("RoseAccord", "RoseAccord"), ("Loowit", "Loowit"), ("Compact", "Compact"), ("Compact2", "Compact")):
        v = S["barr_" + k]; n = "RC_New_Barricade_" + fa
        if k == "Loowit": seat(n, v["pos"][0], v["pos"][1], v["rz"], -3, (-137, -25, 186, 25))
        else: add(n, v["pos"][0], v["pos"][1], v["lo"] - 1, R_(v["rz"]))
    v = S["wreck_64"]; seat("MaxCar01_Derailed", v["pos"][0], v["pos"][1], v["rz"], -60, (-876, -454, 848, 561), .1)                         # the model is nose-up; settle it on its wheels
    v = S["wreck_25"]; a = R_(v["rz"]); c, s = math.cos(a), math.sin(a); seat("MaxCar01_SectionA", v["pos"][0], v["pos"][1], v["rz"], -6, (-948, -92, -2, 92)); seat("MaxCar01_SectionB", v["pos"][0] + 170 * s, v["pos"][1] + 170 * c, v["rz"] - 8, -6, (-70, -92, 948, 92))
    add("UnionStationPAHorn", -18760, 9105.2, 930)
    # interiors
    def inside(cell, m, x, y, z, rz=0): ints.append(dict(cell=cell, m=m, pos=(float(x), float(y), float(z)), rot=(0.0, 0.0, R_(rz) % (2 * PI))))
    inside("RC_StarksVacuums", "TomorrowShopPlinth", 730, 240, 0); inside("RC_StarksVacuums", "TomorrowShopPriceTag", 730, 170, 34); inside("RC_StarksVacuums", "AmbroseRadioCabinet", 1284, 1576, 56.5, 180)
    inside("RC_HollywoodTheatre", "HollywoodProjectorLens", 1818, 552, 56.5); inside("RC_Int_HillsboroFab", "ForemanPortableCore", 2348, 1310, 56.5); inside("RC_Int_Vault971", "ArchiveTapeReels", 2862, 512, 56.5)
    inside("RC_VoodooRadDoughnut", "VoodooPinkBox", 330, 470, 78); inside("RC_VoodooRadDoughnut", "VoodooPinkBox", 292, 474, 78, 8); inside("RC_VoodooRadDoughnut", "VoodooPinkBox_Open", 205, 468, 78)

    # ---- records
    sg = next(g for g in plugin.items if isinstance(g, espio.Grp) and g.gtype == 0 and g.label == b"STAT"); have = {edid(r): r for r in sg.items}; used = plugin.all_fids(); nx = plugin.next_fid(); base = {}; made = []
    for m in sorted(MODELS):
        ed = "RC_New_" + m; assert ed not in have, ed; f = ids.get(ed)
        if not f or f in used:
            while (0x01000000 | nx) in used: nx += 1
            f = 0x01000000 | nx
        used.add(f); md = MODELS[m] + ".nif"; assert os.path.exists(os.path.join(GAME, md)), md
        sg.items.append(P11.stat_record(f, ed, md, BN[md.lower()])); base[m] = f; ids[ed] = f; made.append(f)
    for k in have: base.setdefault(k, have[k].fid)
    for fh, m in e.pop("easels").items(): r = idx[int(fh, 16)][0]; r.set_subs([(t, struct.pack("<I", base[m]) if t == "NAME" else v) for t, v in r.subs() if t != "XSCL"])
    ml = have["RC_New_LloydCenter"]; keep(ml); ml.set_subs([(t, zs(N + "LloydCenter_v2.nif") if t == "MODL" else struct.pack("<6h", -2540, -1825, -147, 2844, 1728, 1317) if t == "OBND" else v) for t, v in ml.subs() if t != "MODT"])
    plugin._recount(max(nx + 1, plugin.next_fid()))
    assert not gone & tunnels
    FC.remove_with_originals(plugin, man, STEP, gone, e)
    for q in refs: q["base"] = base[q["m"]]
    hv = plugin.all_fids(); fids, sk = plugin.add_refs(refs, fids=[f if f not in hv else None for f in oldf[:len(refs)]] + [None] * max(0, len(refs) - len(oldf))); assert not sk
    cells = {}
    def w(items):
        for i, it in enumerate(items):
            if isinstance(it, espio.Grp): w(it.items)
            elif it.type == "CELL": cells[edid(it)] = next((g for g in items[i + 1].items if g.gtype == 9), None) if i + 1 < len(items) and isinstance(items[i + 1], espio.Grp) else None
    w(plugin.interior_top().items); hv = plugin.all_fids(); nx = plugin.next_fid(); ifids = []
    for i, q in enumerate(ints):
        f = oldi[i] if i < len(oldi) and oldi[i] not in hv else None
        if not f: f = 0x01000000 | nx; nx += 1
        r = espio.Rec("REFR", 0, f, 0, espio.FORM_VER, 0, b""); r.set_subs([("NAME", struct.pack("<I", base[q["m"]])), ("DATA", struct.pack("<6f", *q["pos"], *q["rot"]))]); cells[q["cell"]].items.append(r); ifids.append(f)
    plugin._recount(max(nx, plugin.next_fid()))
    from collections import Counter
    rep = dict(stats=len(made), refs=len(fids), interior=len(ifids), removed=len(gone), edited=len(e["inplace"]), by_model=dict(Counter(q["m"] for q in refs)))
    print(json.dumps(rep))
    for q, f in zip(refs, fids):
        if not q["m"].startswith(("Sasq", "Mural", "Street")): print("  %08X %-26s %s rot %s" % (f, q["m"], [round(v, 1) for v in q["pos"]], [round(math.degrees(v), 1) for v in q["rot"]]))
    if "--dry" in sys.argv: print("dry run"); return
    plugin.save(); e.update(fids=fids, int_fids=ifids, recs=made, stable_ids=ids, report=rep); man[STEP] = e; espio.save_manifest(man)
    lod = {}
    for m in list(MODELS) + ["LloydCenter"]:                                                                          # own distant meshes; read after asset_remake's file, so it wins
        d, nm = os.path.split(N + "LloydCenter_v2" if m == "LloydCenter" else MODELS[m]); L = [os.path.join(d, "LOD", "%s_LOD%d.nif" % (nm, l)) for l in (4, 8, 16)]; L = [q if os.path.exists(os.path.join(GAME, q)) else "" for q in L]
        if L[0]: lod["RC_New_" + m] = ["RC_New_" + m, "STAT", 0, L + [L[2]]]
    json.dump(lod, open(LODOUT, "w"), indent=1); print("own distant meshes:", len(lod), [k for k, v in lod.items() if not all(v[3])])


if __name__ == "__main__": main()
