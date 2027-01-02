"""419 复验。私库或 -、公库、可选暂存分书目录。--all 要求私库与416基线。--wiki 和 --north 接受本地只读镜像。"""
import argparse,csv,hashlib,html,io,re,subprocess,unicodedata
from pathlib import Path
from urllib.parse import unquote,urlsplit
BASE='d12030d60b94912840ef2a492afb5c9d43d6e154'
NR='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
K='2576';CHILD='2576-02';AUTHOR='幸运的特别白'
PART='瀛洲号事件（拟结局，编者拟题）'
NAME='澳宋密史之尘封档案·'+PART
H='e915a7f7dbf2d4bc8ecaf4eddcbd0f2ee31ef30c7eec7ecc6212817b968888c1'
M='24283e033ee2b7d6d6c85c3e0ef3a3eb4871191d61602f2a8f2b570f0d3e133c'
F='2850dfdea65f266e5def78221d6e2cf2325569e4bcfd77210cdb9f824b4ef976'
W='23929ef1732a7962c707f153bc3646a784ab503d568aa0f52d08f0c249dcc9b4'
R='d84e1011c87e55326cb78d65e3af9deb538cd144ece3a9684f6cd63265b50de8'
A='17fd8bd6098f9b04e5a18d88ad76ac9bc3f95380d148521e86cb13073f11095a'
KEYS=[AUTHOR,'特别白','澳宋密史','澳宋秘史','尘封档案','特别处置大队','特别处置总队','瀛洲号','瀛洲','4846763177','我也来写一段','军费募捐','秘密档案','黄海北部','王林转任','乞活歌','南明黄昏','芳草地的故事','秋赋案','秋粮案','奏销案','真红骑士','522458']
ROOT=Path(__file__).resolve().parent
def sha(b):
    return hashlib.sha256(b if isinstance(b,bytes) else b.encode()).hexdigest()

def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))

def select(p,k):
    return [r for r in read(p) if r['编号']==k]

def length(b):
    return len(''.join(b.decode().split()))

def project_receipts(v):
    folder=v/'records/audio'
    for name in ('全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json'):
        data=(folder/name).read_bytes()
        assert not any(t in data.decode('utf-8-sig')for t in KEYS)
        yield [name,sha(data),0]

def norm(s):
    return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',html.unescape(s)).casefold())

def full_project(v,b):
    root=v/'library/临高启明同人底稿总集'
    rows=read(root/'底稿索引.csv')
    t=norm(b.decode())
    # 15字内必有一段按原库8字步长对齐的完整8字，命中后再查连续15字。
    short={t[i:i+8]for i in range(len(t)-7)}
    long={t[i:i+15]for i in range(len(t)-14)}
    counts={};same=[]
    for r in rows:
        if not r['文件']:continue
        raw=(root/r['文件']).read_bytes()
        assert sha(raw)==r['SHA256']
        y=norm(raw.decode('utf-8-sig'))
        k=r['卷号']
        counts[k]=counts.get(k,0)+1
        if any(y[i:i+8]in short for i in range(0,len(y)-7,8)):
            if any(y[i:i+15]in long for i in range(len(y)-14)):
                same.append((k,r['原序'],sha(raw),*longest(t,y)))
    assert same==[(K,'1',F,0,1531,403)],same
    assert len(rows)==3555 and sum(counts.values())==3523
    assert [counts[x] for x in ['1010','2025','2565','2753','2844']]==[495,141,1,1,1]

def longest(s,y):
    # 二分寻找最长连续匹配，返回归一字符偏移，不输出正文。
    def match(m):
        if not m:return 0,0
        pos={}
        for i in range(len(s)-m+1):pos.setdefault(s[i:i+m],i)
        for j in range(len(y)-m+1):
            at=pos.get(y[j:j+m])
            if at is not None:return at,j
        return None
    top=min(len(s),len(y),16)
    if top==0:return 0,0,0
    lo=0
    while match(top):
        lo=top;top*=2
    while lo+1<top:
        mid=(lo+top)//2
        if match(mid):lo=mid
        else:top=mid
    a,b=match(lo)
    return a,b,lo

