"""427 离线核查。传私库、公库、可选暂存records/2809目录。私库参数为 - 时仅核公开证据。"""
import argparse,csv,hashlib,html,io,re,subprocess,unicodedata,gzip,json
from pathlib import Path
from urllib.parse import unquote,urlsplit
BASE='a9456e5756092e9646cf0b0e92e3780282424814'
NR='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
K='2809';AUTHOR='btiger333';NAME='远在小河对岸'
H='9b8ce544adfc71064f418823ee899c104c77177bf9f5f7a82b5e2009ec926576'
W='1eda269172ee3cdbf5c64d0c8ebd835f51b97ac63a08f6c9675de6679b14ff97'
F='23de02e9ee5c54198eed2ecd891af662046b8736d5bee07f0f2d07dce2affa6d'
ROOT=Path(__file__).resolve().parent
KEYS=[NAME,'远在小河','小河对岸','小河的对岸',AUTHOR,'马门一走狗','779681','5934322729','张秉德','岙苏珂传','远在小河對岸','远在河对岸']
# 发文顺序、PID、署名行、北朝正文、旧页、038文本。末个非空白行为闭区间终点。
RANGES=[
(2,12518392,16,26,188,79,241,1,163),
(3,12518414,192,198,414,245,461,165,371),
(4,12518435,418,424,660,465,701,373,607),
(6,12518450,670,676,778,705,807,609,709),
(7,12518463,782,788,974,811,1001,711,889),
(8,12518526,978,984,1192,1005,1313,891,1187),
(10,12518671,1202,1208,1224,1317,1443,1189,1309)]
POSTS=[(1,12518359,10,12,'前言和最初使用条件')]+[(j,p,h,y,'正文发文'+str(i))for i,(j,p,h,x,y,*_)in enumerate(RANGES,1)]+[(43,12793355,1436,1438,'询问临高启明公众号转载'),(49,12892685,1476,1484,'作者答允该次请求')]
def sha(b):return hashlib.sha256(b if isinstance(b,bytes)else b.encode()).hexdigest()
def read(p):
    with p.open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def sel(p):return [r for r in read(p)if r['编号']==K]
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',html.unescape(s)).casefold())
def strip(s):return ''.join(s.split())
def link(x,y):return f'https://github.com/lzjluzijie/beichao/blob/{NR}/content/beichao/779681.md#L{x}-L{y}'
def git(p,ref):return subprocess.check_output(['git','-C',p,'show',ref])
def receipts(v):
    folder=v/'records/audio'
    for name in ('全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json'):
        data=(folder/name).read_bytes()
        assert not any(t in data.decode('utf-8-sig')for t in KEYS)
        yield [K,name,sha(data),0]

def postdata(thread,n):
    with gzip.open(thread)as f:g=next(z for y in f if b'779681'in y for z in [json.loads(y)]if str(z['tid'])=='779681')
    assert len(g['posts'])==49 and NAME in g['title']and '已完结'in g['title']
    assert [j for j,p in enumerate(g['posts'],1)if p['uid']==g['author']]==[j for j,*_ in POSTS if j!=43]
    for no,pid,by,last,note in POSTS:
        p=g['posts'][no-1];auth=AUTHOR if no!=43 else 'xuelindiao'
        assert p['pid']==pid and auth+' 于 '+p['post_time'] in n[by]
        h=re.sub(r'(?is)<blockquote.*?</blockquote>|<i class="pstatus".*?</i>','',p['content'])
        text=strip(html.unescape(re.sub(r'<[^>]*>','',h)))
        if 2<=no<=10:
            st=next(r[3]for r in RANGES if no==r[0])
            assert text==(NAME if no==2 else '')+strip(''.join(n[st:last+1]))
            assert not re.search(r'(?i)<img|<audio',h)
        elif no==1:
            assert '网络刊载仅授权' in text and '涉及其他，请联系作者本人' in text
        elif no==43:assert '临高启明公众号' in text
        else:assert '没问题' in text and '临高启明公众号'in p['content']
        ed=n[by+2].split('于 ')[-1].split(' 编辑')[0] if n[by+2].startswith('本帖最后由')else ''
        yield [K,no,pid,auth,p['post_time'],ed,by,last,sha(p['content']),note,link(by,last)]

def north(t):
    n=['']+git(t,NR+':content/beichao/779681.md').decode().splitlines()
    assert '已完结'in n[4]and '修改'in n[4]and AUTHOR in n[5]
    assert NAME==n[22].strip('*')
    assert '本文网络刊载仅授权北朝论坛、临高启明百度贴吧' in n[12]
    assert '吹牛者'in n[12] and '涉及其他，请联系作者本人'in n[12]
    assert n[1224].strip()=='(全文完)' and '临高启明公众号'in n[1438]and n[1480].strip('> ')==n[1438]and '没问题'in n[1484]
    return n

