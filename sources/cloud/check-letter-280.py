"""只核原位置、散列和原件间边界。无正文输出。"""
import csv,hashlib,gzip,json,subprocess
from pathlib import Path
from urllib.parse import quote
ROOT=Path(__file__).resolve().parent
NORTH='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
WIKI='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
WK='data/wikitext/王七索的自救同人.txt'
SONG='c9ff794274cac4e5ebf9e62c5c7ee450b997c92a0872103d4455e293cac12058'
ORIGINAL='1c83bb7667b49a5dd9367d4501df2f3203730684549816514af8e38b6b710134'
MOTHER='a16fb984b0e6d8288d49c5b16e753763aa1977d5818002cf9c9a31d4c8f13e2e'
N1='2feeeb55f2ce0477ad1fd3543e8408b1cefcb0cc1a3d307317e7672121c5e4aa'
N2='bc80be47a38d5e425216231033a8d323f8e5cfb29eb8e98a14534bdc7b2554f0'
W='216e72259d38df28a20537485fb5f820a598e0b49aa2999ee7e966c42f6f7727'
PIDS={7046349:'7bc323c2c3ab76723ebd2e5e15a393dbf6b6ed024bebe3dcdbaeee77b183d716',7060361:'812e38f4dd286a95714f64dcdb506ad0db5af85980775cef31ba4e4a6fb2a7dd',7112036:'13a2136e83be68a2b478196970bbe5029b0122bb7f1d19939ed16caf3338b158'}
def nn(t,a,b):return f'https://github.com/lzjluzijie/beichao/blob/{NORTH}/content/beichao/{t}.md#L{a}-L{b}'
def ww(a,b):return f'https://github.com/lzjluzijie/lgqm/blob/{WIKI}/{quote(WK)}#L{a}-L{b}'
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p,fp=None):
    if fp:assert sha(p.read_bytes())==fp
    with p.open(encoding='utf-8-sig',newline='')as fh:return list(csv.DictReader(fh))
def positions(b,source,n,a,url):
    rows=b.splitlines(keepends=True)
    line=rows[n-1];s=line.decode()
    x=sum(map(len,rows[:n-1]))+len(s[:a-1].encode())
    assert s[a-2]=='“'and s[a+125]=='"'and sha(memoryview(b)[x:x+126])==SONG
    return ['2613',source,n,a,a+125,a-1,a+126,x,x+126,SONG,sha(line),sha(b),url]
def data(v):
    base=v/'cloud/017/2613'
    return [
        positions((base/'对照/596108.txt').read_bytes(),'北朝596108，PID7060361',28,48,nn('596108',28,28)),
        positions((base/'对照/旧页.txt').read_bytes(),'原书库灰机旧页',74,44,ww(74,74)),
        positions((v/'library/临高启明同人底稿总集/历史底稿/26xx/2613 王七索的自救同人.txt').read_bytes(),'历史总集2613',37,44,ww(74,74)),
        positions((base/'00 存本.txt').read_bytes(),'017存本',37,44,ww(74,74)),
        positions((base/'对照/续校.txt').read_bytes(),'017对照续校',35,44,ww(74,74)),
        positions((base/'02 整理正文.txt').read_bytes(),'017整理正文',31,44,ww(74,74)),
        positions((base/'分章/002.txt').read_bytes(),'017分章002',15,44,ww(74,74)),
    ]
