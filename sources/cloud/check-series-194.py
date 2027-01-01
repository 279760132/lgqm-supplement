"""核2178母集95分题，不输出原文。参数见 series-194.md。"""
import argparse,csv,hashlib,html,io,re,subprocess,unicodedata
from pathlib import Path
from functools import lru_cache
from collections import Counter
from urllib.parse import quote
if not __debug__: raise SystemExit('请启用断言')
cli=argparse.ArgumentParser(description=__doc__)
cli.add_argument('pub',type=Path)
for flag in ['private','original','candidate','archive']: cli.add_argument('--'+flag,type=Path)
for flag in ['published','rendered']: cli.add_argument('--'+flag,action='store_true')
args=cli.parse_args()
base='9fc901277fc42cdf484bda258d404740ec47eb40'
old='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
k89='2178-89'
cloud=args.pub/'sources/cloud'
def sha(b):return hashlib.sha256(b).hexdigest()
def git(d,r,f):return subprocess.check_output(['git','-C',d,'show',r+':'+f])
def rows(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
@lru_cache(None)
def data(name):return rows(git(args.pub,base,'sources/cloud/'+name+'.csv'))
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',html.unescape(re.sub(r'<[^>\n]{1,1400}>','',s))).casefold())
def segment(lines,a,b):return '\n'.join(lines[int(a)-1:int(b)])
def valid(s,r):
    assert len(s)==int(r['对照归一字数']) and sha(s.encode())==r['对照归一SHA256'],r['分题']
b=Path(__file__).with_name('series-194.csv').read_bytes()
assert sha(b)=='8e1af68bbab6e9c30960cf260d12886ab8ffff28e9d7b40f56f59d59a6ce5cb3'
series=rows(b)
assert [int(r['原序位']) for r in series]==[n for n in range(1,97) if n!=85]
counts=Counter(r['编号'] for r in series)
assert len(counts)==12 and counts['']==49 and counts[k89]==2
assert Counter(r['选本比对'] for r in series)=={'归一相同':28,'选本包含于存页':4,'保留校订与差异':14,'留母集':49}
ready={r['编号']:r for r in data('ready')}
opened={r['编号']:r for r in data('text/index') if r['编号'].startswith('2178-')}
assert set(opened)=={'2178-81','2178-95'} and set(counts)-{''}=={k89}|{k for k in ready if k.startswith('2178-')}
if args.published or args.rendered:
    ready[k89],=[r for r in rows((cloud/'ready.csv').read_bytes()) if r['编号']==k89]
    new=rows((cloud/'chapters-194.csv').read_bytes())
elif args.candidate:
    ready[k89],=rows((args.candidate/'来源与校记.csv').read_bytes())
    new=rows((args.candidate/'目录.csv').read_bytes())
h189={(r['编号'],r['顺序']):r for r in data('headings-189') if r['编号'].startswith('2178-')}
assert len(h189)==39
if args.original:
    src=git(args.original,old,'data/wikitext/元老院的黑历史.txt').decode().splitlines()
    assert '同人作品版权声明' in src[0] and '3896533911' in src[10]
if args.archive:
    snap=args.archive.read_bytes()
    assert sha(snap)=='75f1d53c3c675134d6928fbb650325f9b8a0e1ea8809b072bb99068542897bb0'
    page=snap.decode().splitlines()
    assert '版权归' in page[440] and '3896533911' in page[449] and '未经特别声明' in page[1771] and 'CC BY-SA' in page[1771]
    assert [j for j in range(559,1708)if re.search('许可|授权|转载|版权|改编|禁转|朗读|转发',re.sub('<[^>]*>','',page[j-1]))]==[1568]
if args.private:
    root=args.private/'cloud'
    mother=root/'003/2178'
    lines=(mother/'02 整理正文.txt').read_text().splitlines()
    diff=[]
for i,(r,p,q) in enumerate(zip(series,data('folio-103'),data('battle-coverage-187'),strict=True),1):
    n=int(r['原序位']);k=r['编号'];tag=r['核稿批次'];seq=r['顺序']
    assert r['存页目录序']==str(i) and r['原序位']==p['原序位']==q['原序位']
    assert r['分题']==p['分件']==q['原题'] and r['003分件SHA256']==p['003分件SHA256']==q['003分件SHA256']
    assert k==(k89 if n in (89,92) else q['选本'])
    a,b=int(r['旧页起行']),int(r['旧页止行'])
    x,y=int(r['存页起行']),int(r['存页止行'])
    assert a==int(p['旧页起行']) and b=={1:44,51:622}.get(n,int(p['旧页止行']))
    assert r['旧页']=='https://github.com/lzjluzijie/lgqm/blob/'+old+'/data/wikitext/'+quote('元老院的黑历史.txt')+f'#L{a}-L{b}'
    if args.original:
        assert r['署名'] in src[int(r['旧页署名行'])-1]
        valid(norm(re.sub(r'\[\[[^\n]*?\|([^|]*?)\]\]',r'\1',segment(src,a,b))),r)
    if args.archive:
        assert r['署名'] in page[int(r['存页署名行'])-1]
        anchor=r['存页直达'].split('#')[1]
        menu=page[int(r['存页目录行'])-1]
        assert f'tocsection-{i}"' in menu and f'href="#{anchor}"' in menu
        assert ('id="'+anchor+'">'+r['分题']+'</span>') in page[x-1]
        valid(norm(segment(page,x,y)),r)
    if args.private:
        assert sha((mother/f'分件/{n:03}.txt').read_bytes())==r['003分件SHA256']
        if sha(norm(segment(lines,p['003起行'],p['003止行'])).encode())!=r['对照归一SHA256']:diff.append(n)
    if not k:continue
    if (k,seq) in h189:
        ref=h189[k,seq]
        assert all(r[f]==ref[f] for f in ['存页直达','选本SHA256','分件SHA256'])
    else:
        assert k in {k89,*opened}
        if args.rendered:
            section=(cloud/f'ready/{tag}.md').read_text().split('## '+k+'\n',1)[1].split('\n## ',1)[0]
            assert r['存页直达'] in section and r['旧页'] in section and '../series-194.csv' in section
    if k in ready:
        assert ready[k]['署名']==r['署名'] and ready[k]['存本SHA256']==r['选本SHA256']
        ch,=[t for t in (new if k==k89 else data('chapters-'+tag)) if t['编号']==k and t['顺序']==seq]
        assert ch['SHA256']==r['分件SHA256'] and ch['分件名']==r['分题']
    if args.private:
        d=args.candidate if k==k89 and args.candidate else root/tag/k
        assert sha((d/'02 整理正文.txt').read_bytes())==r['选本SHA256']
        raw=(d/'分章'/(seq.zfill(3)+'.txt')).read_bytes()
        assert sha(raw)==r['分件SHA256']
        if args.archive:
            s=norm(raw.decode());z=norm(segment(page,x,y))
            assert r['选本比对']==('归一相同' if s==z else '选本包含于存页' if s in z else '保留校订与差异')
if args.private:assert diff==[1,5,51,78]
print('2178 母集95题，11号46件，其中39件沿用原定位、7件新增，余49题留母集。', '已核项目', [k for k,v in vars(args).items() if v])
