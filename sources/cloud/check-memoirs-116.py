"""S0261 原第3件的离线校核。默认只读，译本仅供对照。"""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import unicodedata

if not __debug__:
    raise SystemExit('请勿关闭断言')
BASE = 'd4406a05d36dd361627aef1d7679c25ae8b83dce'
SOURCE = 'e906a7a23d5d1012cbc5556119eed42423612314f994b149d258a00921a4d408'
HEADINGS = ['引子与旧时空注','鸿门宴一则','联合会','我与符悟本同志的谈话','我与林默天首长的会面与谈话']
STARTS = (1,19,123,151,279)
URL = 'https://lgqmonline.top/thread-17028-1-1.html#pid532562830'


def sha(b):
    return hashlib.sha256(b).hexdigest()


def size(text):
    return len(''.join(text.split()))


def norm(s):
    return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())


def read(p):
    with p.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def table(pub,name):
    b = subprocess.check_output(['git','-C',str(pub),'show',BASE+':'+name])
    return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))


def one(p,pattern):
    found, = p.glob(pattern)
    return found


def manuscript(pri):
    root = one(Path(pri),'*/*十二辑/分书/S0261 *')
    body = one(root,'分件/003 *').read_bytes()
    assert sha(body)==SOURCE
    return body


def chapter(text):
    lines = text.splitlines(keepends=True)
    assert len(lines)==357
    assert [lines[i-1].strip() for i in STARTS[1:]]==HEADINGS[1:]
    chunks = [''.join(lines[a-1:b-1]).encode() for a,b in zip(STARTS,STARTS[1:]+(358,))]
    assert b''.join(chunks)==text.encode()
    return chunks


def audit(pri,pub):
    source = manuscript(pri)
    raw = source.decode()
    n = norm(raw)
    assert len(n)==10629 and size(raw)==12006
    root = one(pri,'*/*十二辑/分书/S0261 *')
    assert one(root,'02 *.txt').read_text().splitlines()[108:465]==raw.splitlines()
    for r in table(pub,'sources/collection-12-parts.csv'):
        if r['编号']=='S0261' and ((r['分区']=='正文' and int(r['顺序']) in (2,3,4)) or (r['分区']=='附录' and int(r['顺序']) in (1,2))):
            part = '分件' if r['分区']=='正文' else '附录'
            b = one(root,part+'/%03d *'%int(r['顺序'])).read_bytes()
            assert sha(b)==r['分件 SHA-256']
    assert '契丹自由民回忆录' in one(root,'附录/001 *').read_text().splitlines()[12]
    assert '回忆录的主人马赫诺' in one(root,'分件/004 *').read_text().splitlines()[2]
    assert raw.splitlines()[98]=='*' and raw.count('*')==1 and raw.splitlines()[356]=='—————'
    master = one(pri,'*/*总集/底稿索引.csv')
    record = one(pri,'*/*/逐集视频.csv')
    points = {(r['卷号'],r['分P']):r for r in read(record)}
    terms = {n[i:i+15] for i in range(len(n)-14)}
    works = {(r['异号'],r['分P']):r['原序'] for r in table(pub,'sources/cloud/intersections-040.csv')
             if r['编号']=='S0261' and r['关系']=='项目已制分P'}
    assert len(works)==11
    indexed = {(k,v):p for (k,p),v in works.items()}
    reports = {}
    seen = set()
    count = 0
    for row in read(master):
        f = master.parent/row['文件']
        if not f.is_file():
            continue
        count += 1
        b = f.read_bytes()
        assert sha(b)==row['SHA256']
        other = norm(b.decode('utf-8-sig'))
        k,seq = row['卷号'],row['原序']
        part = indexed.get((k,seq),'') if row['分类']=='正文' else ''
        if part:
            pp = points[k,part]
            assert not seq or norm(row['篇名']) in norm(pp['标题'])
            seen.add((k,part))
        common = {other[i:i+15] for i in range(len(other)-14) if other[i:i+15] in terms}
        if not (part or common):
            continue
        mask = set()
        for i in range(len(n)-14):
            if n[i:i+15] in common:
                mask.update(range(i,i+15))
        if mask:
            prefix = len(norm(''.join(raw.splitlines()[:70])))
            line = norm(raw.splitlines()[70])
            assert mask <= set(range(prefix,prefix+len(line)))
            assert mask and max(mask)-min(mask)+1==len(mask)
        reports[k,seq] = [k,part,seq,row['篇名'],len(mask),sha(b)]
    assert count==3523 and seen==set(works)
    expected = {(r['异号'],r['原序']):int(r['连续15字起算覆盖归一字']) for r in table(pub,'sources/cloud/intersections-040.csv')
                if r['编号']=='S0261' and r['分件']=='3'}
    assert {k:v[4] for k,v in reports.items() if v[4]}==expected
    assert sum(v[4] for v in reports.values() if v[1])==56
    report = [['卷号','项目分P','原序','原题','本件命中归一字','对照件SHA256']]
    report.extend(r for key,r in sorted(reports.items()))
    return report


