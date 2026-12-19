import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rclib import *
def build():
    rig = skeleton(); d = {}
    d['outfit'] = wear('clothes/wastelandcommon/outfitm.nif', rig)
    d['hands'] = wear(CA + 'malehands.nif', rig)
    d['head'] = wear(CA + 'basemalehead.nif', rig)
    d['beard'] = wear(CA + 'beards/bigbeard03.nif', rig)
    d['hair'] = wear(CA + 'hair/male/hair05.nif', rig)
    d['cap'] = wear('clothes/hats/mlongshoremanscap.nif', rig)
    for s, x in (('L', -1), ('R', 1)):
        ik(rig, f'Leg_Thigh.{s}', f'Leg_Calf.{s}', f'Leg_Foot.{s}', (x*16, -5, 6.2), (x*.35, 1, 0))
        pb = rig.pose.bones[f'Leg_Foot.{s}']; pb.matrix = Matrix.Translation(pb.head) @ pb.bone.matrix_local.to_3x3().to_4x4(); upd()   # soles flat
        rot(rig, f'Leg_Foot.{s}', (0, 0, 1), -x*6)
        rot(rig, f'Arm_Collarbone.{s}', (0, 1, 0), -x*4)
    ik(rig, 'Arm_UpperArm.L', 'Arm_ForeArm1.L', 'Arm_Hand.L', (-8.5, 17.5, 82), (-1, -.35, -.35))
    ik(rig, 'Arm_UpperArm.R', 'Arm_ForeArm1.R', 'Arm_Hand.R', (8.5, 18, 84.5), (1, -.35, -.35))
    orient(rig, 'L', (.93, .3, -.12), (-.3, .93, -.1)); orient(rig, 'R', (-.93, .3, -.12), (.3, .93, -.1))
    for s in 'LR':
        curl(rig, s, (12, 18, 14))
        rig.pose.bones[f'Arm_Hand.{s}'].scale *= 1.15
    rot(rig, 'HEAD', (1, 0, 0), -4)
    rig.pose.bones['HEAD'].scale *= 1.18; upd()
    return rig, d
if __name__ == '__main__':
    start(); rig, d = build()
    clay_views(sum(d.values(), []), sys.argv[-1], VIEWS, target=(0, 5, 66), scale=142)
