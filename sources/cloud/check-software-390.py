"""S0421-01 复核。python3 check-software-390.py 私存根或- 补遗根 [暂存分书目录] [--all]"""
import argparse,csv,hashlib,html,io,re,subprocess,unicodedata
from pathlib import Path
BASE='0792ccaa5426dcbab0eeb9684fa9af5bdeb57e02'
K='S0421';CHILD='S0421-01';AUTHOR='部分女髡'
SHORT='澳宋假新闻 · 学习软件';NAME=SHORT.replace(' ','')
URL='https://lgqmonline.top/thread-11341-1-1.html#pid'
PID='532445778';TARGET=URL+PID
H='73cd7aec33a18520d38e0f7f430602e1d61d5d4d4b39b412027ea5371de87279'
O='4c9b6b14033453fd31e5e9fee54669b14da295ffd36456092748b8d6df3a8435'
M='d184d6ada88de9ece1d77c22ba7a402f09b39423eceb2383ac75f268d3227542'
ROOT=Path(__file__).resolve().parent
KEYS=('部分女髡','芳草地艺专','澳宋假新闻','学习软件','三亚矿石场','南海工房','明月山庄物语','钟小英',PID,'532445471')
POSTS=['532445778','532445795','532452641','532445471','532445478','532445489','532445492']
FLAGS=['全收，含栏题、标题和记者署述','节选，不并入','机台说明，不并入','五项外链目录，不并入','更新说明','创作经验','设想']
POINTS=[
 (1,'澳宋假新闻','原栏目及冒号照存'),
 (3,'农牧与城镇规划学习软件','原发长标题，含三组书名号'),
 (5,'（本报讯）','记者到达发售现场'),
 (7,'总策划钟小英','介绍与试用邀请，钟小英为文中人物'),
 (9,'64位学习机','设备和试用准备'),
 (11,'各自不同的剧情主线','与题内三种名称次序相同'),
 (13,'操作失误','试用受挫，意外体验系统其他功能'),
 (15,'钟利时博士','采访硬件开发者，非作者署名'),
 (17,'种地哩','现场感言收束，与前文排队人群照应'),
 (18,'','原分件末空行，连同前行换行构成两个LF')]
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
    counts={}
    for r in rows:
        if not r['文件']:continue
        raw=(root/r['文件']).read_bytes()
        assert sha(raw)==r['SHA256']
        y=norm(raw.decode('utf-8-sig'))
        k=r['卷号']
        counts[k]=counts.get(k,0)+1
        if any(y[i:i+8]in short for i in range(0,len(y)-7,8)):
            assert not any(y[i:i+15]in long for i in range(len(y)-14)),(k,r['原序'])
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
def proof(kind,records):
    table=read(ROOT/('software-'+kind+'-390.csv'))
    assert [list(map(str,r)) for r in records]==[list(row.values()) for row in table],kind

def lines(b):
    a=b.decode().splitlines()
    for i,s,msg in POINTS:
        line=a[i-1]
        assert (line.count(s)==1 if s else not line)
        yield [CHILD,PID,i if i<18 else '',i,len(line),line.index(s)+1 if s else '',len(s),sha(line),msg,TARGET]

def posts(p):
    c=p/'sources/cloud'
    a=select(p/'sources/collection-13-parts.csv',K)
    b=select(c/'chapters-038.csv',K)+select(c/'annex-038.csv',K)
    w=select(c/'witnesses-038.csv',K)
    assert len(a)==len(b)==len(w)==7
    for i,(x,y,z) in enumerate(zip(a,b,w)):
        pid=POSTS[i];src=URL+pid
        assert x['发文号或旧稿定位']==pid and x['分件署名']==AUTHOR
        assert src==x['阅读地址']==y['来源']==z['来源']
        assert x['分件 SHA-256']==z['SHA256'] and z['版本']==f'官坛{pid}-{i+1}'
        assert x['分件名']==y['分件名'] and x['顺序']==y['顺序']
        assert x['非空白字符']==y['非空白字符']==z['非空白字符']
        if i==0:
            assert (x['日期'],x['楼层或旧稿行'],x['分件名'],x['分件 SHA-256'])==('2022-4-15 00:12:40','9',SHORT,O)
            assert (y['起行'],y['止行'],y['SHA256'])==('1','18',H)
        yield [K,pid,x['分件署名'],x['日期'],x['楼层或旧稿行'],x['分区'],x['顺序'],x['分件名'],x['非空白字符'],z['SHA256'],y['SHA256'],FLAGS[i],src]

