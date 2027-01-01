import argparse,csv,gzip,hashlib,html,json,re,subprocess,unicodedata
from bisect import bisect_left
from functools import lru_cache
from pathlib import Path
K='S0727';NEW='S0727-01'
BASE='3648b4609bb33358afde87f259bbe7395f7ead82'
NR='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
HIST='9e238669bdfa2d65971b10e91068e35adbf27f4ce2eb3d90cda44be8adb5e29b'
FULL='2f9f327c0cd21c1009ea121fd4229aed833269b742bfc8ac64fd75dcaa1f1ab5'
def digest(b):return hashlib.sha256(b).hexdigest()
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',html.unescape(s)).casefold())
def read(p,w=None):
    if w:assert digest(p.read_bytes())==w,p
    with p.open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def cut(s):return ''.join(s.split())
def project(t,private):
    lib=private/'library/临高启明同人底稿总集'
    rows=read(lib/'底稿索引.csv')
    s=norm(t)
    @lru_cache(maxsize=8)
    def grams(n):return {s[j:j+n]for j in range(len(s)-n+1)}
    def one(k,seq,name,c,b):
        y=norm(b.decode('utf-8-sig'));m=0
        for j in range(len(y)):
            while j+m<len(y)and y[j:j+m+1] in grams(m+1):m+=1
        return [NEW,k,seq,name,c,len(y),m,digest(b)]
    for r in rows:
        k,seq,name=r['卷号'],r['原序'],r['篇名']
        if k in ('1031','2481') or (k in ('1023','2003','2011') and '南洋'in name and r['分类']=='正文') or (k=='2014'and '髡事指录三则'in name):
            b=(lib/r['文件']).read_bytes()
            assert digest(b)==r['SHA256']
            yield one(k,seq,name,r['分类'],b)
    for tag,k,name in [('029','2481','星星的距离'),('016','2435','护士王语嫣的南吕宋回忆录'),('006','S0736','南洋的风（上）·那黑糊糊的婆罗洲石油')]:
        yield one(k,tag,name,'云端选本',(private/'cloud'/tag/k/'02 整理正文.txt').read_bytes())
def mapping(t,n,posts,w):
    pids=[10,310,556]
    N=[12,12,12,*range(14,61,2),*range(318,351,2),562,564,566,570,572,(574,576),578,580,582,584,586]
    W=[None,474,*range(476,501),504,*range(506,521),(524,534),555,557,558,560,561,(562,563),564,565,566,567,568]
    for i,(v,x,z)in enumerate(zip(t.splitlines()[::2],N,W,strict=True)):
        j=2*i+1
        h=0 if j<=53 else 1 if j<=87 else 2
        p=posts[pids[h]]
        a,b=x if isinstance(x,tuple)else(x,x)
        r,q=z if isinstance(z,tuple)else(z,z)
        if n:
            y=''.join(n[a:b+1])
            assert v in y,j
            assert p['post_time']in n[pids[h]] and n[pids[h]].startswith('gdragonflyj 于 ')
        if w and r:
            y=''.join(html.unescape(re.sub('<[^>]+>','',u))for u in w[r:q+1]).strip()
            assert y==('三'+v[1:] if j==89 else v),j
        note={1:'总题，灰机页名',3:'上篇题',51:'第一楼阳光两本相同，保留原字',55:'中篇题',87:'另存末注，旧页分11段',89:'下篇北朝题一，灰机作三',95:'接回同帖作者附言后文',99:'原576句号随前段',109:'战果与人物转折收束'}.get(j,'')
        loc=str(a)if a==b else f'{a}-L{b}'
        yield [NEW,h+1,j,a,b,p['pid'],p['post_time'],r or '',q or '',len(cut(v)),digest(v.encode()),note,
               f'https://github.com/lzjluzijie/beichao/blob/{NR}/content/beichao/730237.md#L{loc}']

