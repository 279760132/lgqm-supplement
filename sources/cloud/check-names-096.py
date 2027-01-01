"""096 只读复核。参数顺序为补遗根、私存根。试校结果只在内存生成。"""
import csv
import hashlib
from pathlib import Path
import sys
import unicodedata

SHA = {'S0600':'2a56fccd339f47dad9b181e97f446c4d5784b2df96579aa335257b21ce49a915',
       'S0605':'d7674901fa7c20300c45a5b56712e9bbcb8eb7120caba4e58eb4789e50971a6e',
       'S0635':'d932c7e1979331c83aa09eb160f8be4699edc2c03b3021a1b1335bf10cd928d6'}
TRIAL = '54d4304ae57b805cedd1ddda2e0cafaf89b71feca4d3767ad0e7a51e7bd4d607'
POINTS = [(7,69),(65,159),(81,12),(91,6),(115,5)]

def sha(b):
    return hashlib.sha256(b).hexdigest()

def norm(s):
    return ''.join(c for c in unicodedata.normalize('NFKC',s).casefold() if c.isalnum())

def read_parts(pub,home,number,k,zone,total):
    with (pub/'sources'/f'collection-{number}-parts.csv').open(encoding='utf-8-sig',newline='') as f:
        rows=[r for r in csv.DictReader(f) if r['编号']==k and r['分区']==zone]
    parts=sorted((home/('分件' if zone=='正文' else zone)).glob('*.txt'))
    assert len(parts)==len(rows)==total
    out=[]
    for i,(p,r) in enumerate(zip(parts,rows),1):
        b=p.read_bytes()
        assert int(p.name[:3])==int(r['顺序'])==i
        assert sha(b)==r['分件 SHA-256']
        out.append(b)
    return out

def verify(public,private):
    pub,pri=Path(public),Path(private)
    names=['69学社','六九学社','93学社','96学社','93学生']
    for k,batch,n in [('S0600','079',31),('S0605','019',13)]:
        home,=pri.glob('*/*官坛*/分书/'+k+' *')
        chunks=read_parts(pub,home,5,k,'正文',n)
        src,=pri.glob('*/'+batch+'/'+k+'/02*txt')
        b=src.read_bytes()
        assert sha(b)==SHA[k]
        a=b.decode().splitlines()
        before=[x for v in chunks for x in v.decode().splitlines() if x]
        after=[x for x in a if x]
        assert list(map(norm,before))==list(map(norm,after))
        counts=[b.decode().count(s) for s in names]
        assert counts==[sum(x.count(s) for x in before) for s in names]
        if k=='S0600':
            assert len(a)==339 and counts==[30,1,19,6,1]
            assert '9月6号' in a[56] and '96学社' in a[56] and a[56].count('93学社')==2
            assert '改成69学社' in a[60] and '为什么叫69学社' in a[62]
            assert '六九学社' in a[64] and '这样定吧' in a[66]
            assert '93学生' in a[70] and '69学社' in a[72] and a[72].count('93学社')==2
            assert '1676年' in a[320] and a[330].count('96学社')==5
            assert [(i,x.count('**')) for i,x in enumerate(a,1) if '**' in x]==[(77,2),(99,1),(101,1),(103,1),(121,1),(131,1),(149,1)]
        else:
            assert len(a)==495 and counts==[0,0,0,52,0]
        print(k,n,len(before),counts)
    k='S0635'
    home,=pri.glob('*/*官坛*/分书/'+k+' *')
    chunks=read_parts(pub,home,12,k,'正文',10)
    notes=read_parts(pub,home,12,k,'附录',2)
    src,=home.glob('02 *txt')
    b=src.read_bytes()
    assert b==b'\n'.join(chunks) and sha(b)==SHA[k]
    s=b.decode()
    a=s.splitlines()
    assert len(a)==205 and a[-1]=='完' and len(''.join(s.split()))==13977
    assert '表弟' in notes[0].decode() and '删除这个人物' in notes[0].decode()
    assert '暂时没有写出来' in notes[1].decode()
    assert '表弟' not in s and '表兄弟' in a[162] and '表亲' in a[168]
    assert '表哥' in a[172] and '表妹' in a[174]
    assert [i for i,x in enumerate(a,1) if '**' in x]==[43,145,157]
    assert '距离大概XXXXX，速度约为XXXX' in a[62]
    assert s.count('林拓海')==58 and s.count('林托海')==5
    assert all(('林拓海' in a[i-1]) for i in [7,65,77,89,105,125])
    assert '林舰长' in a[78]
    for i,j in POINTS:
        assert a[i-1][j-1:j+2]=='林托海'
    trial=s.replace('林托海','林拓海').encode()
    assert sha(trial)==TRIAL
    print(k,len(chunks),len(notes),'试校 SHA-256',sha(trial))
    return trial

if __name__=='__main__':
    verify(*sys.argv[1:])