def matches(p,v,b):
    c=p/'sources/cloud';cat={r['编号']:r for r in read(c/'catalog.csv')}
    for i in ['2400','N0096','S0872','S0882']+(['N0034','N0047','S0191','2571'] if v else []):
        if i=='S0191':f=v/'library/临高启明同人官坛十三辑/分书/S0191 太白天文台/02 校读正文.txt'
        elif i in ('N0034','N0047','2571'):f=v/'cloud'/('100' if i=='2571' else '024')/i/'02 整理正文.txt'
        else:f=c/'text'/i/'manuscript.txt'
        other=f.read_bytes()
        assert cat[i]['存本SHA256']==sha(other),i
        x,y,n=longest(norm(b.decode()),norm(other.decode()))
        assert n<15
        yield [CHILD,i,cat[i]['作品'],cat[i]['署名'],sha(other),x,y,n]
def private_check(v,p,b,links,full):
    lib=v/'library/临高启明同人官坛十三辑'
    src=lib/'分书/S0421 芳草地艺专系列短篇'
    root=v/'cloud/038/S0421'
    mother=(root/'02 整理正文.txt').read_bytes()
    assert sha(mother)==M and mother==(root/'00 存本.txt').read_bytes()==(src/'02 校读正文.txt').read_bytes()
    assert b==b''.join(mother.splitlines(keepends=True)[:18])
    pages,=[r for r in read(lib/'分页核验.csv')if r['原编号']==K]
    assert [pages[k]for k in ('帖子号','页码','可见发文数','核对选入的作者楼')]==['11341','1','15','7']
    selected=select(lib/'分件行号.csv',K)
    assert select(lib/'分件及出处.csv',K)==select(p/'sources/collection-13-parts.csv',K)
    chunks=[]
    for i,(row,a) in enumerate(zip(posts(p),selected,strict=True)):
        before=(lib/a['相对路径']).read_bytes()
        assert a['发文号或章节号']==row[1] and sha(before)==row[9]==a['分件 SHA-256']
        assert before==(root/'对照'/f'官坛{row[1]}-{i+1}.txt').read_bytes()
        assert a['来源页图片标签数']=='0'
        now=(root/('分章'if i<3 else'附录')/f'{int(row[6]):03}.txt').read_bytes()
        assert sha(now)==row[10] and now==before+(b'\n' if i in (0,1)else b'')
        if i<3:chunks.append(now)
        if i==0:
            assert a['连续稿起行']=='1'and a['连续稿末行']=='17' and b==now
            assert a['提取底本 SHA-256']=='a0f53862946ba033859904cba2020a9f4bdb5234566f3270d6b80e390a1a1105'
        elif i==1:assert '（节选）' in before.decode().splitlines()[2]
        elif i==2:assert '电子游戏机台'in before.decode().splitlines()[0]
        elif i==3:assert [r['核查项']for r in links]==before.decode().splitlines()[2::2]
    assert b''.join(chunks)==mother
    proof('receipts',project_receipts(v))
    proof('compare',matches(p,v,b))
    old=subprocess.check_output(['git','-C',str(p),'show',BASE+':production/list.csv'])
    proj={r['编号']:r for r in csv.DictReader(io.StringIO(old.decode('utf-8-sig')))}
    assert CHILD not in proj and proj[K]['版本指纹']==M[:12]
    assert all(proj[K][key]=='未见'for key in ['已生成音频','已制成视频','已上传B站'])
    assert all(proj[k]['已生成音频']=='是'for k in ('2400','N0096'))
    assert {k for k,x in proj.items()if any(q in x['作品']for q in KEYS)}=={'2400','N0034',K}
    assert all(not H.startswith(r['版本指纹'])for r in proj.values() if len(r['版本指纹'])>=12)
    if full:full_project(v,b)

