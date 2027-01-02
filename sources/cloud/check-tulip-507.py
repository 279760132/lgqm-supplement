"""507复验。参数为私库根目录或 -、公库根目录、可选暂存分书目录。--all 核505基线及私库，--wiki 核原书库，--north 核北朝，--thread 核存档发文号。"""
import argparse,csv,hashlib,html,io,re,subprocess,unicodedata,json,gzip
from pathlib import Path
BASE='6c8c8a6c087c7ecd2faf8b5f26c28497666591ba'
K='2815';NAME='郁金香行动';AUTHOR='平成球圣'
NR='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa';WR='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
H='ab96f249e07191d10a57e00256dbc5e290520531c55464851c6d31a4f26fb955'
NURL='https://github.com/lzjluzijie/beichao/blob/'+NR+'/content/beichao/108760.md'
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
    assert [(u[0],u[1],u[3],u[4],u[5])for u in same]==[(K,"1",0,0,7111)],same
    assert len(rows)==3555 and sum(counts.values())==3523
    assert [counts[x] for x in ['1010','2025','2565','2753','2844']]==[495,141,1,1,1]

def longest(s,y):
    if s in y:return 0,y.index(s),len(s)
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
    assert len(ref)==1656 and len(chapters)==3
    t=norm(b.decode());small={t[i:i+8]for i in range(len(t)-7)};big={t[i:i+15]for i in range(len(t)-14)}
    n=0;hits=[]
    for key,i,h,method,data in lib['entries'](v,c,ref,chapters):
        y=norm(data.decode('utf-8-sig'));n+=1
        if any(y[i:i+8]in small for i in range(0,len(y)-7,8)):
            if any(y[i:i+15]in big for i in range(len(y)-14)):hits.append((key,*longest(t,y)))
    assert n==1659 and sorted(hits)==[(K,0,0,7111)],(n,hits)
def blob(repo,rev,file):
    return subprocess.check_output(['git','-C',repo,'show',rev+':'+file])
def proof(kind,lines):
    return [list(r.values())for r in read(ROOT/f'tulip-{kind}-507.csv')]==[list(map(str,r))for r in lines]
RELATED={
 '2153':'异署同含郁金香题字，迫击炮小传另作',
 '2156':'同一地名，航程未至巴城',
 '2225':'同署，北进与向北两题另核',
 '2230':'同署，前传与十题没有薛若望和郁金香',
 '2247':'合署，长崎海战等五题',
 '2360':'同署，平氏与东南亚参谋前传，未出现薛若望及郁金香',
 '2365':'同署，广东粮食采购另作',
 '2367':'异署，广州商馆致巴达维亚总督报告',
 '2775':'异署同人物，领事日记至赴任及四月四日参观，非本篇',
 'F25':'同署，另存考察报告',
 'S0961':'同署，阅兵场景另作',
 'S0695':'同署待取，另参2360，不断为同篇',
 'S0324':'地名相同、另署，未取正文'}
def related(v,p,b):
    cat={r['编号']:r for r in csv.DictReader(io.StringIO(blob(p,BASE,'sources/cloud/catalog.csv').decode('utf-8-sig')))}
    li={r['编号']:r for r in csv.DictReader(io.StringIO(blob(p,BASE,'production/list.csv').decode('utf-8-sig')))}
    assert len(li)==2233 and li[K]['已生成音频']=='未见'
    lg=v/'library/临高启明同人底稿总集'
    for k,msg in RELATED.items():
        r=cat[k];i=j=m=''
        if r['存本SHA256']:
            if r['分类']=='A':buf=blob(p,BASE,'sources/cloud/text/'+k+'/manuscript.txt')
            elif k=='F25':buf=next((v/'library').glob('*续校/同人附编/F25 *.txt')).read_bytes()
            elif k in ('2360','2365'):buf=next((lg/'历史底稿/23xx').glob(k+' *.txt')).read_bytes()
            else:buf=(v/'cloud'/{'2153':'011','2156':'098','2225':'094'}[k]/k/'02 整理正文.txt').read_bytes()
            assert sha(buf)==r['存本SHA256'],k
            if k in ('2230','2360'):assert not any(term in buf.decode()for term in ['薛若望','郁金香'])
            i,j,m=longest(norm(b.decode()),norm(buf.decode()));assert m<15
        else:assert r['分类']=='E'
        yield [K,k,r['作品'],r['署名'],r['分类'],li[k]['已生成音频'],r['存本SHA256'],i,j,m,msg,r['来源']]
