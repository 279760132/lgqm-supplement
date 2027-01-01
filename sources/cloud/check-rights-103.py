"""第103批。核对同源图书馆、另一书库中的分段和历史另存条目，只读本地Git对象。"""
import re, subprocess, io, hashlib, tarfile, unicodedata, csv
from pathlib import Path
from collections import defaultdict
def canon(t):return ''.join(x for x in unicodedata.normalize('NFKC',t).casefold()if x.isalnum())
def sha(b):return hashlib.sha256(b).hexdigest()
def docs(repo,rev,prefix):
    cmd=['git','-C',repo,'ls-tree','--name-only',rev+':content']
    paths=['content/'+a for a in subprocess.check_output(cmd).decode().splitlines()if a.startswith('1')]if prefix=='content'else [prefix]
    proc=subprocess.Popen(['git','-C',repo,'archive',rev,'--',*paths],stdout=subprocess.PIPE)
    with tarfile.open(fileobj=proc.stdout,mode='r|')as archive:
        for f in archive:
            if f.isfile()and f.name.lower().endswith('.md'):
                yield f.name,archive.extractfile(f).read().decode('utf-8-sig')
    assert proc.wait()==0
def cross(ms,roots,brief=False):
    by=defaultdict(list)
    for k,v in ms.items():
        t=canon(v)
        for i in range(0,len(t)-31,16):by[t[i:i+32]].append((k,i))
    rec=[]
    consent=re.compile(r'版权归|同人授权|授权转载|获.{0,8}作者.{0,5}许可|允许转载|转载请|非商用|免费转载|CC BY|Creative Commons|非商业用途|版权所有|请勿转载|禁止转载|知识共享|随[便意]转|著作权|保留.{0,5}权利',re.I)
    for repo,rev,prefix in roots:
        seen=0;loc=[]
        for p,t in docs(repo,rev,prefix):
            seen+=1
            loc.extend((p,i)for i,x in enumerate(t.splitlines(),1)if consent.search(x))
            q=canon(t); match=defaultdict(list)
            for j in range(len(q)-31):
                f=by.get(q[j:j+32])
                if f:
                    for k,i in f:match[k].append((i,j))
            for k,pairs in sorted(match.items()):
                rec.append((k,rev,p,len(pairs),pairs[0],pairs[-1]))
        assert seen==(119 if prefix=='同人作品'else 907)
        assert sorted(loc)==([]if prefix=='同人作品'else [('content/1010/0238.md',8),('content/1031/0026.md',30)])
    return sorted(rec)

import sys,runpy,difflib
here=Path(__file__).resolve().parent
pr='19052ec3ffd4295166c6c7796a1777969688f230'
wr='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
nr='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
sr='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
lr='d0792c9149e555cbb346868e5d5db5d8b63b2bad'
tr='2df8c88c37830ec5c9fea6211e8dfc9360cfc442'
def git(r,v,p):return subprocess.check_output(['git','-C',r,'show',v+':'+p]).decode('utf-8-sig')
def table(t):return list(csv.DictReader(io.StringIO(t)))
def data(name):return table((here/name).read_text(encoding='utf-8-sig'))
def norm(s):return ''.join(x for x in s if x.isalnum()).casefold()
def mark(t):
 start=next((i for i,s in enumerate(t,1)if s.strip()in ['}}','==正文==','__TOC__']and i>12),0)
 return [(i,x)for i,x in enumerate(t,1)if i>start and len(x)>5 and not re.match(r'^\s*(?:\{\{|\[|<|=|\||__|http)',x)]

def features(t):
 s=mark(t)
 l='\n'.join(x for i,x in s)
 speech=re.findall(r'[说问答喊叫怒笑骂着道][：:]|[：:]“|“[^”]{3,96}[？。！]”',l)
 narr=re.findall(r'他[就把也想是到站说看]|她[就把也想是到站说看]|然而|可是|突然|随后|后来|原来|一边|一面|那天|时候|回忆|记得|走了|问道|想到|终于|从此|正在|就在|正当|于是|不久|之后|夜里|随后|又一次|心想|第二天|一天|没想到|知道|听到',l)
 return len(norm(l)),len(s),len(speech),len(narr),sum(1 for x in t if re.search(r'!\[|\[\[(?:Image|文件|File|图像):',x,re.I))
