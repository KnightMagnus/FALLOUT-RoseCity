import json,sys
c=json.load(open(r'<project>\esp\_catalog.json',encoding='utf8'))
def walk(o,p=''):
    if isinstance(o,dict):
        for k,v in o.items():
            if any(i in str(k).upper() or (isinstance(v,(str,)) and i in v.upper()) for i in sys.argv[1:]): print(p,k,json.dumps(v)[:400])
            else: walk(v,p+'/'+str(k))
    elif isinstance(o,list):
        for i,v in enumerate(o):
            if isinstance(v,(dict,list)): walk(v,p+'/%d'%i)
            elif any(q in str(v).upper() for q in sys.argv[1:]): print(p,json.dumps(o)[:400]); break
walk(c)
