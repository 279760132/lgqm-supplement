"""499复验。参数私库根目录或 -、公库根目录、可选暂存分书目录。--all 需私库与496历史。--north 另核北朝库，--thread 复核其原始归档。"""
import argparse,csv,hashlib,html,io,re,subprocess,unicodedata
from pathlib import Path
from urllib.parse import unquote,urlsplit
import gzip,json
from difflib import SequenceMatcher
BASE='65ff7971cd23ac975f7b01ac6ae220928a76671f'
A=K='2661';NAME='真相';AUTHOR='bart / 举个栗子'
NR='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa';WR='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
H='8449ccf00786f14ade101ccd0673040348c304c6b0ffe020ef0b610b04a146da'
F='44faa9c56d1e20ef57385553bc3252c2271dd978e6dd351e9a5685f249fc55dc'
NURL='https://github.com/lzjluzijie/beichao/blob/'+NR+'/content/beichao/763205.md'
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
        if k==K:
            assert y[:15931]+y[16421:]==t; same.append(k);continue
        if any(y[i:i+8]in short for i in range(0,len(y)-7,8)):
            if any(y[i:i+15]in long for i in range(len(y)-14)):
                same.append((k,r['原序'],sha(raw),*longest(t,y)))
    assert same==[K],same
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
    assert len(ref)==1650 and len(chapters)==3
    t=norm(b.decode());small={t[i:i+8]for i in range(len(t)-7)};big={t[i:i+15]for i in range(len(t)-14)}
    n=0;hits=[]
    for key,i,h,method,data in lib['entries'](v,c,ref,chapters):
        y=norm(data.decode('utf-8-sig'));n+=1
        if any(y[i:i+8]in small for i in range(0,len(y)-7,8)):
            if any(y[i:i+15]in big for i in range(len(y)-14)):hits.append((key,*longest(t,y)))
    assert n==1653 and hits==[(K,0,0,24976)],(n,hits)
def blob(repo,rev,file):
    return subprocess.check_output(['git','-C',repo,'show',rev+':'+file])
def proof(kind,lines):
    return [list(r.values())for r in read(ROOT/f'truth-{kind}-499.csv')]==[list(map(str,r))for r in lines]
PAGES=[(14,18,26,104),(220,220),(256,264,270,338),(344,348),(408,508),(582,722),(746,746),(776,800)]
def raw(i,n):
 rr=PAGES[i]
 q=''.join(''.join(n[j:z+1])for j,z in zip(rr[::2],rr[1::2]))
 q=re.sub(r'^本帖最后由 bart 于 .*? 编辑 ','',q)
 q=re.sub(r'^第[一二三四五六七八]章','',q)
 return q
def get(i,parts):
 return ''.join(parts[i].decode().splitlines()[3 if i==0 else 1:])
ZH='39913514 40016388 40026967 40144573 40252266 40275030 40405615 40485010'.split()
ROLES=['交通事故引出程兴等人的身份疑点','林健、简思分头核档，线索指向汤布乐','记者追查政治调查及律师费','广州案现场的支票与临高案人物相连','追查名单并访知情人，附注另列','报道与核款，收到停报劝告','继续采访，黄瑾确认金额，程永昕接听电话','核实、采纳、播发、报界冷遇和新任副部长亮相']
def trace(parts,n=None):
    notes=iter(['大部份与大部分异字','旧页无骑车动作','律师费旧页两见350，北朝先40后350','追问钱的来源与用途，前段','同处后段','初猜30与300','再猜300与3000','旧页明示谈话绕开尚羽','元老与远老异字','旧页补全因此后的内心独白','第八章后42段，独见旧页长本'])
    details=[];chapters=[]
    for i,y in enumerate(parts):
        a=norm(get(i,parts));c=norm(raw(i,n));equal=0
        for op,j,k,l,m in SequenceMatcher(None,a,c,False).get_opcodes():
            if op=='equal':equal+=k-j;continue
            details.append([K,i+1,j,k,l,m,sha(a[j:k]),sha(c[l:m]),next(notes)])
        chapters.append([K,i+1,'https://zhuanlan.zhihu.com/p/'+ZH[i],'、'.join(str(j)+'至'+str(k)for j,k in zip(PAGES[i][::2],PAGES[i][1::2])),len(a),len(c),equal,sha(a),sha(c),ROLES[i]])
    assert len(details)==11 and details[-1][2:6]==[1060,3034,1032,1032]
    return chapters,details