def receipts(v):
    terms=[NAME,'郁金香',AUTHOR,'108760','薛若望','巴达维亚','巴城','苏鸣岗','苏贞昌','范·迪']
    for key in ('全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json'):
        p=v/'records/audio'/key;data=p.read_bytes();y=data.decode('utf-8-sig')
        assert not any(s in y for s in terms)
        rg=[]
        if K in y or '德隆'in y:
            for j,r in enumerate(read(p),2):
                for col,val in r.items():
                    if K in val:
                        assert col in ['CID','SHA256']
                        rg.append(str(j)+'行 '+r['卷号']+' '+col)
                    if '德隆'in val:assert '祁德隆东强东强'in val
        assert len(rg)==y.count(K)
        yield [key,sha(data),0,y.count(K),y.count('德隆'),'、'.join(rg)]
def editions(v,b):
    lg=v/'library/临高启明同人底稿总集'
    idx=read(lg/'底稿索引.csv')
    assert [j for j,r in enumerate(idx,2)if re.search('郁金香|平成球圣|薛若望|德隆|巴达维亚|巴城|苏鸣岗|苏贞昌',r['篇名']+r['作者'])]==[731,2710,2713,2782,2783,2788,2921,2926,2928,3347,3390]
    videos=read(v/'records/audio/逐集视频.csv');video,=[r for r in videos if '祁德隆东强东强'in r['标题']]
    assert (video['卷号'],video['分P'],video['CID'])==('1010','100','43994906665')and '第300章'in video['标题']
    for j in [731,2710,2713,2782,2783,2788,2921,2926,2928,3347,3390]:
        r=idx[j-2];k=r['卷号'];data=(lg/r['文件']).read_bytes();assert sha(data)==r['SHA256']
        a,u,m=longest(norm(b.decode()),norm(data.decode('utf-8-sig')))
        if j==3390:assert data==b
        else:assert m<15
        v1=video if j==731 else {}
        yield [K,k,j,r['原序'],r['篇名'],v1.get('分P',''),v1.get('BV',''),v1.get('CID',''),sha(data),a,u,m]
def wrow(i):return i+22 if i<=37 else i+23
def compact(y):return ''.join(y.split())
def born(n):
    y=compact(n[12]+n[14])
    pre='本帖最后由平成球圣于2013-3-2719:40编辑'
    post='工作原因，无法写太多，争取这几天多更一些吧。'
    assert y.startswith(pre)and y.endswith(post)
    y=y[len(pre):-len(post)].replace('**1632','1632').replace('要塞**','要塞').replace('城南**','城南').replace(r'\*','*')
    assert y.count('*')==3 and '二***纪'in y
    return y
def lines(b,n):
    x=['']+b.decode().splitlines()
    s=compact(b.decode());y=born(n)if n else s.replace('二十一世纪','二***纪')
    assert len(s)==len(y)==7684 and s[:6475]+ '***'+s[6478:]==y and s[6475:6478]=='十一世'
    assert s.count('二十一世纪')==1 and norm(s)[5982:5985]=='十一世'
    assert norm(s)[:5982]+norm(s)[5985:]==norm(y)
    if n:assert len(compact(n[12].split('编辑 ',1)[1].replace('**','')))==sum(len(compact(x[j]))for j in range(1,52))
    off=0
    for i in range(1,60,2):
        a=compact(x[i]);k=off+len(a);z=y[off:k];j=12 if i<=51 else 14
        assert (a==z)==(i!=55)
        yield [K,1 if i<39 else 2,i,wrow(i),j,off,k,len(a),sha(a),sha(z),'北朝二***纪，旧页二十一世纪'if i==55 else'含标点去空白一致']
        off=k
    assert off==7684
