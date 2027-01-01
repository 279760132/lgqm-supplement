"""只读验证四号的来源、试校、逐件拼合和新收两篇与原队列的匹配。"""
import csv,io,re,sys,json,subprocess,hashlib,unicodedata
from pathlib import Path
if not __debug__: raise SystemExit('请启用断言')
PUB='e934098f177141057ec58b0ab20cedfe9bacd2b3'
ORG='d0792c9149e555cbb346868e5d5db5d8b63b2bad'
def sha(b):return hashlib.sha256(b if isinstance(b,bytes)else b.encode()).hexdigest()
def git(p,r,f):return subprocess.check_output(['git','-C',p,'show',r+':'+f])
def rows(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def norm(t):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',t).casefold())
def verify(p,v,o):
    def rd(f):return rows(git(p,PUB,'sources/cloud/'+f+'.csv'))
    book={r['编号']:r for r in rd('catalog')}
    keys=[r['编号']for r in rd('queue-151')if r['151批末']=='待核']
    assert len(keys)==56
    lib={x[1]:v/'library'/f for f,x in json.loads((v/'inventory/library.json').read_text()).items()if f.endswith('.txt')and x[2]=='plain'}
    def base(k):
        h=book[k]['存本SHA256']
        if k=='S0261':
            parts=[]
            for r in rd('segments-085'):
                if r['编号']!=k:continue
                a=r['校后分件SHA256']
                b=lib.get(a,v/'cloud/085/S0261/007 校后.txt').read_bytes()
                assert sha(b)==a
                parts.append(b)
            assert len(parts)==18
            b=b'\n'.join(parts)
        elif h in lib:b=lib[h].read_bytes()
        else:b=next(x.read_bytes()for x in (v/'cloud').glob('*/'+k+'/*.txt')if sha(x.read_bytes())==h)
        assert sha(b)==h
        return b.decode()
    tx={k:base(k)for k in keys+['S0900','2424','2461']}
    for k,h in [('S0905','8eb31251f1c390889bb5ab17e2dcd8b3b156a7dc7308ed6376722144d7fe0bba'),('S0906','a94fcb77f7fd687c42b96919276b8f4498ee999097b25c7751556a35be331799'),('S0907-02','4d85b744f19f87d7a2f20cacb709579a9353f87cbbec5ccc974522fc70b989f9')]:
        b=(v/'cloud/153'/k/'02 整理正文.txt').read_bytes()
        assert sha(b)==h
        tx[k]=b.decode()
    ref=[['编号','核对位置','行','起列','止列','核对对象','行SHA256','定位片段SHA256']]
    def at(k,key,n,j,w,label):
        if '/'in key:
            root,rev=(p,PUB)if key[0]=='补'else(o,ORG)
            text=git(root,rev,'content/'+key[1:]+'.md').decode()
        else:text=tx[key]
        z=text.splitlines()[n-1]
        assert z[j-1:j-1+len(w)]==w,(key,n,j)
        ref.append([k,key,n,j,j+len(w)-1,label,sha(z),sha(w)])
    k='S0049'
    for j in [28,29]:
        a,=v.glob(f'library/*/分书/S0049 */分件/{j:03}*.txt')
        tx[f'分件{j}']=a.read_bytes().decode()
    a=tx['分件29'].splitlines()[188]
    assert a.count('\u200b')==2 and a.replace('\u200b','')==tx[k].splitlines()[2526]
    at(k,'分件28',77,103,'何去何从','前件复语')
    at(k,'分件29',189,125,'何去何从','本件复语')
    at(k,'分件29',189,132,'众人拾柴，**\u200b','原件复语与遮字')
    at(k,k,2527,136,'**','净稿双星')
    at(k,'分件29',191,98,'众人拾柴','后文只摘四字')
    at(k,'原0007/0246',20,31,'众人拾柴','俗语用法甲')
    at(k,'原1010/0240',88,2,'众人拾柴','俗语用法乙')
    k='S0768'
    at(k,k,17,80,'*','注号')
    at(k,k,21,103,'****','括号甲')
    at(k,k,21,110,'******','括号乙')
    at(k,'2424',45,8,'管天管地','同署异篇')
    at(k,'原1010/0078',104,24,'管天管地','异篇用法')
    for x in ('S0900','S0906'):
        assert not re.search('管天|管地|卫生城市|居民区生活污染物',tx[x])
        ref.append([k,x,1,1,'全件','同署异篇无四词',sha(tx[x]),''])
    k='S0907-02'
    at(k,k,3,38,'铁拳**徽章','修订15142第508行')
    at(k,k,5,133,'***鲳鱼','修订15142第510行')
    at(k,'原0006/0045',70,22,'铁拳爆菊徽章','同长度异称甲')
    at(k,'原0007/0425',16,27,'铁拳齿轮徽章','同长度异称乙')
    assert not re.search('铁拳|徽章|鲳鱼',tx['2461'])
    ref.append([k,'2461',1,1,'全件','同署异篇无三词',sha(tx['2461']),''])
    k='S0897'
    at(k,k,13,198,'**','修订16683第477行')
    at(k,'2804',17,115,'阿贵顿时结巴了','同署异篇不可套用')
    at(k,'补2017/0023',42,57,'心旷神怡','成语用例一')
    at(k,'补1008/4068',28,47,'心旷神怡','成语用例二')
    d=v/'cloud/151/S0897'
    b=(d/'原件/16683.csv').read_bytes()
    assert sha(b)=='5d4e927fad27e71ca02e18aa3ffc1be729412c803432c6bda873e5a3b06e905f'
    page={int(r['页源行']):r['原文净段']for r in rows(b)}
    hold={int(r['修订16683行'])for r in rd('orange-reserved-151')}
    assert hold=={527,528,558,559,563,564} and hold.isdisjoint(page)
    before=['']+tx[k].splitlines(keepends=True)
    assert before[113].strip()==page[553]+page[555] and before[13].strip()==page[477]
    assert [(i,[j for j,c in enumerate(z,1)if c in '“”'])for i,z in enumerate(before)if z.count('“')!=z.count('”')]==[(93,[352,372,401,446,500]),(113,[1,7,238])]
    edits=[['编号','修订16683行','原页净段列','151行','151列','原字','试读','依据','净段SHA256','原稿行SHA256','试校行SHA256']]
    trial=before[:]
    for r,j,l,m,w,y,why in [(509,181,61,181,'恰','怡','成语试校'),(541,534,93,534,'个','','量词重叠试校'),(541,400,93,400,'：“','','出于后直接接书名出处'),(555,29,113,238,'”','','553行引语已闭合')]:
        z=trial[l]
        assert page[r][j-1:j-1+len(w)]==z[m-1:m-1+len(w)]==w
        trial[l]=z[:m-1]+y+z[m-1+len(w):]
        edits.append([k,r,j,l,m,w,y,why,sha(page[r]),sha(before[l].rstrip('\n'))])
    for row in edits[1:]:row.append(sha(trial[row[3]].rstrip('\n')))
    undo=trial[:]
    for _,r,j,l,m,w,y,*_ in reversed(edits[1:]):
        z=undo[l]
        assert z[m-1:m-1+len(y)]==y
        undo[l]=z[:m-1]+w+z[m-1+len(y):]
    assert undo==before and all(z.count('“')==z.count('”')for z in trial)
    parts=[['编号','分章','起行','止行','原字数','试校字数','151原件SHA256','试校SHA256']]
    def part(n,i,j,b):
        x=''.join(trial[i:j+1])
        assert b==''.join(before[i:j+1]).encode()
        parts.append([k,n,i,j,len(''.join(b.decode().split())),len(''.join(x.split())),sha(b),sha(x)])
    old=b''
    for r in rows((d/'目录.csv').read_bytes()):
        n=int(r['顺序'])
        b=(d/f'分章/{n:03}.txt').read_bytes()
        assert sha(b)==r['SHA256']
        part(n,int(r['起行']),int(r['止行']),b)
        old+=b
    part('全篇',1,len(before)-1,old)
    assert old==tx[k].encode() and parts[-1][4:6]==[11306,11302]
    compare=[['新收编号','原号','同段最长连续相同字数（不足6记0）','新稿行','新稿归一列','原件行','原件归一列','片段SHA256']]
    for x in ('S0905','S0906'):
        idx={}
        for n,z in enumerate(tx[x].splitlines(),1):
            a=norm(z)
            for i in range(len(a)-5):idx.setdefault(a[i:i+6],[]).append((n,i,a))
        for k in keys:
            best=[0,'','','','','']
            for m,z in enumerate(tx[k].splitlines(),1):
                b=norm(z)
                for j in range(len(b)-5):
                    for n,i,a in idx.get(b[j:j+6],()):
                        s=6
                        while i+s<len(a)and j+s<len(b)and a[i+s]==b[j+s]:s+=1
                        if s>best[0]:best=[s,n,i+1,m,j+1,sha(a[i:i+s])]
            compare.append([x,k,*best])
    fp=Path(__file__).with_name('dream-pairs-155.csv')
    if fp.is_file():
        data=fp.read_bytes()
        assert sha(data)=='9b2c20b8d6df70ca8596cd01b1249145d904e206ebaaa21fc869217adc6fbbdf'
        sig={r[col]for r in rows(data)for col in ['源净段SHA256','保留段SHA256']}
        assert len(rows(data))==42 and not any(sha(z.strip())in sig for key in keys for z in tx[key].splitlines())
        print('1041 段指纹42组，逐行相同0')
    else:print('未装入后续1041段指纹表，跳过此项')
    return {'readings':ref,'orange-edits':edits,'orange-trials':parts,'crosspages':compare}
if __name__=='__main__':
    if len(sys.argv)!=4:raise SystemExit('参数依次为公开库、私存根、原始书库')
    for name,tab in verify(*map(Path,sys.argv[1:])).items():
        f=Path(__file__).with_name(name+'-154.csv')
        assert list(csv.reader(f.open(encoding='utf-8-sig')))==[list(map(str,r))for r in tab],name
        print(name,len(tab)-1)
