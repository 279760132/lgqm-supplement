from pathlib import Path
from functools import lru_cache
import argparse,csv,json,hashlib,html,re,unicodedata
K='S0515'
F='cf1569d1e48866e40f5834d6cfd31caf8171166ad9d8e9fae6fd8904664e63c6'
H='b5b4ec37c25c84acc25f2c9f8c4b977add2d0eb8bd5a9a476848a480f34d7d87'
W='2eacc81a49224f14bf71aa9298bf9580cd202c0bde278031b2485df037aa23a5'
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(y):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',html.unescape(y)).casefold())
def read(p,fp=None):
    if fp:assert sha(p.read_bytes())==fp,p
    with p.open(encoding='utf-8-sig',newline='')as h:return list(csv.DictReader(h))
def comp(first,v):
    s=norm(first)
    @lru_cache(maxsize=10)
    def gram(b):return {s[i:i+b]for i in range(len(s)-b+1)}
    def row(k,src,p):
        b=p.read_bytes();u=norm(b.decode('utf-8-sig'));m=0
        for i in range(len(u)):
            while i+m<len(u) and u[i:i+m+1]in gram(m+1):m+=1
        return [K,k,src,len(u),m,sha(b)]
    lib=v/'library/临高启明同人底稿总集'
    for r in read(lib/'底稿索引.csv'):
        i=r['卷号']
        if i in ('2619','2844') or (i in ('1008','2002')and '3906'in r['SHA256']):
            res=row(i,'总集'+r['原序']+' '+r['篇名'],lib/r['文件']);assert res[-1]==r['SHA256']
            yield res
    for tag,j in [('091','2619'),('036','2844-R'),('028','S0050'),('067','N0097')]:
        yield row(j,'云端'+tag,v/'cloud'/tag/j/'02 整理正文.txt')
def chapters(ch,pos,n):
    for j,(r,z)in enumerate(zip(ch[:16],pos[:16],strict=True),1):
        ii=322+1+j
        title=n[str(ii)][1]
        ids=list(map(int,z['旧页行'].split(',')))
        head=ids[0]-1
        if j==12:assert head==552
        assert z['顺序']==r['顺序']==str(j)and z['件名']==r['分件名'] and z['SHA256']==r['SHA256']
        assert r['分件名']in n[str(head)][1],(j,r['分件名'],head)
        yield [K,j-1,ii,title.rsplit('——',1)[0],re.search('([0-9]+)楼',title).group(1),head,r['分件名'],ids[0],ids[-1],r['起行'],r['止行'],r['非空白字符'],r['SHA256']]
def issues(ch,pos,ls):
    for r,z in zip(ch[:16],pos[:16],strict=True):
        for i,src in enumerate(z['旧页行'].split(','),int(r['起行'])):
            u=ls[i]
            for m in re.finditer(r'谢孟桥|巴尔达奇|\*+|装逼',u):
                p=m.start()+1
                if m[0]=='*':case='单星';action='无同句，待查原帖48楼'if i==43 else '同类说法见109行，无同句，不补字'
                elif m[0]=='装逼':case='同类说法';action='仅作词例，不代替另一发文'
                else:case=m[0];action='保留异写，核对第零章题名'if case=='谢孟桥'else'保留异写，核对第十一章题名'
                yield [K,int(r['顺序'])-1,i,p,src,case,action,sha(u.encode())]

