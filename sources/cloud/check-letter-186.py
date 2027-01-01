"""传私存根，比对保留节点与选本、整件、分章。仅核位置及指纹。"""
from pathlib import Path
import csv,hashlib,json,re,sys
if not __debug__:raise SystemExit('请启用断言')
def sh(s):return hashlib.sha256(s.encode() if isinstance(s,str)else s).hexdigest()
def verify(v):
    d=v/'cloud/153/S0907-02'
    data=(d/'00 存本.txt').read_bytes()
    assert data==(d/'02 整理正文.txt').read_bytes()==(d/'分章/001.txt').read_bytes()
    assert sh(data)=='4d85b744f19f87d7a2f20cacb709579a9353f87cbbec5ccc974522fc70b989f9'
    page=(d/'原页.json').read_bytes()
    assert sh(page)=='147ded718f448c94f2aedbd19cda51fab28f886019254827d4c1e30e4bb84515'
    meta=json.loads(page)
    assert meta['版本']=='15142'
    a=['']+data.decode().splitlines()
    assert len(a)==23
    for i,x in enumerate(a[1:],1):
        assert meta['节点'][str(i+505 if i>1 else 505)]==(['p',x] if i>1 else ['h2',x])
    hit=lambda x:[(i,m.start()+1)for i,l in enumerate(a)for m in re.finditer(re.escape(x),l)]
    assert hit('马大帅')==[(2,4),(5,1),(8,1),(10,1),(14,1),(16,169),(17,1),(20,2),(21,107)]
    assert hit('马老帅')==[(4,7),(5,36)] and hit('凡卡')==[(16,13)]
    assert [(i,m.start()+1,len(m[0]))for i,l in enumerate(a)for m in re.finditer(r'\*+',l)]==[(3,40,2),(5,133,3)]
    assert [(i,c)for i,c in enumerate(a[16],1)if c in '“”']==[(1,'“'),(12,'”'),(20,'“'),(182,'”')]
    assert a[16][14:18]=='接着写道' and a[16][166:171]=='孙子马大帅'
    roles={2:'开篇写信人',4:'信中称呼',5:'写信人所想祖父',8:'执笔',10:'动作',14:'回想',17:'折信装封',18:'信封收件称呼',19:'补写动作',20:'信封另写姓名，受件名待核',21:'寄信',22:'梦见祖父'}
    rows=[['编号','修订号','原页行','存本行','首位','末位','位置判读','行SHA256']]
    for i,l in enumerate(a):
        for m in re.finditer('马大帅|凡卡|马老帅|\\*+|添上|爷爷',l):
            if m[0]=='爷爷' and i not in [18,22] or m[0]=='添上' and i!=19:continue
            if i==16:role='引语中间的叙述人名'if m[0]=='凡卡'else '同段书信落款'
            elif m[0].startswith('*'):role='原位置不补'
            elif i==5 and m[0]=='马大帅':role='写信人想及祖父'
            else:role=roles[i]
            rows.append(['S0907-02','15142',str(i+505),str(i),str(m.start()+1),str(m.end()),role,sh(l)])
    assert len(rows)==18
    return rows
if __name__=='__main__':
    rows=verify(Path(sys.argv[1]))
    with Path(__file__).with_name('letter-186.csv').open(encoding='utf-8-sig')as f:assert rows==list(csv.reader(f))
    print('S0907-02 OK 22 nodes, 17 locations')
