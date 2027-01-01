"""S0049 历史抽取与零宽位置校验。依次传私存库、补遗库。只读取文本，不执行旧工具。"""
import csv,re,sys
from collections import Counter
from hashlib import sha256
from pathlib import Path

SCRIPTS={
 'lg37/core37.py':'81ad91141d6e6fe77dc569c4b7626bad1eeeeb538d1b71acd04c0c426e145ba8',
 'lg38/b38.py':'8d29cde7b250552d1a37cdd63fee16eb774f649f104a7bab613037b2ae337d02',
 'lg39/b39.py':'0b6d5c77b345a579ec91317f6eb5a520d0ce0c34be327a6d7468a1f42076017b',
 'lg40/core40.py':'166a8ea36608861a3fc7edc4ea1c391f41dfa565564ca1f44b9dc38b39843653',
 'lg41/check41.py':'c03faaaf378399bb0d1e7c54f335ad1874568597284b612170861d4026e0a697',
 'lg41/edit41.py':'f2997b15811091a3628dd665f947f04a763c51434ea69162faeeda73707ea220'}
COLUMNS='编号 原序 原发号 楼层 原行 U200B位置 紧前类 后接空格 本行零宽数 原行SHA256 固定链接'.split()
def h(b):
    return sha256(b).hexdigest()
def one(root,g):
    p,=root.glob(g)
    return p
def read(path):
    with path.open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))

def extract(pri,pub):
    src={}
    for k,expected in SCRIPTS.items():
        b=one(pri,'*/*/'+k).read_bytes()
        assert h(b)==expected
        src[k]=b.decode().splitlines()
    assert '〔原表 ' in src['lg38/b38.py'][70]and '｜' in src['lg38/b38.py'][70]
    assert "imgs=txt.count('<img')" in src['lg38/b38.py'][72]
    assert "images=r['imgs']" in src['lg39/b39.py'][74]
    assert 'restore(' in src['lg41/check41.py'][5]
    assert "aside(1,'首楼目录',1,87)"in src['lg41/edit41.py'][80]
    assert 'add(1,89)'in src['lg41/edit41.py'][81]
    directory=one(pri,'*/*官坛五辑/分件行号.csv')
    items={(r['分区'],int(r['次序'])):r for r in read(directory)if r['编号']=='S0049'}
    parts={(r['分区'],int(r['顺序'])):r for r in read(pub/'sources/collection-5-parts.csv')if r['编号']=='S0049'}
    assert len(parts)==42 and parts.keys()==items.keys()
    first,app=items['正文',1],items['附录',1]
    assert first['提取底本 SHA-256']==app['提取底本 SHA-256']=='f21b9b4cd2a81fad0924598e16e929e2283f198b8636cf1474755cff35233cb3'
    assert first['发文号或章节号']==app['发文号或章节号']=='532646206'
    assert first['来源页图片标签数']==app['来源页图片标签数']=='1'
    assert parts['附录',1]['校记']=='原楼第 1–87 行'and parts['正文',1]['校记']=='原楼第 89–265 行'
    assert items['正文',29]['来源页图片标签数']=='0'
    assert items['正文',29]['发文号或章节号']=='532647171'
    rec={}
    for key,r in items.items():
        data=(directory.parent/r['相对路径']).read_bytes()
        assert h(data)==r['分件 SHA-256']==parts[key]['分件 SHA-256']
        rec[key]=data.decode().splitlines()
    a=rec['附录',1]
    assert len(a)==87 and a[64]=='〔原表 1〕'and a[74]=='〔原表 2〕'
    headings=[(i,s)for i,s in enumerate(a,1)if s.startswith('《')]
    assert len(headings)==41
    assert [(i,s)for i,s in enumerate(a,1)if s and not s.startswith('《')]==[(1,a[0]),(65,a[64]),(75,a[74])]
    for n in [31,32,35,36]:
        assert headings[n-1][1]==parts['正文',n]['分件名']
    assert not any('｜'in s for s in a)
    assert [(j,s.count('**'))for j,s in enumerate(rec['正文',29],1)if '**'in s]==[(189,1)]
    data=[]
    for n in range(1,42):
        part=parts['正文',n]
        for j,s in enumerate(rec['正文',n],1):
            for m in re.finditer('\u200b',s):
                pos=m.start()
                before='双星' if s[:pos].endswith('**')else '标点'if s[pos-1] in '。？！…”，'else '文字'
                after='是' if s[pos+1:pos+2]==' ' else '否'
                data.append(['S0049',str(n),part['发文号'],part['楼层'],str(j),str(pos+1),before,after,str(s.count('\u200b')),h(s.encode()),part['阅读地址']])
    assert len(data)==142
    assert Counter((int(r[1])<32,r[6])for r in data)==Counter({(True,'双星'):1,(True,'标点'):33,(False,'标点'):9,(False,'文字'):99})
    assert [int(r[1])for r in data if int(r[1])>=32]==[32]*108
    assert Counter(int(r[4])for r in data if r[1]=='29')==Counter({121:1,149:1,153:1,173:1,187:2,189:2})
    target=rec['正文',29][188]
    assert target[135:140]=='，**\u200b 'and '众人拾柴'in rec['正文',29][190]
    edited=one(pri,'*/013/S0049/02 *txt').read_text().splitlines()
    assert target.replace('\u200b','')==edited[2526]
    assert edited[2526][135:137]=='**'
    return data

if __name__=='__main__':
    rows=extract(*map(Path,sys.argv[1:]))
    with Path(__file__).with_name('spacing-105.csv').open(encoding='utf-8-sig',newline='')as f:
        assert list(csv.reader(f))==[COLUMNS]+rows
    print('S0049：历史程序六份、目录与四十一件、零宽字符142处通过。')
