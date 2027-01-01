"""只读核2916第五件。依次传原书库、私存库、补遗库根目录。"""
import csv
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys
import unicodedata

REV='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
TITLE='关于田独开发及奴隶贸易的又一重量级著作《血与骨》的摘录'
PAGE='2ccddf7d3a33ff707a584940414efd6cc5d2b7e60d125c6a13fc40ed093f608c'
OLD='25f63ba7d7a53a525e9171a566ef8ee3184d142792a49f01391a915b7e4af34d'
PARENT='9bccffe477463b747378b689923a4568bd49df62edf42806cb103c230ab0dd2f'
TEXT='ac7ef9c0515ce527e8cfcc1ecc01ab72cbdfada859ff18bd8b916b37995dde26'

def digest(b):
    return sha256(b).hexdigest()

def norm(s):
    return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())

def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))

def one(root,pattern):
    file,=root.glob(pattern)
    return file

def archive(pri,b):
    idx=one(pri,'*/*总集/底稿索引.csv')
    rec,=[r for r in read(idx.parent/'核对/混合页与异文.csv') if r['卷号']=='2916']
    assert rec['原文件SHA256']==PAGE and rec['原文件行段']=='163–181'
    assert '仅取盗泉子署名的末段分镜' in rec['整理说明']
    r,=[r for r in read(idx) if r['卷号']=='2916']
    f=(idx.parent/r['文件']).read_bytes()
    assert r['原序']=='1' and digest(f)==r['SHA256']==OLD
    assert f=='盗泉子 :\n\n'.encode()+b
    target=norm(b.decode())
    assert len(target)==170
    windows={target[i:i+15] for i in range(len(target)-14)}
    hits=[]
    n=0
    for r in read(idx):
        p=idx.parent/r['文件']
        if not p.is_file():continue
        data=p.read_bytes()
        assert digest(data)==r['SHA256']
        n+=1
        s=norm(data.decode('utf-8-sig'))
        if any(s[j:j+15] in windows for j in range(len(s)-14)):
            hits.append((r['卷号'],r['原序'],s.find(target)))
    assert n==3523 and hits==[('2916','1',3)],hits
    print('总集实存',n,'件，连续15字命中',hits)

def project(pri,pub):
    root=one(pri,'*/*/底稿对照.csv').parent
    tables={p.name:read(p) for p in root.glob('*.csv')}
    tables['投稿记录']=json.loads((root/'投稿记录.json').read_text())
    tables['成品排重']=read(one(pri,'*/*复核/成品排重.csv'))
    tables['旧排除']=read(one(pri,'*/*十四辑/已制核查.csv'))
    tables['制作候选与排除']=[r for r in read(one(pri,'*/*复核/制作候选与排除.csv'))
                       if r['安排'] in ('已有成品记录','与正篇重合，单列留档','平行版本','异文留档')]
    tables['补遗']=read(pub/'catalog.csv')
    tables['制作总表']=read(pub/'production/list.csv')
    words='甲板马六甲与三亚医院 甲板马六甲 马六甲与三亚医院 田独开发 血与骨 血与白骨 盗泉子 帝国的奠基石 三亚医院的草地上 盗泉子署名 马六甲分镜 3616159'.split()
    words.extend(h[:12] for h in [PAGE,OLD,PARENT,TEXT])
    matched={}
    for name,records in tables.items():
        for r in records:
            s=norm(' '.join(r.values()))
            k=r.get('编号',r.get('卷号',''))
            if k in {'2916','2916-05'} or any(q in s for q in words):
                matched.setdefault(name,set()).add(k)
                if name=='制作候选与排除':
                    assert r['安排']=='异文留档'
                if name=='制作总表':
                    assert r['已生成音频'] in ('未见','否')
    assert set(matched)=={'制作候选与排除','补遗','制作总表'},matched
    assert matched['制作候选与排除']=={'2075','2142','2622'}
    assert matched['制作总表']<={'2916','2916-05'}
    old,=[r for r in tables['补遗'] if r['卷号']=='2916']
    assert old['原底稿SHA256']==PAGE and old['作者']=='盗泉子'
    print('项目与总表',len(tables),'表', {n:sorted(ks) for n,ks in matched.items()})

def verify(original,private,public):
    pri,pub=Path(private),Path(public)
    raw=subprocess.check_output(['git','-C',original,'show',REV+':data/wikitext/'+TITLE+'.txt'])
    assert digest(raw)==PAGE
    w=raw.decode().splitlines()
    assert '盗泉子' in w[12] and '3616159' in w[13]
    assert '完结' in w[25] and '部分转正' in w[27]
    assert '《血与白骨' in w[42] and '《血与骨' in w[72]
    assert '汉家天子使' in w[95] and 'zhuyihexie' in w[139]
    assert w[158:160]==['<hr>','<hr>'] and '盗泉子' in w[162]
    assert w[164]=='<blockquote>' and w[182]=='</blockquote>'
    selected=[i for i in range(168,182) if w[i-1]]
    assert selected==[168,170,172,174,176,178,179,181] and w[177]=='……'
    b=('\n\n'.join(w[i-1] for i in selected)+'\n').encode()
    assert digest(b)==TEXT and len(b)==603 and len(''.join(b.decode().split()))==196
    assert not re.search(r'[*□■�]|[?？]{2,}|https?://|<[^>]+>',b.decode())
    folder=one(pri,'*/072/2916')
    whole=one(folder,'02 *txt').read_bytes()
    assert digest(whole)==PARENT and (folder/'分章/005.txt').read_bytes()==b
    assert ''.join(whole.decode().splitlines(True)[26:]).encode()==b
    assert len(norm(''.join(whole.decode().splitlines()[:26])))==917
    part,=[r for r in read(pub/'sources/cloud/chapters-072.csv') if r['编号']=='2916' and r['顺序']=='5']
    assert part['起行']=='27' and part['止行']=='41' and part['SHA256']==TEXT
    assert part['来源'].endswith('#L168-L181')
    print('2916第五件',len(selected),'段',TEXT)
    project(pri,pub)
    archive(pri,b)

if __name__=='__main__':
    verify(*sys.argv[1:])
