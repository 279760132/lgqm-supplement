"""复核2178-02，输入私存、补遗、原书库三个根目录。只读，不生成文件。"""
import csv,io,json,re,subprocess,sys,unicodedata
from hashlib import sha256
from pathlib import Path
from difflib import SequenceMatcher

K='2178-02'
BASE='19052ec3ffd4295166c6c7796a1777969688f230'
OLD='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
MOTHER='aa53ee49f317a1ea709f0c47f25b1ed43714b887f3243d06fe5f762d346afd4b'
NUM=[2,3,9,18,19,31,49,50,62,63,68,70,72,76,77,79,80]
ANNEX=[19,31,63,79]
FIX=[
 (47,38,'已','以','与后面的为代价组成介词结构。'),
 (47,120,'既','即','说明宣传数字只是号称，作解释。'),
 (93,17,'的','地','修饰发送电报这一动作。'),
 (97,137,'的','','当年作时间状语，后面直接接否定谓语。'),
 (159,38,'的','得','错与程度补语相连。'),
 (159,102,'的','了','原处说明约架地点已改变。'),
 (249,6,'块','块，','区分商品价格和另收的费用。'),
 (251,6,'的','地','修饰交钱动作。'),
 (251,21,'到','道','引出卖方答话。'),
 (257,12,'到','道','竞选承诺引出直接发言。'),
 (257,40,'得','道','前接问句，表说话动作。'),
 (367,92,'局','决','与后面的问题搭配为解决。'),
 (385,64,'任','仍','与然相连，表示依旧可以处理。'),
 (431,81,'。','，','前说听懂口令，下承但却，保留原转折。'),
 (431,120,'。','，','时间从句后接演说现场情形。')]
def h(b):
    return sha256(b).hexdigest()
def norm(t):
    return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',t).casefold())
def one(p,g):
    f,=p.glob(g)
    return f
def read(p):
    with p.open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def git(repo,sha,path):
    return subprocess.check_output(['git','-C',str(repo),'show',sha+':'+path])
def mapping(pub):
    fp=Path(pub)/'sources/cloud/folio-parts-103.csv'
    if not fp.is_file():fp=Path(__file__).with_name('folio-parts-103.csv')
    rows=[r for r in read(fp)if int(r['原题号'])in NUM]
    assert [int(r['原题号'])for r in rows if r['类别']=='正文']==NUM
    assert [int(r['原题号'])for r in rows if r['类别']=='附录']==ANNEX
    return rows
def select(pri,pub):
    """返回三项。校前正文bytes，逐题(元数据,原字bytes,校读bytes)，校后正文bytes。"""
    q=one(Path(pri),'*/003/2178')
    raw=one(q,'02 *txt').read_bytes()
    assert h(raw)==MOTHER
    a=raw.decode().splitlines()
    b=a[:]
    seen=set()
    for i,j,old,new,reason in sorted(FIX,reverse=True):
        assert b[i-1][j-1:j-1+len(old)]==old,(i,j)
        b[i-1]=b[i-1][:j-1]+new+b[i-1][j-1+len(old):]
    assert a[252]=='。'and a[251]==''
    b[250]+=a[252]
    data=[]
    for r in mapping(pub):
        x,y=int(r['母稿起行']),int(r['母稿止行'])
        orig=('\n'.join(a[x-1:y])+'\n').encode()
        chosen=('\n'.join(b[x-1:251 if y==253 else y])+'\n').encode()
        seen.update(range(x,y+1))
        assert h(orig)==r['SHA256']
        if r['类别']=='附录':assert orig==chosen
        data.append((dict(r,编号=K),orig,chosen))
    assert all(i in seen for i,*rest in FIX)
    for n in NUM:
        src=b'\n'.join(u for r,u,v in data if int(r['原题号'])==n)
        assert src==(q/'分件'/f'{n:03d}.txt').read_bytes()
    old,new=[b'\n'.join(item[ix]for item in data if item[0]['类别']=='正文')for ix in (1,2)]
    return old,data,new

