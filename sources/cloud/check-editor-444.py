"""444复验。私库或 -、公库、可选暂存分书目录。--all 需私库与441历史。--wiki、--north 分别使用原书库、北朝本地镜像。"""
import argparse,csv,hashlib,html,io,re,subprocess,unicodedata
from pathlib import Path
from urllib.parse import unquote,urlsplit
BASE='4f8a75f347d01a30c3c3fed28d17d0a7892f8a67'
K='2113';AUTHOR='深海鱼类';NAME='临高时报的土著写手'
H='46893736f66b559b77e0f265915ccdcc976f074fed63e7b607d79c85fc6f4e59'
F='82088b54c2be744245add99cad0d296af41fd41ca19b60274b766e7e9ea7dc45'
KEYS=['深海鱼类','土著写手','香港堡垒','上海堡垒','蒋男','兰萍','33756','临高时报']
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
    assert same==[(K,'1',F,0,0,3427)],same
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
    assert len(ref)==1619 and len(chapters)==3
    t=norm(b.decode());small={t[i:i+8]for i in range(len(t)-7)};big={t[i:i+15]for i in range(len(t)-14)}
    n=0;hits=[]
    for key,i,h,method,data in lib['entries'](v,c,ref,chapters):
        y=norm(data.decode('utf-8-sig'));n+=1
        if any(y[i:i+8]in small for i in range(0,len(y)-7,8)):
            if any(y[i:i+15]in big for i in range(len(y)-14)):hits.append((key,*longest(t,y)))
    assert n==1622 and hits==[(K,0,0,3427)],hits


def project_receipts(v):
    folder=v/'records/audio'
    for name in ('全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json'):
        data=(folder/name).read_bytes()
        assert not [t for t in KEYS if t in data.decode('utf-8-sig')],name
        matches=[(key,r)for r in read(folder/name) for key,t in r.items() if K in str(t)] if name.endswith('.csv')else[]
        fields=sorted(key for key,_ in matches)
        if name=='逐集视频.csv':
            assert fields==['CID','SHA256','SHA256']
            assert [(r['卷号'],r['分P'])for key,r in matches if key=='CID']==[('2001','7')]
            note='编号仅在两项SHA256及2001分P7的CID内偶合'
        elif name=='底稿对照.csv':
            assert sorted(fields)==sorted(['SHA256']*3+['阅读地址'])
            assert [(r['卷号'],r['原序'])for key,r in matches if key=='阅读地址']==[('2003','46')]
            note='编号仅在三项SHA256及2003原序46的阅读地址内偶合'
        else:
            assert not matches and K not in data.decode('utf-8-sig')
            note='署名、帖号、题名、人物和笔名谐音均无命中'
        yield [name,sha(data),0,len(matches),note]
def compare(p,v,b):
    c=p/'sources/cloud';s=norm(b.decode())
    for k in ['2509','S0764','N0005','S0775','N0057']:
        r,=select(c/'text/index.csv',k)
        data=(c/'text'/k/'manuscript.txt').read_bytes()
        assert sha(data)==r['选本SHA256']
        yield [K,k,r['作品'],r['署名'],sha(data),*longest(s,norm(data.decode()))]
    if v:
        for k in ('2868','2133'):
            r,=select(c/'catalog.csv',k)
            if k=='2868':
                data=(v/'cloud/048/2868/02 整理正文.txt').read_bytes()
            else:
                path,=(v/'library').glob('临高启明同人底稿续校/*/2133 */02 正文.txt')
                data=path.read_bytes()
                line=data.decode().splitlines()[176]
                assert '许平'in line and '兰萍'in line and r['署名']==AUTHOR
            assert sha(data)==r['存本SHA256']
            yield [K,k,r['作品'],r['署名'],sha(data),*longest(s,norm(data.decode()))]
def target(c):
    r,=select(c/'witnesses-041.csv',K)
    return r['来源'].split('#')[0]+'#L29-L111'
def wikirow(i):
    return i+28 if i==1 else (31 if i==3 else i+30)
