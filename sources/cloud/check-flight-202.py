"""S0567 原分件、选本与三处可逆试校。依次传入私存、公库根目录。"""
import csv, hashlib, sys
from pathlib import Path
if not __debug__:
    raise SystemExit('请启用断言')

def sha(b):
    return hashlib.sha256(b if isinstance(b,bytes) else b.encode()).hexdigest()

def rows(f):
    with f.open(encoding='utf-8-sig',newline='') as g:
        return list(csv.DictReader(g))

def verify(v,p):
    s=p/'sources'
    f,=v.glob('library/*官坛补收/分书/S0567 */分件/001 *.txt')
    post,=[r for r in rows(s/'forum-chapters.csv') if r['编号']=='S0567' and r['分区']=='正文']
    part,=[r for r in rows(s/'cloud/chapters-021.csv') if r['编号']=='S0567']
    d=v/'cloud/021/S0567'
    raw=f.read_bytes()
    assert post['章节号或发文号']=='532311783' and post['署名']=='笔意云岚'
    assert post['阅读地址']==part['来源']
    assert post['校读分件 SHA-256']==sha(raw)==part['SHA256']=='d31589390e5da83a7d82fe933e94c59b7fc7dfacdae53fc589647d1c37d58e92'
    assert raw==(d/'02 整理正文.txt').read_bytes()==(d/'分章/001.txt').read_bytes()
    a=['']+raw.decode().splitlines(keepends=True)
    assert len(a)==32
    assert sum(l.count('█') for l in a)==3
    assert sum(l.count('所长') for l in a)==1
    assert a[23].count('所长███')==1
    b=a.copy()
    edits=[(11,78,'投','没'),(15,11,'衫','杉'),(27,7,'攀','擎')]
    for i,q,old,new in edits:
        assert a[i][q-1]==old
        b[i]=a[i][:q-1]+new+a[i][q:]
    assert b[11][77:79]==a[23][69:71]=='没有'
    assert b[15][9:11]==a[7][12:14]=='云杉'
    assert b[27][3:7]=='启动引擎' and a[27][48:50]=='启动' and a[27][57:63]=='飞机徐徐升空'
    assert sha(''.join(b))=='4db7b0e619b985ab489992d527faea5d5fecdc0246b2a7d27cb92145592ccb89'
    back=b.copy()
    for i,q,old,new in reversed(edits):
        assert b[i][q-1]==new
        back[i]=b[i][:q-1]+old+b[i][q:]
    assert ''.join(back).encode()==raw
    other,=v.glob('library/*总集/原卷与补遗/2007 */正文/0002*.txt')
    src,=[r for r in rows(p/'catalog.csv') if r['卷号']=='2007' and r['分类']=='正文' and r['原序或制作序号']=='2']
    assert sha(other.read_bytes())==src['原底稿SHA256']=='40f4b8638bcc1174b97c3eb02d137425f206347afd715fb60050a1f8dcd7024c'
    c=['']+other.read_text(encoding='utf-8').splitlines()
    assert all(x not in ''.join(c) for x in ['临高航空研究所','蒂诺','竹木胶合板'])
    assert all(x not in ''.join(a) for x in ['401','403'])
    out=[['编号','底本','行','首位','核验长度','性质','原字','试校','依据','原行SHA256','试校行SHA256','来源']]
    marks=[
        (1,21,'蒂诺','叙述人','第一人称自称'),
        (1,27,'临高航空研究所','机构','无编号'),
        (3,45,'统统庙房之中','待核','副词与地点之间疑脱，未增字'),
        (7,13,'云杉','互证','本篇木料明字'),
        (9,13,'使用什么胶','互证','第二个问题的提出'),
        (11,78,'投','语境试校','9行问胶，13行叙解决，23行同篇有否定词形'),
        (13,19,'一一获得解决','互证','与上文起初无技术的文意相应'),
        (13,49,'奶璐','待核','同句有制胶用途，不能反推原材料名'),
        (15,11,'衫','同篇用词试校','7行13至14位同种木料'),
        (23,65,'███','待核','紧随唯一一处所长，不能据格数推名或匿名意图'),
        (23,70,'没有','互证','仅词形，非同一句的异本'),
        (23,86,'银灰色漆','叙事','所长下令改色'),
        (27,7,'攀','语境试校','启动后轰响转静，第二次启动才起飞'),
        (27,49,'启动','互证','本段第二次启动'),
        (27,58,'飞机徐徐升空','互证','起飞结果'),
        (29,17,'投入使用','收束','回顾未曾投入使用'),
        (31,11,'某归化民','署记','文内记者署记，不能作所长姓名')]
    for i,q,key,kind,label in marks:
        assert a[i].startswith(key,q-1)
        diff=[(o,n) for j,k,o,n in edits if j==i and k==q]
        old,new=diff[0] if diff else ('','')
        out.append(['S0567','021',str(i),str(q),str(len(key)),kind,old,new,label,sha(a[i].rstrip('\r\n')),sha(b[i].rstrip('\r\n')) if diff else '',part['来源']])
    for i,q,key,label in [(9,38,'401','与403并举'),(73,121,'401','国立航空研究所'),(73,192,'403','国立航空工业研究所')]:
        assert c[i].startswith(key,q-1) and label.split('并举')[0].lstrip('与') in c[i]
        out.append(['2007','原序2',str(i),str(q),str(len(key)),'异作辨析','','',label,sha(c[i]),'',src['阅读地址']])
    return out

if __name__=='__main__':
    result=verify(*map(Path,sys.argv[1:]))
    with Path(__file__).with_name('flight-202.csv').open(encoding='utf-8-sig',newline='') as f:
        assert result==list(csv.reader(f))
    print('S0567 三份同稿、20处定位、3处试校及回退核合')
