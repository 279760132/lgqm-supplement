"""复核补署、引用、图位和引唱边界。只核定位，不输出引文。"""
import argparse,csv,io,hashlib,re,html
from pathlib import Path
from functools import lru_cache
if not __debug__:raise SystemExit('请启用断言')
cli=argparse.ArgumentParser(description=__doc__)
cli.add_argument('public',type=Path)
cli.add_argument('--private',type=Path,help='选核附录指纹')
cli.add_argument('--archive',type=Path,help='S0905 灰机16533原始响应')
args=cli.parse_args()
c=args.public/'sources/cloud'
def sha(blob):return hashlib.sha256(blob).hexdigest()
def parse(blob):return list(csv.DictReader(io.StringIO(blob.decode('utf-8-sig'))))
@lru_cache(None)
def data(name):return parse((c/name).read_bytes())
def demand(k,s):
    f=c/'text'/k/'chapters'/f'{int(s):03}.txt'
    return f.read_bytes()
def line(k,n):
    return (c/'text'/k/'manuscript.txt').read_text().splitlines()[n-1]
blob=Path(__file__).with_name('credits-198.csv').read_bytes()
assert sha(blob)=='02a498fe5806b3d4a230fe07c073f1ce75d8e7bc1766443c551cadfe3535f79c'
notes=parse(blob)
prior={r['编号']:r for r in data('scope-194.csv')}
assert len(notes)==67 and len({r['编号'] for r in notes})==44
assert len({(r['编号'],r['目录表'],r['顺序'])for r in notes})==67
n=0
for q in notes:
    k=q['编号'];seq=q['顺序'];f=q['目录表'];tag=prior[k]['核稿批次']
    assert q['书目署名']==prior[k]['署名'] and (c/q['补充依据']).is_file()
    assert f in ('chapters-'+tag+'.csv','annex-'+tag+'.csv')
    r,=[r for r in data(f) if r['编号']==k and r['顺序']==seq]
    assert q['分件SHA256']==r['SHA256'] and q['分件名']==r['分件名']
    if k=='S0796':
        a,=[a for a in data('byline-034.csv') if a['编号']==k and a['顺序']==seq]
        assert a['章节SHA256']==r['SHA256'] and a['署名位置']==q['原始位置']
        assert q['原位与说明']=='旧页第'+a['署名行']+'行，'+a['分署']
    else:assert r['来源']==q['原始位置']
    if f.startswith('chapters'):
        assert sha(demand(k,seq))==r['SHA256'],(k,seq)
    else:
        n+=1
        if args.private:
            a=(args.private/'cloud'/tag/k/'附录'/(seq.zfill(3)+'.txt')).read_bytes()
            assert sha(a)==r['SHA256'],(k,seq)
assert n==33
for file,signals in [('fenghuang-117.md',['copyrightPermission','need_review']),('answer-119.md',['reshipmentSettings','disallowed','isCopyable']),('origins-192.md',['家人','死亡']),('rights-102.md',['习珂博客'])]:
    text=(c/file).read_text()
    assert all(t in text for t in signals)
for r,j,pos in zip(data('images-101.csv'),[2,5,7,9],[20,26,42,60],strict=True):
    assert r['编号']=='S0862' and int(r['备份行'])==pos
    b=demand('S0862',j).decode().strip()
    assert len(''.join(b.split()))==int(r['图文字符']) and sha((b+'\n').encode())==r['图文SHA256']
marks=data('markers-114.csv')
assert [(int(t['旧页行']),int(t['起位']),int(t['止位'])) for t in marks]==[(842,63,70),(845,1,11),(847,1,12),(849,1,11),(851,1,11),(853,1,12),(855,1,15),(857,1,11),(862,56,71)]
assert all(t['编号']=='2278-06-02' and re.fullmatch('[0-9a-f]{64}',t['原片段SHA256']) for t in marks)
assert line('2278-06-02',89)[55:57]=='……'
r,=[t for t in data('align-130.csv')if t['旧页行']=='688']
assert r['归属']=='引唱前叙事' and r['原行SHA256']==r['总集行SHA256']
assert len(line('2278-04',156))==16 and line('2278-04',156).endswith('。')
z=line('N0004-55',169)
assert all(z[i-1]=='“' and z[j-1]=='”' for i,j in [(158,174),(176,188)])
assert '顺口溜' in z[188:] and '童谣' in z[188:]
u,=[t for t in data('witness-153.csv')if t['编号']=='S0905']
assert u['修订']=='16533' and u['响应SHA256']=='c56f2db68c4fbc6f0d20ca769b470243fe705862ef614777b6d84cbd80afaddd'
if args.archive:
    raw=args.archive.read_bytes()
    assert sha(raw)==u['响应SHA256']
    lines=raw.decode().splitlines()
    get=lambda n:html.unescape(re.sub('<[^>]*>','',lines[n-1]))
    assert '火星后继者' in get(440) and '涉及方面' in get(440) and get(441).startswith('改编')
print('44号67处，34件分章、33件附录。16则署名、4处图文及2篇引唱边界已核。附录原件',bool(args.private),'修订16533原页',bool(args.archive))
