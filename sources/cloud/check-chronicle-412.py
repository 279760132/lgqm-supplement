"""第412批。传入私存根或 -、公库根、可选暂存分书目录。--wiki 指向原书库，--all 核项目总集和在库选本。"""
import argparse,csv,hashlib,html,io,re,subprocess,unicodedata
from pathlib import Path
from urllib.parse import unquote,urlsplit
BASE='1ca314483491ac47eb913fb5327160e6373c551d'
K='2570';CHILD='2570-03';AUTHOR='阿胡拉-玛兹达'
NAME='明史•伪髡列传•文得四'
H='81b8b8cd69deb489fe05ba2c2342a3b755e65275b3d75bb1e99a4714c8622a51'
M='836f8dac379c9c315ce2ef781bd194991efee51e5f56d0855ce326c8da92facb'
O='6fe23ccd8e8e5c83b96b09157d7e67c4b45f14f6479b84915d26241348e5c959'
W='93049bc1410fd12335a4aa0b83771637c1717643435dc188f9fd405e8bd57416'
F='65d4922eb43d03b550c2df3fa68370391542361d29d0280c3f207721c39f7856'
KEYS=[AUTHOR,'阿胡拉','玛兹达','伪髡列传','文得四','澳宋史','5552454160','本纪第一','文天祥','明史','贩澳货','四世祖宋祥兴']
ROOT=Path(__file__).resolve().parent
POINTS=[
(90,41,1,0,1,AUTHOR,'引文外署，与主文happy、旧51另署monkey3er分开'),
(92,43,3,1,1,NAME,'保持两处原题圆点U+2022'),
(94,45,5,3,1,'文得四','传主姓名照存，非作者名'),
(94,45,5,3,20,'文天祥','自述渊源，不据实际世系更改'),
(94,45,5,3,45,'贩澳货','经商至临高'),
(94,45,5,3,82,'吴明晋','先与县令交游，后任巡检下吏'),
(94,45,5,3,103,'消负税钱','旧页、附录与总集同字，疑字照存，无异本可改'),
(94,45,5,3,115,'遂入海为盗','追拘在前，入海在后'),
(94,45,5,3,128,'谶语云','原作两层冒号，未加引号'),
(94,45,5,3,157,'丁卯','原纪年照存'),
(94,45,5,3,160,'熹宗黄帝','原为黄字，照存，不替换'),
(94,45,5,3,175,'百仞滩','立寨，呼应临高地名'),
(94,45,5,3,245,'有高举者','高举为人名'),
(94,45,5,3,254,'出貲','繁体貲字照存'),
(94,45,5,3,259,'盐场谭氏','乡人相助'),
(94,45,5,3,294,'地方不能制','郡县失控作结，不外推本纪完篇')]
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
                same.append((k,r['原序'],sha(raw),y.index(t)))
    assert same==[(K,'1',F,836)]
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
    assert len(ref)==1611 and len(chapters)==3
    t=norm(b.decode());small={t[i:i+8]for i in range(len(t)-7)};big={t[i:i+15]for i in range(len(t)-14)}
    n=0
    for key,i,h,method,data in lib['entries'](v,c,ref,chapters):
        y=norm(data.decode('utf-8-sig'));n+=1
        if any(y[i:i+8]in small for i in range(0,len(y)-7,8)):
            assert not any(y[i:i+15]in big for i in range(len(y)-14)),key
    assert n==1614


def target(c):
    x,=[r for r in select(c/'annex-071.csv',K)if r['顺序']=='3']
    assert x['SHA256']==O and x['非空白字符']=='318'
    return x['来源'].split('#')[0]

def proof(kind,rows):
    return [list(r.values())for r in read(ROOT/f'chronicle-{kind}-412.csv')]==[list(map(str,r))for r in rows]

def lines(c,b):
    url=target(c)
    for j,m,i,n,col,term,note in POINTS:
        text=b.decode().splitlines()[n-1]if n else AUTHOR+'  :'
        assert text[col-1:col-1+len(term)]==term
        yield [CHILD,j,m,i,n or '',col,len(term),term,sha(text),note,url+f'#L{j}']

