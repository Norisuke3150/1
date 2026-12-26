"""台本の各文に、音声の時刻を付ける -> work/timeline.json"""
import json,re,difflib,os
import pykakasi
D=os.path.dirname(os.path.abspath(__file__))+'/'
kks=pykakasi.kakasi()
def kana(ch): return ''.join(x['hira'] for x in kks.convert(ch))
A=json.load(open(D+'work/nar/asr.json'))
md=open(D+'台本.md',encoding='utf8').read().split('\n---\n')[0]
P={k:b.strip() for k,b in re.findall(r'\n## (B\d)　.*?\n(.*?)(?=\n## B|\Z)',md,re.S)}
GAP=2.6  # ブロック間の間（章カードを出す）
order=['B1','B2','B3','B4','B5','B6_1','B6_2','B7','B8']
off={};t=0.8
for b in order:
    off[b]=t; t+=A[b]['dur']+(0 if b=='B6_1' else GAP)
total=t
def norm(s): return re.sub(r'[^ぁ-んa-z0-9ー]','',s.lower())
def seq_asr(bs):
    ch=[]
    for b in bs:
        for sg in A[b]['segs']:
            toks=sg['tok']; ts=sg['ts']
            # かなへの変換は区間まとめて行い、文字数比で時刻を配る
            for w in kks.convert(sg['t']):
                pass
            full=''.join(toks); pos=[]
            for tk,tt in zip(toks,ts): pos+= [tt]*len(tk)
            i=0
            for w in kks.convert(full):
                o=w['orig'];h=norm(w['hira'])
                n=len(o)
                if not h or i>=len(pos): i+=n; continue
                t0=pos[i]; t1=pos[i+n] if i+n<len(pos) else sg['e']
                for j,c in enumerate(h): ch.append((c,off[b]+t0+(t1-t0)*j/len(h),off[b]+sg['s'],off[b]+sg['e']))
                i+=n
    return ch
RD=[('寅楠','とらくす'),('山葉','やまは'),('音叉','おんさ'),('源一','げんいち'),('嘉市','かいち'),('船明','ふなぎら'),('YA-1','わいえーわん'),('DKW','でーかーべー'),('日本楽器','にっぽんがっき')]
num=lambda s:s
def digits(s):
    U='零一二三四五六七八九'
    def k(m):
        n=int(m[0].replace(',',''))
        if n==0:return '零'
        o='';
        for d,u in ((10000,'万'),(1000,'千'),(100,'百'),(10,'十'),(1,'')):
            q=n//d;n%=d
            if d==10000 and q>=10: o+=k(re.match(r'.*',str(q)))+u;continue
            if q: o+=('' if q==1 and d in(1000,100,10) else U[q])+u
        return o
    s=s.replace('1.46%','一点四六パーセント').replace('2兆5,000億','二兆五千億')
    return re.sub(r'\d[\d,]*',k,s)
out=[];sid=0
for bk,body in P.items():
    bs=[b for b in order if b.startswith(bk)]
    asr=seq_asr(bs); as_=''.join(c[0] for c in asr)
    lines=[]
    for pi,para in enumerate(body.split('\n\n')):
        for ln in para.split('\n'):
            for s in re.findall(r'[^。？]+[。？]?',ln.strip()):
                if s.strip(): lines.append((pi,s.strip()))
    chunks=[];scr=''
    for li,(pi,s) in enumerate(lines):
        parts=[p for p in re.findall(r'[^、]+、?',s)]
        for p in parts:
            r=digits(p)
            for a,b2 in RD: r=r.replace(a,b2)
            h=norm(kana(r)); chunks.append([li,p,len(scr),len(scr)+len(h)]); scr+=h
    m=difflib.SequenceMatcher(None,scr,as_,autojunk=False)
    mp={}
    for a,b2,n in m.get_matching_blocks():
        for j in range(n): mp[a+j]=b2+j
    ratio=m.ratio()
    def tm(i,edge):
        ks=sorted(mp)
        import bisect
        k=bisect.bisect_left(ks,i)
        if k<len(ks) and ks[k]==i: return asr[mp[i]]
        lo=ks[max(0,k-1)];hi=ks[min(len(ks)-1,k)]
        q=mp[lo] if edge=='e' else mp[hi]
        return asr[q]
    res=[]
    for li,p,a,z in chunks:
        s=tm(a,'s');e=tm(max(a,z-1),'e')
        res.append([li,p,s[1] if s[1]-s[2]>.35 else s[2], e[1]+.15 if e[3]-e[1]>.45 else e[3]])
    for li,(pi,s) in enumerate(lines):
        c=[r for r in res if r[0]==li]
        out.append(dict(id=f'{bk}.{li+1}',block=bk,para=pi,text=s,s=round(c[0][2],2),e=round(c[-1][3],2),chunks=[[r[1],round(r[2],2),round(r[3],2)] for r in c]))
    print(bk,'一致率',round(ratio,3),len(lines))
bad=[(a['id'],a['s'],b['s']) for a,b in zip(out,out[1:]) if b['s']<a['s']+.2 or a['e']>b['s']+.35 or a['e']<=a['s']]
print('順序の乱れ',bad)
json.dump(dict(total=round(total,2),off=off,order=order,lines=out),open(D+'work/timeline.json','w'),ensure_ascii=False,indent=0)
print('total',total)
for l in out: print(l['id'],l['s'],l['e'],l['text'])
