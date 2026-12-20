r"""Steps "river_thin" and "freight_rail" (owner, 2026-12-19: "the amount of boats needs to be thinned out a little bit ...
it should be more like a river that is harder to cross unless you go across one of the bridges"; "evidence of regular
trains" along the Willamette and the Columbia).

  river_thin    boats, tows, midstream floating homes, buoys and pilings listed in placements\river_thin_plan.json leave the
                Willamette (removed, kept whole in the manifest).
  freight_rail  freight track with gaps, yards, locomotives and cars from placements\freight_rail_plan.json, all base-game
                pieces; trees and brush standing on the track bed are removed (kept whole in the manifest).
Both run LAST, after asset_remake_install: --undo them before undoing any earlier step.
Usage: river_rail.py river|rail|both [--undo] [--dry]"""
import json, os, sys
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import espio
import fix_common as FC
from core_write import CAT

PLANS = os.path.join(espio.ROOT, "placements")
STEPS = {"river": ("river_thin", "river_thin_plan.json"), "rail": ("freight_rail", "freight_rail_plan.json")}


def undo(plugin, man, step):
    e = man.get(step)
    if not e: return
    if e.get("fids"): plugin.remove_fids(set(e["fids"]))
    n = FC.restore_originals(plugin, man, e)
    assert n == len(e.get("originals", {})), (step, n)
    man.pop(step)


def apply(plugin, man, step, plan, old_fids):
    e = {"fids": []}
    gone = {int(f, 16): w for f, w in plan["remove"].items()}
    idx = FC.refs_index(plugin); pers = {id(r) for r in plugin._temp_group(0, 0, True).items}
    for f, (base, x, y) in ((int(k, 16), v) for k, v in plan["expect"].items()):      # the plan was made for this very world
        assert f in idx, "%08X is not in the plugin" % f
        b, p, _ = FC.ref_data(idx[f][0])
        assert "%08X" % b == base and abs(p[0] - x) < 1 and abs(p[1] - y) < 1, "%08X is not what the plan removed" % f
        assert id(idx[f][0]) not in pers and not any(t == "EDID" for t, _ in idx[f][0].subs()), "%08X is a named or persistent ref" % f
    FC.remove_with_originals(plugin, man, step, gone, e)
    refs = []
    for r in plan.get("refs", []):
        assert r["base"] in CAT and r["base"].startswith("00"), r["base"]
        refs.append({"base": int(r["base"], 16), "pos": tuple(r["pos"]), "rot": tuple(r["rot"]), "scale": r["scale"]})
    if refs:
        have = plugin.all_fids(); want = [f if f not in have else None for f in old_fids[:len(refs)]]
        fids, skipped = plugin.add_refs(refs, fids=want + [None] * (len(refs) - len(want)))
        assert not skipped
        e["fids"] = fids
    e["report"] = {"removed": dict(Counter(gone.values())), "placed": dict(Counter(r["kind"] for r in plan.get("refs", [])))}
    man[step] = e
    print(step, json.dumps(e["report"]))


def main():
    which = ["river", "rail"] if sys.argv[1] == "both" else [sys.argv[1]]
    plugin = espio.Plugin(); man = espio.load_manifest()
    old = {k: list(man.get(STEPS[k][0], {}).get("fids", [])) for k in which}
    for k in reversed(which): undo(plugin, man, STEPS[k][0])
    if "--undo" not in sys.argv:
        for k in which: apply(plugin, man, STEPS[k][0], json.load(open(os.path.join(PLANS, STEPS[k][1]))), old[k])
    if "--dry" in sys.argv: print("dry run"); return
    plugin._recount(plugin.hedr()[2]); plugin.save(); espio.save_manifest(man)
    print("saved", espio.DATA_ESP)


if __name__ == "__main__":
    main()