def parts(v):
    base=v/'cloud/017/2613'
    old=(base/'00 存本.txt').read_bytes();selected=(base/'02 整理正文.txt').read_bytes()
    assert sha(old)==ORIGINAL and sha(selected)==MOTHER
    a=b=0
    for x,j,tid,pid,i,m,y,z in [('分章',1,595633,7046349,12,24,38,52),('附录',1,595633,7046349,26,30,54,58),('分章',2,596108,7060361,14,38,60,84),('附录',2,596108,7060361,40,42,87,87)]:
        piece=(base/x/f'{j:03}.txt').read_bytes()
        assert memoryview(old)[a:a+len(piece)]==piece
        if x=='分章':assert memoryview(selected)[b:b+len(piece)]==piece
        yield ['2613',x,j,a,a+len(piece),b if x=='分章'else'',b+len(piece)if x=='分章'else'',sha(piece),tid,pid,PIDS[pid],nn(tid,i,m),ww(y,z)]
        a+=len(piece)
        if x=='分章':b+=len(piece)
    assert a==len(old)and b==len(selected)
def threads(path):
    matched={};authors=set()
    with gzip.open(path,'rb')as fh:
        for line in fh:
            if b'595633'not in line and b'596108'not in line:continue
            r=json.loads(line)
            if str(r['tid'])not in ('595633','596108'):continue
            assert int(r['posts'][0]['pid'])=={'595633':7046349,'596108':7060361}[str(r['tid'])]
            for item in r['posts']:
                j=int(item['pid'])
                if j in PIDS:
                    authors.add(item['uid']);matched[j]=sha(item['content'].encode())
            if len(matched)==3:break
    assert matched==PIDS and len(authors)==1
def verify(v,p,o=None,north=None,post_file=None):
    if not __debug__:raise SystemExit('请勿使用 -O')
    c=p/'sources/cloud'
    pos=read(ROOT/'letter-positions-280.csv','c961f5f969c7f04154c2263e417520f508804a01379ec80680c2e50be11ecc52')
    scope=read(ROOT/'letter-boundaries-280.csv','9d10d20c8fb6aec3f1628a9825b3419b61bcb15d1ccffe15913fde0581f6cfc9')
    assert len(pos)==7 and all(r['引唱范围SHA256']==SONG for r in pos)
    for label,name in [('分章','chapters'),('附录','annex')]:
        rows=[r for r in read(c/f'{name}-017.csv') if r['编号']=='2613']
        assert [r['SHA256']for r in rows]==[r['分件SHA256']for r in scope if r['类型']==label]
    if str(v)!='-':
        base=v/'cloud/017/2613'
        assert [list(map(str,r))for r in data(v)]==[list(r.values())for r in pos]
        assert [list(map(str,r))for r in parts(v)]==[list(r.values())for r in scope]
        assert sha((base/'对照/595633.txt').read_bytes())==N1
        assert sha((base/'对照/596108.txt').read_bytes())==N2
        assert sha((base/'对照/旧页.txt').read_bytes())==W
    if o and str(o)!='-':
        b=subprocess.check_output(['git','-C',o,'show',WIKI+':'+WK]);assert sha(b)==W
        assert list(map(str,positions(b,pos[1]['源件'],74,44,ww(74,74))))==list(pos[1].values())
        assert '未完结'in b.splitlines()[26].decode()
    if north:
        for tid,h in [('595633',N1),('596108',N2)]:
            b=subprocess.check_output(['git','-C',north,'show',NORTH+':content/beichao/'+tid+'.md'])
            assert sha(b)==h
            assert b.splitlines()[4]==b'author: 7swords'
            if tid=='596108':assert list(map(str,positions(b,pos[0]['源件'],28,48,nn(tid,28,28))))==list(pos[0].values())
    if post_file:threads(post_file)
    print('2613 两篇两附言，七处引唱定位与指纹一致。','母稿原位'if str(v)!='-'else'公开表','旧页'if o and str(o)!='-'else'','北朝'if north else'','三处发文PID'if post_file else'')
if __name__=='__main__':
    import argparse
    a=argparse.ArgumentParser()
    a.add_argument('private',type=Path);a.add_argument('public',type=Path);a.add_argument('original',nargs='?',type=Path)
    a.add_argument('--north',type=Path);a.add_argument('--threads',type=Path)
    x=a.parse_args()
    verify(x.private,x.public,x.original,x.north,x.threads)