def verify(v,p,stage,full):
    if not __debug__:raise SystemExit('请启用断言')
    c=p/'sources/cloud'
    if stage:
        b=(stage/'02 整理正文.txt').read_bytes();folder=stage/'分章'
        directory,=read(stage/'目录.csv');metadata=select(stage/'来源与校记.csv',CHILD)
        assert len(metadata)==1
    else:
        d=c/'text'/CHILD;b=(d/'manuscript.txt').read_bytes();folder=d/'chapters'
        directory,=select(c/'chapters-390.csv',CHILD)
        metadata=select(c/'catalog.csv',CHILD)+select(c/'ready.csv',CHILD)
        assert len(metadata)==2
        now,=select(p/'production/list.csv',CHILD)
        assert now['作品']==NAME and now['版本指纹']==H[:12]
        page,=select(c/'text/index.csv',CHILD)
        assert page['选本SHA256']==H and page['来源']==TARGET
    assert [r.name for r in folder.glob('*.txt')]==['001.txt']
    assert (folder/'001.txt').read_bytes()==b and len(b)==2671 and sha(b)==H
    assert b.endswith(b'\n\n') and sha(b[:-1])==O
    s=b.decode();aa=s.splitlines()
    assert length(b)==887 and len(norm(s))==817 and len(aa)==18 and len(set(aa[::2]))==9 and not any(aa[1::2])
    assert s.count('“')==s.count('”')==1 and aa[-2].endswith('！”')
    assert s.count('《')==s.count('》')==6 and re.findall('《(.*?)》',aa[2])==re.findall('《(.*?)》',aa[10])
    assert not re.search('[*□�]|待续|未完|节选|唱|插图|图示|附图',s)
    assert all([r['作品'],r['署名'],r['存本SHA256'],r['分类'],r['来源']]==[NAME,AUTHOR,H,'A',TARGET]for r in metadata)
    assert list(directory.values())==[CHILD,'1',SHORT,'1','18','887',H,TARGET]
    links=select(p/'sources/collection-13-links.csv',K)
    assert len(links)==len({r['对照出处']for r in links})==5
    assert all(r['原帖']==URL+'532445471' and r['核查项'].startswith(str(i)+'.') and '学习软件'not in r['核查项']for i,r in enumerate(links,1))
    proof('lines',lines(b));proof('posts',posts(p))
    pairs=read(ROOT/'software-compare-390.csv')
    assert len(pairs)==8 and [list(r.values())for r in pairs[:4]]==[list(map(str,r))for r in matches(p,None,b)]
    assert max(int(r['最长连续字数'])for r in pairs)==5
    assert sha((ROOT/'software-compare-390.csv').read_bytes())=='d1f0b11a2ed1e4880108465344ae1edd46b3543c86af3fedd6dabd1ca92a70e4'
    assert sha((ROOT/'software-receipts-390.csv').read_bytes())=='5403b560712c8af5ba5d7ee88402691aa8faadd51171dfbf46ab32b50d3b5132'
    if str(v)!='-':private_check(v,p,b,links,full)
    elif full:raise ValueError('--all 需提供私存根')
    print(CHILD,'一件887字，十三辑17行、038卷18行，选本原指纹核合。','七件原档和项目记录已核。'if str(v)!='-'else'公开核验。','总集3523件已核。'if full else'')
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('private',type=Path)
    a.add_argument('public',type=Path)
    a.add_argument('stage',type=Path,nargs='?')
    a.add_argument('--all',action='store_true')
    args=a.parse_args()
    verify(args.private,args.public,args.stage,args.all)
