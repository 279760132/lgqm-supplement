"""第132批，复核首篇段落、配方旁注和后四篇界线，不输出叙事文字。"""
from pathlib import Path
import subprocess, hashlib, io, csv, re, sys, json
if not __debug__:raise SystemExit('请打开断言')
PUB='f1cb87153ba057d566ec4c6d9f7566e421810f6c'
PRIV='dad4e48ac6a823a819f898a157e8ae83d1ef582d'
WK='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
HERE=Path(__file__).parent
K='S0378-01'
PID='532450815'
URL='https://lgqmonline.top/thread-11625-1-1.html#pid'+PID

def sha(b):return hashlib.sha256(b if isinstance(b,bytes)else b.encode()).hexdigest()
def git(p,c,f):return subprocess.check_output(['git','-C',str(p),'show',c+':'+f])
def read(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))

def select(pub,priv):
    old={r['编号']:r for r in read(git(pub,PUB,'production/list.csv'))}
    assert K not in old and old['S0378']['可开始制作']==old['2575']['可开始制作']=='待核'
    assert old['S0167']['作品']=='回到明朝开酒吧'
    series=[r for r in read(git(pub,PUB,'sources/continued-parts.csv'))if r['编号']=='S0378' and r['分区']=='正文']
    assert [r['发文号']for r in series]==[PID,'532452364','532456033','532481132','532481158']
    assert series[0]['原帖位置']==URL
    d=priv/'cloud/110/S0378'
    b=(d/'02 整理正文.txt').read_bytes()
    assert sha(b)=='84d16d12fc430e1fa051a08b3878aaa27e235f5d1dbc249eff9492934798d167'
    assert b==b''.join((d/'分章'/f'{n:03}.txt').read_bytes()for n in range(1,6))
    t=['']+b.decode().splitlines()
    assert [(i,m.start()+1,m.end())for i,s in enumerate(t)for m in re.finditer(r'\*+',s)]==[(187,24,25),(189,76,79),(303,194,195)]
    raw,=(priv/'library').glob('*/分书/S0378 */分件/001 *.txt')
    raw=raw.read_bytes()
    assert sha(raw)==series[0]['整理后 SHA256']
    src=['']+raw.decode().splitlines()
    assert len(src)==66
    ann=[(d/'附录'/f'{n:03}.txt').read_bytes()for n in (1,2,4)]
    assert src[41][:5]==t[41] and (src[41][5:]+'\n').encode()==ann[-1]
    assert t[3][126:130]=='口是心扉'and '口是心非'in t[87]
    assert t[37][20:25]=='不理解不了'and t[39].startswith('“理解不了就别想')
    assert all(x in t[n]for n,x in [(25,'鸡尾酒'),(31,'试试这雪茄'),(33,'接过了初晴的雪茄'),(57,'配方抄下'),(63,'四玫瑰波本'),(65,'泡过荔枝木的朗姆'),(65,'可以用'),(69,'回到了宿舍'),(111,'新酒单'),(127,'新菜单')])
    assert not re.search('夜猫子|荔枝木|四玫瑰|配方抄|笔记本',''.join(t[67:]))
    changes={3:(130,'扉','非','同叙述人87行自评'),37:(21,'不','','39行同场答句复述')}
    base=('\n'.join(t[1:66])+'\n').encode()
    assert base+b'\n'==(d/'分章/001.txt').read_bytes()
    out=['']+t[1:66]
    align=[]
    for i in range(1,66,2):
        assert i==41 or src[i]==t[i]
        pos,a,c,reason=changes.get(i,('','','','按110原选'))
        if i==41:reason='致敬已列110附录四'
        if pos:
            assert t[i][pos-1:pos]==a
            out[i]=t[i][:pos-1]+c+t[i][pos:]
            assert out[i][:pos-1]+a+out[i][pos-1+len(c):]==t[i]
        align.append([K,PID,i+4,i,pos,a,c,reason,sha(src[i]),sha(t[i]),sha(out[i]),URL])
    body='\n'.join(out[1:])+'\n'
    assert len(set(out[1::2]))==33 and body.count('“')==body.count('”')==25
    assert len(''.join(body.split()))==2136
    rx=re.compile('只会喝酒|四玫瑰波本|调酒与咖啡|假装清高|新菜单总有新意外|夜猫子一团|回到明朝开酒吧|S0378|532450815|'+sha(body)[:12]+'|'+sha(base)[:12],re.I)
    for tab in ('全书总表','八部制作清单','八部备份核验','公开稿件','底稿对照','逐集视频'):
        rs=read(git(priv,PRIV,'records/audio/'+tab+'.csv'))
        assert not any(rx.search(str(r))for r in rs),tab
    return raw,base,body.encode(),ann,align

def verify(book,pub,priv,root):
    q=root/K
    raw,base,body,ann,align=select(pub,priv)
    assert (q/'00 存本.txt').read_bytes()==base
    assert (q/'原件/首篇.txt').read_bytes()==raw
    assert (q/'02 整理正文.txt').read_bytes()==(q/'分章/001.txt').read_bytes()==body
    assert all((q/'附录'/f'{n:03}.txt').read_bytes()==b for n,b in enumerate(ann,1))
    assert [list(map(str,r))for r in align]==[list(r.values())for r in read((HERE/'coffee-132.csv').read_bytes())]
    wiki=git(book,WK,'data/wikitext/澳宋外传——顺天人在广州.txt').decode().splitlines()
    evidence=json.loads((root/'shuntian-132.json').read_text())
    assert len(evidence)==5
    for i,r in zip((17,23,24,25,26),evidence):
        assert r['url']==re.search(r'https://zhuanlan.zhihu.com/p/\d+',wiki[i-1])[0] and r['archived_snapshots']=={}
    print('S0378首篇33段及三件附记，项目六表核合。',sha(body),'2575五个公开入口收录回执无快照。')
if __name__=='__main__':
    book,pub,priv,*batch=map(Path,sys.argv[1:])
    verify(book,pub,priv,batch[0]if batch else priv/'cloud/132')
