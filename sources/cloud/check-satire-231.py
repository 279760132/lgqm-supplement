"""2583 校验。默认查已发布正文，--before --private DIR 可在发布前核源。"""
from pathlib import Path
import argparse,csv,gzip,hashlib,html,json,re,subprocess,unicodedata
from difflib import SequenceMatcher
ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('root',type=Path,nargs='?',default=Path('.'))
for k in ['private','original','north','threads']:ap.add_argument('--'+k,type=Path)
ap.add_argument('--before',action='store_true')
arg=ap.parse_args()
D=Path(__file__).resolve().parent
C=arg.root/'sources/cloud'
K='2583'
S='fd0d3df28bb78025b5296f7f788a03ae0e732e71d5188e70eac3816f107e2d28'
def sha(b):return hashlib.sha256(b).hexdigest()
def rd(p,check=None):
    if check:assert sha(p.read_bytes())==check,p
    with p.open(encoding='utf-8-sig',newline='') as h:return list(csv.DictReader(h))
def sel(p,k=K):return [r for r in rd(p)if r['编号']==k]
def pick(p,k=K):
    row,=sel(p,k)
    return row
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',html.unescape(s)).casefold())
def clean(s):return ''.join(s.split()).strip("='")
def git(p,rev,path,check):
    v=subprocess.check_output(['git','-C',p,'show',rev+':'+path]);assert sha(v)==check
    return ['']+v.decode().splitlines()
a=rd(D/'satire-231.csv','2f426d68058ea270c603163c53934e64315e53142d8a517a0c5e2252e403c3c4')
b=rd(D/'satire-project-231.csv','3661d41e64fa28c4f44b392c072a072d735c2196af45ef41c23a8650e85f175e')
assert len(a)==151 and len({r['PID']for r in a})==13 and len(b)==116
assert sum(bool(r['正文SHA256'])for r in b)==113
assert all(max(int(r['最长归一同文'] or 0)for r in b if r['对照号']==k)==6 for k in ['1002','1004'])
p=arg.root/'production/list.csv'
x=pick(p)
assert x['版本指纹']==S[:12] and x['作品']=='澳宋政治讽刺小说《是，首长》'
cc=pick(C/'catalog.csv')
assert cc['署名']=='bart' and cc['存本SHA256']==S
parts=sel(C/'chapters-030.csv');apps=sel(C/'annex-030.csv')
assert len(parts)==len(apps)==2
assert [r['分件名']for r in parts]==['第一章  初来乍到','第二章 外事活动']
if arg.before:
    assert arg.private
    base=arg.private/'cloud/030/2583'
    body=(base/'02 整理正文.txt').read_bytes();chap=base/'分章'
else:
    assert x['可开始制作']=='是' and cc['分类']=='A' and pick(C/'ready.csv')['存本SHA256']==S
    assert pick(C/'text/index.csv')['选本SHA256']==S
    base=C/'text/2583';body=(base/'manuscript.txt').read_bytes();chap=base/'chapters'
assert sha(body)==S
text=body.decode();t=['']+text.splitlines()
assert len(t)==288 and len(''.join(text.split()))==5180 and len(norm(text))==4353
assert [i for i,v in enumerate(t)if v.count('“')!=v.count('”')]==[67,69]
pieces=[(chap/f'{i:03}.txt').read_bytes()for i in (1,2)]
assert b''.join(pieces)==body and [sha(v)for v in pieces]==[r['SHA256']for r in parts]
assert [len(''.join(v.decode().split()))for v in pieces]==[2454,2726]
assert [int(r['选本行'])for r in a if '章'in r['部位']]==[i for i,v in enumerate(t)if v]
ann={}
if arg.private:
    v=arg.private/'cloud/030/2583'
    assert all((v/f).read_bytes()==body for f in ['00 存本.txt','02 整理正文.txt'])
    assert all((v/'分章'/f'{j:03}.txt').read_bytes()==data for j,data in enumerate(pieces,1))
    for j,r in enumerate(apps,1):
        data=(v/'附录'/f'{j:03}.txt').read_bytes()
        assert sha(data)==r['SHA256'];ann[f'附录{j:03}']=['']+data.decode().splitlines()
    for j in (382,426):assert sha((v/f'对照/北朝748205-{j}.txt').read_bytes())==apps[1]['SHA256']
    lib=arg.private/'library/临高启明同人底稿总集'
    ix=rd(lib/'底稿索引.csv')
    own,=[r for r in ix if r['卷号']==K]
    raw=(lib/own['文件']).read_bytes();assert sha(raw)==own['SHA256']=='2bb37f06e83d7a6647ca769fa6eae685e25e25445c0ed5032f975a9a252e9d0b'
    old=['']+raw.decode('utf-8-sig').splitlines()