def fields(rows):return [list(row.values())for row in rows]
def check():
    if not __debug__:raise SystemExit('请勿使用 -O')
    ap=argparse.ArgumentParser(description='S0515第一部分的目录、卷界、存疑位置和分集核验，只读')
    ap.add_argument('root',type=Path,nargs='?',default=Path('.'))
    ap.add_argument('--private',type=Path);ap.add_argument('--wiki',type=Path)
    q=ap.parse_args();c=q.root/'sources/cloud';d=Path(__file__).resolve().parent
    def tab(name):return [r for r in read(c/(name+'-142.csv'))if r['编号']==K]
    ch,pos,ann=tab('chapters'),tab('positions'),tab('annex')
    assert len(ch)==38 and len(ann)==5
    book,=tab('review')
    assert book['存本SHA256']==F
    a=read(d/'cavalry-242.csv','c5cce3606d9ebacf75b74ee0ff69dc3b3397730a1284d30f841bab7683c9a308')
    b=read(d/'cavalry-review-242.csv','2941ad5e516678fb7f097225747f53687cdd4e9a8d0fb82cec0fb9d7611b03c3')
    p=read(d/'cavalry-project-242.csv','82c873d0060acae37975dd50dd8057dc8b974e646539bb760f71a16082d1a375')
    assert [int(r['章号'])for r in a]==list(range(16))
    assert sum(int(r['非空白字符'])for r in a)==42154
    for r,z,x in zip(a,ch[:16],pos[:16],strict=True):
        assert r['原分件SHA256']==z['SHA256']==x['SHA256']
        assert r['正文题']==z['分件名']and r['合本起行']==z['起行']and r['合本止行']==z['止行']
        seq=x['旧页行'].split(',')
        assert seq[0]==r['旧页正文起行']and seq[-1]==r['旧页正文止行']
    assert [(r['合本行'],r['起字'])for r in b if r['类别']=='单星']==[('43','293'),('168','114'),('169','15'),('169','225')]
    assert [sum(r['类别']==flag for r in b)for flag in ['谢孟桥','巴尔达奇']]==[9,5]
    assert len(p)==8 and max(int(r['最长连续同文'])for r in p)==23
    if q.private:
        folder=q.private/'cloud/142/S0515'
        note=json.loads((folder/'原页.json').read_text())
        assert note['原响应SHA256']==W and str(note['版本'])=='31953'
        n=note['节点']
        assert 'thread-3906-'in note['引用'][0] and '薤露梦浮桥'in note['页头']
        assert n['323'][1]=='第一部分 肇始练兵多般误' and n['340'][1]=='第二部分 丙子乱流谋渔利'
        assert '第一部分即将结束'in n['596'][1] and n['626'][1].endswith('（第1部分结束）')
        assert '第十六章'in n['628'][1]
        chunks=[(folder/'分章'/f'{i:03}.txt').read_bytes()for i in range(1,39)]
        assert [sha(f)for f in chunks]==[r['SHA256']for r in ch]
        assert [sha((folder/'附录'/f'{i:03}.txt').read_bytes())for i in range(1,6)]==[r['SHA256']for r in ann]
        full=b''.join(chunks);assert full==(folder/'02 整理正文.txt').read_bytes() and sha(full)==F
        first=b''.join(chunks[:16]);assert sha(first)==H and len(first)==125715
        ls=['']+full.decode().splitlines()
        assert not ls[201] and ls[200]==n['626'][1] and ls[202]==n['629'][1]
        assert len(''.join(first.decode().split()))==42154 and len(''.join(full[len(first):].decode().split()))==88504
        assert [list(map(str,z))for z in chapters(ch,pos,n)]==fields(a)
        assert [list(map(str,z))for z in issues(ch,pos,ls)]==fields(b)
        for r,z in zip(ch[:16],pos[:16],strict=True):
            assert [n[i][1]for i in z['旧页行'].split(',')]==ls[int(r['起行']):int(r['止行'])+1]
        assert [list(map(str,z))for z in comp(first.decode(),q.private)]==fields(p)
        u=(q.private/'cloud/067/N0097/02 整理正文.txt').read_text()
        assert 'toosimplesometimesnaive'in norm(ls[169]) and 'toosimplesometimesnaive'in norm(u)
        rec=q.private/'records/audio'
        matches=[]
        for name in ['全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json']:
            f=rec/name;t=f.read_text()
            assert not any(s in t for s in '薤露梦浮桥 朔方辰星高 谢梦桥 谢孟桥 肇始练兵多般误 巴尔达齐 巴尔达奇 丙子乱流'.split())
            if '3906'in t:
                for r in read(f):
                    for k,x in r.items():
                        if '3906'in x:matches.append((r['卷号'],k))
        assert sorted(matches)==[('1001','SHA256'),('1008','SHA256'),('2002','SHA256')]
    if q.wiki:
        raw=q.wiki.read_bytes();assert sha(raw)==W
        lines=['']+raw.decode().splitlines()
        assert '第1部分结束'in lines[626]and '第一部分'in lines[323]and '第二部分'in lines[340]
        for r in b:
            y=html.unescape(re.sub('<[^>]+>','',lines[int(r['旧页行'])])).strip()
            assert sha(y.encode())==r['行SHA256']
        if q.private:
            for z in pos[:16]:
                for src in z['旧页行'].split(','):
                    assert html.unescape(re.sub('<[^>]+>','',lines[int(src)])).strip()==n[src][1]
    print('S0515 第一部分 16章42154字，三行四星待核。已核',*[k for k,v in vars(q).items()if v])
if __name__=='__main__':check()
