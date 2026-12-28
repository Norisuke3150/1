import json,re,unicodedata,os
P=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'plan.json')));bad=0
f=lambda s:set(re.sub(r'[\s、。「」（）()・]','',s))
for k,(t,w,*_) in P.items():
    o=f(t)&f(w);n=len(re.sub(r'[\s、。「」（）]','',w));L=sum(1 if unicodedata.east_asian_width(c) in'WFA' else .5 for c in t)
    ng=bool(o) or not 4<=n<=8 or L>22;bad+=ng
    print('NG' if ng else 'ok',k,t,f'{L}字|',w,f'{n}字',o or '')
print('NG計',bad)