if arg.original:
    wiki=git(arg.original,'a4f7b3385a6ddd115abd1633f8e205a67c60076f','data/wikitext/'+x['作品']+'.txt','eefb29f8f0d9d91a92f3403af47e9f6e36c259cf8b256a6c9d357398b0be9f0f')
    assert 'bart'in wiki[7] and '748205'in wiki[8] and '未完结'in wiki[27]
if arg.north:
    n=git(arg.north,'d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa','content/beichao/748205.md','1e0c268ee62f4baee09f6d6f14b7af61d21b0f5dfaaf7fb2ee68ce763cef43ac')
    assert n[382:385]==n[426:429] and '外事无小事'in n[380]
    assert '是，大臣'in n[18] and '是，首相'in n[18] and '虚造'in n[20]
if arg.threads:
    assert arg.north
    with gzip.open(arg.threads,'rb') as f:
        doc=next(obj for line in f if b'748205'in line and str((obj:=json.loads(line))['tid'])=='748205')
    posts=dict(zip((j for j,z in enumerate(n)if '发表了：'in z and '于 'in z),doc['posts'],strict=True))
    assert len(posts)==41
for j,r in enumerate(a):
    l,tot,w,h,f=(int(r[k])for k in ['选本行','总集行','旧页行','北朝署名行','北朝行'])
    assert r['编号']==K and tot==2*j+1 and r['旧页'].endswith('#L'+str(w)) and r['北朝存档'].endswith('#L'+str(f))
    y=ann.get(r['部位'],[])if r['部位'].startswith('附录')else t
    if y:
        assert sha(y[l].encode())==r['段SHA256'] and len(''.join(y[l].split()))==int(r['非空白字符'])
        if arg.private:assert clean(y[l])==('“'if tot==77 else '')+clean(old[tot])
        if arg.original:assert clean(y[l])==('“'if w==127 else '')+clean(wiki[w])
        if arg.north:assert clean(y[l])==clean(n[f])
    if arg.north:assert n[h].startswith('bart 于 '+r['时间']) and h<f and '---------'not in n[h:f]
    if arg.threads:
        z=posts[h];assert str(z['pid'])==r['PID'] and z['post_time']==r['时间']
if arg.private:
    audio=arg.private/'records/audio'
    for file in ['全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json']:
        raw=(audio/file).read_text().casefold()
        assert not any(v in raw for v in '是，首长 是，部长 外事活动 初来乍到 何普比 伯万利 bart 尚羽 748205'.split()),file
    vid=rd(audio/'逐集视频.csv')
    for book,m in [('1002',23),('1004',80)]:
        assert sorted(int(r['分P'])for r in vid if r['卷号']==book)==list(range(1,m+1))
        assert f'{m}P' in pick(p,book)['制作范围']
    ref=[r for book in ['1002','1004']for r in ix if r['卷号']==book]
    for r,z in zip(ref,b,strict=True):
        assert [r[q]for q in ('卷号','原序','篇名','SHA256')]==[z[q]for q in ('对照号','原序','篇名','正文SHA256')]
        if not r['文件']:
            assert r['分类']=='仅索引' and not z['最长归一同文']
            continue
        data=(lib/r['文件']).read_bytes();assert sha(data)==r['SHA256']
        y=norm(data.decode('utf-8-sig'));assert len(y)==int(z['归一字数'])
        assert SequenceMatcher(None,norm(text),y,autojunk=False).find_longest_match().size==int(z['最长归一同文'])
print('2583 两章5180字，144段含章题，附录5+2段，13帖。已核',*[key for key,val in vars(arg).items()if val])
