"""离线核对2178全95件及103分题校前原字。依次传原书库、私存库、补遗库根目录。"""
import csv
from difflib import SequenceMatcher
from hashlib import sha256
import io
import json
from pathlib import Path
import re
import subprocess
import sys
import unicodedata

ORIG='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
BASE='19052ec3ffd4295166c6c7796a1777969688f230'
PAGE='4c7384386290447039efebfb0cc9c91acbcd6642458704d0d28f9aeac4afd8e7'
OLD='ae4c7a61531e0b6bcc4c9e28a6ba2494b54c5da76c83b566c6f3a0a303717d4c'
PROOF='34d74eb842f87db0d61453f366b812a4e5311172b1cac84c325a69ac66e9d6a0'
PARENT='aa53ee49f317a1ea709f0c47f25b1ed43714b887f3243d06fe5f762d346afd4b'

SETS={'2178-45':([45,71],199,'bb8c2077467585097257b8468e8d2d4bda90e3986e626ffebf0ae9f2ff36a93b'),
      '2178-90':([90,91],905,'faaf23484f041e02807383e97962f99b7b356123e89ec689791e5d1b1a824425')}
PRIOR={'2178-07':[7,23,24,33,34,46,47],'2178-64':[64,65,66],'2178-81':[81,82,83],'2178-95':[95,96]}
OTHER={2,3,9,18,19,31,49,50,62,63,68,70,72,76,77,79,80}

def digest(b):
    return sha256(b).hexdigest()

def norm(s):
    return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())

def show(root,commit,path):
    return subprocess.check_output(['git','-C',str(root),'show',commit+':'+path])

def read(p):
    return list(csv.DictReader(io.StringIO(p.read_bytes().decode('utf-8-sig'))))

def one(root,pattern):
    file,=root.glob(pattern)
    return file

def lines(f,expected):
    b=f.read_bytes()
    assert digest(b)==expected
    return b.decode('utf-8-sig').splitlines()

def select(orig,pri,pub):
    raw=show(orig,ORIG,'data/wikitext/元老院的黑历史.txt')
    assert digest(raw)==PAGE
    w=raw.decode().splitlines()
    assert '1452696488' in w[9] and '3896533911' in w[10] and '完结' in w[25]
    assert [i for i,x in enumerate(w,1) if '作者' in x]==[1025,1039,1050,1433,1445]
    q=one(pri,'*/003/2178')
    assert one(q,'01 *txt').read_bytes()==raw
    mother=lines(one(q,'02 *txt'),PARENT)
    proof=lines(one(q,'00 *txt'),PROOF)
    idx=one(pri,'*/*总集/底稿索引.csv')
    old,=[r for r in read(idx)if r['卷号']=='2178']
    assert old['原序']=='1' and old['SHA256']==OLD
    hist=lines(idx.parent/old['文件'],OLD)
    parts={int(r['原序位']):r for r in read(pub/'sources/cloud/chapters-003.csv')if r['编号']=='2178'}

    data=read(Path(__file__).with_name('folio-103.csv'))
    assert len(data)==95 and [int(r['原序位'])for r in data]==sorted(set(range(1,97))-{85})
    assert len(parts)==95
    targets={}
    prev=0
    for r in data:
        n=int(r['原序位'])
        x,y,a,b=map(int,[r[k]for k in '003起行 003止行 旧页起行 旧页止行'.split()])
        assert x==1 if not prev else x==prev+2
        prev=y
        d=mother[x-1:y]
        assert d[0]==r['分件']==parts[n]['分件']==w[a-1].strip('=')
        assert r['来源']==parts[n]['固定来源'] and r['来源'].endswith('#L'+str(a))
        text='\n'.join(d)+'\n'
        assert (q/'分件'/f'{n:03d}.txt').read_bytes()==text.encode()
        assert digest(text.encode())==r['003分件SHA256']==parts[n]['SHA256']
        if n not in OTHER|{45,71,90,91}:continue
        assert r['筛查']==('可独立复校'if n in OTHER else '本批分题')
        oldlines=[re.sub('<[^>]*>','',s).strip('=').replace("'",'')for s in w[a-1:b]]
        oldlines=[s for s in oldlines if s]
        if n==3:oldlines[-1]+='”'
        assert oldlines==d[::2],n
        assert not re.search(r'[*□■�×]|https?://|<[^>]+>',text)
        assert text.count('“')==text.count('”') and text.count('《')==text.count('》')
        targets[n]=norm(''.join(d[2:-2]if n in (19,31,63,79)else d[2:]))
    assert prev==len(mother) and len(targets)==21
    for k,ids in PRIOR.items():
        assert [int(r['原序位'])for r in data if r['选本']==k]==ids
    assert [i for i,s in enumerate(mother,1)if all(q in s for q in ('广州','地图','广播','将军'))]==[225,363]
    for k,(ids,count,sha)in SETS.items():
        assert [int(r['原序位'])for r in data if r['选本']==k]==ids
        body='\n'.join((q/'分件'/f'{n:03d}.txt').read_text()for n in ids)
        assert digest(body.encode())==sha and len(''.join(body.split()))==count
        print(k,'原字',count,'字',sha)
    mapping=read(Path(__file__).with_name('folio-parts-103.csv'))
    assert len(mapping)==25
    assert [int(r['原题号'])for r in mapping if r['类别']=='附录']==[19,31,63,79]
    for n in targets:
        group=[r for r in mapping if int(r['原题号'])==n]
        pieces=[]
        for r in group:
            x,y,lo,hi=[int(r[v])for v in ('母稿起行','母稿止行','原页起行','原页止行')]
            assert r['来源'].endswith(f'#L{lo}'+(f'-L{hi}'if hi!=lo else ''))
            t='\n'.join(mother[x-1:y])+'\n'
            assert digest(t.encode())==r['SHA256']and len(''.join(t.split()))==int(r['非空白字符'])
            pieces.append(t)
        assert '\n'.join(pieces)==(q/'分件'/f'{n:03d}.txt').read_text()
    return targets,idx