def positions(c,b,w=None):
    l=b.decode().splitlines();url=target(c).split('#')[0]
    for i in range(1,82,2):
        first=wikirow(i);end=33 if i==3 else first
        u=l[i-1]
        z=url+f'#L{first}'+(f'-L{end}'if end!=first else '')
        frame='报社约稿'if i<=11 else('稿中稿'if i<=39 or i in (55,57,69,71,73)else'报社评稿')
        yield [K,1+(i>11),i,first,end,len(u),sha(u),frame,z]
QUOTES=[(29,1,24),(33,1,15),(35,1,46),(39,1,7),(41,1,63),(51,21,68),(55,1,24)]
def reconstruct(b):
    # 反转041的七组引号，然后在“之后”中间放回原空行。
    l=['']+b.decode().splitlines()
    assert l[3][0:3]=='目前丁'and '“现充”之后水力'in l[3]
    a,z=l[3].split('“现充”之后水力')
    l[3:4]=[a+'“现充”之','','后水力'+z]
    for j,left,right in QUOTES:
        t=list(l[j]);assert t[left-1]=='“'and t[right-1]=='”'
        t[left-1]='"'if j==29 else '”';t[right-1]='“';l[j]=''.join(t)
    buf=('\n'.join(l[1:])+'\n').encode()
    assert sha(buf)==F
    return buf
def oldchanges(b):
    raw=reconstruct(b);l=raw.decode().splitlines(keepends=True);edits=[]
    for j,left,right in QUOTES:
        before=sha(''.join(l));t=list(l[j-1]);old=t[left-1]+t[right-1]
        t[left-1]='“';t[right-1]='”';l[j-1]=''.join(t)
        yield [K,j+28,j,j-2,left,right,old,'“”','依原有问答及发言边界校正，同行其余引语不动',before,sha(''.join(l))]
    before=sha(''.join(l));assert l[3]=='\n'and l[2].endswith('之\n') and l[4].startswith('后')
    l[2:5]=[l[2].rstrip('\n')+l[4]]
    yield [K,'31、33','3、5',3,'','','之〈LF〉〈LF〉后','之后','“现充”之后为时间短语，合并跨段断词',before,sha(''.join(l))]
    assert ''.join(l).encode()==b
def proof(kind,lines):
    return [list(r.values())for r in read(ROOT/f'editor-{kind}-444.csv')]==[list(map(str,r))for r in lines]
def blob(repo,rev,file):
    return subprocess.check_output(['git','-C',repo,'show',rev+':'+file])
TRIAL=[(3,51,'倒了','到了','接这个时空，指抵达而非倒下'),
 (3,142,'一般','一半','写作中止，上文称仅有大纲'),
 (7,6,'不最','不是最','判断句，承接第9行的主要原因'),
 (11,93,'投身与','投身于','后接写手行列'),
 (19,10,'造假','造价','后接昂贵，形容制冷设备成本'),
 (31,18,'问到','问道','宝珠提出问句'),
 (35,158,'中地','中的','后接齿轮，位置作定语'),
 (53,21,'口僻','口癖','回指兰萍上一句的语气词'),
 (57,12,'组建','逐渐','修饰蔓延，下一句亦用逐渐'),
 (57,24,'连这','连着','与后半句再连着对举'),
 (57,35,'累成','垒成','指用沙包堆成的阵地'),
 (57,41,'两国的在','两国在','引出战争持续的时间，的与在叠用')]
TRIAL.extend([(17,64,'憎恨他','憎恨它','指上文炎热气候，同音，拟作泛物指代'),(59,14,'他们那这实力','他们这实力','那与这叠用，按口语停顿亦可作他们那实力，暂不定字')])
def trial(b):
    l=b.decode().splitlines(keepends=True);steps=[]
    for no,(j,col,a,z,why)in enumerate(sorted(TRIAL,key=lambda t:(t[0],-t[1])),1):
        t=l[j-1];i=col-1;assert t[i:i+len(a)]==a
        before=sha(''.join(l));l[j-1]=t[:i]+z+t[i+len(a):];after=sha(''.join(l))
        steps.append((j,i,a,z))
        yield [K,no,j,col,wikirow(j),a,z,why,before,after]
    for j,i,a,z in reversed(steps):
        t=l[j-1];assert t[i:i+len(z)]==z
        l[j-1]=t[:i]+a+t[i+len(z):]
    assert ''.join(l).encode()==b
