import json,re,base64,subprocess,sys
subprocess.run(['python3','parse_it.py'],check=True,stdout=open('build/parse.log','w'))
def tok(s): return s
T={};cur=None
for l in open('data/theory.txt'):
    l=l.rstrip('\n')
    if l.startswith('@'):
        k,p,a,b=l[1:].split('|'); cur=T[k]=dict(p=[int(x) for x in p.split(',')],ti=a,te=b,f=[],i=[],e=[])
    elif l: cur[{'=':'f','i':'i','e':'e'}[l[0]]].append(l[2:])
O=[];o=None
for f in ('data/open1.txt','data/open2.txt','data/open3.txt'):
    for l in open(f):
        l=l.rstrip('\n')
        if l.startswith('@'):
            k,s=l[1:].split('|'); o=dict(id=k,s=s,p=[]);O.append(o)
        elif l[:2]=='i ': o['it']=l[2:]
        elif l[:2]=='e ': o['en']=l[2:]
        elif l[:2]=='= ': o['p'].append(['=',l[2:]])
        elif l[:2]=='- ':
            a=l[2:].split(' || '); assert len(a)==2,(o['id'],l); o['p'].append(['-']+a)
        elif l: raise SystemExit(l)
assert all(x['s'] in T for x in O)
Q=json.load(open('data/mcq.json')); assert all(q['s'] in T for q in Q)
order={k:i for i,k in enumerate(['N7','M1','M2','H8','HM','N8','N9','N10','N11','N12','S1','S2','S3'])}
O.sort(key=lambda x:(int(x['s'].split('.')[0]),order[x['id'].split('.')[0]],int(x['id'].split('.')[1])))
pg=json.load(open('build/pages.json'))
D=dict(q=[dict(id=q['id'],s=q['s'],a=q['a'],it=q['it'],en=q['en']) for q in Q],t=T,o=O,p=pg['p'],a=pg['a'],sfx=json.load(open('build/sfx.json')),brand=json.loads(open('build/brand.json').read()))
b=lambda p:base64.b64encode(open(p,'rb').read()).decode()
N='node_modules/'
F=[('Gabarito','400 900','normal',N+'@fontsource-variable/gabarito/files/gabarito-latin-wght-normal.woff2',None),('Figtree','300 900','normal',N+'@fontsource-variable/figtree/files/figtree-latin-wght-normal.woff2',None)]
for st in ('italic','normal'):
    for sub,ur in (('latin','U+0000-00FF,U+0131,U+2000-206F,U+2212'),('greek','U+0370-03FF')):
        F.append(('STIX Two Text','400',st,N+f'@fontsource/stix-two-text/files/stix-two-text-{sub}-400-{st}.woff2',ur))
css=''.join(f"@font-face{{font-family:'{n}';font-weight:{w};font-style:{s};font-display:block;src:url(data:font/woff2;base64,{b(p)}) format('woff2');{'unicode-range:'+u+';' if u else ''}}}" for n,w,s,p,u in F)
js=json.dumps(D,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
html=f'''<!DOCTYPE html>
<html lang="it" class="boot"><head><meta charset="utf-8"><title>OPTO</title><meta name="claude:search" content="Italian and English study app for a university optoelectronics midterm: multiple-choice quizzes by chapter, mock exams graded out of 30, open questions with step-by-step answers, theory cards with handbook pages, statistics and a study plan. Portrait phone and tablet layout, black or white with laser blue, with an emission line that narrows as you improve."><meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no,viewport-fit=cover"><meta name="theme-color" content="#000000"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="OPTO"><meta name="apple-mobile-web-app-status-bar-style" content="default"><link rel="apple-touch-icon" href="icon-180.png"><link rel="icon" href="icon-192.png"><link rel="manifest" href="manifest.webmanifest"><meta name="mobile-web-app-capable" content="yes"><style>{css}{open('src/app.css').read()}</style></head>
<body><div id="app"><div id="blob"></div></div><div id="rot"></div><script>window.__D={js}</script><script>{open('src/app.js').read()}</script></body></html>'''
import os; os.makedirs('dist',exist_ok=True)
open('dist/index.html','w').write(html); print(len(Q),len(O),len(T),round(len(html)/1e6,2),'MB')
import shutil,os
for f in ('sw.js','manifest.webmanifest','icon-180.png','icon-192.png','icon-512.png'): shutil.copy('src/'+f,'dist/'+f)
shutil.copy('dist/index.html','ios/OPTO/index.html')
