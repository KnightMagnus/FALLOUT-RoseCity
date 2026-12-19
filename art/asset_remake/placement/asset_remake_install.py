r"""Step "asset_remake_install" (owner approved 2026-12-19): the remade models of art\asset_remake go into the world.

  * Every STAT / MSTT whose mesh was replaced in place gets the new mesh's bounds.
  * Anchorage Reclamation Coliseum and Rose Garden Arena back down on the street (an earlier reseat had lifted both about
    330 units onto their own podium), old glass panes and hidden collision blocks removed.
  * Lloyd Center mall (new) on a levelled block; the old sheds, dome and rink go. Vault 971's door sits in the mall's
    south-east service bay. A rubble bank leads up to the collapsed corner, the way into the upper gallery.
  * Big Pink (new, turned 180 degrees) with the mooring mast; the Vigilant hangs on it nose-in and its spots move to the
    command deck. Old deck blocks removed.
  * Voodoo Rad Doughnut building, Weather Machine, MAX cars, faction banners and barricades, murals, Vault 1845's number.
  * Hidden blocks of Paul Bunyan and the USS Portland, and the White Stag's loose stag statue, removed.
Terrain: mall block levelled; ground under the Coliseum and arena floors lowered (originals in asset_remake_orig.npz).
Runs LAST, after inner_east_respace; --undo it before undoing any earlier step. Touched records are kept whole.
Usage: asset_remake_install.py [--dry] [--undo]"""
import json, math, os, re, struct, sys
from collections import Counter
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import espio
import fix_common as FC
import fix_hw_deck_terrain as HW
import land_texture as LT
import micro_relief_terrain as MR
import road_grade_terrain as RG
import road_shoulders as RS
import phase11_backdrop as P11
from core_write import CAT

STEP = "asset_remake_install"
PI = math.pi
BOUNDS = os.path.join(espio.ROOT, "_cache", "work", "respace", "bounds.json")     # {rel nif: [6]} of the export
LODOUT = os.path.join(espio.ROOT, "_cache", "work", "zz_asset_remake", "Data", "lod_own_asset_remake.json")
ORIG = lambda: os.path.join(espio.HEIGHTMAP_DIR, "asset_remake_orig.npz")
COL = (-3760.0, 14600.0, 714.0)
ARENA = (2150.0, 14800.0, 650.0)
MALL = (8100.0, 15000.0, 742.0)
MALL_BOX = (5560.0, 13220.0, 10640.0, 16370.0)
PAD = (5480.0, 13060.0, 10620.0, 16440.0)
BERM = (10752.0, 15744.0, 10900.0, 16128.0)
PINK = (-18469.0, 1096.0, 904.0)
SHIP_RZ = math.radians(20.0)
SHIP = (PINK[0] + 4517.0, PINK[1] - 1313.0, PINK[2] + 10215.0)
VOO = (-15633.0, 2640.0, 902.0)
FACTIONS = ("Bridgeburners", "Compact", "FortVancouver", "FreeCoop", "Loowit", "RoseAccord")
T = espio.Terrain()


def rot(lx, ly, rz):                                   # Fallout 4: positive rz turns clockwise
    c, s = math.cos(rz), math.sin(rz); return lx * c + ly * s, -lx * s + ly * c
def ship(lx, ly, lz):
    x, y = rot(lx, ly, SHIP_RZ); return SHIP[0] + x, SHIP[1] + y, SHIP[2] + lz
def zs(s): return s.encode("latin1") + b"\0"