def posts(g,n):
    parts=[(1,10,14,'首楼午后及傍晚。14行末作者说明工作原因，拟续更'),(3,24,28,'读者询问定价'),(4,32,42,'作者回复价格可能混乱，拟调整'),(5,46,50,'作者另谈攻略，非正文')]
    assert [i for i,p in enumerate(g['posts'],1)if p['uid']==g['author']]==[1,4,5]
    for no,a,z,role in parts:
        p=g['posts'][no-1];raw=p['content']
        who=AUTHOR if no!=3 else '读者'
        if no!=3:assert n[a].startswith(AUTHOR+' 于')
        y=html.unescape(re.sub('<[^>]+>','',raw))
        t=norm(y);q=norm(''.join(n[a+2:z+1]))
        if no==4:
            assert norm(n[42])in t
            assert '1600弗罗林'in t and '稍后调整一下'in t
        else:assert t==q,(no,len(t),len(q))
        if no==1:assert '二***纪'in raw and '<img'not in raw
        yield [K,no,p['pid'],who,a,z,sha(raw),sha(t),role,NURL+f'#L{a}-L{z}']
NOTES=[(3,'银行尚无着落。请报疑为情报，照存。'),(5,'闲旗冷子与不在巴达维亚按原文，不推改人物位置。'),(11,'另一项重要任务提示。'),(23,'开端及远景预叙，未将行动全过程视为已完。'),(35,'报价为约五两、二十两。'),(37,'400弗罗林、诱使对方谋求独供及鱼已上钩。公用疑为功用。'),(39,'原题头换场，日期不改。'),(41,'苏鸣岗人名，与47行连读。'),(47,'到了苏鸣岗，或指其处所，不添字。'),(51,'苏贞昌告别，仍在赴临高之前。'),(53,'发展为外围成员仅为意向。'),(55,'大图书馆资料述1636年4000多弗罗林。二十一世纪据旧页。规划民照存。'),(57,'八股、六股半、一股半，募股完成并开业。'),(59,'已经营一月，继而获准小额代付。已经经营按两词读。')]
def notes(b):
    x=['']+b.decode().splitlines()
    for i,s in NOTES:yield [K,i,wrow(i),sha(x[i]),s]
def trial(b):
    x=['']+b.decode().splitlines(True);rev=[]
    for i,a,z,why in [(3,'请报','情报','下文第11、53、55行均有情报局或情报部门'),(5,'闲旗冷子','闲棋冷子','棋子语义，仅作同音试读'),(37,'极好的公用','极好的功用','与疗效并提，疑为功用'),(55,'规划民','归化民','文中人群称谓疑误')]+[(j,'流通卷','流通券','兑换及支付场景，七见同形')for j in (55,57,59)]:
        for m in list(re.finditer(a,x[i])):
            j=m.start();pre=sha(''.join(x));x[i]=x[i][:j]+z+x[i][j+len(a):]
            assert len(a)==len(z);rev.append((i,j,a,z))
            yield [K,i,j+1,a,z,why,pre,sha(''.join(x))]
    for i,j,a,z in rev[::-1]:
        assert x[i][j:j+len(z)]==z
        x[i]=x[i][:j]+a+x[i][j+len(z):]
    assert len(rev)==11 and ''.join(x).encode()==b