def original(raw):
    assert sha(raw)==W
    w=['']+raw.decode().splitlines()
    assert AUTHOR in w[7]and AUTHOR in w[10]and '779681'in w[8] and '5934322729'in w[11]
    assert '未完结'in w[26]and '网络刊载仅授权'in w[59] and '吹牛者'in w[61]and '涉及其他'in w[63]
    assert w[1443]=='(全文完)'and not any(t.startswith('==')for t in w[79:1444])
    return w

def parts(b,src,w=None,n=None,directory=None,files=None):
    assert sha(b)==H and len(b)==141463
    s=b.decode();lines=s.splitlines(keepends=True)
    assert len(lines)==1309 and len(strip(s))==46726 and len(norm(s))==41231
    assert len(set(t.strip()for t in lines if t.strip()))==655
    assert [j for j,t in enumerate(lines,1) if t.count('“')!=t.count('”')]==[799,1109,1113]
    assert not re.search('[＊*□�×]|[Xx]{2,}',s)
    cursor=0;pos=0
    for no,(j,pid,by,u,z,x,y,i,h)in enumerate(RANGES,1):
        hi=h+int(no<7)
        assert cursor==i-1
        block=''.join(lines[i-1:hi]);raw=block.encode()
        assert b[pos:pos+len(raw)]==raw
        if files is not None:files.append(raw)
        cursor=hi;pos+=len(raw)
        if w:assert [t for t in w[x:y+1]if t.strip()]==[t for t in block.splitlines()if t.strip()]
        if n:assert strip(''.join(n[u:z+1]))==strip(block)
        url=link(u,z)
        if directory is not None:directory.append([K,no,f'北朝第{no}次正文发文（{pid}）',i,hi,len(strip(block)),sha(raw),url])
        yield [K,no,pid,i,h,hi,x,y,u,z,block.count('\n'),len(strip(block)),len(norm(block)),len(raw),sha(raw),sha(strip(block)),url,src+f'#L{x}-L{y}']
    assert cursor==len(lines)and pos==len(b)

def review(b,w=None,n=None):
    a=['']+b.decode().splitlines()
    points=[(193,275,228,'比喻，不作引唱处理'),(739,839,816,'谈姓名，留原位核读'),(799,903,880,'说书开引，801停顿，803再开后闭，按跨段引语保留'),(801,907,884,'双省略独行，北朝同下段合行'),(803,909,884,'说书续段含内引，闭引结束'),(917,1035,1014,'送丧叙事内四段零散引唱，仅记位置与指纹，使用另核'),(923,1041,1020,'前段场景延续，按原位核读'),(1033,1153,1132,'描写性比喻'),(1109,1235,1182,'开引未闭，1111转为旁听者内心，建议1109末试补闭引'),(1111,1237,1182,'叙述者插语，未加引号'),(1113,1239,1182,'再次开引未闭，1115转入叙述，建议1113末试补闭引')]
    for row,wi,ni,why in points:
        s=a[row]
        if w:assert s==w[wi]
        if n:assert strip(s)in strip(n[ni])
        yield [K,row,wi,ni,1,len(s),sha(s),why,link(ni,ni)]
        if row==917:
            for p,q in [(89,90),(93,95),(98,99),(110,115)]:
                assert s[p-2]=='“'and s[q]=='”'
                yield [K,row,wi,ni,p,q,sha(s[p-1:q]),'引号内定位，不据片语恢复歌名、歌词或旋律',link(ni,ni)]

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
                same.append((k,r['原序'],sha(raw),y.index(t),len(t)))
    assert same==[(K,'1',F,301,41231)],same
    assert len(rows)==3555 and sum(counts.values())==3523
    assert [counts[x] for x in ['1010','2025','2565','2753','2844']]==[495,141,1,1,1]

def corpus(v,p,b):
    import runpy
    c=p/'sources/cloud'
    lib=runpy.run_path(str(c/'check-corpus-389.py'))
    def table(name):
        buf=subprocess.check_output(['git','-C',p,'show',BASE+':sources/cloud/'+name+'.csv'])
        return list(csv.DictReader(io.StringIO(buf.decode('utf-8-sig'))))
    ref=[(r['编号'],r['存本SHA256'])for r in table('catalog')if r['存本SHA256']]
    chapters=[r for r in table('chapters')if r['编号']=='S0631']
    assert len(ref)==1617 and len(chapters)==3
    t=norm(b.decode());small={t[i:i+8]for i in range(len(t)-7)};big={t[i:i+15]for i in range(len(t)-14)}
    n=0;hits=[]
    for key,i,h,method,data in lib['entries'](v,c,ref,chapters):
        y=norm(data.decode('utf-8-sig'));n+=1
        if any(y[i:i+8]in small for i in range(0,len(y)-7,8)):
            if any(y[i:i+15]in big for i in range(len(y)-14)):hits.append((key,y.index(t),len(t)))
    assert n==1620 and hits==[(K,0,41231)],hits