def corpus(v,p,b):
    import runpy
    c=p/'sources/cloud'
    lib=runpy.run_path(str(c/'check-corpus-389.py'))
    def table(name):
        buf=subprocess.check_output(['git','-C',p,'show',BASE+':sources/cloud/'+name+'.csv'])
        return list(csv.DictReader(io.StringIO(buf.decode('utf-8-sig'))))
    ref=[(r['编号'],r['存本SHA256'])for r in table('catalog')if r['存本SHA256']]
    chapters=[r for r in table('chapters')if r['编号']=='S0631']
    assert len(ref)==1614 and len(chapters)==3
    t=norm(b.decode());small={t[i:i+8]for i in range(len(t)-7)};big={t[i:i+15]for i in range(len(t)-14)}
    n=0;hits=[]
    for key,i,h,method,data in lib['entries'](v,c,ref,chapters):
        y=norm(data.decode('utf-8-sig'));n+=1
        if any(y[i:i+8]in small for i in range(0,len(y)-7,8)):
            if any(y[i:i+15]in big for i in range(len(y)-14)):hits.append((key,*longest(t,y)))
    assert n==1617 and not hits,hits


def compare(p,v,b):
    c=p/'sources/cloud';s=norm(b.decode())
    for k in ['2247','2680','S0888','2029-02']:
        r,=select(c/'text/index.csv',k)
        data=(c/'text'/k/'manuscript.txt').read_bytes()
        assert sha(data)==r['选本SHA256']
        yield [CHILD,k,r['作品'],r['署名'],sha(data),*longest(s,norm(data.decode()))]
    if not v:return
    for k,t in [(K,'083'),('2350','188')]:
        r,=select(c/'catalog.csv',k)
        data=(v/'cloud'/t/k/'02 整理正文.txt').read_bytes()
        assert sha(data)==r['存本SHA256']
        yield [CHILD,k,r['作品'],r['署名'],sha(data),*longest(s,norm(data.decode()))]

def target(c):
    ref,ann=select(c/'annex-083.csv',K)
    assert ref['SHA256']==R and ref['分件名']=='拟结局说明' and ref['来源'].endswith('#L94-L94')
    assert ann['SHA256']==H and ann['分件名']=='拟结局' and ann['来源'].endswith('#L98-L104')
    wit,=select(c/'witnesses-083.csv',K)
    assert wit['SHA256']==W and wit['版本']=='旧页原档'
    return ann['来源']

def positions(c,b):
    src=target(c).split('#')[0];l=b.decode().splitlines()
    for j,note in [(1,'出发、十四日失联、十六日发现、十七日派船、十九日发现救生艇。只述四人幸存，不补其他人数'),(3,'四人中三人随后死亡，末无句号保持原排'),(5,'总队撤编及王林转任，保留与前后段不同的组织层级'),(7,'次年春节火灾，档案毁损。保留密级原字与限定范围')]:
        text=l[j-1]
        yield [CHILD,97+j,50+j,j,len(text),sha(text),note,src+f'#L{97+j}']

def witness(raw,b):
    assert sha(raw)==W
    a=['']+raw.decode().splitlines()
    assert len(a)==122 and AUTHOR in a[10] and 'tieba.baidu.com/p/4846763177' in a[11]
    assert '未完结' in a[26]and '2016-11-02'in a[19]and '2016-11-03'in a[20]
    assert '特别处置总队' in a[51]and '特别处置大队'in a[53]
    assert sha(a[94].strip(chr(39))+'\n')==R and '结局'in a[94]
    assert ('\n'.join(a[98:105])+'\n').encode()==b and a[106]=='</div>'
    assert norm(raw.decode()).index(norm(b.decode()))==1846