def verify(pri,pub,orig):
    raw,items,selected=select(pri,pub)
    assert h(raw)=='6406ad973070349aacab30dac43f5c410010fdedc930b3c3a64aa72320ef322b'
    assert h(selected)=='fed8db41ae2619a0cdc35b0d8925abb66cebf928cb8b4d1e9c660bb405db2c65'
    assert len(''.join(raw.decode().split()))==len(''.join(selected.decode().split()))==1956
    assert len(raw.decode().splitlines())==75 and len(selected.decode().splitlines())==73
    assert sum(len(''.join(b.decode().split()))for r,a,b in items if r['类别']=='附录')==181
    old=git(orig,OLD,'data/wikitext/元老院的黑历史.txt').decode().splitlines()
    assert '1452696488' in old[9]and '3896533911'in old[10]
    assert old[595]=='</div>。'
    t=[]
    for r,b,c in items:
        lo,hi=int(r['原页起行']),int(r['原页止行'])
        z=[re.sub('<[^>]*>','',s).strip('=').replace("'",'')for s in old[lo-1:hi]]
        z=[s for s in z if s]
        if int(r['原题号'])==3:z[-1]+='”'
        assert z==b.decode().splitlines()[::2]
        if r['类别']!='正文':continue
        for x in [b,c]:
            s=x.decode()
            assert s.count('“')==s.count('”')and s.count('《')==s.count('》')
            assert not re.search(r'[*□■�×]|https?://|<[^>]+>',s)
            t.append(norm(s.split('\n',2)[2]))
    print('十七题完整，四条说明逐字一致，原页与003稿复验通过。')
    q=one(pri,'*/003/2178/分件')
    def tab(path):
        return list(csv.DictReader(io.StringIO(git(pub,BASE,path).decode('utf-8-sig'))))
    cat={r['编号']:r for r in tab('sources/cloud/catalog.csv')}
    jobs={r['编号']:r for r in tab('production/list.csv')}
    for k,tag,m in [('2178-07','102',4),('2178-64','102',4),('2178-81','064',6),
                    ('2178-95','064',3),('2867','101',4),('2178-45','',5),('2178-90','',3)]:
        if tag:
            b=one(pri,'*/'+tag+'/'+k+'/02 *txt').read_bytes()
            assert h(b)==cat[k]['存本SHA256']
        else:
            b=b'\n'.join((q/f'{i:03d}.txt').read_bytes()for i in ([45,71]if k=='2178-45'else[90,91]))
        v=norm(b.decode())
        for arr in (t[::2],t[1::2]):
            assert max(SequenceMatcher(None,s,v,autojunk=False).find_longest_match().size for s in arr)==m
        print(k,'逐题最长同文',m)
    assert '3/3'in jobs['2178-81']['制作范围']and '2/2'in jobs['2178-95']['制作范围']
    root=one(pri,'*/*/底稿对照.csv').parent
    tables={p.name:read(p)for p in root.glob('*.csv')}
    tables['投稿记录']=json.loads((root/'投稿记录.json').read_text())
    tables['成品排重']=read(one(pri,'*/*复核/成品排重.csv'))
    tables['旧排除']=read(one(pri,'*/*十四辑/已制核查.csv'))
    tables['制作候选与排除']=[r for r in read(one(pri,'*/*复核/制作候选与排除.csv'))
                       if r['安排'] in ('已有成品记录','与正篇重合，单列留档','平行版本','异文留档')]
    keys='元老院的黑历史 1452696488 3896533911 超龄星舰 收据发票 参谋部门口 黑历史四十九 黑历史七十六'.split()
    keys.extend(h(b)[:12]for b in [raw,selected]+[v for r,x,y in items for v in (x,y)])
    def hit(r):
        s=norm(' '.join(r.values()))
        return any(k in s for k in keys)
    for name,records in tables.items():
        assert not any(hit(r)for r in records),name
    assert {k for k,r in jobs.items()if hit(r)}=={'2178','2178-07','2178-64','2178-81','2178-95'}
    terms={s[i:i+15]for s in t for i in range(len(s)-14)}
    idx=one(pri,'*/*总集/底稿索引.csv')
    n=0
    hits=[]
    for r in read(idx):
        p=idx.parent/r['文件']
        if not p.is_file():continue
        b=p.read_bytes()
        assert h(b)==r['SHA256']
        n+=1
        s=norm(b.decode('utf-8-sig'))
        if any(s[i:i+15]in terms for i in range(len(s)-14)):
            hits.append((r['卷号'],r['原序']))
    assert n==3523 and hits==[('2178','1')],hits
    print('项目历史',len(tables),'表及总集实存',n,'件通过，命中',hits)

if __name__=='__main__':
    verify(*map(Path,sys.argv[1:]))
