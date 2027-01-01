"""复核三份题注及分章来源。根目录参数为补遗库，可加 --original 原书库。"""
from pathlib import Path
from urllib.parse import unquote,urlsplit
from functools import lru_cache
import argparse,csv,hashlib,io,subprocess,re,unicodedata
if not __debug__: raise SystemExit('请启用断言')
cli=argparse.ArgumentParser(description=__doc__)
cli.add_argument('public',type=Path)
cli.add_argument('--original',type=Path)
cli.add_argument('--baseline',action='store_true',help='补丁应用前核旧目录和原件')
args=cli.parse_args()
c=args.public/'sources/cloud'
src=Path(__file__).resolve().parent
rev='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
def h(t):
    return hashlib.sha256(t if isinstance(t,bytes) else t.encode()).hexdigest()
@lru_cache(None)
def rows(fname,d=c):
    return list(csv.DictReader(io.StringIO((d/fname).read_bytes().decode('utf-8-sig'))))
def pinned(name,digest):
    assert h((src/name).read_bytes())==digest
    return rows(name,src)
@lru_cache(None)
def original(url):
    path=unquote(urlsplit(url).path)
    head='/lzjluzijie/lgqm/blob/'+rev+'/'
    assert path.startswith(head+'data/wikitext/')
    return subprocess.check_output(['git','-C',args.original,'show',rev+':'+path[len(head):]]).decode().splitlines()
def many(k):
    return c/'text'/k
items=pinned('boundaries-201.csv','d5d447110613243228674536f2e6c9d4de50854a409ba4d569423e8d871896f4')
fixes=pinned('reading-201.csv','a50794b1f2f6a41e6355eab4bc12dc7fca51b077df5594bbe941c9dce5dc260e')
assert len(items)==7 and {r['编号'] for r in items}=={r['编号'] for r in fixes}=={'2053','2278-02','2281'}
release={r['编号']:r for r in rows('transfer-197.csv')}
seen=set();chapters={};total=0
for k,r in release.items():
    d=many(k)
    book=(d/'manuscript.txt').read_bytes()
    assert h(book)==r['选本SHA256']
    lines=book.decode().splitlines()
    start=1
    parts=[p for p in rows('chapters-'+r['核稿批次']+'.csv')if p['编号']==k]
    for i,p in enumerate(parts,1):
        assert int(p['顺序'])==i and int(p['起行'])==start
        stop=int(p['止行'])
        b=(d/'chapters'/f'{i:03}.txt').read_bytes()
        assert lines[start-1:stop]==b.decode().splitlines() and h(b)==p['SHA256']
        text=re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',b.decode()).casefold())
        assert text and h(text) not in seen,(k,i)
        seen.add(h(text))
        chapters[k,str(i)]=p
        total+=1;start=stop+1
    assert len(parts)==int(r['正文分件']) and start==len(lines)+1
assert (len(release),total)==(134,337)
for r in items:
    k=r['编号'];s=r['顺序'];tag=r['核稿批次']
    p=chapters[k,s];d=many(k)
    assert r['选本SHA256']==release[k]['选本SHA256'] and r['分件SHA256']==p['SHA256']
    assert r['旧目录地址']==p['来源'] and r['分件名']==p['分件名']
    m,pn,a,b,x,u,v=(int(r[f])for f in '选本行 分章行 起位 止位 旧页行 旧起位 旧止位'.split())
    t=(d/'manuscript.txt').read_text().splitlines()[m-1]
    assert m==int(p['起行'])+pn-1
    assert t==(d/'chapters'/(s.zfill(3)+'.txt')).read_text().splitlines()[pn-1]
    assert h(t)==r['选本行SHA256'] and h(t[a-1:b])==r['片段SHA256']
    base=r['旧目录地址'].split('#')[0]
    assert r['原位']==base+'#L'+str(x)
    assert r['分件复核地址']==(base+'#L38-L58' if k=='2053' else r['旧目录地址'])
    if args.original:
        old=original(base);w=old[x-1]
        assert h(w)==r['旧页行SHA256']
        if r['类型']=='格式残符':
            assert w[u-1:v]=="'"*6 and t[a-1:b]=="'"
        else:assert w[u-1:v]==t[a-1:b]
        if x==38:assert w==t and len(t)==143 and t[8:].startswith('崇祯')
        if k=='2281':
            for n,j in [(49,2),(63,3)]:
                assert old[n-1]==(d/'chapters'/f'{j:03}.txt').read_text().splitlines()[0]
    if not args.baseline:
        section=(c/f'ready/{tag}.md').read_text().split('## '+k+'\n',1)[1].split('\n## ',1)[0]
        assert all(t in section for t in ('../boundaries-201.md',r['分件复核地址'],r['原位'],r['朗读提示']))
for r in fixes:
    k=r['编号'];d=many(k)
    page=(d/'README.md').read_bytes();sums=(d/'SHA256SUMS').read_bytes()
    assert release[k]['分章校验清单SHA256']==r['旧清单SHA256']
    if not args.baseline:
        assert h(page)==r['新目录SHA256'] and h(sums)==r['新清单SHA256']
        assert r['补入说明'].encode() in page
        assert (h(page)+'  README.md').encode() in sums
        if k=='2053':assert b'#L38-L58' in page and b'#L40-L58' not in page
        page=page.replace((r['补入说明']+'\n\n').encode(),b'',1)
        if k=='2053':page=page.replace(b'#L38-L58',b'#L40-L58',1)
        sums=sums.replace(r['新目录SHA256'].encode(),h(page).encode(),1)
    assert h(page)==r['旧目录SHA256'] and h(sums)==r['旧清单SHA256']
print('134号337分件行序相符，三号七处题注和出处通过。', '原书库',bool(args.original),'新版阅读页',not args.baseline)
