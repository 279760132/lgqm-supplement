"""只读复算。依次传私存、补遗、原书库根目录，可选另传2178-11分书目录。"""
import csv,json,io,hashlib,re,sys,unicodedata,subprocess
from pathlib import Path
from difflib import SequenceMatcher
if not __debug__:raise SystemExit('请启用断言')
BASE='2e3f3a4ee4639a717db64ca2ea663e4ec1127b69'
OLD='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
K='2178-11'
N=[11,12,20,28,48]
D='5ec4139678bca144af0b128929ce9b87878d41cacdd649ecba04e0df79bc1f45'
prior={2:[2,3,9,18,19,31,49,50,62,63,68,70,72,76,77,79,80],7:[7,23,24,33,34,46,47],
       45:[45,71],64:[64,65,66],81:[81,82,83],90:[90,91],95:[95,96]}
def h(b):return hashlib.sha256(b).hexdigest()
def norm(t):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',t).casefold())
def count(b):return len(''.join(b.decode().split()))
def git(p,r,f):return subprocess.check_output(['git','-C',str(p),'show',r+':'+f])
def csvdata(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def read(p):return csvdata(p.read_bytes())
def one(d,g):
    item,=d.glob(g)
    return item
def verify(v,p,o,d=None):
    if d is None:d=v/'cloud/172'/K
    cat={r['编号']:r for r in csvdata(git(p,BASE,'sources/cloud/catalog.csv'))}
    jobs={r['编号']:r for r in csvdata(git(p,BASE,'production/list.csv'))}
    m=v/'cloud/003/2178'
    raw=(m/'02 整理正文.txt').read_bytes()
    assert h(raw)==cat['2178']['存本SHA256']=='aa53ee49f317a1ea709f0c47f25b1ed43714b887f3243d06fe5f762d346afd4b'
    a=['']+raw.decode().splitlines()
    old=['']+git(o,OLD,'data/wikitext/元老院的黑历史.txt').decode().splitlines()
    assert '1452696488' in old[10] and '3896533911'in old[11]
    folio={int(r['原序位']):r for r in csvdata(git(p,BASE,'sources/cloud/folio-103.csv'))}
    used={n:f'2178-{k:02}'for k,t in prior.items()for n in t}
    assert len(used)==36 and len(folio)==95 and 85 not in folio and not used.keys()&set(N)
    assert set(folio)-set(used)=={n for n,r in folio.items()if r['筛查']=='母集保留'}
    assert all((folio[n]['选本'] or '2178-02')==k for n,k in used.items())
    assert all(jobs[k]['已生成音频']==('是' if k in ('2178-81','2178-95') else '未见') for k in set(used.values()))
    distribution=[['原序位','原题','003起行','003止行','状态','选本','003分件SHA256','依据']]
    why={11:'士子传闻及反转，另存解释',12:'明接整鱼吃法，解释时间限制',20:'提出工兵安危悬问',28:'回扣早期工兵困境，解毒末行有结局',48:'新成员推翻旧判断，保留调查终止题记'}
    for n,r in folio.items():
        lo,hi=int(r['003起行']),int(r['003止行'])
        b=(m/f'分件/{n:03}.txt').read_bytes()
        assert h(b)==r['003分件SHA256']
        if n in N:assert b==('\n'.join(a[lo:hi+1])+'\n').encode()
        status='本批选读' if n in N else '项目已制' if n in [81,82,83,95,96] else '此前选读' if n in used else '保留母集'
        note=why.get(n,r['核心情节或疑点'])
        if n in used:note='依既有分选范围'
        if n in (52,69):note='110批另有近版，不增设排期'
        if n in (78,84):note='112批图注与题号另核'
        if n in (86,87,88):note='改编使用范围另核'
        distribution.append([n,r['分件'],lo,hi,status,used.get(n,K if n in N else ''),h(b),note])
    assert sum(r[4]=='保留母集'for r in distribution)==54
    assert [j for j,s in enumerate(a) if '工兵' in s or '炸药包' in s]==[103,139]
    assert '生吞' in a[57] and '生吃整鱼' in a[63] and '吃饭时间' in a[63]
    assert a[103].endswith('…') and '伙房' in a[141] and '终止' in a[241]
    assert (a[103][2],a[103][26],a[103][85])==('的','的','。')
    pieces=[];tokens=[];allb=[];i=1
    cs=read(d/'目录.csv')
    assert len(cs)==5
    annex=(d/'附录/001.txt').read_bytes()
    ar,=read(d/'附录目录.csv')
    assert annex==(a[59]+'\n').encode()==(old[158]+'\n').encode()==(d/'对照/旧页158至158附录.txt').read_bytes()
    assert ar['SHA256']==h(annex) and count(annex)==21 and ar['来源'].endswith('#L158')
    for j,n in enumerate(N,1):
        r=folio[n]
        lo,hi=int(r['旧页起行']),int(r['旧页止行'])
        if n==11:hi-=1
        b=('\n'.join(old[lo:hi+1])+'\n').encode()
        assert b==(d/f'对照/旧页{lo}至{hi}正文.txt').read_bytes()
        lines=[re.sub('<[^>]*>','',s).strip('=')for s in old[lo:hi+1]]
        data='\n\n'.join(s for s in lines if s)
        assert not re.search('图:|图片|File:|http|[*×□■�]|歌词|乐谱|引唱',data,re.I)
        assert data.count('“')==data.count('”')
        original=(data+'\n').encode()
        assert original+(b'\n'+annex if n==11 else b'')==(m/f'分件/{n:03}.txt').read_bytes()
        seg=original+(b'\n' if n!=48 else b'')
        assert seg==(d/f'分章/{j:03}.txt').read_bytes()
        r=cs[j-1];end=i+len(seg.splitlines())-1
        assert [r[x]for x in ('编号','顺序','分件名','起行','止行','非空白字符','SHA256')]==[K,str(j),a[int(folio[n]['003起行'])],str(i),str(end),str(count(seg)),h(seg)]
        assert r['来源'].endswith(f'#L{lo}-L{hi}')
        i=end+1;pieces.append(seg);tokens.append(norm(data.split('\n',2)[2]));allb.extend([h(original),h(seg)])
    text=b''.join(pieces)
    assert text==(d/'00 存本.txt').read_bytes()==(d/'02 整理正文.txt').read_bytes()
    assert count(text)==524 and h(text)==D and i==24
    choice,=read(d/'来源与校记.csv')
    assert choice['编号']==K and choice['存本SHA256']==D and choice['非空白字符']=='524'
    print('003稿95件，原选36，本批5，余54。正文524字，另注21字。')
    targets=[['编号','版本指纹','音频','11最长同文','12最长同文','20最长同文','28最长同文','48最长同文']]
    inv={row[1]:v/'library'/name for name,row in json.loads((v/'inventory/library.json').read_text()).items()if name.endswith('.txt')and row[2]=='plain'}
    for k,r in sorted(cat.items()):
        if k=='2178' or not r['存本SHA256']:continue
        if not (re.search('笑话|段子|野史|黑历史',r['作品']) or k in ('2164','2495','2867')):continue
        digest=r['存本SHA256']
        f=inv.get(digest)or next(f for f in (v/'cloud').glob('*/'+k+'/*.txt')if h(f.read_bytes())==digest)
        b=f.read_bytes()
        assert h(b)==digest
        z=norm(b.decode())
        lengths=[SequenceMatcher(None,z,t,autojunk=False).find_longest_match().size for t in tokens]
        assert max(lengths)<15
        targets.append([k,digest,jobs[k]['已生成音频'],*lengths])
    print('相关选本',len(targets)-1)
    root=one(v,'*/*/底稿对照.csv').parent
    tables={p.name:read(p)for p in root.glob('*.csv')}
    tables['投稿记录']=json.loads((root/'投稿记录.json').read_text())
    tables['成品排重']=read(one(v,'*/*复核/成品排重.csv'))
    tables['旧排除']=read(one(v,'*/*十四辑/已制核查.csv'))
    tables['制作候选与排除']=[r for r in read(one(v,'*/*复核/制作候选与排除.csv')) if r['安排']in ('已有成品记录','与正篇重合，单列留档','平行版本','异文留档')]
    keys='元老院的黑历史 1452696488 3896533911 生吃整鱼 生吞一整条鱼 工兵的死活 某个被终止的瘟疫调查 黑历史十一 黑历史十二 黑历史二十 黑历史四十八'.split()
    keys.extend(x[:12]for x in [*allb,D])
    def hit(r):
        s=norm(' '.join(str(y) for y in r.values()))
        return any(k in s for k in keys)
    for name,rs in tables.items():assert not any(hit(r)for r in rs),name
    assert {k for k,r in jobs.items()if hit(r)}==set(used.values())|{'2178'}
    grams={t[i:i+15]for t in tokens for i in range(len(t)-14)}
    idx=one(v,'*/*总集/底稿索引.csv')
    n=0;hits=[]
    for r in read(idx):
        f=idx.parent/r['文件']
        if not f.is_file():continue
        b=f.read_bytes()
        assert h(b)==r['SHA256']
        z=norm(b.decode('utf-8-sig'))
        if any(z[i:i+15] in grams for i in range(len(z)-14)):hits.append((r['卷号'],r['原序']))
        n+=1
    assert n==3523 and hits==[('2178','1')],hits
    print('历史项目表',len(tables),'总集',n,'命中',hits)
    return {'three-coverage':distribution,'three-overlap':targets}
if __name__=='__main__':
    for name,table in verify(*map(Path,sys.argv[1:])).items():
        with Path(__file__).with_name(name+'-172.csv').open(encoding='utf-8-sig',newline='') as f:
            assert list(csv.reader(f))==[list(map(str,r))for r in table]