def pieces(pri):
    """返回原始分件、仅校标点和间隔的正文及另列的试校本字节。"""
    raw = manuscript(pri)
    rows = raw.decode().splitlines(keepends=True)
    for n,src in enumerate(rows,1):
        s=src.rstrip('\r\n')
        if n==17:
            s=s.replace('1636)','1636）')
        if n==71:
            assert s.count('“')==3 and s.endswith('“')
            s=s[:-1].replace('：“世界','：‘世界').replace('身上。”','身上。’')+'”'
        if n==147:
            s=s.replace('，，','，')
        if n==251:
            s=s+'”'
        if n in (297,303,315,335):
            assert s.endswith('"')
            s=s[:-1].rstrip()
        if n in (299,305,337):
            s='"'+s
        if n==337:
            s=s.replace('目 标。','目标）。')
        if n==347:
            s=s.replace('错"\'不可','错不可')
        if n>=283:
            for marker,pair in [('"','“”'),("'",'‘’')]:
                assert s.count(marker)%2==0,n
                signs=iter(pair*(s.count(marker)//2))
                s=re.sub(re.escape(marker),lambda m:next(signs),s)
            s=re.sub(r'(?<=[一-鿿]) +(?=[一-鿿])','',s)
        rows[n-1]=s+src[len(src.rstrip('\r\n')):]
    body=''.join(rows)
    assert norm(body)==norm(raw.decode())
    stack=[]
    for ch in body:
        if ch in '“‘（｛':
            stack.append(ch)
        elif ch in '”’）｝':
            assert stack.pop()==dict(zip('”’）｝','“‘（｛'))[ch]
    assert not stack
    trial=rows.copy()
    for n,a,b in [(107,'真相在在','真相在'),(285,'特别是是伪明一对','特别是伪明——对'),(307,'真令憾','真令人遗憾'),(347,'错不可避免','错误是不可避免')]:
        assert trial[n-1].count(a)==1
        trial[n-1]=trial[n-1].replace(a,b)
    assert rows[152]==trial[152]==raw.decode().splitlines(keepends=True)[152]
    return raw,body.encode(),''.join(trial).encode()


def changes(pri):
    data = pieces(pri)
    variants = [b.decode().splitlines() for b in data]
    out = [['第3件行','提取稿行','母稿行','性质','备注','原行SHA256','排印校读SHA256','试校SHA256','出处']]
    why = {
        17:'纪年括号配对',49:'仅叙述有人唱山歌',71:'答话内引，句末正闭引。项目命中全在引用内',
        99:'单星分场，保留位置',107:'试校叠字，后句有并列的在',121:'女又拆字照存',
        147:'并列两逗改一逗',153:'疑省对象，173行及英译仅注不补',
        187:'杜文与115行杜雯异写，保留',223:'临川与213行临武异写，保留',
        251:'本段合引，253对方开始答话',285:'试校重复的是及破折号，见下文287、译文344',
        297:'段末孤引连下段',299:'段首承297，见译文356',
        303:'段末孤引连下段',305:'段首承303，见译文365',
        307:'试校脱字，中文369及英译',315:'本段间接引语，去孤立闭引',
        335:'段末孤引属下文',337:'承335开引，目标后闭括号，见译文389',
        347:'两引符夹入字间，试校见中文402及英译',
        353:'告别及遗忘凭据，改编不同照留',355:'离院收束，保留改编对象',357:'章末横线，不接下一章'
    }
    for n,(a,b,c) in enumerate(zip(*variants,strict=True),1):
        if a==b==c and n not in why:
            continue
        what='另有试校' if c!=b else ('排印校读' if a!=b else '原样')
        out.append([n,n+54,n+108,what,why.get(n,'西文引号转中文或清除汉字间多余空格'),*[sha(x.encode()) for x in (a,b,c)],URL])
    return out


def aliases(p,pub):
    root=one(p,'*/*/底稿对照.csv').parent
    tables={f.name:read(f) for f in root.glob('*.csv')}
    tables['投稿记录']=json.loads((root/'投稿记录.json').read_text())
    tables['成品排重']=read(one(p,'*/*复核/成品排重.csv'))
    tables['旧排除']=read(one(p,'*/*十四辑/已制核查.csv'))
    tables['制作候选与排除']=read(one(p,'*/*复核/制作候选与排除.csv'))
    tables['补遗']=table(pub,'catalog.csv')
    tables['制作总表']=table(pub,'production/list.csv')
    words='S0261 安娜其 风起逍遥 契丹自由民 回忆录原型 思想与实践 鸿门宴一则 我与符悟本 我与林默天 532562830 532562831 e906a7a23d5d fe3590430272 38ee6931a13f'.split()
    for name,t in tables.items():
     m=set()
     for r in t:
      k=r.get('编号',r.get('卷号',''))
      z=norm(' '.join(r.values()))
      keys=[x for x in words if norm(x) in z]
      if keys:m.add(k)
     assert m=={'补遗':{'2862'},'制作总表':{'S0261','S0261-02','2862'}}.get(name,set()),name
    assert len(tables)==12


def checks(pri,pub):
    aliases(pri,pub)
    for name,computed in [('memoirs-116.csv',changes(pri)),('memoirs-project-116.csv',audit(pri,pub))]:
        with Path(__file__).with_name(name).open(encoding='utf-8-sig',newline='') as f:
            assert list(csv.reader(f))==[list(map(str,row)) for row in computed]
    print('S0261 第3件。两楼相邻章节、原件与附录、项目11集和历史3523件通过。')
    selections = pieces(pri)
    assert [sha(data) for data in selections]==[SOURCE,
        'fe35904302722ce88ccc0f0dad0debb3c81e0774f1afac9e17d31f5a900bb6c0',
        '38ee6931a13f13fb02f89423bd474ca5a61d8ff3cd6b439e1620cee482fce867']
    for name,body in zip(['原件','排印校读','另存试校'],selections):
        print(name,size(body.decode()),sha(body),len(chapter(body.decode())))


def editions(cn,en):
    with Path(__file__).with_name('memoirs-witnesses-116.csv').open(encoding='utf-8-sig',newline='') as f:
        for row in csv.DictReader(f):
            path = cn if row['文本']=='中文' else en
            if path:
                lines=path.read_text().splitlines()
                i=int(row['来源行'])
                if row['文本']=='中文' and len(lines)==98:
                    i-=336
                assert sha(lines[i-1].encode())==row['来源行SHA256'],row['来源行']
    if cn or en:
        print('提供的原型参考行核验通过。')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('pri',type=Path)
    p.add_argument('pub',type=Path)
    p.add_argument('--cn',type=Path)
    p.add_argument('--en',type=Path)
    args=p.parse_args()
    editions(args.cn,args.en)
    checks(args.pri,args.pub)
