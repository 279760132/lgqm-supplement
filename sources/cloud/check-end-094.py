"""核旧页、025四件和星号位置。另可输入两份词例来源作逐行比对。"""
import hashlib
from pathlib import Path
import re
import subprocess
import sys

W = 'a4f7b3385a6ddd115abd1633f8e205a67c60076f'
RAW = 'e3e9d8c30114e9bc7ffc06db96f85183b151675e64140b8e827e8e8ae20f79dd'
TEXT = '9a4084d309dc829c57b0ee2a60da5304e1d31462ffd52a16aa101aae4c1e4166'
PARTS = [
    (1,54,1935,'d8066fc4c82ab8914bd85e249c0eeac856f7b9962e8a16110cc3c55242d3719f'),
    (55,146,3463,'4358cd4ba837c808b25d976d822aec5856eac75258fb4469182de845ab45ab1e'),
    (147,214,3033,'c57a3776eedded325dab03eea0751228a65d41f40e20108e732a72035f8255af'),
    (215,299,2692,'760b2484c85eacc1d77daf7278bbb0a2f3f98de78836469af41234029266adac'),
]
EXAMPLES = [
    (278,40,'17a988d75739b24f3c77a84abd7053b036fefd9dc43d394092a6f52fe622b9b5'),
    (115,128,'474ac99570319bfed723d25fddd6e28e6cad0ebea7fa2cc0fd00d52294046262'),
]


def digest(data):
    return hashlib.sha256(data).hexdigest()


def example(line, col, expected):
    assert digest(line.encode()) == expected and line[col-1:col+3] == '弹药配备'


def verify(original, private=None, *sources):
    w=subprocess.check_output(['git','-C',original,'show',W+':data/wikitext/五百废的末日.txt']).decode().splitlines()
    assert '命运选中的人' in w[9] and '4295951446' in w[10] and w[25].endswith('= 完结')
    assert '蘑菇云' in w[350] and w[354].endswith('至此终焉。')
    assert all('Image:五百废的末日.jpg' in w[i-1] for i in (4,353))
    assert re.search(r'<div[^>]*></div></center>\]\]$',w[352])
    assert [i for i,x in enumerate(w,1) if '*' in x] == [229] and w[228].count('*')==1
    pairs=[(i,x) for i,x in enumerate(w,1) if 35<=i<=355 and i!=353 and x]
    assert len(pairs)==150 and pairs[73][0]==191 and pairs[91][0]==229
    p=[t for _,t in pairs]
    raw=('\n\n'.join(p)+'\n').encode()
    assert digest(raw)==RAW and p[73][4]=='“'
    p[73]=p[73][:4]+'”'+p[73][5:]
    text='\n\n'.join(p)+'\n'
    a=text.splitlines()
    assert digest(text.encode())==TEXT and len(a)==299 and len(''.join(text.split()))==11123
    assert a[182]==w[228] and a[182][42:47]=='弹药*配备'
    assert a[182][47:50]=='也消耗' and a[182][58:62]=='重新补给'
    assert [(i,x.count('“')-x.count('”')) for i,x in enumerate(a,1) if x.count('“')!=x.count('”')]==[(237,1),(239,-1)]
    chunks=[]
    for start,end,count,expected in PARTS:
        t=''.join(text.splitlines(keepends=True)[start-1:end])
        assert len(''.join(t.split()))==count and digest(t.encode())==expected
        chunks.append(t.encode())
    assert b''.join(chunks)==text.encode()
    if private:
        d=Path(private)/'cloud/025/2144'
        assert (d/'00 存本.txt').read_bytes()==raw and (d/'02 整理正文.txt').read_bytes()==text.encode()
        for i,c in enumerate(chunks,1):
            assert (d/'分章'/f'{i:03d}.txt').read_bytes()==c
    print('2144 旧页150段、025四件11123字、单星原位及图位前后复核通过')
    if sources:
        for f,(i,col,expected) in zip(sources,EXAMPLES,strict=True):
            example(Path(f).read_text(encoding='utf-8').splitlines()[i-1],col,expected)
        print('两项词例行号、字位、散列通过')


if __name__=='__main__':
    if not __debug__ or len(sys.argv)not in (2,3,5):
        raise SystemExit('python3 check-end-094.py 原书库 [私存库 [词例文件一 词例文件二]]')
    verify(*sys.argv[1:])
