"""483复验。参数私库根目录或 -、公库根目录、可选暂存分书目录。--all 需私库与480历史。--wiki 另核本地原书库。"""
import argparse,csv,hashlib,html,io,re,subprocess,unicodedata
from pathlib import Path
from urllib.parse import unquote,urlsplit
BASE='ccda775609e1224d7f2ea532d3c98d8df00ab792'
K='2776';AUTHOR='繁华烬燃';NAME='虫洞后遗症'
H='c35b5f8edbf5e9663d61131c60e954a23abc641bb1efe6ddd51d1cc14ecd1d2e'
F='0bf1b22f5dd9cdae7e65d72a24db51e17b87bc1805d77265276591e8500be854'
W='77932539de948432ee7acde4948194e984a380fe8d36b6ec8a0808f28b82d47f'
WR='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
NR='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
KEYS=[NAME,AUTHOR,'777204','12441518','虫洞','后遗症']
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
    assert same==[(K,'1',F,0,0,3003)],same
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
    assert len(ref)==1639 and len(chapters)==3
    t=norm(b.decode());small={t[i:i+8]for i in range(len(t)-7)};big={t[i:i+15]for i in range(len(t)-14)}
    n=0;hits=[]
    for key,i,h,method,data in lib['entries'](v,c,ref,chapters):
        y=norm(data.decode('utf-8-sig'));n+=1
        if any(y[i:i+8]in small for i in range(0,len(y)-7,8)):
            if any(y[i:i+15]in big for i in range(len(y)-14)):hits.append((key,*longest(t,y)))
    assert n==1642 and hits==[(K,0,0,3003)],hits


def project_receipts(v):
    folder=v/'records/audio'
    for name in ('全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json'):
        data=(folder/name).read_bytes()
        assert not [t for t in KEYS if t in data.decode('utf-8-sig')],name
        matches=[(key,r)for r in read(folder/name)for key,t in r.items() if K in str(t)]if name.endswith('.csv')else[]
        if name=='逐集视频.csv':
            assert sorted((k,r['卷号'],r['分P'])for k,r in matches)==[('SHA256','1001','140'),('SHA256','1001','51'),('SHA256','1023','2'),('秒数','1012','1')]
            note='1001与1023合计三处摘要、1012第1分P时长与编号偶合'
        elif name=='底稿对照.csv':
            assert sorted((k,r['卷号'],r['原序'])for k,r in matches)==[('SHA256','1004','74'),('SHA256','2013','9'),('SHA256','2014','36')]
            note='三处摘要含编号，核原序74、9、36'
        else:
            assert not matches and K not in data.decode('utf-8-sig')
            note='未见题名、作者、北朝主题或发文号'
        yield [name,sha(data),0,len(matches),note]
def blob(repo,rev,file):
    return subprocess.check_output(['git','-C',repo,'show',rev+':'+file])
def compare(p,v,b):
    c=p/'sources/cloud'
    for key in ['2135','2409','S0269','S0467','N0040','2289','2130','2681','1012']:
        if not v and key=='2130':break
        if key=='1012':
            base=v/'library/临高启明同人底稿总集'
            item=read(base/'底稿索引.csv')[956]
            assert item['卷号']==key and item['原序']=='0001'
            data=(base/item['文件']).read_bytes()
            assert sha(data)==item['SHA256']
            yield [K,key,item['作品']+'原序0001',item['作者'],sha(data),*longest(norm(b.decode()),norm(data.decode()))]
            continue
        r,=select(c/'catalog.csv',key)
        if key=='2130':file,=(v/'library/临高启明同人底稿总集/历史底稿/21xx').glob('2130 *.txt')
        elif key=='2681':file,=(v/'library/临高启明同人底稿续校').glob('*/2681 */02 正文.txt')
        else:file=c/'text'/key/'manuscript.txt'
        data=file.read_bytes()
        assert sha(data)==r['存本SHA256']
        yield [K,key,r['作品'],r['署名'],sha(data),*longest(norm(b.decode()),norm(data.decode()))]