def posts(g,n):
    heads=[j for j,ll in enumerate(n)if ll.endswith(' 发表了：')]
    for no,key in zip([1,2,15,19,20,21,29,30,34,37,41],'1123345附678'):
        h=heads[no-1];z=heads[no]-4;assert n[h].startswith('bart 于')
        p=g['posts'][no-1];s=p['content'];assert p['uid']==g['author']
        y=norm(html.unescape(re.sub('<[^>]*>','',re.sub(r'(?is)<i class="pstatus".*?</i>','',s))).strip())
        u=norm(re.sub('^本帖最后由 bart 于 .*? 编辑 ','',''.join(n[h+2:z+1])))
        assert y==u and len(u)>0
        yield [K,key,no,p['pid'],h,z,len(y),sha(s),sha(y),NURL+f'#L{h}-L{z}']
def receipts(v):
    for k in ('全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json'):
        p=v/'records/audio'/k;data=p.read_bytes();s=data.decode('utf-8-sig')
        assert not any(y in s for y in ['bart','举个栗子','763205','程永昕','林健','简思','临央台']+ZH)
        yield [k,sha(data),0,s.count('真相'),s.count(K)]
def episodes(v,b):
    lg=v/'library/临高启明同人底稿总集';videos=read(v/'records/audio/逐集视频.csv');idx=read(lg/'底稿索引.csv')
    vk={(r['卷号'],r['分P']):r for r in videos if '真相'in r['标题']}
    assert set(vk)=={('1001','73'),('1001','101'),('1011','20')}
    assert [j for j,r in enumerate(idx,2) if '真相'in r['篇名']]==[74,102,953,3230,3231,3304]
    for j,ep in [(74,'73'),(102,'101'),(953,'20'),(3231,''),(3304,'')]:
        r=idx[j-2];k=r['卷号'];video=vk.get((k,ep),{});data=(lg/r['文件']).read_bytes()
        assert sha(data)==r['SHA256']
        i,z,m=longest(norm(b.decode()),norm(data.decode('utf-8-sig')));assert m<15
        yield [K,k,j,r['原序'],r['篇名'],ep,video.get('BV',''),video.get('CID',''),sha(data),i,z,m]
def clean(s):
    return html.unescape(re.sub(r"<[^>]*>|''+|^=+|=+$",'',s.strip())).strip()
def original(w,b,ann):
    assert 'bart'in w[7]and '763205'in w[8]and '举个栗子'in w[16]and '未完结'in w[33]
    assert [re.search('/p/([0-9]+)',w[i])[1]for i in range(17,25)]==ZH
    x=['']+b.decode().splitlines()
    assert [clean(w[j])for j in range(695,724)if clean(w[j])]==ann.decode().splitlines()[::2]
    rr=[(i,clean(s))for i,s in enumerate(w)if 42<=i<=1107 and not 695<=i<=723 and clean(s)]
    assert len(rr)==490
    for h,(i,y)in enumerate(rr):
        if i==932:y=y[:-1]+'”';assert h*2+1==809 and w[i].endswith('?“')
        if i==1045:y=y.replace('官员之间“每次','官员之间每次');assert h*2+1==917
        assert y==x[h*2+1],(i,h*2+1)
    return rr