def compare(p,v,b):
    c=p/'sources/cloud';s=norm(b.decode())
    for k in ['2920','2471','2910','S0833','S0879']:
        r,=select(c/'text/index.csv',k)
        data=(c/'text'/k/'manuscript.txt').read_bytes()
        assert sha(data)==r['选本SHA256']
        yield [CHILD,k,r['作品'],r['署名'],sha(data),*longest(s,norm(data.decode()))]
    if not v:return
    for k,t in [(K,'071'),('2929','073'),('2220','039'),('S0761','013'),('2383','093')]:
        r,=select(c/'catalog.csv',k)
        data=(v/'cloud'/t/k/'02 整理正文.txt').read_bytes()
        assert sha(data)==r['存本SHA256']
        yield [CHILD,k,r['作品'],r['署名'],sha(data),*longest(s,norm(data.decode()))]

def archived(v,c,b):
    folder=v/'cloud/071'/K
    source=(folder/'对照/旧页本纪及另署两处.txt').read_bytes()
    assert sha(source)==W
    a=(folder/'附录/003.txt').read_bytes()
    o=(folder/'00 存本.txt').read_bytes()
    assert sha(a)==O and sha(o)==F
    assert o.splitlines(True)[40:]==a.splitlines(True)and a.splitlines(True)[2:]==b.splitlines(True)
    s=source.decode().splitlines()
    assert s[51].strip(chr(39))==AUTHOR+'  :'and s[53].strip(chr(39))==NAME and s[55]==b.decode().splitlines()[2]
    assert (v/'cloud/071/2920/对照/异作2570篇末另署.txt').read_bytes()==b''.join(source.splitlines(True)[49:])
    assert sha((folder/'02 整理正文.txt').read_bytes())==M
    pool=v/'library';lot=list(pool.glob('临高启明同人底稿*校/未完或缺文/2570 */02 正文.txt'))
    total,=(pool/'临高启明同人底稿总集/历史底稿/25xx').glob('2570 *.txt')
    assert len(lot)==2 and all(x.read_bytes()==o for x in [*lot,total])
    h=(folder/'对照/题录与日期.txt').read_bytes()
    assert sha(h)=='9562dd47b34e367793e54b9f8816dbc1c81a195f4b7aa7333903a2646ddde35e'
    assert 'happy' in h.decode().splitlines()[0]and '5552454160'in h.decode().splitlines()[1]
    assert '未完结'in h.decode().splitlines()[16]