def target(c):
    return select(c/'chapters-026.csv',K)[0]['来源']
WW=[40,42,44,46,48,50,52,54,58,63,65,67,71,73,75,77,81,83,85,87,91,93,95,97,99,103,105,107,109,112,114,116,118,120,124,126,128,130,132,134,136,145]
def edits(b):
    l=b.decode().splitlines(keepends=True)
    for i,pos,orig,final,label in [(9,123,'“','”','秘书试探前收束问话'),(17,214,'“','”','律师问句末收束'),(29,34,'”','“','问道后起引'),(29,72,'“','”','重复协议后收束')]:
        t=l[i-1];j=pos-1;assert t[j]==final
        l[i-1]=t[:j]+orig+t[j+1:]
        yield [K,i,pos,WW[i//2],i+13,orig,final,label,sha(''.join(l))]
def restore(b):
    lines=b.decode().splitlines(keepends=True)
    for _,i,pos,_,_,orig,final,_,h in edits(b):
        t=lines[i-1];lines[i-1]=t[:pos-1]+orig+t[pos:]
        assert sha(''.join(lines))==h
    return ''.join(lines).encode()
def positions(c,b):
    url=target(c).split('#')[0]
    nx=select(c/'witnesses-026.csv',K)[1]['来源'].split('#')[0]
    old=restore(b).decode().splitlines()[::2]
    for n,(t,x,j)in enumerate(zip(b.decode().splitlines()[::2],old,WW,strict=True)):
        i=1+2*n
        mark='几小时后' if i<19 else '几天后' if i<33 else '几个月后' if i<41 else '几年后' if i<69 else '位面外'
        note={9:'校一处引号',17:'保罗自述，校一处引号',29:'校两处引号',51:'第29至32列四星，北朝反斜线是转义',53:'催同伴传阅，问昨日未发',55:'前日无新穿者',57:'再次催阅，写受限处境',59:'转至各地基地，含身体检查',81:'催更属人物对白',83:'全文完，北朝末尾表情另记'}.get(i,'')
        yield [K,i,j,i+13,mark,len(''.join(t.split())),sha(t),sha(x),t.count('“'),t.count('‘'),note,url+f'#L{j}',nx+f'#L{i+13}']
def proof(kind,lines):
    return [list(r.values())for r in read(ROOT/f'return-{kind}-483.csv')]==[list(map(str,r))for r in lines]
def northposts(north,threads,b):
    import gzip,json
    with gzip.open(threads,'rb')as f:
        doc=next(json.loads(t)for t in f if re.search(rb'"tid":\s*777204\b',t[:1200]))
    d=['']+blob(north,NR,'content/beichao/777204.md').decode().splitlines()
    assert len(doc['posts'])==13 and doc['title']=='【恶搞向短篇同人】虫洞后遗症（12.9完结）'
    for i,post in zip([q for q,z in enumerate(d)if '于 'in z and '发表了：'in z],doc['posts'],strict=True):
        if not d[i].startswith(AUTHOR+' 于 '):continue
        assert d[i]==AUTHOR+' 于 '+post['post_time']+' 发表了：'and post['uid']==doc['author']
        j=next(n-2 for n in range(i+1,len(d))if d[n]=='---------')
        if i==10:
            x=post['content'];assert str(post['pid'])=='12441518'and x[2500:2506]=='《****》'
            rows=[z.strip()for z in html.unescape(re.sub('<[^>]+>','',x)).splitlines()if z.strip()]
            assert rows[1:]==restore(b).decode().splitlines()[::2]
        note={10:'全篇、刊名四星及末图',100:'询问附图显示',120:'解释反穿越及保罗',132:'说明老范及平行宇宙设定',150:'补充设定，请读者看个乐',178:'答复人物提问',196:'自述写作和催更缘由'}[i]
        yield [K,'777204',post['pid'],AUTHOR,post['post_time'],i,j,sha(post['content']),sha('\n'.join(d[i:j+1])+'\n'),note,f'https://github.com/lzjluzijie/beichao/blob/{NR}/content/beichao/777204.md#L{i}-L{j}']
TRIAL=[(3,6,'的后','后','关闭后与几小时相接，疑重出一助词'),(11,11,'还不','还不是','疑反问句省略判断词，不作原字补入'),(59,45,'另一个','领一个','凭牌取得下句所说的筐，按语义试校'),(65,37,'各个','各国','上文各国政府及下文各国均可旁证，按语义试校')]
def wikirow(i):
    return WW[i//2]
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
def verify(v,p,stage=None,full=False,wiki=None,north=None,threads=None):
    if not __debug__:raise SystemExit('请启用断言')
    c=p/'sources/cloud';dest=target(c)
    if stage:
        b=(stage/'02 整理正文.txt').read_bytes()
        folder=stage/'分章';chapters=read(stage/'目录.csv')
        data=select(stage/'来源与校记.csv',K);assert len(data)==1
    else:
        parent=c/'text'/K
        b=(parent/'manuscript.txt').read_bytes()
        folder=parent/'chapters';chapters=select(c/'chapters-483.csv',K)
        data=select(c/'catalog.csv',K)+select(c/'ready.csv',K);assert len(data)==2
        now,=select(p/'production/list.csv',K)
        assert now['作品']==NAME and now['版本指纹'] in (H[:12],H)
        page,=select(c/'text/index.csv',K)
        assert page['选本SHA256']==H and page['来源']==dest
        x,=select(c/'editions-483.csv',K)
        assert x['整理SHA256']==H and x['基线SHA256']==F and x['归一SHA256']==sha(norm(b.decode()))
    assert all([r['作品'],r['署名'],r['存本SHA256'],r['分类'],r['来源']]==[NAME,AUTHOR,H,'A',dest]for r in data)
    assert sha(b)==H and length(b)==3388 and len(b)==10219 and b.endswith(b'\n')
    assert chapters==select(c/'chapters-026.csv',K)==select(ROOT/'chapters-483.csv',K)
    assert list(chapters[0].values())==[K,'1',NAME,'1','83','3388',H,dest]
    assert [f.name for f in folder.glob('*.txt')]==['001.txt'] and (folder/'001.txt').read_bytes()==b
    s=b.decode();l=['']+s.splitlines();z=norm(s);f=restore(b)
    assert sha(f)==F and length(f)==3388 and norm(f.decode())==z
    assert len(z)==3003 and sha(z)=='68a9609edeb840a0bf21572d5ac8c3da8a5db3b4b467fe33b4b4ceba3c743c44'
    assert len(l)==84 and len(set(l[1::2]))==42 and all(bool(t)==bool(i%2)for i,t in enumerate(l))
    for a,y,n in [('“','”',22),('‘','’',4),('《','》',7),('（','）',1)]:
        assert s.count(a)==s.count(y)==n and all(t.count(a)==t.count(y)for t in l)
    assert s.count('*')==4 and l[51][27:33]=='《****》'and not re.search(r'[＊□�]|待续|引唱|!\[\]',s)
    for i,t in [(1,'几个小时后'),(17,'保罗'),(19,'几天后'),(33,'几个月后'),(41,'几年后'),(51,'新一期'),(53,'我还没看呢'),(53,'昨天没发'),(55,'前天没新穿者'),(57,'快点看'),(57,'除了阳台和小花园'),(69,'几个位面外'),(71,'老范'),(81,'该更新了'),(83,'（全文完……）')]:assert t in l[i]
    refs=select(ROOT/'witnesses-483.csv',K)
    assert [q['SHA256']for q in refs]==[H,F,W,'ce860bb0f06aa393a48cc5c7d297bbfc11519448148aae6987613d73c9c5666a']
    assert refs[-2:]==select(c/'witnesses-026.csv',K)
    assert dest.endswith('#L40-L145') and unquote(urlsplit(dest).path).endswith(WR+'/data/wikitext/'+NAME+'.txt')
    for label,h in [('compare', 'd4a7c9ae787877393dc0622f23efcb37c0eb9b32846d3b7e61096a309dfd1db8'), ('hits', 'd35aade5ed1d5a4b22d2484af309994065dc77ee7e2a21a2d7bf196efbe298e5'), ('lines', '992429a529617e20a151e7ae6283c8d585986466a7918c921bc59e59b13895be'), ('posts', 'ead64f34b2885d1d615c8dff152db790d3415b83025c19dab8d5327c28a4ca3a'), ('quotes', '3adbc478eb89cd285381cee12d83feba9a95a912f3cfce76e28b262e2039ccb6'), ('receipts', 'edc704ca6cb1cacfe51486a7674a1dd9251927d9e3b42ca0456662f83f117702'), ('trial', 'd6c9c87af820dcaa2596cb58602ad5a8bf6f83c7852df05a0ee80eb3ba229a14')]:
        assert sha((ROOT/f'return-{label}-483.csv').read_bytes())==h,label
    assert proof('lines',positions(c,b)) and proof('quotes',edits(b))and proof('trial',trial(b))
    assert [list(r.values())for r in read(ROOT/'return-compare-483.csv')[:6]]==[list(map(str,q))for q in compare(p,None,b)]
    wb,=select(c/'wayback-121.csv',K)
    assert wb['修订号']=='20908' and wb['快照行']=='56' and wb['旧页行']=='103'
    assert wb['快照行SHA256']==wb['旧行SHA256']==sha(l[51])
    pic,=select(c/'images-068.csv',K)
    assert pic['字节']=='5356' and pic['SHA256']=='5c0d8a68906e07ea1ad9a709673acfe962b7b38c6343f49bc050489ed4edf820'
    posts=select(ROOT/'return-posts-483.csv',K)
    assert [q['发文号']for q in posts]==['12441518','12651983','12652560','12652567','12653231','12653719','12653979']
    q=select(c/'positions-069.csv',K)[0]
    assert q['原PID']=='12441518'and q['原content字段起字']=='2502'and q['原星数']=='4'and q['SHA256']==posts[0]['发文SHA256']
    books={K:z,'L2776/3348':norm(f.decode())}
    if wiki:
        raw=blob(wiki,WR,'data/wikitext/'+NAME+'.txt');assert sha(raw)==W
        w=['']+raw.decode().splitlines()
        assert w[7].endswith(AUTHOR)and '777204'in w[8]and NAME in w[8]
        assert w[26].split('=')[-1].strip()=='完结'and w[28].endswith('待转正')
        assert [i for i,t in enumerate(w)if 40<=i<=145 and t and not t.startswith('<')]==WW
        assert w[143]=='<blockquote>'and w[144].startswith('<div style=')and w[145]==l[83]
        assert ('\n\n'.join(w[i]for i in WW)+'\n').encode()==f
        books['W'+NAME]=norm(raw.decode())
        assert books['W'+NAME][3273:3276]==z[-3:]=='全文完'
    if north:
        raw=blob(north,NR,'content/beichao/777204.md').decode();t=['']+raw.splitlines()
        assert sha('\n'.join(t[10:97])+'\n')==refs[-1]['SHA256']
        assert '12.9完结'in t[4]and AUTHOR in t[10]and '反穿越'in t[128]and '平行宇宙'in t[140]
        assert '催更'in t[204]and '140523yd7d3ndcc1lcy11n.png'in t[96]
        assert ('\n'.join(t[14:97]).split('![](')[0].replace('\\*','*')+'\n').encode()==f
        for r in posts:
            i,j=int(r['署名行']),int(r['止行'])
            assert sha('\n'.join(t[i:j+1])+'\n')==r['备份段含末LF的SHA256']
        books['N777204']=norm(raw)
    if threads:assert north and proof('posts',northposts(north,threads,b))
    hits=read(ROOT/'return-hits-483.csv')
    overlap={q['对照']:(int(q['归一命中并集']),int(q['最长连续']))for q in select(ROOT/'overlap-483.csv',K)}
    assert overlap=={K:(3003,3003),'L2776/3348':(3003,3003),'W'+NAME:(3000,3000),'N777204':(3003,3003)}
    assert {r['对照']for r in hits}==set(overlap)and len(hits)==4
    for r in hits:
        k=r['对照'];i,j,n=[int(r[x])for x in ('选本归一偏移','对照归一偏移','连续字数')]
        assert i==0 and n==overlap[k][0]
        if k in books:assert z[:n]==books[k][j:j+n],(k,i,j,n)
    if str(v)!='-':
        import json
        d=v/'cloud/026'/K
        assert (d/'00 存本.txt').read_bytes()==f and all((d/t).read_bytes()==b for t in ['02 整理正文.txt','分章/001.txt'])
        assert read(d/'目录.csv')==chapters
        assert sorted(sha(x.read_bytes())for x in (d/'对照').glob('*.txt'))==sorted(q['SHA256']for q in refs[-2:])
        doc,=[x for x in json.loads((v/'cloud/121/wayback-121.json').read_bytes())if x['编号']==K]
        assert str(doc['修订'])=='20908'and doc['疑点行']['56']==l[51]and doc['页面SHA256']==wb['页面SHA256']
        png=(v/'cloud/068/2776/完结附图.png').read_bytes()
        assert sha(png)==pic['SHA256']and len(png)==5356 and png[16:24]==(120).to_bytes(4,'big')*2
        item=(v/'cloud/135/directory.tmp').read_text().splitlines()[16285:16295]
        assert sha('\n'.join(item)+'\n')=='62eb54234c0787ed910384ea8e8501fdeacaf820770767848da194f1b0f88915'
        assert [re.sub('<[^>]+>','',t).strip()for t in item]==['1226',NAME,AUTHOR,'反应、恶搞','旧位面','2018-12-09','2018-12-09','完结','待转正','3.3']
        pool=v/'library';root=pool/'临高启明同人底稿总集'
        orig,=(root/'历史底稿/27xx').glob('2776 *.txt')
        col=list(pool.glob('临高启明同人底稿*校/*/2776 */02 正文.txt'))
        assert len(col)==2 and all(x.read_bytes()==f for x in [orig,*col])
        idx=read(root/'底稿索引.csv');row=idx[3346]
        assert [row[t]for t in ('卷号','原序','作品','作者','SHA256')]==[K,'1',NAME,AUTHOR,F]
        assert [r['卷号']for r in idx if '虫洞'in r['篇名']or AUTHOR in r['作者']]==['2130','2135','2409','2681',K]
        assert proof('receipts',project_receipts(v))and proof('compare',compare(p,v,b))
        first,=[x for x in read(v/'records/audio/逐集视频.csv')if x['秒数']==K]
        assert [first[k]for k in ['卷号','分P','BV','CID']]==['1012','1','BV1KYsz6nEqi','43680664061']
    if full:
        assert str(v)!='-'
        records={q['编号']:q for q in csv.DictReader(io.StringIO(blob(p,BASE,'production/list.csv').decode('utf-8-sig')))}
        assert len(records)==2215 and records[K]['版本指纹']==H[:12]
        assert records[K]['可开始制作']=='待核'and records[K]['已生成音频']=='未见'
        assert [k for k,r in records.items()if len(r['版本指纹'])>=12 and H.startswith(r['版本指纹'])]==[K]
        assert records['1012']['制作范围']=='归档版 8P'
        full_project(v,b);corpus(v,p,b)
    print(K,'42段3388字，刊名四星、四处引号回退核合。','原稿、快照、图位、目录及七表核合。'if str(v)!='-'else'公开核验。','旧页核合。'if wiki else'','北朝核合。'if north else'','原发号核合。'if threads else'','总集3523件及480基线1642组核合。'if full else'')
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('private',type=Path);a.add_argument('public',type=Path)
    a.add_argument('stage',type=Path,nargs='?');a.add_argument('--all',action='store_true')
    a.add_argument('--wiki',type=Path);a.add_argument('--north',type=Path);a.add_argument('--threads',type=Path)
    arg=a.parse_args();verify(arg.private,arg.public,arg.stage,arg.all,arg.wiki,arg.north,arg.threads)