def check():
    if not __debug__:raise SystemExit('勿使用 -O。')
    ap=argparse.ArgumentParser(description='核 S0727-01《南洋之虎勋素济》及母号覆盖范围。只读，不另存文本。')
    ap.add_argument('root',nargs='?',type=Path,default=Path('.'))
    ap.add_argument('--before',action='store_true')
    for v in ['north','threads','wiki','private']:ap.add_argument('--'+v,type=Path)
    q=ap.parse_args()
    C=q.root/'sources/cloud';P=q.root/'production/list.csv';D=Path(__file__).resolve().parent
    def rows(p,k=K):return [r for r in read(p)if r['编号']==k]
    def pick(p,k=K):
        z,=rows(p,k);return z
    lines=read(D/'tiger-236.csv','29450c2066106aab697939741d636825a6ee26bf06d99d74956ac337c508b474')
    projects=read(D/'tiger-project-236.csv','f8ff58379d78150e71989de8d0abe2cbb827d873efb9196ac53430c5864ed10e')
    parts=read(D/'tiger-chapters-236.csv','23f6966e440b18e36cc52cacfe05ec3dc11384c513cc52dcb9f3de56d40c2147')
    assert len(lines)==55 and len(projects)==69 and len(parts)==3
    assert len([r for r in projects if r['对照号']=='1031'])==58
    assert max(int(r['最长归一同文'])for r in projects if r['对照号']=='1031')==7
    assert max(int(r['最长归一同文'])for r in projects)==12
    hist=rows(C/'chapters-006.csv');ann=rows(C/'annex-006.csv')
    assert len(hist)==8 and len(ann)==7
    assert pick(C/'editions-006.csv')['整理SHA256']==FULL
    assert pick(C/'catalog.csv')['存本SHA256']==FULL
    assert pick(C/'snapshots-134.csv')['修订号']=='20276'
    assert [(r['行'],r['状态'])for r in rows(C/'image-refs-134.csv')]==[('502','404'),('522','404')]
    if q.before:
        assert q.private
        for path in (P,C/'catalog.csv',C/'ready.csv',C/'text/index.csv'):
            assert not rows(path,NEW)
        assert not(C/'text'/NEW).exists()
    else:
        assert pick(P,NEW)['可开始制作']=='是' and pick(P,NEW)['版本指纹']==HIST[:12]
        for path in [C/'catalog.csv',C/'ready.csv']:
            r=pick(path,NEW);assert r['分类']=='A' and r['存本SHA256']==HIST and int(r['非空白字符'])==7873
            assert all(n in r['署名']for n in ['魔鬼慈善家','gdragonflyj'])
        assert pick(C/'text/index.csv',NEW)['选本SHA256']==HIST
        folder=C/'text'/NEW
        pub=[(folder/'chapters'/f'{i:03}.txt').read_bytes()for i in range(1,4)]
        assert b''.join(pub)==(folder/'manuscript.txt').read_bytes()
    if q.private:
        d=q.private/'cloud/006/S0727'
        old=[(d/'分章'/f'{i:03}.txt').read_bytes()for i in range(1,9)]
        full=(d/'02 整理正文.txt').read_bytes()
        assert b'\n'.join(old)==full and digest(full)==FULL
        selected=(d/'03 南洋之虎勋素济.txt').read_bytes()
        assert selected==b'\n'.join(old[:3]) and full==selected+b'\n'+b'\n'.join(old[3:])
        assert len(cut(full.decode()))==20257
        assert len(cut(full[len(selected):].decode()))==12384
        linked,=[r for r in rows(d.parent/'基线.csv')if r['SHA256']==HIST]
        assert (q.private/linked['文件']).read_bytes()==selected
        if q.before:pub=[(b'\n'if i else b'')+z for i,z in enumerate(old[:3])]
        assert b''.join(pub)==selected
        draft=(d/'00 旧合稿.txt').read_bytes()
        assert digest(draft)==pick(C/'editions-006.csv')['基线SHA256']
        s=draft.decode().splitlines()
        assert s[90:95]==old[2].decode().splitlines()[:5] and len(cut(''.join(s[90:95])))==208
        th=['']
        for i,r in enumerate(ann,1):
            b=(d/'附录'/f'{i:02}.txt').read_bytes()
            assert digest(b)==r['SHA256'];th.append(b.decode().strip())
        for i,r in enumerate(hist,1):
            assert digest(old[i-1])==r['SHA256']
            assert digest((d/'原段'/f'{i:03}.md').read_bytes())==r['原段SHA256']
    body=b''.join(pub);t=body.decode()
    assert digest(body)==HIST and len(body)==23506 and len(cut(t))==7873 and len(norm(t))==7114
    l=['']+t.splitlines()
    assert len(l)==110 and len(cut(''.join(l[95:])))==1225
    assert all(x.count('“')==x.count('”') and x.count('（')==x.count('）')for x in l)
    for i,(r,b)in enumerate(zip(parts,pub,strict=True),1):
        orig=b if i==1 else b[1:];lo,hi=int(r['合本起行']),int(r['合本止行'])
        z=hist[i-1]
        assert r['编号']==NEW and r['原题']==z['题目'] and r['原件']==z['来源']
        assert digest(orig)==z['SHA256']==r['006原分章SHA256']
        assert digest(b)==r['公开分章SHA256'] and orig.decode().splitlines()==l[lo:hi+1]
        assert int(r['非空白字符'])==len(cut(orig.decode()))==int(z['非空白字符'])
    posts={h:{'pid':int(r['PID']),'post_time':r['发文时间']}for h,r in zip([10,310,556],[lines[0],lines[27],lines[44]])}
    n=w=None
    if q.north:
        obj=subprocess.check_output(['git','-C',q.north,'show',NR+':content/beichao/730237.md'])
        assert digest(obj)=='9473a7c41540fec14ff50da270f1aa92cc4161250e16a5b52560a59c61592026'
        n=['']+obj.decode().splitlines()
        for z in hist[:3]:
            a,b=map(int,z['来源'].split('#L')[1].split('-L'))
            assert digest('\n'.join(n[a:b+1]).encode())==z['原段SHA256']
        assert '魔鬼慈善家'in n[12] and '授权临高启明作者随意取用，修改'in n[12]
        assert '零阵亡'in n[586]and '离职与接任'in n[636]and '共用'in n[628]
        assert n[574]+n[576]==l[99] and n[566]==l[93] and n[570]==l[95]
        if q.private:
            assert n[12].endswith(th[1]+l[1]+l[3]+l[5])
            assert th[2].splitlines()==[n[314],n[560]]
            a,b=th[7].splitlines()[:2]
            assert a==n[316]and n[350]==b+l[87]+th[3]and th[4]==n[568]
    if q.threads:
        assert q.north
        with gzip.open(q.threads,'rb')as f:
            doc=next(o for z in f if b'730237'in z and str((o:=json.loads(z))['tid'])=='730237')
        posts=dict(zip([i for i,x in enumerate(n)if ' 于 'in x and '发表了：'in x],doc['posts'],strict=True))
        assert len(posts)==80 and all(z['post_time']in n[i]for i,z in posts.items())
        for h in (10,310,556):
            assert not re.search(r'<img\b|\[attach',posts[h]['content'],re.I)
        assert int(posts[632]['pid'])==12327844
    if q.wiki:
        b=q.wiki.read_bytes();assert digest(b)=='bb6a30a1cdac39fc7abbfdbb851c7fde19d2b17416f2354d3bebeda4bb483f30'
        w=['']+b.decode().splitlines()
        assert 'gdragonflyj'in w[446] and '730237'in w[451] and '离职与接任'in w[573]
        assert '苏比克湾租地龙珠岛地图'in w[502] and '苏比克湾全图'in w[522]
        if q.private:
            clean=lambda y:html.unescape(re.sub('<[^>]+>','',y))
            assert norm(clean(w[559]))==norm(th[4])
            assert norm(clean(w[540]+''.join(w[543:547])))==norm(th[3])
    assert [list(map(str,z))for z in mapping(t,n,posts,w)]==[list(r.values())for r in lines]
    if q.private:
        rec=q.private/'records/audio'
        for name in ['全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json']:
            u=(rec/name).read_text().casefold()
            assert not any(v in u for v in '730237 南洋的风 吕宋归心 南洋之虎 勋素 门多萨 龙珠岛 苏比克湾 富强号 gdragonflyj 魔鬼慈善家'.split()),name
        video=read(rec/'逐集视频.csv')
        assert sorted(int(r['分P'])for r in video if r['卷号']=='1031')==list(range(1,55))
        assert [(r['卷号'],r['分P'])for r in video if re.search('吕宋|南洋|马尼拉|菲律宾|勋素',r['标题'])]==[('1023','7'),('1031','1'),('1031','49'),('2003','45'),('2003','46'),('2011','33'),('2011','34'),('2014','139')]
        assert [list(map(str,r))for r in project(t,q.private)]==[list(r.values())for r in projects]
    print('S0727-01 三节7873字，55处逐行定位，原指纹与分章一致；与S0727母本首109行重合。已核',*[k for k,v in vars(q).items()if v])
if __name__=='__main__':check()