def undo(plugin, man, e):
    if e.get("fids") or e.get("recs"): plugin.remove_fids(set(e.get("fids", [])) | set(e.get("recs", [])))
    plugin.remove_fids({int(f, 16) for f in e.get("before", {})})
    per = {}
    for fh, (pers, cx, cy, i, hx) in e.get("before", {}).items(): per.setdefault((pers, cx, cy), []).append((i, fh, hx))
    for (pers, cx, cy), lst in per.items():
        g = plugin._temp_group(cx, cy, bool(pers))
        for i, fh, hx in sorted(lst): g.items.insert(min(i, len(g.items)), espio._parse(bytes.fromhex(hx), 0, len(hx) // 2)[0])
    back = {int(k, 16): v for k, v in e.get("inplace", {}).items()}
    def w(items):
        for k, it in enumerate(items):
            if isinstance(it, espio.Grp): w(it.items)
            elif it.fid in back: items[k] = espio._parse(bytes.fromhex(back[it.fid]), 0, len(back[it.fid]) // 2)[0]
    if back: w(plugin.items)
    for st, fs in e.get("removed", {}).items():
        for fh, pos in sorted(fs, key=lambda x: x[1]): man[st]["fids"].insert(min(pos, len(man[st]["fids"])), int(fh, 16))
    if os.path.exists(ORIG()):
        cur = T.units.copy(); base = cur.copy()
        with np.load(ORIG()) as z: base.ravel()[z["idx"]] = z["h"]
        heights(plugin, cur, base); os.remove(ORIG())
    man.pop(STEP, None)


def heights(plugin, cur, target):
    delta = target - cur
    HW.write_land_heights(plugin, T, target, HW.changed_cells(T, plugin, delta))
    if os.path.exists(MR.ORIG()):
        with np.load(MR.ORIG()) as mz: midx, mh = mz["idx"].copy(), mz["h"].copy()
        np.savez_compressed(MR.ORIG(), idx=midx, h=mh + delta.ravel()[midx])
    np.save(os.path.join(espio.HEIGHTMAP_DIR, "rosecity_heights_units.npy"), target.astype(np.float32))
    T.units[...] = target


def grade(plugin):
    """target heights (same grid as T.units)"""
    class G: pass
    cur = T.units.astype(np.float64); H_, W_ = cur.shape
    X = T.x0g + np.arange(W_) * 128.0; Y = T.y0g + (T.H - np.arange(H_)) * 128.0
    X, Y = np.meshgrid(X, Y); t = cur.copy()
    def dist(b): return np.hypot(np.maximum(np.maximum(b[0] - X, X - b[2]), 0), np.maximum(np.maximum(b[1] - Y, Y - b[3]), 0))
    pad = dist(PAD); z = MALL[2] - 8
    k = np.where(pad < 448, RG.smooth(pad / 448.0), 0.0)
    t = t + (z - t) * k
    bd = dist(BERM); berm = MALL[2] + 390 - np.maximum(bd, 0) * 0.62
    east = X >= BERM[0] - 1
    t = np.where(east & (bd < 900), np.maximum(t, berm), t)
    inC = (np.abs(X - COL[0]) < 1460) & (np.abs(Y - COL[1]) < 1460); t = np.where(inC, np.minimum(t, COL[2] - 30), t)
    inA = np.hypot(X - ARENA[0], Y - ARENA[1]) < 1385; t = np.where(inA, np.minimum(t, ARENA[2] - 20), t)
    inV = (X > VOO[0] + 10) & (X < VOO[0] + 970) & (Y > VOO[1] + 10) & (Y < VOO[1] + 760); t = np.where(inV, np.minimum(t, VOO[2] - 12), t)
    return cur, t


def main():
    dry = "--dry" in sys.argv
    plugin = espio.Plugin(); man = espio.load_manifest()
    olde = man.get(STEP, {}); old_fids = list(olde.get("fids", [])); old_recs = dict(olde.get("rec_ids", {}))
    if olde: undo(plugin, man, olde)
    if "--undo" in sys.argv:
        plugin._recount(plugin.hedr()[2]); plugin.save(); espio.save_manifest(man); print(STEP, "undone"); return
    BN = json.load(open(BOUNDS)); rep = {}; e = {"before": {}, "inplace": {}, "removed": {}}
    idx = FC.refs_index(plugin); own = FC.owners(man, STEP); pgrp = plugin._temp_group(0, 0, True)
    recs = {}
    for g in plugin.items:
        if isinstance(g, espio.Grp) and g.gtype == 0 and g.label not in (b"WRLD", b"CELL"):
            for r in g.items:
                if isinstance(r, espio.Rec): s = dict(r.subs()); recs[r.fid] = (r, s.get("EDID", b"").rstrip(b"\0").decode("latin1"), s)
    cat = json.load(open(os.path.join(espio.HERE, "_catalog.json")))
    R = {}
    for f, (rec, key, items) in idx.items():
        b, p, sc = FC.ref_data(rec)
        if p is None: continue
        c = cat.get("%08X" % b)
        if b in recs: s = recs[b][2]; ed = recs[b][1]; md = s.get("MODL", b"").rstrip(b"\0").decode("latin1"); bn = struct.unpack("<6h", s["OBND"]) if len(s.get("OBND", b"")) == 12 else None
        else: ed, md, bn = (c.get("edid") or "", c.get("model") or "", c.get("bnd")) if c else ("?%08X" % b, "", None)
        R[f] = dict(p=p, sc=sc, b=ed, m=md, bnd=bn, o=own.get(f, "?"), pers=items is pgrp.items,
                    e=dict(rec.subs()).get("EDID", b"").rstrip(b"\0").decode("latin1"))
    by = {r["e"]: f for f, r in R.items() if r["e"]}
    gone, moves, rebase, refs = set(), {}, {}, []          # rebase: fid -> (new base fid, scale)
    def box(f):
        r = R[f]; b = r["bnd"] or (-40, -40, 0, 40, 40, 40); P = [rot(u * r["sc"], v * r["sc"], r["p"][5]) for u in (b[0], b[3]) for v in (b[1], b[4])]
        return r["p"][0] + min(q[0] for q in P), r["p"][1] + min(q[1] for q in P), r["p"][0] + max(q[0] for q in P), r["p"][1] + max(q[1] for q in P)
    def hit(a, b): return a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]
    def pos(name): return R[by[name]]["p"]
    def mv(name, x, y, z, rz=None):
        f = by[name] if isinstance(name, str) else name; p = R[f]["p"]; moves[f] = (x, y, z, p[3], p[4], p[5] if rz is None else rz % (2 * PI))

    # ---- base records: new bounds, Big Pink's mesh, new statics
    def keep(rec): e["inplace"].setdefault("%08X" % rec.fid, rec.pack().hex())
    n = 0
    for fid, (rec, ed, s) in recs.items():
        m = s.get("MODL", b"").rstrip(b"\0").decode("latin1").replace("/", "\\")
        new = {"RC_LM_BigPinkTower": r"RoseCity\New\BigPink.nif"}.get(ed, m)
        k = next((q for q in BN if ("rosecity\\" + q).lower() == new.lower()), None)
        if not k: continue
        keep(rec); ob = struct.pack("<6h", *[int(round(v)) for v in BN[k]]); n += 1
        rec.set_subs([(t, ob if t == "OBND" else zs(new) if t == "MODL" else v) for t, v in rec.subs() if not (t == "MODT" and new != m)])
        rep.setdefault("bounds_updated", []).append(ed)
    new = {"RC_New_LloydCenter": "New\\LloydCenter", "RC_New_MooringMast": "New\\MooringMast", "RC_New_VoodooDoughnuts": "New\\VoodooDoughnuts",
           "RC_New_VoodooSign": "New\\VoodooDoughnuts_Sign", "RC_New_WeatherMachine": "New\\WeatherMachine", "RC_New_MaxCar01": "New\\MAX\\RCMaxCar01"}
    for fa in FACTIONS:
        new["RC_New_Banner_" + fa] = "New\\Factions\\BannerPole_" + fa; new["RC_New_Barricade_" + fa] = "New\\Factions\\Barricade_" + fa
    for i in (1, 2, 3): new["RC_New_Mural%02d" % i] = "New\\Murals\\RCMural%02d" % i
    B = {}; used = plugin.all_fids(); nx = plugin.next_fid()
    sg = next(g for g in plugin.items if isinstance(g, espio.Grp) and g.gtype == 0 and g.label == b"STAT")
    def alloc(ed):
        nonlocal nx
        f = old_recs.get(ed)
        if not f or f in used:
            while (0x01000000 | nx) in used: nx += 1
            f = 0x01000000 | nx
        used.add(f); return f
    for ed, rel in new.items():
        B[ed] = alloc(ed); sg.items.append(P11.stat_record(B[ed], ed, "RoseCity\\" + rel + ".nif", BN[rel + ".nif"]))
    mg = next((g for g in plugin.items if isinstance(g, espio.Grp) and g.gtype == 0 and g.label == b"MSWP"), None)
    if mg is None: mg = espio.Grp(b"MSWP", 0, 0, 0, []); plugin.items.insert(plugin.items.index(sg), mg)
    B["RC_VaultNumber1845Swap"] = alloc("RC_VaultNumber1845Swap"); ms = espio.Rec("MSWP", 0, B["RC_VaultNumber1845Swap"], 0, espio.FORM_VER, 0, b"")
    ms.set_subs([("EDID", zs("RC_VaultNumber1845Swap")), ("BNAM", zs(r"Interiors\Vault\Vault111\VaultNumber111.BGSM")), ("SNAM", zs(r"RoseCity\New\VaultNumber1845.BGSM"))]); mg.items.append(ms)
    e["rec_ids"] = dict(B); e["recs"] = sorted(B.values())
    plugin._recount(max(nx, plugin.next_fid()) + 1)
    def add(base, x, y, z, rz=0.0, sc=1.0, rx=0.0, ry=0.0, edid=None):
        b = B[base] if base in B else int(base, 16)
        refs.append({"base": b, "pos": (float(x), float(y), float(z)), "rot": (rx, ry, rz % (2 * PI)), "scale": sc, "extra_subs": [], "edid": edid, "n": base})

    cur, tgt = grade(plugin)
    def H(x, y): return HW.bil(T, tgt, x, y)

    # ---- Coliseum and arena
    glass = [f for f, r in R.items() if r["o"] == "glass_box" and r["b"] != "RC_Core_MemorialColiseum"]
    gone |= set(glass); rep["glass_box_removed"] = len(glass)
    mv(next(f for f, r in R.items() if r["b"] == "RC_Core_MemorialColiseum"), *COL)
    mv(next(f for f, r in R.items() if r["b"] == "RC_Core_RoseGardenArena"), *ARENA)
    for f, r in R.items():                                 # the two front lines step clear of the wider building
        p = r["p"]
        if r["o"] != "core_story" or r["e"] or not (-5500 < p[0] < -2300 and 12700 < p[1] < 16600): continue
        dx = dy = 0
        if r["b"].startswith("JunkWall") and p[0] > -2600: dx = 300
        elif r["b"].startswith("JerseyBarricade") and p[0] > -3200: dy = -240
        elif p[0] < -4990 and r["b"].startswith(("Sandbag", "Spotlight", "DefaultLight")) : dx = -290
        elif "_Static" in r["b"] and p[1] > 16000: dy = 140
        elif r["b"] == "Sedan03_Static" and p[0] < -4900: dy = -300
        elif r["b"] == "Sedan03_Static": dx = 420
        if dx or dy: x, y = p[0] + dx, p[1] + dy; mv(f, x, y, p[2] + H(x, y) - HW.bil(T, cur, p[0], p[1]))
    mv("RC_GlassBox_KillZoneNorth", -4200, 16680, H(-4200, 16680) + 2); mv("RC_MM_MemorialColiseum", -3900, 12870, H(-3900, 12870) + 64)
    for f, r in R.items():
        if r["b"] == "TireStack01" and r["o"] == "core_story" and math.hypot(r["p"][0] - ARENA[0], r["p"][1] - ARENA[1]) < 1380: mv(f, r["p"][0], r["p"][1], ARENA[2] + 1)
    dy = ARENA[1] - 1484 - pos("RC_Door_HQ_BridgeburnersExt")[1]
    mv("RC_Door_HQ_BridgeburnersExt", 2150, ARENA[1] - 1484, ARENA[2] + 1); mv("RC_Slice_RoseGardenDoorSpot", 2150, ARENA[1] - 1530, max(H(2150, ARENA[1] - 1530), ARENA[2] - 8) + 4)

    # ---- Lloyd Center
    old_mall = re.compile(r"^(0107A[BC]|0107AE(1D|1E|1F|2[0-8A]))")
    left = Counter()
    trunk = {}
    for f, r in R.items():
        p = r["p"]
        if not (4700 < p[0] < 11100 and 11500 < p[1] < 17300): continue
        if r["pers"] or r["e"]: continue
        street = r["b"].startswith(("Road", "SW", "BlackWire", "TPSet", "StreetLamp", "RRTrack")) or r["o"] in ("core_streets", "sandy_blvd", "outer_catenary", "road_shoulders")
        if r["o"] == "loot_world" and hit(box(f), MALL_BOX):
            trunk[f] = p; continue
        if r["o"] in ("core_story", "perf_merge") and (old_mall.match("%08X" % f) or r["b"].startswith(("Shack_", "Wrhs", "RC_PM_"))) and not re.search(r"_Static|StreetLamp|^Tree|^Jersey|^Bus|^Car", r["b"]): gone.add(f)
        elif hit(box(f), MALL_BOX):
            if street: left[r["b"]] += 1
            else: gone.add(f)
    rep["street_pieces_under_mall"] = dict(left)
    for i, (f, p) in enumerate(sorted(trunk.items())): mv(f, MALL[0] - 2250 + 45 * i, MALL[1] + 1180, MALL[2] + 1 + (p[2] - min(q[2] for q in trunk.values())))
    add("RC_New_LloydCenter", *MALL, edid="RC_New_LloydCenterRef")
    mv("RC_Door_Vault971Ext", MALL[0] + 1800, MALL[1] - 1192, MALL[2] + 8); mv("RC_Vault971DoorSpot", MALL[0] + 1800, MALL[1] - 1440, MALL[2])
    mv("RC_MM_LloydCenter", 8100, 12980, H(8100, 12980) + 64); mv("RC_MM_Vault971", 9900, 13430, H(9900, 13430) + 64)
    for i in range(4): add("00062314", 10655, 15800 + 112 * i, MALL[2] + 394 + (i % 2), 0.02 * (i - 1.5), 1.3)
    for x, y, s, a in ((10790, 15690, .9, .4), (10880, 16180, 1.0, 2.1), (11020, 15950, .7, 3.3), (10700, 16230, .8, 5.0), (10830, 15600, .7, 1.1)): add("0008AEEF", x, y, H(x, y) - 6, a, s)
    mx, my, mz = MALL
    for sx in (-1, 1):                                     # the hall round the rink: benches, planters, bins, lights
        for x in (-420, 0, 420): add("000D8F8C", mx + x, my + sx * 420, mz + 1, 0 if sx > 0 else PI)
        for x in (-900, 900): add("0007E2A6", mx + x, my + sx * 430, mz + 11, 0)
        add("00021E7A", mx + 620, my + sx * 450, mz + 1); add("000560DC", mx + 800 * sx, my, mz + 300); add("000560D0", mx + 1900 * sx, my - 1010, mz + 300)
    for x, y, a in ((-1000, -1240, 0.3), (-2300, -1240, 5.9), (1150, -1230, .1), (-1300, 420, 2.2), (1350, -350, 4.4)): add("0014F697", mx + x, my + y, mz + 10, a)

    # ---- Big Pink, mast, Vigilant
    mv("RC_LM_BigPink", *PINK, rz=PI); rebase[by["RC_LM_BigPink"]] = (None, 1.0); add("RC_New_MooringMast", *PINK, PI, edid="RC_New_MooringMastRef")
    d = pos("RC_Door_BigPinkExt"); bx = PINK[0] + 1217 + 10.5
    mv("RC_Door_BigPinkExt", bx, d[1], d[2]); mv("RC_BigPinkDoorSpot", bx + 40, d[1], d[2] + 4)
    for f, r in R.items():
        x, y, z = r["p"][:3]
        if r["o"] == "dt_street" and -20580 < x < -20490 and -700 < y < 2900 and z > 895: gone.add(f)
        if r["o"] == "core_story" and 1550 < z < 1700 and -17300 < x < -16500 and 900 < y < 1600: gone.add(f)
        if r["b"].startswith("QryLedgeCube") and r["o"] == "bible_north" and -18000 < x < -7500 and 9000 < z < 10000: gone.add(f)
    m = next(f for f, r in R.items() if r["b"] == "HancockExtAntennaJH01" and abs(r["p"][0] + 18749) < 5)
    roof = PINK[2] + 8400 - 6; dz = roof - R[m]["p"][2]; mv(m, *R[m]["p"][:2], roof); q = pos("RC_BigPink_MastTop"); mv("RC_BigPink_MastTop", q[0], q[1], q[2] + dz)
    mv("RC_BoS_VigilantRef", *SHIP, rz=SHIP_RZ)
    fw = SHIP_RZ + PI / 2                                    # facing along the ship's +X
    mv("RC_Vigilant_HargraveSpot", *ship(-1580, 0, -1099), rz=fw); mv("RC_Vigilant_TeagueSpot", *ship(-1060, -130, -1099), rz=fw + PI)
    mv("RC_Vigilant_DeckhouseDoorSpot", *ship(-1300, 0, -1099), rz=fw); mv("RC_Vigilant_VertibirdPadSpot", *ship(-620, 60, -1308), rz=fw)
    mv("RC_Vigilant_GangwaySpot", *ship(-480, 60, -1308), rz=fw); mv("RC_Vigilant_WinchHookSpot", *ship(-620, 0, -2700))

    # ---- USS Portland, Paul Bunyan, White Stag
    for f, r in R.items():
        x, y, z = r["p"][:3]
        if r["b"].startswith("QryLedgeCube") and (r["o"] == "dist_north" and ((abs(x + 25600) < 60 and 26500 < y < 35500) or math.hypot(x + 17300, y - 40650) < 400)): gone.add(f)
        if r["e"].startswith("RC_USSPortlandDeckBlock"): gone.add(f)
    s0 = pos("RC_North_USSPortlandRef")
    def hull(lx, ly, lz): a = rot(lx, ly, s0[5]); return s0[0] + a[0], s0[1] + a[1], s0[2] + lz
    mv("RC_Door_USSPortlandExt", *hull(-300, 490, 813)); mv("RC_USSPortlandDoorSpot", *hull(-300, 490, 817))
    gone.add(by["RC_LM_WhiteStagStag"])
    for n_, dz in (("RC_Backdrop_Plume_MtHood_Steam0", 600), ("RC_Backdrop_Plume_MtStHelens_Steam1", 1350), ("RC_Backdrop_Plume_MtStHelens_Steam2", 1350)):
        q = pos(n_); mv(n_, q[0], q[1], q[2] + dz)           # the new craters are higher: steam starts above the rock

    # ---- Voodoo, Weather Machine, MAX cars
    gone.add(next(f for f, r in R.items() if r["b"] == "RC_SAB_CustomDiner01" and r["o"] == "core_story" and abs(r["p"][0] + 15441) < 5))
    add("RC_New_VoodooDoughnuts", *VOO, edid="RC_New_VoodooRef"); add("RC_New_VoodooSign", *VOO)
    mv("RC_Door_VoodooRadDoughnutExt", -15250, VOO[1] - 20, VOO[2] + 3); mv("RC_VoodooRadDoughnutDoorSpot", -15250, 2575, pos("RC_VoodooRadDoughnutDoorSpot")[2])
    pl = next(f for f, r in R.items() if r["b"] == "StatuePlinth01" and math.hypot(r["p"][0] + 19508, r["p"][1] + 4771) < 30)
    rebase[pl] = (B["RC_New_WeatherMachine"], 1.0); mv(pl, -19508, -4772, H(-19508, -4772) + 16, 0)
    gone.add(next(f for f, r in R.items() if r["b"] == "GlobeLightTall01" and math.hypot(r["p"][0] + 19508, r["p"][1] + 4772) < 30))
    cars = 0
    for name in [k for k in by if k.startswith("RC_TEMP_MAX") and (k.endswith("_CarA") or k.endswith("Car1A"))]:
        a, b = by[name], by[name[:-1] + "B"]; p, q = R[a]["p"], R[b]["p"]
        rebase[a] = (B["RC_New_MaxCar01"], 1.0); mv(a, (p[0] + q[0]) / 2, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2 - 159); gone.add(b); cars += 1
    for f in (0x0107B064, 0x0107B066): p = R[f]["p"]; rebase[f] = (B["RC_New_MaxCar01"], 1.0); mv(f, p[0], p[1], p[2] - 159); cars += 1
    rep["max_cars"] = cars

    # ---- faction kit and murals
    def banner(fa, x, y, rz=0.0): add("RC_New_Banner_" + fa, x, y, H(x, y) - 4, rz)
    def barr(fa, x, y, rz=0.0): add("RC_New_Barricade_" + fa, x, y, H(x, y) - 2, rz)
    banner("Bridgeburners", 1600, 13190); banner("Bridgeburners", 2700, 13190, PI); barr("Bridgeburners", 1450, 13080, .1); barr("Bridgeburners", 2850, 13080, -.1)
    banner("Bridgeburners", -3350, 12960); barr("Bridgeburners", -4450, 12860, .1)
    for i in range(1, 10): p = pos("RC_Compact_GuardPost%02d" % i); d = rot(-90, 0, p[5]); add("RC_New_Banner_Compact", p[0] + d[0], p[1] + d[1], p[2] - 4, p[5])
    banner("FortVancouver", -10560, 67560, 0); banner("FortVancouver", -9900, 67480, PI); barr("FortVancouver", -10620, 67300, 2.07); barr("FortVancouver", -9820, 67150, 2.07)
    p = pos("RC_MtTabor_LoowitRite")
    for s in (-1, 1): banner("Loowit", p[0] + 260 * s, p[1] + 190, 0 if s < 0 else PI)
    z0 = 4642.0
    for s in (-1, 1): add("RC_New_Banner_RoseAccord", -37600, 1300 + 330 * s, z0, 0)
    add("RC_New_Banner_FreeCoop", -27150, 5060, 920, 0)
    add("RC_New_Mural01", mx - 2501, my - 100, mz + 20, PI / 2); add("RC_New_Mural02", mx - 1200, my + 1351, mz + 10, PI); add("RC_New_Mural03", VOO[0] + 981, VOO[1] + 385, VOO[2] + 10, 3 * PI / 2)

    # ---- ground-seated things follow the new ground
    delta = tgt - cur; sh = 0
    for f, r in R.items():
        if f in gone or f in moves: continue
        dz = HW.bil(T, delta, *r["p"][:2])
        if abs(dz) < .5: continue
        k = LT.classify(r["b"].lower(), r["m"].lower())
        if k in HW.NOMOVE or r["b"].startswith(("RC_", "QryLedge")) or abs(r["p"][2] - HW.bil(T, cur, *r["p"][:2])) > 160: rep.setdefault("kept_on_changed_ground", []).append([r["b"], round(r["p"][0]), round(r["p"][1]), round(dz)]); continue
        p = r["p"]; moves[f] = (p[0], p[1], p[2] + dz) + tuple(p[3:]); sh += 1
    rep.update(ground_followers=sh, max_lower=round(float(delta.min())), max_raise=round(float(delta.max())), removed=len(gone), moved=len(moves), new=len(refs),
               removed_by=dict(Counter(R[f]["o"] for f in gone)), named_removed=[R[f]["e"] for f in gone if R[f]["e"]])
    chk = []                                               # what still stands inside new pieces
    for n_, b in (("coliseum", (COL[0] - 1490, COL[1] - 1515, COL[0] + 1490, COL[1] + 1490)), ("arena", (ARENA[0] - 1330, ARENA[1] - 1330, ARENA[0] + 1330, ARENA[1] + 1330)),
                  ("mall", MALL_BOX), ("voodoo", (VOO[0], VOO[1], VOO[0] + 980, VOO[1] + 770)), ("pink", (PINK[0] - 1734, PINK[1] - 1099, PINK[0] + 1734, PINK[1] + 1099))):
        for f, r in R.items():
            if f in gone or f in moves or not r["bnd"] or r["p"][2] > 2500: continue
            if hit(box(f), b): chk.append([n_, r["b"], r["e"], r["o"], [round(v) for v in r["p"][:3]]])
    for q in refs:
        if "Banner" in q["n"] or "Barricade" in q["n"]:
            a = (q["pos"][0] - 60, q["pos"][1] - 60, q["pos"][0] + 60, q["pos"][1] + 60)
            for f, r in R.items():
                if f in gone or not r["bnd"] or abs((moves.get(f) or r["p"])[0] - q["pos"][0]) > 900 or abs((moves.get(f) or r["p"])[1] - q["pos"][1]) > 900: continue
                top, lo_ = r["p"][2] + r["bnd"][5] * r["sc"], r["p"][2] + r["bnd"][2] * r["sc"]
                if f not in moves and hit(box(f), a) and top > q["pos"][2] + 25 and lo_ < q["pos"][2] + 300: chk.append([q["n"], r["b"], r["e"], r["o"], [round(v) for v in r["p"][:3]]])
    rep["still_inside"] = chk
    print(json.dumps({k: v for k, v in rep.items()}, indent=None)[:14000])
    if dry: print("dry run"); return

    # ---- write
    extra = {0x0100C6E3: B["RC_VaultNumber1845Swap"]}
    for f in gone | set(moves) | set(rebase) | set(extra):
        rec, key, items = idx[f]; c = FC.cell_of(*R[f]["p"][:2])
        e["before"]["%08X" % f] = [int(R[f]["pers"]), c[0], c[1], next(i for i, q in enumerate(items) if q is rec), rec.pack().hex()]
    for f in gone:
        if f in own: e["removed"].setdefault(own[f], []).append(["%08X" % f, man[own[f]]["fids"].index(f)])
    for st in e["removed"]: man[st]["fids"] = [f for f in man[st]["fids"] if f not in gone]
    for f, (nb, sc) in rebase.items():
        rec = idx[f][0]; s = [(t, v) for t, v in rec.subs() if t != "XSCL"]
        rec.set_subs([(t, struct.pack("<I", nb) if t == "NAME" and nb else v) for t, v in s])
    for f, sw in extra.items():
        rec = idx[f][0]; s = rec.subs(); i = next(i for i, (t, v) in enumerate(s) if t == "DATA"); rec.set_subs(s[:i] + [("XMSP", struct.pack("<I", sw))] + s[i:])
    for f, p in moves.items():
        rec, key, items = idx[f]; FC.set_data(rec, p); a, b = FC.cell_of(*R[f]["p"][:2]), FC.cell_of(*p[:2])
        if not R[f]["pers"] and a != b: items[:] = [q for q in items if q is not rec]; plugin._temp_group(*b).items.append(rec)
    doors = {"RC_Door_HQ_BridgeburnersInt": "RC_Door_HQ_BridgeburnersExt", "RC_Door_Vault971Int": "RC_Door_Vault971Ext", "RC_Door_BigPinkInt": "RC_Door_BigPinkExt",
             "RC_Door_USSPortlandInt": "RC_Door_USSPortlandExt", "RC_Door_VoodooRadDoughnutInt": "RC_Door_VoodooRadDoughnutExt"}; done = []
    def inner(items):
        for it in items:
            if isinstance(it, espio.Grp): inner(it.items); continue
            if it.type != "REFR": continue
            ed = dict(it.subs()).get("EDID", b"").rstrip(b"\0").decode("latin1")
            if ed not in doors: continue
            f = by[doors[ed]]; a, b = R[f]["p"], moves[f]; keep(it); done.append(ed)
            def fx(v):
                q = list(struct.unpack("<I6f", v[:28])); q[1] += b[0] - a[0]; q[2] += b[1] - a[1]; q[3] += b[2] - a[2]
                if "Vault971" in ed: q[2] = MALL[1] - 1290
                if "USSPortland" in ed: q[1:4] = hull(-300, 385, 835)
                return struct.pack("<I6f", *q) + v[28:]
            it.set_subs([(t, fx(v) if t == "XTEL" else v) for t, v in it.subs()])
    inner(plugin.items); assert len(done) == 5, done
    plugin.remove_fids(gone); have = plugin.all_fids()
    for q in refs:
        if q["edid"]: q["extra_subs"] = []
    want = [f if f not in have else None for f in old_fids[:len(refs)]] + [None] * max(0, len(refs) - len(old_fids))
    fids, sk = plugin.add_refs(refs, fids=want); assert not sk
    ix = FC.refs_index(plugin)
    for f, q in zip(fids, refs):
        if q["edid"]: ix[f][0].set_subs([("EDID", zs(q["edid"]))] + ix[f][0].subs())
    base = cur; heights(plugin, cur, tgt); ii = np.nonzero(np.abs(tgt - base).ravel() > 1e-6)[0]
    np.savez_compressed(ORIG(), idx=ii.astype(np.int64), h=base.ravel()[ii].astype(np.float64))
    e["fids"] = fids; e["report"] = rep; man[STEP] = e
    plugin._recount(plugin.hedr()[2]); plugin.save(); espio.save_manifest(man)
    lod = {}                                               # distant meshes, by EDID (read last, so it wins)
    mdir = os.path.join(espio.ROOT, "art", "asset_remake", "export", "Meshes", "RoseCity")
    for g in plugin.items:
        if isinstance(g, espio.Grp) and g.gtype == 0 and g.label in (b"STAT", b"MSTT"):
            for r in g.items:
                s = dict(r.subs()); m = s.get("MODL", b"").rstrip(b"\0").decode("latin1")
                if not m.lower().startswith("rosecity\\"): continue
                gdir, nm = os.path.split(m[9:-4]); L = lambda l: os.path.join(gdir, "LOD", "%s_LOD%d.nif" % (nm, l))
                P = ["RoseCity\\" + L(l) if os.path.exists(os.path.join(mdir, L(l))) else "" for l in (4, 8, 16, 32)]
                if not P[0]: continue
                P[3] = P[3] or P[2]; ed = s["EDID"].rstrip(b"\0").decode("latin1"); lod[ed] = [ed, g.label.decode(), 0, P]
    os.makedirs(os.path.dirname(LODOUT), exist_ok=True); json.dump(lod, open(LODOUT, "w"), indent=1)
    print("%s: %d new refs, %d moved, %d removed, %d own distant meshes" % (STEP, len(fids), len(moves), len(gone), len(lod)))


if __name__ == "__main__":
    main()
