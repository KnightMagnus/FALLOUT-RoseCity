r"""Step "tunnels_open" (owner 2026-12-19): both West Hills tunnels can be entered, and Vault 503's main entrance is in the MAX
tunnel.

Cause of "we have neither": the load doors stood at the back of the portals, about 1,000 (Vista Ridge) and 1,600 (Robertson)
units inside the hill, and the ground (a height field, it cannot have a hole) closes every mouth in front of them.
  * All seven tunnel doors come forward to the mouth, each on a stone bulkhead (the block already used as bore plug) that stands
    just in front of where the ground reaches the road / the track. The far lanes get the same bulkhead. No terrain change.
  * East portal, right bore: a MAX train comes out of the mountain there, so that bore's outside door is inside the train and its inside door
    lets the player out beside it, in front of the left bore.
  * Inside, the parked monorail cars in the east bore are replaced by two coupled MAX cars (RCMaxCar01).
  * North of the station the west bore opens into a cavern with Vault 503's gear door (the base game's gear-door room, stairs and
    facade in Vault 114's arrangement, the small lobby behind it as at Vault 95). Doors RC_Door_Robertson_VaultInt (lobby) and
    RC_Door_Robertson_ServiceInt (crossover cavern, the old zoo service way) are linked to each other here; the quest plugin
    re-links them to Vault 503's airlock and to the zoo service tunnels.
  * Elephant skeletons at the zoo, when their models are installed (ELEPHANTS).
Everything touched is kept whole in the manifest. Runs LAST, after asset_remake_install: --undo it before any earlier step.
Usage: tunnels_open.py [--dry] [--undo]"""
import json, math, os, struct, sys
import numpy as np
sys.path.insert(0, os.environ.get("RC_ESPDIR", r"<project>\esp"))
import espio
import interiors_story as IS
from slice_esm import ESM
from slice_kits import rot_vec

STEP = "tunnels_open"
PI = math.pi
G = (-2724.0, 8640.0, -888.0)                 # gear-door room origin (exterior side is +x)
BED = -980.0                                  # track bed of the bores
FLOOR = -896.0
PLUG, PLUG_S = 0x0010E25D, 1.08               # 512 cube
V114, V114_O, V114_RZ = 0x000428E4, (736.0, 6768.0, -1400.0), PI / 2
V95, GEAR_ROOM = 0x0000E6E3, 0x0009B08A
FRONT = {"VistaRidge": 1064.0, "Robertson": 1648.0}      # bulkhead face, outwards from the old door
MAXCAR = "RC_New_MaxCar01"
ELE = os.path.join(espio.ROOT, "placements", "tunnels_elephants.json")   # [{edid, model, bnd, refs: [[x, y, rz, dz]]}]


def data(s): return struct.unpack_from("<6f", s["DATA"])
def eid(s): return s.get("EDID", b"").rstrip(b"\0").decode("latin1")


