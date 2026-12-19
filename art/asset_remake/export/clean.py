import json,os,shutil
E=os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','export')); U=os.path.normpath(os.path.join(E,'..','work','unused'))
n=0
for r,m in json.load(open('verify.json'))['problems']:
    if 'NOTE' in m and 'VaultNumber' not in r: d=os.path.join(U,r); os.makedirs(os.path.dirname(d),exist_ok=True); os.replace(os.path.join(E,r),d); n+=1
print('moved',n)