def duplicate(c,v=None):
    # 只对既有文本做哈希与同文判断，不提取或复原任何音乐材料。
    for j,ch,h,nh in [(5,2,1011,'1bcd6ecdd860ef3eb9cc6e51f40a28dfbd5b9bbe513e54f9ff49cc439a67e5f9'),(6,3,2213,'5e1ac9e7843efe7dba2d197c26ba19f1d1f55bac90851d19510c1f8ccc4467d6')]:
        ann,=[e for e in select(c/'annex-023.csv','2233')if e['顺序']==str(j)]
        cur,=[e for e in select(c/'chapters-046.csv','2390-01')if e['顺序']==str(ch)]
        b=(c/'text/2390-01/chapters'/f'{ch:03d}.txt').read_bytes()
        assert cur['SHA256']==sha(b)
        z=norm(b.decode())
        assert len(z)==h and sha(z)==nh
        if v:
            other=(v/'cloud/023/2233/附录'/f'{j:03d}.txt').read_bytes()
            assert sha(other)==ann['SHA256'] and norm(other.decode())==z
        yield ['2233',j+3,j,ann['SHA256'],ann['来源'],'2390-01',ch,sha(b),cur['来源'],h,nh,'两件归一各自全同，保留两侧原档，仅按2390-01选读']

def proof(kind,lines):
    return [list(r.values())for r in read(ROOT/f'wreck-{kind}-419.csv')]==[list(map(str,r))for r in lines]