HASHES={'tulip-episodes-507.csv': '20517b16a076a8f80f40d5fad3f2f7df07ddefa2398c2bd2471a215400fe3248', 'tulip-hits-507.csv': '6fa89b067ffcb2cb9ed6e7d77dc875a4bca6cdd638659b1b359d935db7eac2f0', 'tulip-lines-507.csv': 'd821877907f6deffa81498bdfaeea506f951fde13f5805d5b8c32863f52c4ebc', 'tulip-notes-507.csv': 'fa700075e6980904a303021316ddb80b4869e863be01d442e63d71e282ce3c7c', 'tulip-posts-507.csv': '9be007a2874a06fd3721a7c43acb6f9c0b466b57d2f683c25112bce6a1a9d10c', 'tulip-receipts-507.csv': 'f38468550a21c81a8b8543b9814ae38a43dc09fdae9764505c7e569397d30fe2', 'tulip-related-507.csv': 'e80b294b39155a2045987b64fc069007291a11621d70d7a7e9a8ca91ee3584e6', 'tulip-trial-507.csv': 'e1b562f8725529118ba8a868044c9c55a82fd6b7bf75dbd8f54a884f57c5ed35'}
def verify(v,p,stage=None,full=False,wiki=None,north=None,thread=None):
    if not __debug__:raise SystemExit('请启用断言')
    c=p/'sources/cloud'
    if stage:
        b=(stage/'02 整理正文.txt').read_bytes()
        f=stage/'分章';ch=read(stage/'目录.csv')
        data=select(stage/'来源与校记.csv',K);assert len(data)==1
    else:
        parent=c/'text'/K
        b=(parent/'manuscript.txt').read_bytes()
        f=parent/'chapters';ch=select(c/'chapters-507.csv',K)
        data=select(c/'catalog.csv',K)+select(c/'ready.csv',K);assert len(data)==2
        now,=select(p/'production/list.csv',K)
        assert now['可开始制作']=='是'and H.startswith(now['版本指纹'])and len(now['版本指纹'])>=12
    assert all(r['作品']==NAME and r['署名']==AUTHOR and r['存本SHA256']==H and r['分类']=='A'for r in data)
    z=norm(b.decode());x=['']+b.decode().splitlines()
    assert sha(b)==H and length(b)==7684 and len(z)==7111
    assert ch==select(ROOT/'chapters-507.csv',K)==select(c/'chapters-028.csv',K)
    assert len(ch)==len(list(f.glob('*.txt')))==2
    assert len(x)==60 and not any(x[2::2])and len(set(x[1::2]))==30 and all(x[1::2])
    assert not re.search('[*＊□■�]',b.decode())and b.decode().count('“')==13
    assert all(q.count('“')==q.count('”')and q.count('（')==q.count('）')for q in x)
    assert '银行影子都还没有'in x[3]and '拉开了序幕'in x[23]and '鱼已上钩'in x[37]
    assert '400弗罗林'in x[37]and '4000多弗罗林'in x[55]and '二十一世纪'in x[55]
    assert '股份的募集'in x[57]and '银行便正式开业'in x[57]and '经营了一个月'in x[59]and x[59].endswith('代付。')
    parts=[]
    for j,(r,i,u)in enumerate(zip(ch,(1,39),(38,59)),1):
        bb=(f/f'{j:03}.txt').read_bytes()
        assert bb==b''.join(b.splitlines(True)[i-1:u])and sha(bb)==r['SHA256']
        assert [int(r[k])for k in ['顺序','起行','止行','非空白字符']]==[j,i,u,length(bb)]
        assert x[i]==r['分件名']and len(bb)-len(bb.rstrip(b'\n'))==3-j
        parts.append(bb)
    assert b''.join(parts)==b
    for file,h in HASHES.items():assert sha((ROOT/file).read_bytes())==h,file
    assert proof('notes',notes(b))and proof('trial',trial(b))
    records=select(ROOT/'witnesses-507.csv',K)
    assert records==select(c/'witnesses-028.csv',K)
    par=select(c/'parallel-028.csv',K)[1]
    assert par['处理']=='两场题头差异'and par['选本命中并集']=='7108'
    w=n=None;book={K:z}
    if str(v)!='-':
        d=v/'cloud/028'/K
        assert b==(d/'00 存本.txt').read_bytes()==(d/'02 整理正文.txt').read_bytes()
        assert all(y==(d/f'分章/{j:03}.txt').read_bytes()for j,y in enumerate(parts,1))
        assert read(d/'目录.csv')==ch
        for rr in records:
            ar=(d/'对照'/(rr['版本']+'.txt')).read_bytes()
            assert sha(ar)==rr['SHA256']
        assert (d/'对照/旧选正文.txt').read_bytes()==parts[0][:-1]
        w=['']+(d/'对照/旧页.txt').read_text().splitlines()
        n=['']*10+(d/'对照/北朝108760-10.txt').read_text().splitlines()
        assert proof('receipts',receipts(v)) and proof('episodes',editions(v,b))
        book['L2815/3390']=z
    if wiki:
        data=blob(wiki,WR,'data/wikitext/'+NAME+'.txt')
        assert sha(data)==records[0]['SHA256']
        w=['']+data.decode().splitlines()
    if w:
        assert w[4]==AUTHOR and 'tid=108760'in w[8] and '未完结，待转正'in w[12]
        assert all(re.sub(r'^=+|=+$','',w[wrow(i)]).strip()==x[i]for i in range(1,60,2))
        book['W'+NAME]=norm(''.join(w))
    if north:
        n=['']+blob(north,NR,'content/beichao/108760.md').decode().splitlines()
        assert sha('\n'.join(n[10:15])+'\n')==records[2]['SHA256']
        assert '1600弗罗林'in n[28]and '价格上可能有些混乱了'in n[42]and n[32].startswith('平成球圣 于')
        assert n[46].startswith('平成球圣 于')and '攻略'in n[50]
        book['N108760']=norm(''.join(n))
    if n:
        assert n[10].startswith('平成球圣 于')and len(norm(n[12]+n[14]))==7150
        assert '二\\*\\*\\*纪'in n[14]
    if thread:
        assert north,'--thread 须同时指定 --north'
        g=next(json.loads(ll)for ll in gzip.open(thread)if b'108760'in ll and json.loads(ll)['tid']==108760)
        assert proof('posts',posts(g,n))
    assert proof('lines',lines(b,n))
    covered={};mx={}
    for r in read(ROOT/'tulip-hits-507.csv'):
        k=r['对照'];i,j,m=[int(r[l])for l in ('选本归一偏移','对照归一偏移','连续字数')]
        if k in book:assert z[i:i+m]==book[k][j:j+m]
        covered.setdefault(k,set()).update(range(i,i+m));mx[k]=max(m,mx.get(k,0))
    overlap={q['对照']:(int(q['归一命中并集']),int(q['最长连续']))for q in select(ROOT/'overlap-507.csv',K)}
    assert overlap=={k:(len(t),mx[k])for k,t in covered.items()}=={K:(7111,7111),'L2815/3390':(7111,7111),'W'+NAME:(7111,3776),'N108760':(7108,5982)}
    assert covered[K]-covered['N108760']==set(range(5982,5985))
    if full:
        assert str(v)!='-'
        assert proof('related',related(v,p,b))
        full_project(v,b);corpus(v,p,b)
    print(K,'两场7684字及三字差核合。','028原件、七表及分集核合。'if str(v)!='-'else'','北朝原帖核合。'if north else'','固定发文核合。'if thread else'','总集3523件及505基线1659组核合。'if full else'')
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('private',type=Path);a.add_argument('public',type=Path);a.add_argument('stage',type=Path,nargs='?')
    a.add_argument('--all',action='store_true');a.add_argument('--wiki',type=Path);a.add_argument('--north',type=Path);a.add_argument('--thread',type=Path)
    arg=a.parse_args();verify(arg.private,arg.public,arg.stage,arg.all,arg.wiki,arg.north,arg.thread)
