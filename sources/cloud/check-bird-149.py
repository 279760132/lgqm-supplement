"""S0883 按原字复核。只读两库，可另传 thread.jsonl.gz，不输出原文。"""
from pathlib import Path
import io,csv,gzip,hashlib,json,re,sys,subprocess,unicodedata
from difflib import SequenceMatcher
if not __debug__:raise SystemExit('请启用断言')
PUB='fecccd068ff59138e03ae13bf941579d7d0896fc'
PRIV='008c76378be861811e1ebad0e573bb374c84447a'
HOME=Path(__file__).parent
KEY='S0883'
def git(p,c,f):return subprocess.check_output(['git','-C',p,'show',c+':'+f])
def sha(b):return hashlib.sha256(b if isinstance(b,bytes)else b.encode()).hexdigest()
def norm(t):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',t).casefold())
def rows(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def check(pub,v,raw=None):
    def idx(f):return {r['编号']:r for r in rows(git(pub,PUB,f))}
    prod=idx('production/list.csv')
    book=idx('sources/cloud/catalog.csv')
    assert book[KEY]['分类']=='B' and prod[KEY]['可开始制作']=='待核'
    d=v/'cloud/110'/KEY
    b=(d/'02 整理正文.txt').read_bytes()
    assert sha(b)==book[KEY]['存本SHA256']=='9525cb7fa9f51a4665335bff21c0073333490b7989809a434dde919c43a1d92b'
    assert b==(d/'00 存本.txt').read_bytes()==(d/'分章/001.txt').read_bytes()==(d/'对照/北朝1.txt').read_bytes()==(d/'对照/镜像1.txt').read_bytes()
    assert (d/'原发文/1650547.txt').read_bytes()=='nangi 于 2012-10-16 22:28:27 发表了：\n\n'.encode()+b
    r,=rows((d/'目录.csv').read_bytes())
    assert r['来源']==book[KEY]['来源'] and r['SHA256']==sha(b)
    s=b.decode().rstrip('\n');z=norm(s)
    assert b==(s+'\n').encode()and len(s)==203 and len(z)==179
    assert sha(z)==idx('sources/cloud/editions-110.csv')[KEY]['归一SHA256']
    assert not re.search(r'[\s*□█�？?<>]|歌|唱|授权|转载',s)
    assert sha('\n'+s)=='4fe0155ddafb6d4f241f3805f66483cc2a8eeeaab004a12701639d577d5d6bce'
    if raw:
        digest=hashlib.sha256();seen=0
        with gzip.open(raw,'rb')as r:
            for record in r:
                digest.update(record)
                if b'1650547'not in record:continue
                q=json.loads(record)
                for post in q['posts']:
                    if int(post['pid'])!=1650547:continue
                    assert int(q['tid'])==74770 and post['post_time']=='2012-10-16 22:28:27'
                    assert post['content']=='\n'+s
                    seen+=1
        assert seen==1 and digest.hexdigest()=='57e185e06811ee14c3c3eb26d456f0212b7bc0451d0d3755b2dae5aef327956a'
    assert s[116:119]=='跑过来'and s[121]=='“'and s[142]=='”'
    assert s[137:141]=='跑步出来'and s[138]=='步'
    assert s[132]=='，'and s[133:137]=='那鸟绝对'
    assert s.count('“')==s.count('”')==2 and '河獭'in s[165:]and s[165:].count('小鸟')==2
    assert s[74:76]==s[139:141]==s[179:181]=='出来'
    segments=[]
    for lo,hi,tag in [(1,44,'打猎，鸟飞入林'),(45,87,'第一组报告未获'),(88,108,'第二组奉命'),(109,121,'多铎回报前的动作'),(122,143,'多铎说话，139位照读步'),(144,165,'文德斯派第三组'),(166,203,'带回河獭，自称小鸟')]:
        segments.append([KEY,1650547,lo,hi,tag,sha(s[lo-1:hi])])
    assert ''.join(s[lo-1:hi]for _,_,lo,hi,_,_ in segments)==s
    rx=re.compile('nangi|抓鸟|抓小鸟|猎鸟|烧林|河獭|74770|1650547|s0883|9525cb7fa9f5|小鸟|文德斯|打猎|文德嗣打猎')
    for fn in ['全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json']:
        assert not rx.search(norm(git(v,PRIV,'records/audio/'+fn).decode('utf-8-sig')))
    assert {k for k,r in prod.items()if rx.search(norm(r['作品']+' '+r['版本指纹']))}=={KEY,'2451'}
    assert {k for k,r in book.items()if rx.search(norm(r['作品']+r['署名']+r['来源']))}=={KEY,'2451','S0785','S0884','S0890','S0894'}
    inv={x[1]:v/'library'/f for f,x in json.loads((v/'inventory/library.json').read_text()).items()if f.endswith('.txt')and x[2]=='plain'}
    records=[]
    def log(k,i,t):
        txt=norm(t.decode())
        n=SequenceMatcher(None,z,txt,autojunk=False).find_longest_match().size
        records.append([KEY,k,book[k]['作品'],i,prod[k]['已生成音频'],len(txt),n,sha(t)])
        return n
    for k,m in [('S0785',2),('2854',2),('S0783',5),('S0884',2),('S0890',2),('S0894',2),('2451',4)]:
        h=book[k]['存本SHA256']
        f=inv.get(h)or next(x for x in (v/'cloud').glob('*/'+k+'/*.txt')if sha(x.read_bytes())==h)
        t=f.read_bytes()
        assert sha(t)==h and log(k,'全选',t)==m
        if k in ['S0785','2854']:
            n=5 if k=='S0785'else 3
            assert prod[k]['已生成音频']=='是'and f'{n}/{n}' in prod[k]['制作范围']
            pieces=[(v/'cloud/023'/k/'分章'/f'{i:03}.txt').read_bytes()for i in range(1,n+1)]
            assert b''.join(pieces)==t
            assert max(log(k,i,x)for i,x in enumerate(pieces,1))==2
    return segments,records
if __name__=='__main__':
    for name,rs in zip(['bird-149','bird-versions-149'],check(*map(Path,sys.argv[1:]))):
        with (HOME/(name+'.csv')).open(encoding='utf-8-sig')as f:
            assert list(csv.reader(f))[1:]==[list(map(str,r))for r in rs]
    print('S0883 203字、7段定位、原发文内容指纹、项目六表与投稿记录、7份选本及已制8则通过。')