def values(lines):return [list(map(str,r))for r in lines]
def proof(kind,lines):
    return [list(r.values())for r in read(ROOT/f'river-{kind}-427.csv')]==values(lines)

def verify(v,p,stage=None,full=False,wiki=None,t=None,thread=None):
    if not __debug__:raise SystemExit('请启用断言')
    c=p/'sources/cloud'
    for label,h in [('parts','7c110646af1e9a8c92be2e3d87fa5ccb7639a78b031a2d60d2e5de752915b8b7'),('posts','1c6ea106ef85a234a0f60796852ffef5d1ef3742c29a32e24ca93cb33b62188a'),('review','f82e6b73414a95ad27aa84c394cff582344dc2b067fb3622a48e6e8defefd605'),('receipts','850f7b88686e4e41268b2a5dd5e3b6db1130cd08098bc339a4fa06ecb418d9dd')]:
        assert sha((ROOT/f'river-{label}-427.csv').read_bytes())==h,label
    r,=sel(c/'chapters-038.csv');assert r['SHA256']==H and r['非空白字符']=='46726'
    src=r['来源']
    ws={r['版本']:r['SHA256']for r in sel(c/'witnesses-038.csv')}
    assert ws['旧页']==W
    assert '取得全部同人文的转载授权'in (c/'review-197.md').read_text()
    q=read(ROOT/'river-parts-427.csv')
    assert len(q)==7 and sum(int(r['非空白字符'])for r in q)==46726
    assert sum(int(r['归一字符'])for r in q)==41231 and sum(int(r['字节'])for r in q)==141463
    assert [int(r['发文号'])for r in q]==[r[1]for r in RANGES]
    n=north(t)if t else None
    if thread:assert t and proof('posts',postdata(thread,n))
    if wiki:
        ref,file=unquote(urlsplit(src).path).split('/blob/')[1].split('/',1)
        assert re.fullmatch('[0-9a-f]{40}',ref)
        original(git(wiki,ref+':'+file))
    if str(v)!='-':
        d=v/'cloud/038/2809';b=(d/'02 整理正文.txt').read_bytes()
        assert (d/'00 存本.txt').read_bytes()==b==(d/'分章/001.txt').read_bytes()
        w=original((d/'对照/旧页.txt').read_bytes())
        for j,z in [(10,12),(1476,1484)]:
            tag=f'北朝779681-{j}';raw=(d/'对照'/(tag+'.txt')).read_bytes()
            assert sha(raw)==ws[tag]
            if n:assert raw.decode()=='\n'.join(n[j:z+1])+'\n'
        folder=stage if stage else v/'cloud/427/records/2809'
        if not (folder/'分章').exists()and (folder/K/'分章').exists():folder=folder/K
        fs=sorted((folder/'分章').glob('*.txt'))
        assert [x.name for x in fs]==[f'{j:03d}.txt'for j in range(1,8)]
        chapter=[];files=[]
        assert proof('parts',parts(b,src,w,n,chapter,files)) and proof('review',review(b,w,n))
        assert [list(r.values())for r in read(folder/'目录.csv')]==values(chapter)
        assert [f.read_bytes()for f in fs]==files and b''.join(files)==b
        lib=v/'library'
        total=(lib/'临高启明同人底稿总集/历史底稿/28xx/2809 远在小河对岸.txt').read_bytes()
        assert sha(total)==F and total[1048:]==b and total[:1048].count(b'\n')==28
        for tag in ['编校','续校']:
            r,=(lib/('临高启明同人底稿'+tag)).glob('*/2809 */02 正文.txt')
            assert r.read_bytes()==b and (r.parent/'01 卷首.txt').read_bytes()+b'\n'+b==total
        assert proof('receipts',receipts(v))
    if full:
        assert str(v)!='-'
        db={r['编号']:r for r in csv.DictReader(io.StringIO(git(p,BASE+':production/list.csv').decode('utf-8-sig')))}
        assert len(db)==2193 and db[K]['版本指纹']==H[:12]and db[K]['可开始制作']=='否'
        assert db[K]['已生成音频']=='未见' and [x for x,r in db.items()if re.search('远在小河|小河对岸|小河的对岸|远在河对岸',r['作品'])]==[K]
        assert [x for x,r in db.items()if r['版本指纹']==H[:12]]==[K]
        full_project(v,b);corpus(v,p,b)
    print('2809，七次发文，46726字。', '私存逐件拼回038原稿。'if str(v)!='-'else'公开表校验。','北朝十条发文含HTML指纹。'if thread else'','424基线1620组、总集3523件核合。'if full else'')
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('private',type=Path);a.add_argument('public',type=Path)
    a.add_argument('stage',type=Path,nargs='?');a.add_argument('--all',action='store_true')
    a.add_argument('--wiki',type=Path);a.add_argument('--north',type=Path);a.add_argument('--thread','--threads',type=Path)
    arg=a.parse_args();verify(arg.private,arg.public,arg.stage,arg.all,arg.wiki,arg.north,arg.thread)
