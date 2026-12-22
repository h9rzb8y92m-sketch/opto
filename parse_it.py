import re,json,glob
def parse(f):
    out={}
    for b in re.split(r'(?m)^@',open(f).read())[1:]:
        L=b.strip('\n').split('\n'); k=L[0].strip(); o=out.setdefault(k,{}); rest=False
        for l in L[1:]:
            if l=='=': o['rest']=1
            elif l[1:2]==' ' and l[0] in 'abcdqw': o[l[0]]=l[2:].strip()
            elif l.strip(): raise SystemExit((f,k,l))
    return out
raw=json.load(open('data/en_raw.json')); P=parse('data/en_patch.txt')
def fixen(s):
    for a,b in [('ω-dop','δ-dop'),('ω layer','δ layer'),('^{′}','′'),('^{◦}','°'),('°C','°C'),('Perot','Pérot'),('mΩa','mΩ a'),('mΩ(','mΩ ('),('Ωa','Ω a'),(' ,',','),(' .','.'),('≃−','≃ −'),('→∞','→ ∞'),('ϕ','ϕ'),('opencircuit','open-circuit')]: s=s.replace(a,b)
    s=s.replace('\u2126','\u03a9'); s=re.sub(r'Ω(?=[a-z(])','Ω ',s); s=s.replace('kBT','k_BT').replace('/T0}','/T_0}').replace('−Ln/Ln','−L_n/L_n').replace(' ;',';').replace(' )',')')
    s=re.sub(r'(\d) ?× ?10',r'\1 × 10',s); s=re.sub(r'(\d+)°C',r'\1 °C',s); s=re.sub(r'\} /','}/',s); s=re.sub(r'⇒(?=\S)','⇒ ',s); s=re.sub(r'(?<=\S)⇒',' ⇒',s)
    s=re.sub(r'(?<=[↑↓])(?=[A-Za-zτµ])',' ',s)
    return re.sub(r'\s+',' ',s).strip()
en={}
for k,o in raw.items():
    if 'open' in o: continue
    e=dict(q=o['q'],w=o['why'],a=o['a'],o=list(o['o']),s=re.search(r'[\d.]+',o['sec'])[0].rstrip('.'))
    p=P.pop(k,{})
    for f in 'qw':
        if f in p: e[f]=p[f]
    for i,l in enumerate('abcd'):
        if l in p: e['o'][i]=p[l]
    for f in 'qw': e[f]=fixen(e[f])
    e['w']=re.sub(r'\s*\[§.*$','',e['w'])
    if not re.search(r'[:?.]$',e['q']): e['q']=e['q'][:e['q'].rindex(':')+1]
    e['o']=[fixen(x) for x in e['o']]; en[k]=e
print('unused patches',list(P))
it={}
for f in sorted(glob.glob('data/it_*.txt')): 
    d=parse(f); assert not set(d)&set(it); it.update(d)
print('missing IT',[k for k in en if k not in it],'extra',[k for k in it if k not in en])
def num(s): 
    s=re.sub(r'(?<=\d)\.(?=\d)',',',s); return s.replace(' and ',' e ')
Q=[]
eng=re.compile(r'\b(the|and|with|because|of|always|is|for|whatever|larger)\b')
for k,e in en.items():
    t=it[k]; o=[]
    for i,l in enumerate('abcd'):
        if l in t and t[l]!='=': o.append(t[l])
        else:
            assert l in t or 'rest' in t,(k,l); o.append(num(e['o'][i]))
            if eng.search(o[-1]): print('ENGLISH in IT',k,l,o[-1])
    Q.append(dict(id=k,s=e['s'],a=e['a'],en=[e['q'],e['o'],e['w']],it=[t['q'],o,t['w']]))
for b in re.split(r'(?m)^@',open('data/ch7.txt').read())[1:]:
    L=b.strip('\n').split('\n'); k,sec,a=L[0].split('|'); d={}
    for l in L[1:]:
        if l.strip(): d[l[0]]=[x.strip() for x in l[2:].split(' || ')]
    assert set(d)==set('qabcdw') and all(len(x)<3 for x in d.values()),k
    assert all(len(d[x])==2 for x in 'qw'),k
    g=lambda x,i:num(d[x][0]) if i==0 else d[x][-1]
    Q.append(dict(id=k,s=sec,a='abcd'.index(a),en=[g('q',1),[g(x,1) for x in 'abcd'],g('w',1)],it=[g('q',0),[g(x,0) for x in 'abcd'],g('w',0)]))
json.dump(Q,open('data/mcq.json','w'),ensure_ascii=False,indent=0)
print(len(Q)); 
from collections import Counter; print(sorted(Counter(q['s'] for q in Q).items(),key=lambda x:[int(y) for y in x[0].split('.')]))
# number consistency check between languages
def nums(s): return sorted(re.findall(r'\d+(?:[.,]\d+)?',re.sub(r'(?<=\d)[ ](?=000)','',s.replace(',','.'))))
for q in Q:
    for i in range(4):
        if nums(q['en'][1][i])!=nums(q['it'][1][i]): print('NUM',q['id'],i,q['en'][1][i],'|',q['it'][1][i])
    if nums(q['en'][0])!=nums(q['it'][0]): print('NUMQ',q['id'],q['en'][0],'|',q['it'][0])
