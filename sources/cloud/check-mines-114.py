"""2665 第2、7、10章定位、原典及试校指纹。仅读取，默认仅输出验证状态。"""
import argparse
import csv
import gzip
import hashlib
import json
import re
import subprocess
from pathlib import Path

WREF='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
NREF='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
ORIG='053ffbdb17715f445e6528b99acd207a3c18ecf6b2fba9754f8e10019c0616de'
NEWS='https://www.gutenberg.org/cache/epub/45631/pg45631.txt'
EXAMPLES=[
    (183,272,'III',1300,1306,'人物年龄、卷发及服饰顺序','65119343d8d74576255578ee50186cd08f78fe10fb1fd147f3f33b243ea50c91'),
    (253,355,'VI',2237,2240,'孩子的两次呼喊和伸臂，移至本段之首','b96798b292d3a63f138329304dc992d87cd165365b7b2c44548b1c410b42ef4d'),
    (255,357,'VI',2181,2189,'抱紧母亲、被拉扯至险些跌倒','65b0ce928e9378c65c69d9e8dea07f4f8efafbb6c9724bf992796dc80c80d4d8'),
    (257,359,'VI',2189,2192,'哀求不要分离、请求一同买下','c00fe2f8a5fb337f0f6e47b218741d38f6010910fc3d0ce95293e2795c7bb021'),
    (259,361,'VI',2192,2193,'呼求慈悲、跪求买主','080ec0a495bc692a56fa00a3e95b9ff7f0af2b751b00032b542d90389297050d'),
    (261,363,'VI',2193,2194,'直接引语到表示将死的句子结束','055da2dc6ba2f5e696d252485aaa7f37dba46802dece05257d8eec5a0c99dfab'),
    (261,363,'VI',2196,2200,'转间接叙述，子女名与身份有改写','1f861ec013f51812b0d49d6afe5f31dc1503fc6a7f5f7514c36ea13f782f197b'),
    (367,487,'VI',2103,2108,'船上患病与孩子哭泣，小说改换病程','1ff8199ac64f2737eeae7270bd34c6c389b2e668046c451f730783b7edff2881'),
]
POSTS={
    12674542:'b8a54fe8e6f05e120ed3268440b2a7417d94bac4fe250583915f4d44623d9d75',
    12741773:'9c139983128533d48961dabcd90d3976033da3503e98c78241d0ece39cb557c1',
    12741813:'7eeb7d86ba6cc502e64c75046020fc197997cf57d2df1df83bfb7540941e369d',
    12741822:'a1e8273600dbb49ab42ac534d8bc8672a2c034efa78becae6f5309c26e6af5fe',
    12741824:'fa8efc4d94150af31a7a7ebeeb8070e8da93df6aa188b9b5da98d8a0a6d5b8bf',
}


def sha(s):
    return hashlib.sha256(s.encode() if isinstance(s,str) else s).hexdigest()


def git(root,ref,path):
    return ['']+subprocess.check_output(['git','-C',str(root),'show',ref+':'+path]).decode().splitlines()


def verify_raw(path):
    with gzip.open(path,'rb') as f:
        t=next(t for b in f if b'12741813' in b for t in [json.loads(b)] if int(t['tid'])==784516)
    selected=[(int(p['pid']),sha(p['content'])) for p in t['posts'] if int(p['pid']) in POSTS]
    assert dict(selected)==POSTS
    assert [i for i,_ in selected][1:4]==[12741773,12741813,12741822]


def verify(pri,wiki,north,raw=None,book=None):
    selected=next(p for p in Path(pri).glob('library/*/*/2665 */02*.txt') if sha(p.read_bytes())==ORIG)
    l=['']+selected.read_text().splitlines()
    w=git(wiki,WREF,'data/wikitext/石城银矿.txt')
    n=git(north,NREF,'content/beichao/784516.md')
    assert l[55]==w[108] and l[55] in n[168]
    assert l[461]==w[590] and l[461] in n[352]
    assert '这一段不停的和谐' in n[284] and '第八章' in n[290]
    assert all(l[i]==w[i+102] for i in range(237,264,2))
    assert l[55][52:62]==l[55][52]+l[55][100:109]
    assert '甲板' in l[193] and l[253][18]=='?' and l[261][23]=='”'
    assert '**' in l[559]
    if raw:
        verify_raw(raw)
    if book:
        with open(book,'r',encoding='utf-8-sig') as stream:
            if str(book).endswith('.tmp'):
                source={int(i):v for i,v in json.load(stream).items()}
            else:
                source={}
                for i,s in enumerate(stream,1):
                    if i>2240:
                        break
                    if any(a<=i<=b for _,_,_,a,b,_,_ in EXAMPLES):
                        source[i]=s.rstrip()
    parallels=[['编号','选本行','旧页行','英文章','英文起行','英文止行','对照点','中文行SHA256','英文段SHA256','原典']]
    for i,j,ch,a,b,note,h in EXAMPLES:
        assert l[i]==w[j]
        if book:
            assert h==sha('\n'.join(source[q] for q in range(a,b+1)))
        parallels.append([2665,i,j,ch,a,b,note,sha(l[i]),h,NEWS])
    changes=[
        (55,101,'','“','第二次感叹与第53至62位相同，取最小开引范围'),
        (263,110,'”','','第三人称叙述，无跨段开引。第261行内直接引语已闭合'),
        (461,148,'”','','矿区叙述连续，无直接引语'),
        (263,13,'扳','板','同篇67、79、81、179、193行同指船上甲板'),
        (263,53,'肓','育','接受教育，形近误字试校'),
    ]
    for i,j in [(253,31),(257,22),(261,118),(261,145)]:
        changes.append((i,j,'幵','开','动词推开、分开、离开中的形近字试校'))
    for i,j in [(253,39),(255,39),(255,80),(255,121),(257,37),(259,13),(261,106),(261,147),(263,39),(263,80)]:
        changes.append((i,j,' ','','词间空格，按连续语意试并'))
    detail=[['编号','章','选本行','选本列','旧页行','原字','试校','依据','原章SHA256','试校章SHA256']]
    for ch,lo,hi in [(2,21,55),(7,195,263),(10,413,461)]:
        z={i:l[i] for i in range(lo,hi+1)}
        edits=sorted(r for r in changes if lo<=r[0]<=hi)
        def text():
            return '\n'.join(z.values())+'\n'
        old=text()
        assert old.count('”')-old.count('“')==1
        for i,j,x,y,_ in reversed(edits):
            assert z[i][j-1:j-1+len(x)]==x
            z[i]=z[i][:j-1]+y+z[i][j-1+len(x):]
        new=text()
        assert new.count('”')==new.count('“')
        for i,j,x,y,why in edits:
            assert z[i][j-1:j-1+len(y)]==y
            z[i]=z[i][:j-1]+x+z[i][j-1+len(y):]
            detail.append([2665,ch,i,j,{55:108,461:590}.get(i,i+102),x.replace(' ','U+0020'),y,why,sha(old),sha(new)])
        assert text()==old
    return detail,parallels


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('pri','wiki','north','--raw','--book'):
        p.add_argument(name,type=Path)
    a=p.parse_args()
    for rows,file in zip(verify(**vars(a)),('mines-114.csv','northup-114.csv')):
        with Path(__file__).with_name(file).open(encoding='utf-8-sig',newline='') as f:
            assert list(csv.reader(f))==[list(map(str,r)) for r in rows]
    print('2665 三章19处试校复原通过，八处原典定位，已核备份',bool(a.raw),'已核英文存本',bool(a.book))
