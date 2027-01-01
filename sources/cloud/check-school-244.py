from pathlib import Path
from functools import lru_cache
import argparse,csv,gzip,hashlib,html,json,re,subprocess,unicodedata
K='S0740';CHILD='S0740-11';NR='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
M='eff626a4b44173351b020fe3ed7608fc35abc905d375287372821e9b9c2b5747'
H='a8ecaf05e74cbc57af8a0813ad6eed237c6ec4cc22ee414abddaa1fa1578cd3f'
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(y):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',html.unescape(y)).casefold())
def read(p,fp=None):
    if fp:assert sha(p.read_bytes())==fp,p
    with p.open(encoding='utf-8-sig',newline='')as h:return list(csv.DictReader(h))
def strip(s):return ''.join(s.split())
def comp(t,pub,private):
    s=norm(t)
    @lru_cache(maxsize=10)
    def gram(b):return {s[i:i+b]for i in range(len(s)-b+1)}
    def row(k,src,p):
        b=p.read_bytes();u=norm(b.decode('utf-8-sig'));m=0
        for i in range(len(u)):
            while i+m<len(u) and u[i:i+m+1]in gram(m+1):m+=1
        return [CHILD,k,src,len(u),m,sha(b)]
    for k in ['2034','S0359','2496','S0737']:
        yield row(k,'公开选本',pub/'text'/k/'manuscript.txt')
    if not private:return
    lib=private/'library/临高启明同人底稿总集'
    for r in read(lib/'底稿索引.csv'):
        k=r['卷号']
        if k in ('2034','2901','2496'):
            res=row(k,'总集'+r['原序']+' '+r['篇名'],lib/r['文件']);assert res[-1]==r['SHA256']
            yield res
    for tag,j in [('079','S0738'),('005','S0739'),('055','S0601'),('081','S0838')]:
        yield row(j,'云端'+tag,private/'cloud'/tag/j/'02 整理正文.txt')
def fields(table):return [list(r.values())for r in table]
def equal(table,ref):assert [list(map(str,z))for z in table]==fields(ref)
def segments(t):
    lo=1
    for j,x in enumerate(t.splitlines(),1):
        if not x:continue
        section=11 if j<95 else 12 if j<167 else 13
        loc={11:798,12:810,13:816}[section]
        if j in [1,95,167]:lo=1
        hi=lo+len(strip(x))-1
        note={1:'篇一题',95:'篇二题',167:'篇三题',209:'高调比喻',213:'新生训话',231:'学生回应',233:'季思退的感想'}.get(j,'')
        for a,b in [(101,105),(159,163),(175,177),(185,187),(219,221)]:
            if a<=j<=b:note=f'{a}至{b}同一发言'
        yield [CHILD,section,j,j+1032,loc,lo,hi,len(strip(x)),sha(x.encode()),note]
        lo=hi+1

