import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, json
a = sys.argv[sys.argv.index('--') + 1:]
if a[0].endswith('.blend'): bpy.ops.wm.open_mainfile(filepath=a[0])
else:
    import rcrun; rcrun.run(a[0], a[1:])
import common_survey