def verify(v,p,stage=None,full=False,wiki=None,t=None):
    if not __debug__:raise SystemExit('请启用断言')
    c=p/'sources/cloud';dest=target(c)
    if stage:
        b=(stage/'02 整理正文.txt').read_bytes()
        folder=stage/'分章';row,=read(stage/'目录.csv')
        data=select(stage/'来源与校记.csv',CHILD);assert len(data)==1
    else:
        parent=c/'text'/CHILD
        b=(parent/'manuscript.txt').read_bytes()
        folder=parent/'chapters';row,=select(c/'chapters-419.csv',CHILD)
        data=select(c/'catalog.csv',CHILD)+select(c/'ready.csv',CHILD);assert len(data)==2
        now,=select(p/'production/list.csv',CHILD)
        assert now['作品']==NAME and now['版本指纹'] in (H[:12],H)
        page,=select(c/'text/index.csv',CHILD)
        assert page['选本SHA256']==H and page['来源']==dest
        x,=select(c/'editions-419.csv',CHILD)
        assert x['整理SHA256']==H and x['归一SHA256']==sha(norm(b.decode()))
    assert [r.name for r in folder.glob('*.txt')]==['001.txt']
    assert (folder/'001.txt').read_bytes()==b and sha(b)==H and len(b)==1330
    s=b.decode();l=['']+s.splitlines();z=norm(s)
    assert length(b)==441 and len(z)==403 and sha(z)=='8e08efbb09aba575f762d3d716273d6c154712f8ebef266527b26e3a4e48ee2a'
    assert len(l)==8 and b.endswith(b'\n') and l[1].startswith('圣历二十一年冬')
    assert all(bool(x)==bool(i%2)and x.count('‘')==x.count('’')for i,x in enumerate(l))
    assert l[3].endswith('并发症') and l[7].startswith('圣历二十二年春节')and not re.search('[＊*□�]|未完|待续|引唱|图片',s)
    assert list(row.values())==[CHILD,'1',PART,'1','7','441',H,dest]
    assert all([r['作品'],r['署名'],r['存本SHA256'],r['分类'],r['来源']]==[NAME,AUTHOR,H,'A',dest]for r in data)
    for j,col,x in [(1,22,'特别处置大队'),(1,58,'瀛洲'),(1,150,'四名'),(3,16,'其他三名'),(5,37,'特别处置总队'),(5,74,'撤编'),(5,107,'王林'),(7,43,'秘密档案'),(7,53,'特别处置大队'),(7,64,'密二级')]:
        assert l[j][col-1:].startswith(x)
    for label,h in [('lines','cbad6ab80b87752a17213d274dc8ce046b347443c91c5a13f979ed40f5f403b1'),('crosscheck','bf1f2c44aff53be1f19561cb76b74b47491240fc219ccea43a2e9c0283695890'),('compare','a15b4a11047620740af0b2922fb0fb612ed2be62852f098942c62428ab1d8a70'),('receipts','b5b5abed455dc8cdc1a62cac04aa4e4a6fcab41c2b124b6019fd2793977f141d')]:
        assert sha((ROOT/f'wreck-{label}-419.csv').read_bytes())==h,label
    pairs=read(ROOT/'wreck-compare-419.csv')
    assert [list(q.values())for q in pairs[:4]]==[list(map(str,r))for r in compare(p,None,b)]
    assert proof('lines',positions(c,b)) and proof('crosscheck',duplicate(c))
    if wiki:
        path=unquote(urlsplit(dest).path).split('/blob/')[1];ref,file=path.split('/',1)
        assert re.fullmatch('[0-9a-f]{40}',ref)
        witness(subprocess.check_output(['git','-C',wiki,'show',ref+':'+file]),b)
    if t:
        path='content/beichao/522458.md'
        checks=subprocess.check_output(['git','-C',t,'grep','-l','-E','秋赋案|髡匪版江南奏销案',NR,'--','content/beichao/*.md']).decode().splitlines()
        assert checks==[NR+':'+path]
        n=['']+subprocess.check_output(['git','-C',t,'show',checks[0]]).decode().splitlines()
        assert [j for j,x in enumerate(n) if re.search('秋赋案|髡匪版江南奏销案',x)]==[4,2558]
        assert '接下来进入秋赋案' in n[2558]
    if str(v)!='-':
        old=v/'cloud/083/2576'
        main=(old/'00 存本.txt').read_bytes();notice=(old/'附录/001.txt').read_bytes()
        assert sha(main)==A and sha(notice)==R
        assert (old/'附录/002.txt').read_bytes()==b and sha((old/'02 整理正文.txt').read_bytes())==M
        witness((old/'对照/旧页原档.txt').read_bytes(),b)
        root=v/'library';h=(root/'临高启明同人底稿总集/历史底稿/25xx/2576 澳宋密史之尘封档案.txt').read_bytes()
        assert sha(h)==F and b''.join(h.splitlines(True)[50:])==b
        assert main+b'\n'+notice+b'\n'+b==h
        suffix='未完或缺文/2576 澳宋密史之尘封档案'
        hist=root/'临高启明同人底稿编校'/suffix
        upd=root/'临高启明同人底稿续校'/suffix
        assert (hist/'02 正文.txt').read_bytes()==h
        assert (upd/'02 正文.txt').read_bytes()==main and (upd/'03 附录.txt').read_bytes()==notice
        assert (upd/'07 另版选篇.txt').read_bytes()==b
        assert proof('compare',compare(p,v,b))and proof('receipts',project_receipts(v))
        assert proof('crosscheck',duplicate(c,v))
    if full:
        assert str(v)!='-'
        tab=subprocess.check_output(['git','-C',p,'show',BASE+':production/list.csv'])
        records={q['编号']:q for q in csv.DictReader(io.StringIO(tab.decode('utf-8-sig')))}
        assert CHILD not in records and len(records)==2190
        assert records[K]['可开始制作']=='否' and records[K]['版本指纹']==M[:12]
        keys={'2247','2680','2350','2576','S0888','2029-02'}
        assert all(records[k]['已生成音频']=='未见' for k in keys)
        assert not any(H.startswith(r['版本指纹'])for r in records.values() if len(r['版本指纹'])>=12)
        assert {k for k,r in records.items()if re.search('澳宋密史|澳宋秘史|尘封档案|特别处置|瀛洲号|秘密档案|长崎海战|之男儿|鲁钝|拟结局',r['作品'])}==keys
        assert '2233附录五六不另排' in records['2390-01']['底稿范围']
        full_project(v,b);corpus(v,p,b)
    print(CHILD,'441字四段，单列拟结局。','083、总集、编校、续校、七表和2233两题核合。'if str(v)!='-'else'公开核验。','原书库核合。'if wiki else'','北朝预告定位核合。'if t else'','总集3523件、416基线1617组复验。'if full else'')
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('private',type=Path);a.add_argument('public',type=Path)
    a.add_argument('stage',type=Path,nargs='?');a.add_argument('--all',action='store_true')
    a.add_argument('--wiki',type=Path);a.add_argument('--north',type=Path)
    arg=a.parse_args();verify(arg.private,arg.public,arg.stage,arg.all,arg.wiki,arg.north)
