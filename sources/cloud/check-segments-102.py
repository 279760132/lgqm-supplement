"""离线核对两组选本校读前的原字。依次传原书库、私存库、补遗库根目录。"""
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
BASE='8df48ed48b775762c84c27949c998bb889bff7dd'
PAGE='4c7384386290447039efebfb0cc9c91acbcd6642458704d0d28f9aeac4afd8e7'
OLD='ae4c7a61531e0b6bcc4c9e28a6ba2494b54c5da76c83b566c6f3a0a303717d4c'
PROOF='34d74eb842f87db0d61453f366b812a4e5311172b1cac84c325a69ac66e9d6a0'
PARENT='aa53ee49f317a1ea709f0c47f25b1ed43714b887f3243d06fe5f762d346afd4b'
SETS={'2178-07':([7,23,24,33,34,46,47],624,'39c2cc4558bc7e5574ba04adde2651e14b92ca22666bd8f9795c471ed73ca99b'),
      '2178-64':([64,65,66],376,'ca7d15a2c186c7a659fa4fe4b6eaaa26a69fa651f11168075b1a58a59d4c7ecb')}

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
    data=read(Path(__file__).with_name('segments-102.csv'))
    assert len(data)==11
    annex,=[r for r in data if r['类别']=='附录']
    assert annex['原题号']=='46' and annex['编号']=='2178-07' and annex['顺序']=='1'
    pieces={}
    for r in data:
        n=int(r['原题号'])
        x,y,a,b,j,i=map(int,[r[k] for k in '母稿起行 母稿止行 原页起行 原页止行 总集起行 编校起行'.split()])
        d=mother[x-1:y]
        assert d==hist[j-1:j-1+len(d)]==proof[i-1:i-1+len(d)]
        assert [s for s in d if s]==[s.strip('=')for s in w[a-1:b]if s and not s.startswith('<')]
        assert r['来源'].endswith(f'#L{a}'+(f'-L{b}' if a!=b else ''))
        t='\n'.join(d)+'\n'
        assert digest(t.encode())==r['SHA256'] and len(''.join(t.split()))==int(r['非空白字符'])
        assert not re.search(r'[*□■�×]|https?://|<[^>]+>',t)
        assert t.count('“')==t.count('”') and t.count('《')==t.count('》')
        if r['类别']=='正文':
            assert d[0]==r['分件名']==parts[n]['分件']==w[a-1].strip('=')
            assert parts[n]['固定来源'].endswith(f'#L{a}')
            pieces[n]=t
        else:
            assert t.startswith('解毒') and a==549 and x==231
            note=t
    targets={}
    for k,(ids,count,sha) in SETS.items():
        rows=[r for r in data if r['编号']==k and r['类别']=='正文']
        assert [int(r['顺序'])for r in rows]==list(range(1,len(ids)+1))
        assert [int(r['原题号'])for r in rows]==ids
        for n in ids:
            entry=pieces[n]+('\n'+note if n==46 else '')
            assert (q/'分件'/f'{n:03d}.txt').read_bytes()==entry.encode()
            assert digest(entry.encode())==parts[n]['SHA256']
            targets[n]=norm(pieces[n].split('\n',2)[2])
        body='\n'.join(pieces[n]for n in ids)
        assert digest(body.encode())==sha and len(''.join(body.split()))==count
        print(k,'原字',count,'字',sha)
    assert '接上一条' in pieces[24] and '接上面' in pieces[34] and '首舰爆炸' in pieces[47]
    assert '三大' in pieces[64] and '第二计划' in pieces[65] and '第三就是' in pieces[66]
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
    words='元老院的黑历史 1452696488 3896533911 契卡三大 染色计划 伪造密党 伪造宋朝宣称权 黑历史七 黑历史二十三 黑历史三十三 黑历史四十六 黑历史六十四 军粮与狗屎'.split()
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
    assert {k for k,r in jobs.items()if hit(r)}=={'2178','2178-81','2178-95'}
    assert jobs['2178']['已生成音频']=='未见' and not SETS.keys()&jobs.keys()
    assert '3/3' in jobs['2178-81']['制作范围'] and '2/2' in jobs['2178-95']['制作范围']
    cat={r['编号']:r for r in base('sources/cloud/catalog.csv')}
    assert cat['2178']['署名']==cat['2867']['署名']=='1452696488'
    for k,m in [('2178-81',4),('2178-95',3),('2867',5)]:
        p=one(pri,('*/101/' if k=='2867' else '*/064/')+k+'/02 *txt')
        s=norm(''.join(lines(p,cat[k]['存本SHA256'])))
        assert max(SequenceMatcher(None,t,s,autojunk=False).find_longest_match().size for t in targets.values())==m
        print(k,'各题正文最长同文',m)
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
