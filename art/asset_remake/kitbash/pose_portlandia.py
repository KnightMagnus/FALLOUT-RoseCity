import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rclib import *
def build():
    rig = skeleton(); d = {}
    d['dress'] = wear('clothes/slinkydress/dressfsequin.nif', rig)
    d['hands'] = wear(CA + 'femalehands.nif', rig)
    d['head'] = wear(CA + 'basefemalehead.nif', rig)
    d['hair'] = wear(CA + 'hair/female/femalehair01.nif', rig)
    pose(rig)
    return rig, d
def pose(rig):
    move(rig, 'COM', (0, 0, 36))
    rot(rig, 'Pelvis', (1, 0, 0), -12)
    for b, f, t, l in (('SPINE1', -17, 7, -3), ('SPINE2', -17, 8, -4), ('Chest', -14, 8, -5)):
        rot(rig, b, (1, 0, 0), f); rot(rig, b, (0, 0, 1), t); rot(rig, b, (0, 1, 0), l)
    ik(rig, 'Leg_Thigh.L', 'Leg_Calf.L', 'Leg_Foot.L', (-11, -27, 7), (-.15, 1, -.5))
    ik(rig, 'Leg_Thigh.R', 'Leg_Calf.R', 'Leg_Foot.R', (12, 24, 6.2), (.25, 1, 1))
    f = head(rig, 'Leg_Foot.L'); aim(rig, 'Leg_Foot.L', 'Leg_Toe1.L', f + Vector((0, -2, -9)))
    f = head(rig, 'Leg_Foot.R'); aim(rig, 'Leg_Foot.R', 'Leg_Toe1.R', f + Vector((1.5, 8.5, -6)))
    sh = head(rig, 'Arm_UpperArm.L'); print('SHOULDER', sh, head(rig, 'Arm_UpperArm.R'))
    ik(rig, 'Arm_UpperArm.L', 'Arm_ForeArm1.L', 'Arm_Hand.L', sh + Vector((-9, 23, -23.5)), (-1, -.3, .1))
    orient(rig, 'L', (-.05, .72, -.69), (-.95, .1, .1)); curl(rig, 'L', (6, 14, 10))
    rot(rig, 'Arm_Collarbone.R', (0, 1, 0), -10)
    ik(rig, 'Arm_UpperArm.R', 'Arm_ForeArm1.R', 'Arm_Hand.R', (30, 18, 78), (.6, -.6, -1))
    orient(rig, 'R', (-.35, .9, .1), (-.1, .1, -1)); curl(rig, 'R', (55, 75, 45))
    aim(rig, 'Arm_Finger11.R', 'Arm_Finger12.R', head(rig, 'Arm_Finger22.R')); aim(rig, 'Arm_Finger12.R', 'Arm_Finger13.R', head(rig, 'Arm_Finger23.R'))
    rot(rig, 'Neck', (1, 0, 0), 10); rot(rig, 'HEAD', (1, 0, 0), 12); rot(rig, 'HEAD', (0, 0, 1), 10)
if __name__ == '__main__':
    start(); rig, d = build()
    clay_views(sum(d.values(), []), sys.argv[-1], VIEWS, target=(0, 8, 50), scale=118)