def check():
    if not __debug__:raise SystemExit('请勿使用 -O')
    ap=argparse.ArgumentParser(description='S0740-11《蓝翔技校》原帖、分章、母本与成品排重，离线只读')
    ap.add_argument('root',nargs='?',type=Path,default=Path('.'))
    ap.add_argument('--before',action='store_true')
    for k in ['private','north','threads']:ap.add_argument('--'+k,type=Path)
    q=ap.parse_args()
    D=Path(__file__).resolve().parent;C=q.root/'sources/cloud';P=q.root/'production/list.csv'
    def select(path,k=K):return [r for r in read(path)if r['编号']==k]
    def pick(path,k=K):
        r,=select(path,k)
        return r
    lines=read(D/'school-244.csv','a28ffbc05884a903f2918a79c94503d3955337a1b8851468dc715343bdcec8a5')
    chapters=read(D/'school-chapters-244.csv','8bf5ed1540931866ec93c9cc84358cc742e41c0b1648891f376dc462f42b185a')
    proj=read(D/'school-project-244.csv','07ad530b3cb0bb0d69ba8e8771ea43e03deffdf595a7680c9906e0111e6d37dc')
    assert len(lines)==117 and len(chapters)==3 and len(proj)==11
    assert max(int(r['最长连续同文'])for r in proj)==8
    old=select(C/'chapters-005.csv')
    assert len(old)==38 and [int(r['章序'])for r in old if '蓝翔'in r['题目']]==[11,12,13]
    assert pick(C/'editions-005.csv')['整理SHA256']==M
    assert pick(C/'catalog.csv')['存本SHA256']==M
    if q.before:
        assert q.private
        for p in (C/'catalog.csv',C/'ready.csv',C/'text/index.csv',P):
            assert not select(p,CHILD)
        assert not(C/'text'/CHILD).exists()
    else:
        assert pick(P,CHILD)['可开始制作']=='是' and pick(P,CHILD)['版本指纹']==H[:12]
        for p in (C/'catalog.csv',C/'ready.csv'):
            rec=pick(p,CHILD)
            assert rec['分类']=='A' and rec['署名']=='晚到的约瑟' and rec['存本SHA256']==H
        assert pick(C/'text/index.csv',CHILD)['选本SHA256']==H
        folder=C/'text'/CHILD
        public=[(folder/'chapters'/f'{i:03}.txt').read_bytes()for i in range(1,4)]
        assert b''.join(public)==(folder/'manuscript.txt').read_bytes()
    if q.private:
        d=q.private/'cloud/005/S0740'
        m=(d/'02 整理正文.txt').read_bytes()
        assert sha(m)==M
        pieces=[(d/'分章'/f'{i:03}.txt').read_bytes()for i in [11,12,13]]
        for i,z in enumerate(pieces,11):
            assert sha(z)==old[i-1]['SHA256']==old[i-1]['存本分件SHA256']
            assert sha((d/'原段'/f'{i:03}.md').read_bytes())==old[i-1]['原段SHA256']
        legacy,=[r for r in select(d.parent/'另本.csv')if r['SHA256']==H]
        b=(q.private/legacy['存档路径']).read_bytes()
        assert b==b'\n'.join(pieces) and m.count(b)==1 and sha(b)==H
        assert m.decode().splitlines()[1032:1265]==b.decode().splitlines()
        assert len(norm(m.split(b)[0].decode()))==28234 and len(strip(m.decode()))==128090
        if q.before:public=[(b'\n'if i else b'')+p for i,p in enumerate(pieces)]
        assert b''.join(public)==b
        audio=q.private/'records/audio'
        for name in ['全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json']:
            v=(audio/name).read_text()
            assert not any(term in v for term in '神灯计划 那年花开 蓝翔 陆乘风 季思退 姜野 晚到的约瑟 石出由 767321'.split()),name
        assert not any(re.search('技校|技术工人|技工学|职业教|职业学|工读学',r['标题'])for r in read(audio/'逐集视频.csv'))
    b=b''.join(public)
    assert sha(b)==H and len(b)==27333
    t=b.decode();l=['']+t.splitlines()
    assert len(strip(t))==9069 and len(norm(t))==8012 and len(l)==234
    assert not re.search('[*□�]',t) and '高调'in l[209] and '姜校长'in l[213]
    assert '姜野'in l[231] and '技校'in l[233]
    assert [(j,v.count('“')-v.count('”'))for j,v in enumerate(l)if v.count('“')!=v.count('”')]==[(101,1),(105,-1),(159,1),(163,-1),(175,1),(177,-1),(185,1),(187,-1),(219,1),(221,-1)]
    equal(segments(t),lines)
    for j,(r,z,v)in enumerate(zip(chapters,old[10:13],public,strict=True),1):
        assert r['原章序']==z['章序']and r['题目']==z['题目'] and r['来源']==z['来源']
        assert sha(v)==r['公开分章SHA256']
        y=v[1:]if j>1 else v
        assert sha(y)==r['旧分章SHA256']==z['SHA256']
        assert z['原段SHA256']==r['原段SHA256']and l[int(r['起行']):int(r['止行'])+1]==y.decode().splitlines()
    equal(comp(t,C,q.private),proj if q.private else proj[:4])
    assert pick(P,'2034')['已生成音频']=='是'
    assert '蓝翔技校厨师班'in(C/'text/2034/manuscript.txt').read_text()
    tie=(C/'text/S0359/manuscript.txt').read_text().splitlines()[226]
    assert all(u in tie for u in ['姜野','蓝翔技校','那年花开'])
    assert '532354787'in select(C/'chapters-005.csv','S0359')[3]['来源']
    assert all(not(int(r['本稿起'])<36246 and int(r['本稿止'])>28234)for r in select(C/'overlap-005.csv')if r['对照号']=='2496')
    if q.north:
        def source(tid,w):
            buf=subprocess.check_output(['git','-C',q.north,'show',NR+':content/beichao/'+tid+'.md'])
            assert sha(buf)==w
            return ['']+buf.decode().splitlines()
        n=source('767321','dfa6622296ec9f42c111aeff3c08e691c4ac4ad28f59435a4157a8af652a3957')
        prior=source('750398','d4267758354707288d64f66d81a89cf7a6e4d515d8e5ff9e2865fe3a4a772292')
        assert '水晶玻璃'in n[774]and '排版占位'in n[822]and '旧痛新伤'in n[906]
        assert 'tid=750398'in n[834]and '职业教育'in n[836]and n[826].startswith('晚到的约瑟 于')
        assert prior[10].startswith('晚到的约瑟 于')and norm(prior[12])[:46]==norm(t)[2038:2084]
        for i,r in zip([798,810,816],chapters,strict=True):
            assert sha(n[i].encode())==r['原段SHA256'] and n[i-2].startswith('晚到的约瑟 于 '+r['发文时间'])
            u=strip(n[i].replace('**',''))
            assert len(u)==int(r['北朝非空白字符'])
            for a in lines:
                if int(a['北朝行'])!=i:continue
                assert strip(l[int(a['选本行'])])==u[int(a['原帖去格式起字'])-1:int(a['原帖去格式止字'])]
        if q.threads:
            with gzip.open(q.threads,'rb')as f:
                doc=next(z for line in f if b'767321'in line and str((z:=json.loads(line))['tid'])=='767321')
            post=dict(zip([i for i,v in enumerate(n)if '于 'in v and '发表了：'in v],doc['posts'],strict=True))
            assert len(post)==316
            for i,r in zip([796,808,814],chapters,strict=True):
                assert str(post[i]['pid'])==r['PID'] and post[i]['post_time']==r['发文时间']
                assert not re.search(r'<img\b|\[attach',post[i]['content'],re.I)
            assert [post[h]['pid']for h in (820,826,904)]==[12348775,12348888,12376624]
    if q.threads:assert q.north
    print('蓝翔技校 三节9069字，117段，母号1033至1265行，项目11份对照。已核',*[k for k,v in vars(q).items()if v])
if __name__=='__main__':check()