def restore(plugin, man, e):
    if e.get("fids"): plugin.remove_fids(set(e["fids"]))
    back = {int(k, 16): v for k, v in e.get("inplace", {}).items()}
    def w(items):
        for k, it in enumerate(items):
            if isinstance(it, espio.Grp): w(it.items)
            elif it.fid in back: items[k] = espio._parse(bytes.fromhex(back[it.fid]), 0, len(back[it.fid]) // 2)[0]
    w(plugin.items)
    if e.get("removed"):
        g = cell_groups(plugin, e["cell"])[1]
        for fh, (i, hx) in sorted(e["removed"].items(), key=lambda q: q[1][0]):
            g.items.insert(min(i, len(g.items)), espio._parse(bytes.fromhex(hx), 0, len(hx) // 2)[0])
    man.pop(STEP, None)


def cell_groups(plugin, cf):
    """(persistent group, temporary group) of an interior cell."""
    out = {}
    def w(items):
        for it in items:
            if isinstance(it, espio.Grp):
                if it.gtype in (8, 9) and it.label == struct.pack("<I", cf): out[it.gtype] = it
                else: w(it.items)
    w(plugin.interior_top(False).items)
    return out[8], out[9]


def hexrec(r):
    return r.pack().hex()


class Cell:
    """refs of the vault entrance, in the gear room's own frame"""
    def __init__(s, K): s.K, s.refs = K, []
    def put(s, b, x, y, z, rz=0.0, sc=1.0, rx=0.0, ry=0.0, extra=()):
        b = s.K.fid(b) if isinstance(b, str) else b
        s.refs.append((b, (G[0] + x, G[1] + y, G[2] + z), (rx, ry, rz % (2 * PI)), sc, list(extra)))
    def world(s, b, x, y, z, rz=0.0, sc=1.0): s.put(b, x - G[0], y - G[1], z - G[2], rz, sc)


def vanilla(E, cell, o, rz0):
    for f in E.children_of(cell):
        if E.type(f) != "REFR": continue
        s = E.subs(f); b = struct.unpack("<I", s["NAME"])[0]; d = data(s); x, y = rot_vec(d[0] - o[0], d[1] - o[1], -rz0)
        yield E.edid(b) or "", E.type(b), b, x, y, d[2] - o[2], d, (struct.unpack("<f", s["XSCL"])[0] if "XSCL" in s else 1.0), s


STEPS = (r"Interiors\Building\BldMarbleStairs02.BGSM", r"Architecture\Buildings\MarbleBrickWall01.BGSM")
SWAPS = {"RC_VaultGearRoom503Swap": (r"interiors\Vault\VltSignWelcome01_114.BGSM", r"RoseCity\Tunnels\VaultSign503.BGSM"),
         "RC_VaultNumber503Swap": (r"Interiors\Vault\Vault111\VaultNumber111.BGSM", r"RoseCity\New\VaultNumber503.BGSM"),
         "RC_TunnelBulkheadSwap": [(r"Architecture\Quarry\QuarryMarble0%d.BGSM" % k, r"Interiors\Subway\SubWall02.BGSM") for k in (1, 2, 4)],
         "RC_TunnelStepsSwap": [(a, r"Interiors\Subway\SubWall02.BGSM") for a in STEPS],
         "RC_VistaRidgeSignSwap": (r"Architecture\Car Tunnel\MassPIkeDecal01.BGSM", r"RoseCity\Tunnels\VistaRidgeSign.BGSM")}


def vault_entrance(C, SW):
    E = ESM(); Q = PI / 2; p = C.put
    p("VltGearDoorRoom01", 0, 0, 0, extra=[("XMSP", struct.pack("<I", SW["RC_VaultGearRoom503Swap"]))])
    p("VltGearDoorStatic01", 0, 0, 0, extra=[("XMSP", struct.pack("<I", SW["RC_VaultNumber503Swap"]))])
    p("VltHallResCorIn01", -128, -768, 0, 3 * Q); p("VltFloorHalf01", -128, -640, 0, Q)      # closes the lobby's south end
    p("VltGearDoorRoomExt01", 1152, -128, 0); p("VltGearDoorStairs01", 2, 2, 0)
    p("VaultDoorConsole01NoActivate", 480, -255, 128, .07)
    # ---- lobby behind the gear room (Vault 95's), with a load door where its lift was
    o = next(data(E.subs(f)) for f in E.children_of(V95) if E.type(f) == "REFR" and struct.unpack("<I", E.subs(f)["NAME"])[0] == GEAR_ROOM)
    keep = ("VltHall", "VltFloor", "VltCeiling", "Vault_Crate", "Vault_Shelf", "GenericPoster", "Vault_FloorMat", "VltLight")
    for n, t, b, x, y, z, d, sc, s in vanilla(E, V95, o[:3], o[5]):
        if t != "STAT" or not n.startswith(keep) or not -260 < x < 420 or not -700 < y < 340: continue
        if n == "VltHallUtilDoor03Elevator": n = b = "VltHallUtilDoor02NoGirder"
        p(b, x, y, z, d[5] - o[5], sc)
    for n, x, y, z in (("DefaultLightWhite01NS", -110, -384, 150), ("DefaultLightWhite01NS", -110, 20, 150), ("defaultLightCool01NS", 260, -361, 190),
                       ("defaultLightCool01NS", 280, -3, 190), ("DefaultLightWhite01NS", 640, -120, 300), ("DefaultLightWhite01NS", 922, -86, 97)): p(n, x, y, z)
    for y in (-384, 0): p("VltLight05UtilCage01MountedWhiteLit", -100, y, 214, 0)
    # ---- the cavern: Vault 114's kit and its rubble, with a smaller room
    def wall(x, y, rz):
        p("CaveRmWall01", x, y, 248, rz); p("CaveRmWallFreeWallSheet01", x, y, -136, rz); p("CaveRmWall01Floor", x, y, -40, rz)
    def corner(x, y, rz):
        p("CaveRmWallCorIn01", x, y, 248, rz); p("CaveRmWallCorInWallFree01", x, y, -8, rz); p("CaveRmWallCorIn01Floor", x, y, -40, rz)
    corner(1136, -480, Q); corner(1136, 544, 2 * Q); corner(1904, 544, 3 * Q); corner(1904, -480, 0)
    p("CaveRmWallDblVault114Hole01", 1136, -96, 248, 2 * Q); p("CaveRmWall01", 1136, 288, 248, 2 * Q)
    for y in (-224, 32, 288): p("CaveRmWallFreeWallSheet01", 1136, y, -136, 2 * Q); p("CaveRmWall01Floor", 1136, y, -40, 2 * Q)
    for x in (1392, 1648): wall(x, -480, Q); wall(x, 544, 3 * Q)
    for x in (1264, 1776):
        for y in (-352, 160, 672): p("CaveRmFloor512Mid01", x, y, -72, 3 * Q)
    p("CaveRmCeiling512v01", 1520, -96, 248, 3 * Q)
    for x, y in ((1392, 288), (1648, 288), (1904, -224), (1904, 32), (1904, 288)): p("CaveRmCeiling256", x, y, 248, 3 * Q)
    for n, t, b, x, y, z, d, sc, s in vanilla(E, V114, V114_O, V114_RZ):
        if not 1030 < x < 1960 or not -700 < y < 480 or not -230 < z < 560: continue
        if n.startswith(("CaveMound", "CaveColm", "CavePedestal", "CinderBlocks", "ExtRubble", "CrateLarge", "DebrisPileLargeWood")) and t == "STAT":
            p(b, x, y, z, d[5] - V114_RZ, sc, d[3] if abs(d[3]) < .001 else 0, 0)
        elif n in ("KlaxonLightGlow", "defaultLightWarm01NS", "KlaxonLight01"): p(b, x, y, z, d[5] - V114_RZ, extra=[(k, v) for k, v in s.items() if k in ("XRDS", "XLIG")])
    for y in (-187, -19): p("KlaxonLight01", 897, y, 414, 5.5); p("KlaxonLightGlow", 897, y, 414)
    # ---- the opening into the west bore: crossover pieces turned to the west side, a concrete wall round it
    for y, n in ((8416.0, "SubCTunnel02"), (8928.0, "SubCTunnel03")): C.world(n, -576.0, y, FLOOR)
    cy, xw = 8672.0, -716.0
    for sy in (-1, 1):
        for z in (-960.0, -680.0): C.world("SubPlatformWall03", xw, cy + sy * 560.0, z, 2 * Q)
    for k in range(4): C.world("SubPlatformWall03", xw - 26.0, cy - 384.0 + 256.0 * k, -596.0, 2 * Q)
    for sy in (-1, 1): C.world("SubSignBlueLine01" if sy < 0 else "SubSignRedline01", xw - 14.0, cy + sy * 500, -790.0, 3 * Q)
    C.world("CeilingLamp02On", -576.0, cy, -592.0); C.world("SubwayOmni01NSNonSpec", -576.0, cy, -640.0)


def main():
    plugin = espio.Plugin(); man = espio.load_manifest(); old = man.get(STEP, {}); sid = espio.StableIds(plugin, man, STEP)
    reuse = dict(old.get("stable_ids", {}))
    if old: restore(plugin, man, old)
    if "--undo" in sys.argv:
        plugin._recount(plugin.hedr()[2]); plugin.save(); espio.save_manifest(man); print(STEP, "undone"); return
    T = espio.Terrain(); K = IS.Kit(); named, world = IS.scan(plugin); cf = man["robertson_tunnel"]["cells"][0]
    pers, temp = cell_groups(plugin, cf); pw = plugin._temp_group(0, 0, True)
    e = {"inplace": {}, "removed": {}, "cell": cf}; rep = {"doors": {}}
    n = plugin.next_fid(); made = {}
    def new(edid=None):
        nonlocal n
        f = reuse.get(edid) if edid else None
        if not f:
            f = 0x01000000 | n; n += 1
        if edid: made[edid] = f
        return f
    def edit(r, subs=None, flags=None):
        e["inplace"].setdefault("%08X" % r.fid, hexrec(r))
        if subs is not None: r.set_subs(subs)
        if flags is not None: r.flags = flags
    fids = []
    def add(group, r): group.items.append(r); fids.append(r.fid)
    def wrefs(rs):
        fs = plugin.add_refs(rs, persistent=False, fids=[new() for _ in rs])[0]; fids.extend(fs); return fs

    SW = {}; mg = next(g for g in plugin.items if isinstance(g, espio.Grp) and g.gtype == 0 and g.label == b"MSWP")
    for k, q in SWAPS.items():
        SW[k] = new(k); add(mg, IS.rec("MSWP", SW[k], [("EDID", IS.zstr(k))] + [(t, IS.zstr(v)) for ab in (q if isinstance(q, list) else [q]) for t, v in zip(("BNAM", "SNAM"), ab)]))
    for nm, (r, s) in named.items():                     # the portals' lettering says Vista Ridge, not Massachusetts Turnpike
        if nm.startswith("RC_VistaRidge_Portal"):
            q = [v for v in r.subs() if v[0] != "XMSP"]; i = [t for t, _ in q].index("DATA")
            edit(r, q[:i] + [("XMSP", struct.pack("<I", SW["RC_VistaRidgeSignSwap"]))] + q[i:])

    # ------------------------------------------------ 1. the tunnel mouths
    new_arr = {}
    for nm, (r, s) in sorted(named.items()):
        if not (nm.startswith(("RC_Door_VistaRidge_", "RC_Door_Robertson_")) and nm.endswith("_Ext")) or "Headhouse" in nm: continue
        x, y, z, _, _, rz = data(s); ox, oy = -math.sin(rz), -math.cos(rz); D = FRONT[nm.split("_")[2]]
        at = lambda a, b=0.0: (x + ox * a - oy * b, y + oy * a + ox * b)
        dx, dy = at(D + 12); ax, ay = at(D + 170)
        az = max(z, max(T.height(ax + u, ay + v) for u in (-40, 0, 40) for v in (-40, 0, 40))) + 8
        new_arr[nm] = (ax, ay, az, math.atan2(ox, oy) % (2 * PI))
        half = 256 * PLUG_S
        lanes = [0.0]
        if "VistaRidge" in nm:
            c = named["RC_VistaRidge_Portal" + {"N": "%sN", "S": "%sS"}[nm[19]] % {"W": "West", "E": "East"}[nm[20]]][1]; c = data(c)
            lat = (c[0] - x) * -oy + (c[1] - y) * ox; lanes.append(2 * lat)
        wrefs([{"base": PLUG, "pos": (*at(D - half, b), z + 256.0), "rot": (0, 0, rz), "scale": PLUG_S,
                "extra_subs": [("XMSP", struct.pack("<I", SW["RC_TunnelBulkheadSwap"]))]} for b in lanes])
        edit(r, [(t, struct.pack("<6f", dx, dy, z, 0, 0, rz) if t == "DATA" else v) for t, v in r.subs()])
        rep["doors"][nm] = dict(pos=[round(dx), round(dy), round(z)], ground_at_door=round(T.height(*at(D + 30)) - z), arrive_ground=round(T.height(ax, ay) - z), lanes=[round(v) for v in lanes])
    for nm, (r, s) in named.items():
        if nm.startswith(("RC_Door_VistaRidge_", "RC_Door_Robertson_")) and nm.endswith("_Int") and "Headhouse" not in nm:
            t = {"RC_Door_Robertson_WestL_Int": "RC_Door_Robertson_West_Ext"}.get(nm, nm[:-3] + "Ext")
            edit(r, [(k, IS.xtel(named[t][0].fid, *new_arr["RC_Door_Robertson_EastL_Ext" if "EastR" in t else t]) if k == "XTEL" else v) for k, v in r.subs()])

    # ------------------------------------------------ 2. MAX trains
    car = next(r.fid for g in plugin.items if isinstance(g, espio.Grp) and g.gtype == 0 and g.label == b"STAT" for r in g.items if eid(dict(r.subs())) == MAXCAR)
    base = lambda r: struct.unpack("<I", dict(r.subs())["NAME"])[0]
    for i, r in list(enumerate(temp.items)):
        if r.type == "REFR" and (K.E.edid(base(r)) or "").startswith("Monorail"): e["removed"]["%08X" % r.fid] = [i, hexrec(r)]
    temp.items[:] = [r for r in temp.items if "%08X" % r.fid not in e["removed"]]
    RAIL = BED + 8.0
    for y in (5900.0, 5900.0 + 1904.0): add(temp, IS.refr(new(), car, (768.0, y, RAIL), PI / 2))
    for x, y, rz in ((866.0, 4800.0, PI),):      # steps up to the east platform (the train covers its rubble ramp), sunk to its height
        add(temp, IS.refr(new(), K.fid("BldDecoSmStairsHalfBlockShort01"), (x, y, FLOOR - 128.0), rz, extra=[("XMSP", struct.pack("<I", SW["RC_TunnelStepsSwap"]))]))
    x, y, z, _, _, rz = data(named["RC_Door_Robertson_EastR_Ext"][1]); ox, oy = -math.sin(rz), -math.cos(rz)
    a = FRONT["Robertson"] + 560.0                                   # the rear part stays in the mountain
    wrefs([{"base": car, "pos": (x + ox * a, y + oy * a, z + 8.0), "rot": (0, 0, rz + PI / 2)}])

    # ------------------------------------------------ 3. the vault entrance and the zoo service door
    for r in temp.items:
        if r.type != "REFR": continue
        s = dict(r.subs()); d = data(s); ed = K.E.edid(base(r)) if base(r) < 0x01000000 else ""
        sw = {("SubLTunnel01", 8416): "SubRTunnelOpen02", ("SubLTunnel01", 8928): "SubRTunnelOpen01"}.get((ed, round(d[1])))
        if sw: edit(r, [(t, struct.pack("<I", K.fid(sw)) if t == "NAME" else v) for t, v in r.subs()])
        if ed == "Cardboard_Box_Empty01_CustomStatic" and abs(d[0] - 298) < 2 and abs(d[1] - 8048) < 2:
            edit(r, [(t, struct.pack("<6f", 216.0, *d[1:]) if t == "DATA" else v) for t, v in r.subs()])
    C = Cell(K); vault_entrance(C, SW)
    for b, pos, rot, sc, ex in C.refs: add(temp, IS.refr(new(), b, pos, rot, sc, extra=ex))
    W = lambda x, y, z: (G[0] + x, G[1] + y, G[2] + z)
    spots = {"VaultDoorSpot": (*W(60, -384, 4), PI / 2), "ServiceDoorSpot": (320.0, 7930.0, -956.0, PI), "GuardEscortEnd": (*W(150, -150, 4), PI / 2),
             "SealPanel": (*W(-222, -190, 106), 3 * PI / 2), "VaultCave": (*W(1700, 32, -68), PI / 2), "MoleRat1": (-150.0, 7400.0, -956.0, PI),
             "MoleRat2": (300.0, 7600.0, -956.0, PI), "MoleRat3": (-420.0, 6200.0, -892.0, PI / 2)}
    for k, v in spots.items(): add(pers, IS.refr(new("RC_IS_Robertson_" + k), IS.XMH, v[:3], v[3], edid="RC_IS_Robertson_" + k, persistent=True))
    dv, ds = new("RC_Door_Robertson_VaultInt"), new("RC_Door_Robertson_ServiceInt")
    q = W(-256, -384, 0)
    add(pers, IS.refr(dv, K.fid("VltDoorResLoad01B"), q, 3 * PI / 2 + PI, edid="RC_Door_Robertson_VaultInt", persistent=True,
                      extra=[("XTEL", IS.xtel(ds, *spots["ServiceDoorSpot"]))]))
    add(pers, IS.refr(ds, K.fid("SubDoor02LeftLoad"), (320.0, 8064.0, -960.0), 0.0, edid="RC_Door_Robertson_ServiceInt", persistent=True,
                      extra=[("XTEL", IS.xtel(dv, *spots["VaultDoorSpot"]))]))

    # ------------------------------------------------ 4. elephant skeletons
    if os.path.exists(ELE):
        sg = next(g for g in plugin.items if isinstance(g, espio.Grp) and g.gtype == 0 and g.label == b"STAT")
        for m in json.load(open(ELE)):
            f = new(m["edid"]); b = m["bnd"]
            add(sg, IS.rec("STAT", f, [("EDID", IS.zstr(m["edid"])), ("OBND", struct.pack("<6h", *b)), ("MODL", IS.zstr(m["model"]))]))
            wrefs([{"base": f, "pos": (x, y, T.height(x, y) + dz), "rot": (0, 0, rz)} for x, y, rz, dz in m["refs"]])
            rep.setdefault("elephants", {})[m["edid"]] = len(m["refs"])
    if K.missing: rep["missing_editor_ids"] = sorted(K.missing)
    rep.update(refs_in_cell=len(C.refs), removed=len(e["removed"]), edited=len(e["inplace"]), added=len(fids))
    print(json.dumps(rep, indent=1))
    if "--dry" in sys.argv: print("dry run: nothing written"); return
    plugin._recount(max(n, plugin.next_fid())); plugin.save()
    e.update(fids=fids, stable_ids=made, report=rep); man[STEP] = e; espio.save_manifest(man)


if __name__ == "__main__": main()