def check(book,north,mirror,story,pub,private=None):
    def public(name):return git(pub,pr,'sources/cloud/'+name)
    def n(i):return git(north,nr,f'content/beichao/{i}.md').splitlines()
    def m(i):return git(mirror,sr,f'content/9025/{i}.md').splitlines()
    def old(name):return git(book,wr,'data/wikitext/'+name+'.txt').splitlines()
    screen=data('rescreen-103.csv')
    assert len(screen)==len({x['原序']for x in screen})==124
    tt={}
    for x in screen:
        t=tt[int(x['原序'])]=old(x['页题'])
        assert sha('\n'.join(t).encode())==x['来源页SHA256']
        assert x['固定来源'].split('/'+wr+'/')[0]=='https://github.com/lzjluzijie/lgqm/blob'
        c,l,s,a,i=features(t)
        assert [len(t),l,c,s,a,i]==[int(x[k])for k in ('页行数','候选行数','候选行归一字符','对白词命中','叙事词命中','图像标记行')]
    x=tt[285];y=n(547732);z=m(547732)
    assert '完结'in x[14]and '磁爆步兵杨永信'in y[9]
    assert all(norm(x[i-1])==norm(y[i-20])==norm(z[i-20])for i in range(47,64,2))
    x=tt[8]
    assert '1634'in x[10]and '经作者同意'in x[38]and '1636'in x[38]
    u=norm(''.join(x[126:139]));v=norm(git(book,lr,'content/0007/0022.md'))
    assert len(u)==588 and difflib.SequenceMatcher(None,u,v,autojunk=False).find_longest_match().size==110
    assert '申论试卷'in git(pub,pr,'content/2015/0002.md').splitlines()[23]
    x=tt[956];y=n(538847);z=m(538847);other=old('澳宋通史')
    assert all(norm(x[i-1])==norm(y[i-25])==norm(z[i-25])for i in range(36,49,2))
    assert len(norm(x[43]))==77 and norm(x[43])in norm(other[155])
    assert difflib.SequenceMatcher(None,norm(x[45]),norm(other[66]),autojunk=False).find_longest_match().size==46
    x=tt[826]; y=n(667372); z=m(667372)
    for a,b,c in ((36,12,12),(40,12,12),(44,28,28),(46,30,30),(48,32,32),(52,68,66),(54,70,68)):
        assert norm(x[a-1])in norm(y[b-1])and norm(y[b-1])==norm(z[c-1])
    assert '东厂掌刑千户'in y[9] and '可乐加冰块②'in y[21]and '东厂掌刑千户'in y[63]
    x=tt[486]; assert '情系甘州赵行德'in x[70]
    assert all('尊王辅幕新选组'in x[i-1]for i in (87,109))
    a=[norm(re.split('（(?:席亚洲|司凯德) 该段作者为',x[i-1])[0])for i in range(75,110,2)]
    b=[norm(t)for t in public('text/2132/manuscript.txt').splitlines()if t.strip()]
    assert len(a)==len(b)==18 and a[:-1]==b[:-1]and len(a[-1])==len(b[-1])==100 and a[-1]!=b[-1]
    assert '汉家天子使'in n(5448)[925]and '汉家天子使'in n(599236)[155]
    assert 'WIKI'in n(569831)[1247]and 'knifers'in n(569831)[1255]and '知乎'not in n(569831)[1257]
    print('124份旧页指纹及五项出处、署名与版本定位通过。')
    scope=table(public('scope-102.csv'))+table(public('release-additions-102.csv'))
    assert len(scope)==62
    allready={x['编号']:x for x in table(public('ready.csv'))}
    assert set(allready)-{x['编号']for x in table(public('text/index.csv'))}=={x['编号']for x in scope}
    for x in scope:assert x['选本SHA256']==allready[x['编号']]['存本SHA256']
    assert '版权'in git(story,tr,'README.md').splitlines()[10]
    if private:
        ms={}
        for x in scope:
            k=x['编号'];f=private/'cloud'/x['核稿批次']/k/'02 整理正文.txt'
            assert sha(f.read_bytes())==x['选本SHA256']
            ms[k]=f.read_text(encoding='utf-8-sig')
        pairs=cross(ms,[(book,lr,'content'),(mirror,sr,'content'),(story,tr,'同人作品')])
        assert [(k,rev,c) for k,rev,p,c,a,b in pairs]==[('2205',tr,6),('2205',lr,6),('2205',sr,6),('S0418-01',tr,106),('S0418-01',tr,227),('S0418-01',tr,188)]
        q=canon(ms['2205'].splitlines()[782])
        assert len(q)==121 and q in canon(git(book,lr,'content/1006/9801.md').splitlines()[45])
        print('62项对1933份同人文档，六组命中复验通过。')
    if '--byline'in sys.argv:
        prior=pub/'sources/cloud/check-rights-100.py'
        assert sha(prior.read_bytes())=='b5f01390a8fa6f4340acae12fcd3cc698e55c7ca49dafc0a8edd11b8b9e9b181'
        scan=runpy.run_path(str(prior))['inspect']
        extra=data('rights-names-103.csv')
        assert len(extra)==15 and list(scan(north,[x['署名']for x in extra]))==[list(x.values())for x in extra]
        print('15个增量署名摘要相符。')
if __name__=='__main__':
    args=[Path(a)for a in sys.argv[1:]if a!='--byline']
    if len(args)not in (5,6)or not __debug__:raise SystemExit('python3 check-rights-103.py 原书库 北朝库 同源镜像 lgqm_story 补遗库 [授权存档] [--byline]')
    check(*args)