NOTES=[
('3','水门事件改编。原帖第12行另有故事时间说明。'),
('15 17 29','出百仞城南行往临高县城，林健从县城向北，方向相反有据。'),
('59 459 475 665','临高广播电台、临高中央广播电台与临央台均保留。'),
('131 731','南京南为两处同写，保留末字。'),
('199 227 859','三处省略号分别保留原停顿。'),
('375 377','律师费先报350再传超过350。北朝328作40，330作350，不跨本替换。'),
('399 401 449 513','广州案现场、羊城银行支票、程兴和程永昕各有指向。'),
('513 517 665 731','百仞城至临高县、百临、临百、临-百依次照存。'),
('613','选本问来源，北朝506问用途，按选本。'),
('641','有是按存字，语意或为又是，无异本确证。'),
('665','新闻稿为情节的一部分，保留原位置。'),
('677 679 681 683 685 687 689','30转300，两次摇头与两次加零是问答，末点头，均保留。'),
('705 849 851 879','四处3万，支持上文300再加两个零。'),
('809','旧932末开引号改闭，沿092。'),
('861','打的的简思，前一个的是打车动宾词末字，后一个是结构助词。'),
('887 891','旧页有绕开尚羽及因此后独白。北朝796戛止后接电话核实段。'),
('895 897 909','核实后次日上午交稿，尚羽决定亲自署名播发。'),
('917','旧1045去官员之间后第二个开引号，沿092。'),
('957','在缓缓地吐出来，语意或为再，保留原字。'),
('973 977 979','播发、舆论反应及人事结果，报道事件收束。')]
def notes(x,w):
    for lines,why in NOTES:
        for j in map(int,lines.split()):
            yield [K,j,w[(j-1)//2][0],len(''.join(x[j].split())),sha(x[j]),why]

HASHES={'truth-chapters-499.csv': '4ace6fab9fa15916805c3f0e66c1169ff3aada26396baf009f0e87be236607b2', 'truth-episodes-499.csv': 'e750dfac5636ff50ad6b4cd28b16eaaaed11ecbdd39c0439ad673834a604c1fa', 'truth-hits-499.csv': '6a5edf66b9329e4c48fa9500fcd7b543a10932d242fab69327db7eb32ce6b25c', 'truth-notes-499.csv': 'ae9cedf93b518f2ee7095ab1269170369ebb63d74b932e594f07b0f82e1f6cf3', 'truth-posts-499.csv': 'e7d8be6d986672dc808d0a0f113fa7789681481e8183c9aa55214adcb1a825c6', 'truth-receipts-499.csv': '504d9ad200ba7b14bda38f6981812a1a0ee81151f9a93affa6c4f38880dc6d4d', 'truth-variants-499.csv': '77c086e68d864c39b8cdb4b8f29e95ebad8f3deb67eff9aba11909c6c786e635'}
def verify(v,p,stage=None,full=False,north=None,thread=None,wiki=None):
    if not __debug__:raise SystemExit('请启用断言')
    c=p/'sources/cloud'
    if stage:
        b=(stage/'02 整理正文.txt').read_bytes()
        f=stage/'分章';ann=(stage/'附录/001.txt').read_bytes()
        chapters=read(stage/'目录.csv');ax=read(stage/'附录目录.csv')
        data=select(stage/'来源与校记.csv',K);assert len(data)==1
    else:
        parent=c/'text'/K
        b=(parent/'manuscript.txt').read_bytes()
        f=parent/'chapters';ann=(parent/'annex/001.txt').read_bytes()
        chapters=select(c/'chapters-499.csv',K);ax=select(c/'annex-499.csv',K)
        data=select(c/'catalog.csv',K)+select(c/'ready.csv',K);assert len(data)==2
        now,=select(p/'production/list.csv',K)
        assert now['可开始制作']=='是'and H.startswith(now['版本指纹'])and len(now['版本指纹'])>=12
    assert sha(b)==H and length(b)==28216 and sha(ann)==F and length(ann)==549
    assert all(r['作品']==NAME and r['署名']==AUTHOR and r['存本SHA256']==H and r['分类']=='A'for r in data)
    assert chapters==select(ROOT/'chapters-499.csv',K)==select(c/'chapters-092.csv',K)
    assert ax==select(ROOT/'annex-499.csv',K)==select(c/'annex-092.csv',K)
    assert len(ax)==1 and len(chapters)==8 and len(list(f.glob('*.txt')))==8
    assert re.findall(r'^(\d+)：',ann.decode(),re.M)==list(map(str,range(1,13)))
    x=['']+b.decode().splitlines();z=norm(b.decode());pieces=[]
    assert len(x)==980 and len(z)==24976 and not any(x[2::2]) and all(x[1::2])
    assert not re.search('[*＊□■�]',b.decode())and all(y.count('“')==y.count('”')for y in x)
    assert [i for i,y in enumerate(x)if y and x.count(y)>1]==[199,227,681,683,685,687,859]
    assert '改编自水门事件'in x[3]and '播发'in x[973]and '宣传部副部长'in x[979]
    assert all('3万'in x[j] for j in [705,849,851,879])
    assert len(norm(''.join(x[897:])))==1974 and len(''.join(''.join(x[897:]).split()))==2262
    for j,(r,a,h,num) in enumerate(zip(chapters,[1,135,263,387,515,617,755,871],[134,262,386,514,616,754,870,979],[43,57,58,47,47,69,36,40]),1):
        q=(f/f'{j:03}.txt').read_bytes()
        assert q==b''.join(b.splitlines(True)[a-1:h])
        assert [int(r[k])for k in ['顺序','起行','止行','非空白字符']]==[j,a,h,length(q)]
        assert sha(q)==r['SHA256']and x[a]==r['分件名']=='第'+'一二三四五六七八'[j-1]+'章'
        assert q.decode().count('“')==num
        pieces.append(q)
    assert b''.join(pieces)==b
    for file,h in HASHES.items():
        assert sha((ROOT/file).read_bytes())==h,file
    for row in select(ROOT/'truth-notes-499.csv',K):
        y=x[int(row['选本行'])];assert sha(y)==row['行SHA256'] and len(''.join(y.split()))==int(row['非空白字符'])
    for j,row in enumerate(select(ROOT/'truth-chapters-499.csv',K)):
        t=norm(get(j,pieces));assert sha(t)==row['选本归一SHA256']
    records=select(ROOT/'witnesses-499.csv',K)
    assert records==select(c/'witnesses-092.csv',K)
    w=n=g=None;books={K:z}
    if str(v)!='-':
        d=v/'cloud/092'/K
        assert (d/'02 整理正文.txt').read_bytes()==b and (d/'附录/001.txt').read_bytes()==ann
        assert all(y==(d/f'分章/{i:03}.txt').read_bytes()for i,y in enumerate(pieces,1))
        assert read(d/'目录.csv')==chapters and read(d/'附录目录.csv')==ax
        for r in records:assert sha((d/'对照'/(r['版本']+'.txt')).read_bytes())==r['SHA256']
        w=['']+(d/'对照/旧页原档.txt').read_text().splitlines()
        assert proof('receipts',receipts(v)) and proof('episodes',episodes(v,b))
        store=v/'library/临高启明同人底稿总集';r=read(store/'底稿索引.csv')[3228]
        data0=(store/r['文件']).read_bytes()
        assert data0==(d/'00 存本.txt').read_bytes() and r['SHA256']==sha(data0)
        u=norm(data0.decode('utf-8-sig'))
        assert u==z[:15931]+norm(ann.decode())+z[15931:];books['L2661/3230']=u
    if wiki:
        ww=['']+blob(wiki,WR,'data/wikitext/真相.txt').decode().splitlines()
        if w:assert w==ww
        w=ww
    if w:
        books['W真相']=norm(''.join(w))
        assert proof('notes',notes(x,original(w,b,ann)))
    if north:
        n=['']+blob(north,NR,'content/beichao/763205.md').decode().splitlines()
        books['N763205']=norm(''.join(n))
        assert '水门事件'in n[12] and '长江以南'in n[12] and n[796].endswith('因此')
        for r in records[1:]:
            i,j=map(int,re.search('#L([0-9]+)-L([0-9]+)',r['来源']).groups())
            assert sha('\n'.join(n[i:j+1])+'\n')==r['SHA256']
        cc,dd=trace(pieces,n)
        assert proof('chapters',cc) and proof('variants',dd)
    if thread:
        assert n,'--thread 需同时指定 --north'
        g=next(json.loads(ll)for ll in gzip.open(thread)if b'763205'in ll and json.loads(ll)['tid']==763205)
        assert proof('posts',posts(g,n))
    coverage={};longs={}
    for q in read(ROOT/'truth-hits-499.csv'):
        i,j,m=map(int,[q['选本归一偏移'],q['对照归一偏移'],q['连续字数']]);k=q['对照']
        if k in books:assert z[i:i+m]==books[k][j:j+m],(k,i,j,m)
        coverage.setdefault(k,set()).update(range(i,i+m));longs[k]=max(m,longs.get(k,0))
    overlap={q['对照']:(int(q['归一命中并集']),int(q['最长连续']))for q in select(ROOT/'overlap-499.csv',K)}
    assert overlap=={k:(len(t),longs[k])for k,t in coverage.items()}and len(overlap)==4
    assert (min(coverage['N763205']),max(coverage['N763205']))==(13,23001)
    assert overlap['N763205']==(22938,3270)and overlap['W真相']==(24942,3472)
    if full:
        assert str(v)!='-'
        hist=list(csv.DictReader(io.StringIO(blob(p,BASE,'production/list.csv').decode('utf-8-sig'))))
        assert len(hist)==2227 and [r['已生成音频']for r in hist if r['编号']==K]==['未见']
        full_project(v,b);corpus(v,p,b)
    print(K,'八章、正文28216字及附注549字核合。','私档、七表核合。'if str(v)!='-'else'','北朝存页核合。'if n else'','发文号及原档核合。'if g else'','总集3523件及496基线1653组核合。'if full else'')
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('private',type=Path);a.add_argument('public',type=Path);a.add_argument('stage',type=Path,nargs='?')
    a.add_argument('--all',action='store_true');a.add_argument('--north',type=Path);a.add_argument('--thread',type=Path);a.add_argument('--wiki',type=Path)
    arg=a.parse_args();verify(arg.private,arg.public,arg.stage,arg.all,arg.north,arg.thread,arg.wiki)