def checkold(raw,f):
    assert sha(raw)=='1960781d0656ff72d3bab0d3dbbbfaabbf3d9b6134ffe05ffb83aed765572630'
    w=['']+raw.decode().splitlines()
    assert w[4]==AUTHOR and 'tid=33756'in w[10]and '未完结'in w[15]and '待转正'in w[15]
    assert 'WIKI编辑分卷'in w[25]and NAME in w[27] and w[43]=='===香港堡垒（一）==='
    assert [i for i in range(29,139)if re.sub(r'<[^>]*>','',w[i]).strip()]==list(range(29,112,2))
    assert ('\n\n'.join(w[i].strip('=')for i in range(29,112,2))+'\n').encode()==f
    assert '江南'in w[109]and '蒋男'in w[111]and not any(t in raw.decode()for t in ('上海堡垒','改编','戏仿','模仿','致敬'))
def verify(v,p,stage=None,full=False,wiki=None,north=None):
    if not __debug__:raise SystemExit('请启用断言')
    c=p/'sources/cloud';dest=target(c)
    if stage:
        b=(stage/'02 整理正文.txt').read_bytes()
        folder=stage/'分章';chapters=read(stage/'目录.csv')
        data=select(stage/'来源与校记.csv',K);assert len(data)==1
    else:
        parent=c/'text'/K
        b=(parent/'manuscript.txt').read_bytes()
        folder=parent/'chapters';chapters=select(c/'chapters-444.csv',K)
        data=select(c/'catalog.csv',K)+select(c/'ready.csv',K);assert len(data)==2
        now,=select(p/'production/list.csv',K)
        assert now['作品']==NAME and now['版本指纹'] in (H[:12],H)
        page,=select(c/'text/index.csv',K)
        assert page['选本SHA256']==H and page['来源']==dest
        x,=select(c/'editions-444.csv',K)
        assert x['整理SHA256']==H and x['基线SHA256']==F and x['归一SHA256']==sha(norm(b.decode()))
    assert all([r['作品'],r['署名'],r['存本SHA256'],r['分类'],r['来源']]==[NAME,AUTHOR,H,'A',dest]for r in data)
    assert sha(b)==H and len(b)==11241 and length(b)==3723
    s=b.decode();l=s.splitlines();z=norm(s)
    f=reconstruct(b);assert norm(f.decode())==z and length(f)==3723
    assert len(z)==3427 and sha(z)=='d3dd602c16bd33b0b5b79a4c240633055036d0e301a8439edc220db7d2822690'
    assert len(l)==81 and b.endswith('吧。\n'.encode())and l[12]=='香港堡垒（一）'
    assert all(bool(x)==bool(i%2)and x.count('“')==x.count('”')for i,x in enumerate(l,1))
    assert len(set(l[::2]))==41 and not re.search('[＊*□�]|待续|引唱|图片',s)
    assert '兰萍'in l[10]and '许平'in l[10]and '江南'in l[78] and '蒋男'in l[80]
    assert chapters==select(c/'chapters-041.csv',K)==select(ROOT/'chapters-444.csv',K)
    assert len(chapters)==2 and sorted(q.name for q in folder.glob('*.txt'))==['001.txt','002.txt']
    parts=[]
    for i,(r,(a,end))in enumerate(zip(chapters,[(29,41),(43,111)]),1):
        raw=(folder/f'{i:03}.txt').read_bytes();parts.append(raw)
        assert sha(raw)==r['SHA256']and length(raw)==int(r['非空白字符'])
        assert int(r['顺序'])==i and r['分件名']==['时报约稿','香港堡垒（一）与评稿'][i-1]
        assert r['来源']==dest.split('#')[0]+f'#L{a}-L{end}'
        assert raw==b''.join(b.splitlines(keepends=True)[int(r['起行'])-1:int(r['止行'])])
        assert raw.endswith(b'\n\n')==(i==1)
    assert b''.join(parts)==b
    for label,h in [('compare','d36388cbd645249791ce00da5d0d108cbb4d2b2af6881ac94dd3d8c15d9ac9e1'),('lines','db8e174fa9db872005fdeb4d5320fdaeaafd5e0db17990d7bbe9f83eae4430bf'),('original','3687cb961d2f6e820e7c68af6dc466a034e5d39452012e3d4f5548f0024b44e5'),('receipts','c71119e9befd139c1b4149a17b61b84b5844c4b2841067cc710cbd6af00cc377'),('trial','e1937adc60136e7a6187c5009daa6f048f6242f1f3d3194450e086c06520c8e1')]:
        assert sha((ROOT/f'editor-{label}-444.csv').read_bytes())==h,label
    pairs=read(ROOT/'editor-compare-444.csv')
    assert [list(q.values())for q in pairs[:5]]==[list(map(str,r))for r in compare(p,None,b)]
    assert proof('lines',positions(c,b))and proof('trial',trial(b))and proof('original',oldchanges(b))
    wh,=select(c/'witnesses-041.csv',K)
    assert [q['SHA256']for q in select(ROOT/'witnesses-444.csv',K)]==[H,F,wh['SHA256']]
    assert [int(q['原行'])for q in select(c/'edits-041.csv',K)]==[i for i,_,_ in QUOTES]
    refs={q['对照']:(int(q['归一命中并集']),int(q['最长连续']))for q in select(ROOT/'overlap-444.csv',K)}
    assert refs=={'L2113/2670':(3427,3427),'W'+NAME:(3422,2761),K:(3427,3427)}
    if wiki:
        path=unquote(urlsplit(dest).path).split('/blob/')[1];ref,file=path.split('/',1)
        assert ref=='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
        raw=blob(wiki,ref,file);checkold(raw,f)
        old=norm(raw.decode())
        for i,j,n in [(0,301,661),(666,992,2761)]:assert z[i:i+n]==old[j:j+n]
        assert z[661:666]=='香港堡垒一'
    if north:
        nr='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
        t=blob(north,nr,'content/beichao/652460.md').decode().splitlines()[1177]
        assert sha(t+'\n')=='8286ef16c6783ab3017cbbada45f389712e532967d34ec27b2a5efa530be44ec'
        assert NAME in t and AUTHOR in t and '土著编辑日常'in t and '2012/4/26'in t
    if str(v)!='-':
        d=v/'cloud/041'/K
        assert (d/'00 存本.txt').read_bytes()==f and (d/'02 整理正文.txt').read_bytes()==b
        assert [(d/'分章'/f'{i:03}.txt').read_bytes()for i in range(1,3)]==parts
        checkold((d/'对照/旧页.txt').read_bytes(),f)
        pool=v/'library'
        orig,=(pool/'临高启明同人底稿总集/历史底稿/21xx').glob('2113 *.txt')
        col=list(pool.glob('临高启明同人底稿*校/*/2113 */02 正文.txt'))
        assert len(col)==2 and all(x.read_bytes()==f for x in [*col,orig])
        assert proof('compare',compare(p,v,b))and proof('receipts',project_receipts(v))
    if full:
        assert str(v)!='-'
        tab=blob(p,BASE,'production/list.csv')
        records={q['编号']:q for q in csv.DictReader(io.StringIO(tab.decode('utf-8-sig')))}
        assert len(records)==2195 and records[K]['版本指纹']==H[:12]
        assert records[K]['可开始制作']=='否' and records[K]['已生成音频']=='未见'
        assert [k for k,r in records.items()if len(r['版本指纹'])>=12 and H.startswith(r['版本指纹'])]==[K]
        assert {k for k,r in records.items()if re.search('土著写手|香港堡垒|上海堡垒|兰萍|蒋男|临高时报',r['作品'])}=={K,'2868','S0764','N0005','S0767','S0775','S0794','N0056','N0057','N0061','N0075'}
        full_project(v,b);corpus(v,p,b)
    print(K,'两件3723字，七行校引与合行还原，十四处试读逆验。','041、总集、编校、续校、七表及七稿核合。'if str(v)!='-'else'公开核验。','旧页核合。'if wiki else'','北朝题录核合。'if north else'','总集3523件、441基线1622组复验。'if full else'')
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('private',type=Path);a.add_argument('public',type=Path)
    a.add_argument('stage',type=Path,nargs='?');a.add_argument('--all',action='store_true')
    a.add_argument('--wiki',type=Path);a.add_argument('--north',type=Path)
    arg=a.parse_args();verify(arg.private,arg.public,arg.stage,arg.all,arg.wiki,arg.north)
