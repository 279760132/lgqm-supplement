"""2178-52 离线复验。私存根或 -、补遗根，可加候选书目录及 --original 原书库根、--page 修订14581存页、--all。可选 --north 北朝及镜像仓库的共同上级目录 --forum 74770原档。"""
import argparse,csv,hashlib,html,io,json,re,subprocess,unicodedata
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
K='2178';B='2178-52'
BASE='03ac76592bd5d9cda3c6a38f38f7aa12c587c317'
OLD='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
ARC='75f1d53c3c675134d6928fbb650325f9b8a0e1ea8809b072bb99068542897bb0'
FP='ef8765847cb768277431c8ca99924b671683214cdfa5f897b70dc43221cb5a07'
M='aa53ee49f317a1ea709f0c47f25b1ed43714b887f3243d06fe5f762d346afd4b'
def git(p,r,f):return subprocess.check_output(['git','-C',str(p),'show',r+':'+f])
def plain(t):return html.unescape(re.sub('<[^>]+>','',t)).strip()
def parse(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def read(f):return parse(f.read_bytes())
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',html.unescape(s)).casefold())
def total(v,b):
    t=norm(b.decode())
    idx,=v.glob('library/*总集/底稿索引.csv')
    short={t[i:i+8]for i in range(len(t)-7)}
    long={t[i:i+15]for i in range(len(t)-14)}
    n=0;hits=[]
    for z in read(idx):
        if not z['文件']:continue
        raw=(idx.parent/z['文件']).read_bytes()
        assert sha(raw)==z['SHA256']
        y=norm(raw.decode('utf-8-sig'));n+=1
        if any(y[i:i+8]in short for i in range(0,len(y)-7,8)):
            if any(y[i:i+15]in long for i in range(len(y)-14)):hits.append((z['卷号'],z['原序']))
    assert sorted(hits)==[('2178','1')],hits
    assert n==3523
    print('历史总集',n)
def longest(s,t):
    low=0;high=min(len(s),len(t))+1
    while high-low>1:
        n=(high+low)//2;index={s[j:j+n] for j in range(len(s)-n+1)}
        if any(t[j:j+n]in index for j in range(len(t)-n+1)):low=n
        else:high=n
    return low
def sha(b):return hashlib.sha256(b if isinstance(b,bytes)else b.encode()).hexdigest()
def build(v,p,stage=None,original=None,page=None,all_files=False,north=None,forum=None):
    def old(f):return git(p,BASE,'sources/cloud/'+f)
    cat={r['编号']:r for r in parse(old('catalog.csv'))}
    jobs={r['编号']:r for r in parse(git(p,BASE,'production/list.csv'))}
    assert B not in jobs and B not in cat
    assert cat[K]['存本SHA256']==M and jobs[K]['可开始制作']=='待核'
    prior=parse(old('scenes-coverage-510.csv'))
    groups={int(r['原序位']):r['选本']for r in prior if r['选本']}
    nums=[52,53];used=set(groups.values())
    assert len(prior)==95 and len(groups)==82 and len(used)==18 and not set(nums)&groups.keys()
    assert set(r['编号']for r in jobs.values()if r['编号'].startswith('2178-'))==used
    assert {n for n,t in groups.items() if jobs[t]['已生成音频']=='是'}=={81,82,83,95,96}
    assert all(jobs[t]['已生成音频']=='未见'for t in used-{K+'-81',K+'-95'})
    assert set(r['页面SHA256']for r in parse(old('snapshot-121.csv'))if r['编号']==K)=={ARC}
    source={int(r['原序位']):r for r in parse(old('series-194.csv'))}
    cov=[['原序位','原题','003起行','003止行','003分件SHA256','选本','处理']]
    private=str(v)!='-'
    if private:
        m=v/'cloud/003/2178'
        raw=(m/'02 整理正文.txt').read_bytes()
        assert sha(raw)==M
        a=['']+raw.decode().splitlines()
        x=(m/'00 原校读稿.txt').read_bytes()
        assert sha(x)=='34d74eb842f87db0d61453f366b812a4e5311172b1cac84c325a69ac66e9d6a0'
        x=['']+x.decode().splitlines()
    for r in prior:
        n=int(r['原序位'])
        assert r['003分件SHA256']==source[n]['003分件SHA256']
        if private:
            assert sha((m/f'分件/{n:03}.txt').read_bytes())==r['003分件SHA256']
        cov.append([n,r['原题'],r['003起行'],r['003止行'],r['003分件SHA256'],B if n in nums else r['选本'],'本批选读'if n in nums else '此前选读'if r['选本']else '保留母集'])
    assert [r[0]for r in cov[1:]if not r[-2]]==[25,35,43,44,69,78,84,86,87,88,93]
    if stage:
        folder=stage/'分章';whole=stage/'02 整理正文.txt';toc=read(stage/'目录.csv')
        entry,=read(stage/'来源与校记.csv')
    else:
        c=p/'sources/cloud';folder=c/'text'/B/'chapters';whole=folder.parent/'manuscript.txt'
        toc=[r for r in read(c/'chapters-513.csv')if r['编号']==B]
        for name in ('catalog','ready'):
            entry,=[r for r in read(c/(name+'.csv'))if r['编号']==B]
            assert entry['存本SHA256']==FP and entry['分类']=='A'
    assert entry['编号']==B and entry['存本SHA256']==FP and entry['署名']=='1452696488'
    parts=[(folder/f'{j:03}.txt').read_bytes()for j in range(1,3)]
    base=b''.join(parts)
    assert len(toc)==2 and base==whole.read_bytes()and sha(base)==FP and len(base)==562
    assert len(''.join(base.decode().split()))==184 and len(norm(base.decode()))==165
    l=['']+base.decode().splitlines()
    assert len(l)==11 and l[1]=='黑历史五十二'and l[8]=='黑历史五十三'
    assert not re.search(r'[*＊�□█]|唱|歌词|曲谱',base.decode())
    if private or original:
        raw=git(original,OLD,'data/wikitext/元老院的黑历史.txt')if original else (m/'01 原页.txt').read_bytes()
        if private:assert raw==(m/'01 原页.txt').read_bytes()
        assert sha(raw)=='4c7384386290447039efebfb0cc9c91acbcd6642458704d0d28f9aeac4afd8e7'
        o=['']+raw.decode().splitlines()
        assert '1452696488'in o[10]and '3896533911'in o[11]and '完结'in o[26]
        assert '总算过半了'in o[622] and '黑历史五十四'in o[651]
        assert not any(t.strip() for t in o[635:640]if '<'not in t)
    if page:
        assert sha(page.read_bytes())==ARC
        w=['']+page.read_text().splitlines()
    lines=[['编号','原序','题或段','旧页行','修订14581行','初校行','003行','513行','字数','行SHA256','旧页','存页']]
    for n,uo,uw,u0,um,us in [(52,626,1047,271,263,1),(53,640,1057,279,271,8),(69,829,1204,351,343,None)]:
        if n==69 and not private:continue
        end={52:3,53:1,69:6}[n]
        q=source[n]
        if us:
            j=n-52;f=toc[j];b=parts[j]
            assert b==('\n'.join(l[us:us+2*end+1])+'\n').encode()
            assert sha(b)==q['003分件SHA256']==f['SHA256']
            assert f['来源']==q['旧页']and f['分件名']==q['分题']
            assert [int(f[k])for k in ('顺序','起行','止行','非空白字符')]==[j+1,us,us+end*2,len(''.join(b.decode().split()))]
            if private:assert b==(m/f'分件/{n:03}.txt').read_bytes()
        for j in range(end+1):
            r=um+j*2;t=l[us+j*2]if us else a[r];oi=uo+(2+2*j if j else 0);wi=uw+(2+j if j else 0)
            if private:assert a[r]==x[u0+2*j]==t
            if private or original:assert o[oi]==(t if j else '=='+t+'==')
            if page:assert plain(w[wi])==t
            if us:lines.append([B,n,j or '题',oi,wi,u0+j*2,r,us+j*2,len(t),sha(t),q['旧页'],q['存页直达']])
    fixes=[['原序','003行','513行','位置','原字或定位','正文改动','解释']]
    for i,pos,key,note in [(3,6,'军官俱乐部','与酒吧、酒肆各本不同'),(5,9,'反对','元老院为政治对象，语序照原稿'),(7,6,'不进','保留拟书出处，另三本没有'),(10,3,'契卡','承接拟书题名，原题头另起'),(10,19,'必须进去','由回避入狱转为主动求捕'),(10,27,'掉水','原型共有的第一种困境'),(10,37,'被群殴','第二种困境'),(10,44,'被债主','第三种困境，追的走投无路原字照留'),(10,63,'打倒','同2594口号，未换用其他版本'),(10,84,'新澳洲','下文交代被送走的结果'),(10,93,'一去不复返','与上铐收尾诸本不同')]:
        assert l[i].startswith(key,pos-1),(i,pos)
        fixes.append([52 if i<8 else 53,(262 if i<8 else 263)+i,i,pos,key,'无',note])
    current={k:old('text/'+k+'/manuscript.txt')for k in ['2594','S0805','S0783','S0784','S0785']}
    assert all(sha(b)==cat[k]['存本SHA256']for k,b in current.items())
    assert jobs['S0805']['已生成音频']=='是'and '9/9'in jobs['S0805']['制作范围']
    assert jobs['S0784']['已生成音频']==jobs['S0785']['已生成音频']=='是'
    x5,=[r for r in parse(old('chapters-050.csv'))if r['编号']=='S0805'and int(r['顺序'])==5]
    assert int(x5['起行'])<=37 and int(x5['止行'])>=39
    assert sha(old('text/S0805/chapters/005.txt'))==x5['SHA256']
    x5t=norm(current['S0805'].decode());t=norm(base.decode())
    assert x5t[277:310]==t[15:48]and longest(x5t,t)==33
    assert t[15:48]==norm(l[3][10:]+l[5][:9])
    assert longest(t,norm(current['S0783'].decode()))<15
    result={'cells-lines':lines,'cells-coverage':cov,'cells-edits':fixes}
    if not private:return result
    tokens=[norm(z.decode().split('\n',1)[1])for z in parts]
    proj=[['编号','项目范围','条数','第52题连续同文字数','第53题连续同文字数','依据']]
    keys=('元老院的黑历史','1452696488','3896533911','不进契卡牢房','你必须进去','新澳洲殖民地从此',FP[:12],M[:12])+tuple(sha(u)[:12]for u in parts)
    root=v/'records/audio'
    tables={f.name:read(f)for f in root.glob('*.csv')}
    tables['投稿记录']=json.loads((root/'投稿记录.json').read_text())
    for pat,title in [('*/*复核/成品排重.csv','成品排重'),('*/*十四辑/已制核查.csv','旧排除'),('*/*复核/制作候选与排除.csv','制作候选与排除')]:
        f,=v.glob(pat)
        tables[title]=[r for r in read(f)if title!='制作候选与排除'or r['安排']in ('已有成品记录','与正篇重合，单列留档','平行版本','异文留档')]
    for title,rs in sorted(tables.items()):
        assert not any(any(key in txt for key in keys)for r in rs for txt in [norm(str(r))]),title
        proj.append([B,title,len(rs),'','','书名、同署、角色、分题关键词、帖号与指纹未见对应成品'])
    assert len(tables)==10
    assert {k for k,r in jobs.items() if any(key in norm(str(r))for key in keys)}==used|{K}
    for k in sorted(used|{'2867','2594','S0783','S0805','S0784','S0785','S0890','S0894','S0933','S0934','S0935','2854','F11'}):
        digest=cat[k]['存本SHA256']
        if k!='2867':b=old('text/'+k+'/manuscript.txt')
        else:
            b=next(z.read_bytes()for z in (v/'cloud').glob('*/'+k+'/*.txt')if sha(z.read_bytes())==digest)
        assert sha(b)==digest,k
        z=norm(b.decode());lengths=[longest(t,z)for t in tokens]
        assert max(lengths)==33 if k=='S0805' else max(lengths)<15,(k,lengths)
        proj.append([B,k,1,*lengths,cat[k]['作品']+'，项目音频'+jobs[k]['已生成音频']])
    result['cells-project']=proj
    if all_files:total(v,base)
    if north:cross(result,old,cat,v,m,north,forum,original)
    return result
import html,re
def comparedump(blob):
 data=['']+re.sub(r'<[^>]*>','',html.unescape(blob)).splitlines()
 start=[(int(q[1]),i)for i,x in enumerate(data)if (q:=re.match(r'^\s*(\d{1,2})(?:[.、：。），,]|(?=\s*抓获))',x))]
 out={}
 for(n,i),(_,k)in zip(start,start[1:]+[(999,len(data))]):
  if n==10:continue
  j=i+(n==72)if 70<=n<=80 else k-1
  while j>i and not data[j].strip():j-=1
  out[n]=(i,j,[z.strip() for z in data[i:j+1]if z.strip()])
 return out
def comparemd(blob,stop):
 result={};m=0
 for i,t in enumerate(blob.splitlines(),1):
  if i<14 or i>stop or not t:continue
  for k in re.split(r'(?=\*\*70\.)',t):
   x=k.split('![](')[0].replace('*','').replace('\\','').strip()
   q=re.match(r'^(\d{1,2})(?:[.、：。），,]|(?=\s*抓获))',x)
   if q:m=int(q[1])
   if m==10 or not x or (70<=m<=80 and not q and not x.startswith('是的,')):continue
   r=result.setdefault(m,[i,i,[]])
   r[1]=i;r[2].append(x)
 return result
def cross(result,old,cat,v,m,north,forum,original):
    from difflib import SequenceMatcher
    from urllib.parse import unquote
    pref='https://github.com/lzjluzijie/'
    ba='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
    mb='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
    site=pref+'beichao/blob/'+ba+'/content/beichao/'
    extra=pref+'lgqm-sjk/blob/'+mb+'/content/9025/'
    def pair(n):
        s=git(north/'beichao',ba,'content/beichao/'+str(n)+'.md')
        t=git(north/'lgqm-sjk',mb,'content/9025/'+str(n).zfill(6)+'.md')
        return s.decode(),t.decode()
    one,two=pair(74770)
    assert '不食美麦闻一多'in one.splitlines()[4]and '2012-10-23'in one.splitlines()[11]
    data=comparemd(one,568);other=comparemd(two,502)
    num=set(range(1,82))-{10,32}
    assert set(data)==set(other)==num
    if forum:
        f=json.loads(forum.read_text())
        assert f['tid']==74770 and f['posts'][0]['pid']==1647449
        first=comparedump(f['posts'][0]['content'])
        assert set(first)==num
    series={int(x.stem):norm(x.read_text().split('\n',1)[1])for x in sorted((m/'分件').glob('*.txt'))}
    assert len(series)==95
    registry={}
    for i,t in series.items():
        for off in range(len(t)-1):registry.setdefault(t[off:off+2],set()).add(i)
    checks=[['首帖题号','北朝起','北朝止','镜像起','镜像止','可比范围','归一字数','归一SHA256','最长连续同文字数','并列2178题号','结论','北朝','镜像']]
    lookup={}
    def renumber(s):return re.sub(r'^[0-9]{1,2}(?:[.。，,]|(?=\s*抓获))','',s)
    for i in sorted(data):
        l,r,text=data[i];a,b,u=other[i]
        x=norm(renumber(''.join(text)))
        assert x==norm(renumber(''.join(u))),i
        if forum:assert x==norm(renumber(''.join(first[i][2]))),i
        lookup[i]=x
        best=1;entities=set()
        for s in range(len(x)-1):
            for n in registry.get(x[s:s+2],()):
                if x[s:s+best]not in series[n]or s+best>len(x):continue
                while s+best<len(x)and x[s:s+best+1]in series[n]:
                    best+=1;entities.clear()
                entities.add(n)
        if best==1:entities={n for n,y in series.items() if not set(x).isdisjoint(y)}
        if not entities:best=0
        assert best<6 or (i,best)in [(5,7),(8,33)],(i,best)
        note={1:'大会识敌，与68题睡过撤职不同',5:'69题同一问答结构',6:'53题只共有落水获救母题',8:'52题问答中段连同33字',11:'照片题注，与81、83题养猪故事不同',28:'影院强迫鼓掌，与79题演说伴舞不同',40:'校内提问，与90题经费和纪念碑事件不同',69:'节能会议，与50题竞选配给不同'}.get(i,'图内未核'if 70<=i<=80 else '未见另可认定的同一事件')
        checks.append([i,l,r,a,b,'题图文字'if 70<=i<=80 else '文字',len(x),sha(x),best,'、'.join(map(str,sorted(entities))),note,site+f'74770.md#L{l}-L{r}',extra+f'074770.md#L{a}-L{b}'])
    result['cells-cross']=checks
    row={i:['']+old('text/'+i+'/manuscript.txt').decode().splitlines()for i in ['2594','S0805']}
    row['S0783']=['']+(v/'cloud/024/S0783/02 整理正文.txt').read_text().splitlines()
    row[K]=['']+(m/'02 整理正文.txt').read_text().splitlines()
    s1,s2=pair(743722);s1=['']+s1.splitlines();s2=['']+s2.splitlines()
    assert '火星后继者'in s1[10] and 'LONGBEST'in s1[196]
    assert s1[54:57]==s2[48:51]==row['S0783'][33:36]
    assert s1[108]==s2[102]=='1'+row['S0783'][177]
    early={(r['期'],r['原号']):r for r in parse(old('early-items-058.csv'))}
    for it,d in [(('1','7'),'S0805:37–39'),(('2','6'),'2594:31–35'),(('4','5'),'2594:43–51')]:
        assert early[it]['对照']==d and not early[it]['选稿行']
    chapter=[['2178原序','对照本','对照原号','核对稿行','来源行','归一字数','归一SHA256','与2178同题最长连续','2178起点','对照起点','对照与判断','来源']]
    def record(n,k,title,at,address,x,note,url):
        t=series[n];best=SequenceMatcher(None,t,x,autojunk=False).find_longest_match()
        chapter.append([n,k,title,at,address,len(x),sha(x),best.size,best.a,best.b,note,url])
        if k!=K:assert x!=t
    indices=[
        (52,K,'52',265,269,630,634,'军官俱乐部和元老院，问答后有拟书出处'),
        (52,'S0783','1期7',33,35,103,105,'酒吧和元老院，答语少对字。第058批已择S0805'),
        (52,'S0805','5',37,39,73,75,'酒肆和反明，问答无拟书题署。九集音频齐'),
        (53,K,'53',273,273,644,644,'三种求救处境，送往新澳洲。与上题不进牢房反向'),
        (53,'2594','5',31,35,74,78,'长者与契卡，口号同，末为上铐'),
        (53,'S0783','2期6',177,177,251,251,'广州旧士绅与警察，换为点名，末为上铐。第058批择2594'),
        (69,K,'69',345,355,833,843,'台湾认侄，文总赶走荷兰人，追问髡贼后有三个句点。留母集'),
        (69,'2594','7',43,51,88,96,'珠江认外甥，文德嗣击垮伪明，追问髡贼。现选'),
        (69,'S0783','4期5',279,289,363,373,'西班牙认外甥，文德嗣赶跑腓力四世，追问鞑靼人。第058批择2594')]
    for n,k,no,l,r,u,w,note in indices:
        url=cat[k]['来源'].split('#')[0]
        text=norm(renumber(''.join(row[k][l:r+1])))
        if original:
            ff=git(original,OLD,unquote(url.split(OLD+'/')[1])).decode().splitlines()
            assert norm(renumber(''.join(ff[u-1:w]).replace("'''",'')))==text,(n,k)
        if k==K:assert text==series[n]
        record(n,k,no,f'{l}–{r}',f'{u}–{w}',text,note,url+f'#L{u}-L{w}')
    for n,i,note in [(52,8,'酒吧和反澳宋，未署拟书'),(53,6,'老者与警察，口号无万恶的，末为上铐'),(69,5,'澄迈认外甥，马前卒赶跑贪官，追问髡匪')]:
        l,r,t=data[i]
        record(n,'北朝74770',i,'',f'{l}–{r}',lookup[i],note,site+f'74770.md#L{l}-L{r}')
    for n,i,l,r,note in [(52,7,54,56,'与S0783第一期第7则同文，非S0784已制回帖'),(53,16,108,108,'与S0783第二期第6则仅编号不同，非S0784已制回帖')]:
        record(n,'北朝743722',i,'',f'{l}–{r}',norm(renumber(''.join(s1[l:r+1]))),note,site+f'743722.md#L{l}-L{r}')
    result['cells-variants']=[chapter[0],*sorted(chapter[1:],key=lambda y:y[0])]
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    for k in ('private','public'):ap.add_argument(k,type=Path)
    ap.add_argument('stage',type=Path,nargs='?')
    for k in ('original','page','north','forum'):ap.add_argument('--'+k,type=Path)
    ap.add_argument('--all',action='store_true')
    args=ap.parse_args()
    if str(args.private)=='-'and(args.all or args.north):ap.error('--north 与 --all 均需私存根')
    if args.forum and not args.north:ap.error('--forum 需要 --north')
    for name,rows in build(args.private,args.public,args.stage,args.original,args.page,args.all,args.north,args.forum).items():
        with Path(__file__).with_name(name+'-513.csv').open(encoding='utf-8-sig',newline='')as f:
            assert list(csv.reader(f))==[list(map(str,r))for r in rows],name
        print(name,len(rows)-1)
    print('2178-52 两题184字。母集已选84，余11。')