def verify(v,p,stage=None,full=False,wiki=None):
    if not __debug__:raise SystemExit('请启用断言')
    c=p/'sources/cloud'
    src=target(c);dest=src+'#L92-L94'
    if stage:
        b=(stage/'02 整理正文.txt').read_bytes()
        folder=stage/'分章';row,=read(stage/'目录.csv')
        data=select(stage/'来源与校记.csv',CHILD);assert len(data)==1
    else:
        parent=c/'text'/CHILD
        b=(parent/'manuscript.txt').read_bytes()
        folder=parent/'chapters';row,=select(c/'chapters-412.csv',CHILD)
        data=select(c/'catalog.csv',CHILD)+select(c/'ready.csv',CHILD);assert len(data)==2
        now,=select(p/'production/list.csv',CHILD)
        assert now['作品']==NAME and now['版本指纹'] in (H[:12],H)
        page,=select(c/'text/index.csv',CHILD)
        assert page['选本SHA256']==H and page['来源']==dest
        x,=select(c/'editions-412.csv',CHILD)
        assert x['整理SHA256']==H and x['归一SHA256']==sha(norm(b.decode()))
    assert [r.name for r in folder.glob('*.txt')]==['001.txt']
    assert (folder/'001.txt').read_bytes()==b and sha(b)==H and len(b)==933
    s=b.decode();ls=s.splitlines();z=norm(s)
    assert length(b)==310 and len(z)==260 and sha(z)=='bff5d9b98b8ca3ffcc96153678b293f0955f78755a87fb163c724ddd3ab8f3c4'
    assert len(ls)==3 and not ls[1] and b.endswith(b'\n') and ls[0]==NAME
    assert ls[2].endswith('地方不能制。') and len(ls[2])==299
    assert s.count('•')==2 and not re.search('[＊*□�]|未完|待续|引唱|图片',s)
    assert list(row.values())==[CHILD,'1',NAME,'1','3','310',H,dest]
    assert all([r['作品'],r['署名'],r['存本SHA256'],r['分类'],r['来源']]==[NAME,AUTHOR,H,'A',dest]for r in data)
    w,=[r for r in select(c/'witnesses-071.csv',K) if r['版本']=='旧页本纪及另署两处']
    assert w['SHA256']==W and w['来源']==src+'#L39-L97'
    h,=[r for r in select(c/'witnesses-071.csv','2920') if r['版本']=='异作2570篇末另署']
    assert h['来源']==src+'#L88-L97' and h['SHA256']=='242523c2075392c75dd58bbbd62a2cde2a108c59d62fa9fd3dc3fb2540e6f350'
    for label,digest in (('lines','083418504621310475a6b61dee2057ac6cbf0f2517e64bb341edd9fe243c1405'),
                         ('compare','4da590ca53e4ef2a6197ab2b5d3d3293b7597681d829576d1bf30412cf10ad87'),
                         ('receipts','b5b5abed455dc8cdc1a62cac04aa4e4a6fcab41c2b124b6019fd2793977f141d')):
        assert sha((ROOT/f'chronicle-{label}-412.csv').read_bytes())==digest
    pair=read(ROOT/'chronicle-compare-412.csv')
    assert len(pair)==10 and max(int(q['最长连续字数'])for q in pair)==4
    assert [list(q.values())for q in pair[:5]]==[list(map(str,r))for r in compare(p,None,b)]
    assert proof('lines',lines(c,b))
    if wiki:
        path=unquote(urlsplit(src).path).split('/blob/')[1];ref,file=path.split('/',1)
        assert re.fullmatch('[0-9a-f]{40}',ref)
        book=subprocess.check_output(['git','-C',wiki,'show',ref+':'+file]).decode()
        a=['']+book.splitlines()
        assert 'happy'in a[10] and '5552454160'in a[11] and '未完结'in a[26]
        assert sha('\n'.join(a[39:98])+'\n')==W
        assert 'monkey3er'in a[51] and '高祖得脱'in a[53]
        assert a[90].strip(chr(39))==AUTHOR+'  :'and a[92].strip(chr(39))==NAME
        assert (NAME+'\n\n'+a[94]+'\n').encode()==b and norm(book).find(z)==1153
    if str(v)!='-':
        archived(v,c,b)
        assert proof('compare',compare(p,v,b))and proof('receipts',project_receipts(v))
    if full:
        assert str(v)!='-'
        tab=subprocess.check_output(['git','-C',p,'show',BASE+':production/list.csv'])
        records={q['编号']:q for q in csv.DictReader(io.StringIO(tab.decode('utf-8-sig')))}
        assert CHILD not in records and len(records)==2187
        assert records[K]['可开始制作']=='否' and records[K]['版本指纹']==M[:12]
        assert records['2920']['制作范围']=='音频 2/2 集'
        assert all(records[k]['已生成音频']=='是' for k in ('2471','2910','2920'))
        assert not any(H.startswith(r['版本指纹'])for r in records.values() if len(r['版本指纹'])>=12)
        assert {k for k,r in records.items()if re.search('伪髡列传|阿胡拉|文得四|明史|本纪|澳宋史|5552454160',r['作品'])}=={'2471','2220','2910','2383','2570','2920','S0761','S0833','S0879'}
        full_project(v,b);corpus(v,p,b)
    print(CHILD,'题头与全文310字，保留两处圆点。','总集、编校、续校、071原件核合。'if str(v)!='-'else'公开校验。','历史总集3523件、1614组比对通过。'if full else'')
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('private',type=Path);a.add_argument('public',type=Path)
    a.add_argument('stage',type=Path,nargs='?');a.add_argument('--all',action='store_true');a.add_argument('--wiki',type=Path)
    arg=a.parse_args();verify(arg.private,arg.public,arg.stage,arg.all,arg.wiki)