def project(pri,pub,targets,idx):
    tables={}
    root=one(pri,'*/*/底稿对照.csv').parent
    tables.update({p.name:read(p) for p in root.glob('*.csv')})
    tables['投稿记录']=json.loads((root/'投稿记录.json').read_text())
    tables['成品排重']=read(one(pri,'*/*复核/成品排重.csv'))
    tables['旧排除']=read(one(pri,'*/*十四辑/已制核查.csv'))
    tables['制作候选与排除']=[r for r in read(one(pri,'*/*复核/制作候选与排除.csv'))
                       if r['安排'] in ('已有成品记录','与正篇重合，单列留档','平行版本','异文留档')]

    words='元老院的黑历史 1452696488 3896533911 张将军 广播直播战争 无名烟民烈士纪念碑 官交所 黑历史四十五 黑历史七十一 黑历史九十 黑历史九十一'.split()
    words.extend(v[:12] for v in [PAGE,PARENT,OLD,PROOF]+[s[2]for s in SETS.values()])
    def hit(r):
        s=norm(' '.join(r.values()))
        return any(q in s for q in words)
    assert len(tables)==10
    for name,records in tables.items():
        assert not any(hit(r)for r in records),name
    def base(path):
        return csv.DictReader(io.StringIO(show(pub,BASE,path).decode('utf-8-sig')))
    assert {r['卷号']for r in base('catalog.csv')if hit(r)}=={'2178','2867'}
    jobs={r['编号']:r for r in base('production/list.csv')}

    assert {k for k,r in jobs.items()if hit(r)}=={'2178',*PRIOR}
    assert jobs['2178']['已生成音频']=='未见' and not SETS.keys()&jobs.keys()
    assert '3/3' in jobs['2178-81']['制作范围'] and '2/2' in jobs['2178-95']['制作范围']
    cat={r['编号']:r for r in base('sources/cloud/catalog.csv')}
    assert cat['2178']['署名']==cat['2867']['署名']=='1452696488'
    for k,tag,m in [('2178-07','102',[3,4,4]),('2178-64','102',[3,4,4]),
                    ('2178-81','064',[2,3,6]),('2178-95','064',[2,3,3]),('2867','101',[4,4,4])]:
        path=one(pri,'*/'+tag+'/'+k+'/02 *txt')
        s=norm(''.join(lines(path,cat[k]['存本SHA256'])))
        assert [max(SequenceMatcher(None,targets[n],s,autojunk=False).find_longest_match().size for n in subset)
                for subset in ({45,71},{90,91},OTHER)]==m,k
        print(k,'两组和其余17题各自最长同文',m)
    lookup={s[i:i+15] for s in targets.values() for i in range(len(s)-14)}
    hits=[]
    n=0
    for r in read(idx):
        p=idx.parent/r['文件']
        if not p.is_file():continue
        data=p.read_bytes()
        assert digest(data)==r['SHA256']
        n+=1
        s=norm(data.decode('utf-8-sig'))
        if any(s[j:j+15] in lookup for j in range(len(s)-14)):
            hits.append((r['卷号'],r['原序']))
    assert n==3523 and hits==[('2178','1')],hits
    print('项目历史十表无命中，总集实存',n,'件，连续15字命中',hits)

if __name__=='__main__':
    orig,pri,pub=map(Path,sys.argv[1:])
    project(pri,pub,*select(orig,pri,pub))
