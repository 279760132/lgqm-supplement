"""第225批 2455《文物猎人》第一季，复核前言、分章、图位、旧页、存页及制作记录。"""
import argparse,csv,hashlib,html,io,re,subprocess,unicodedata
from pathlib import Path
from urllib.parse import unquote
if not __debug__:raise SystemExit('复核需要启用断言')
ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('public',type=Path)
for opt in ['original','private','snapshot','north']:ap.add_argument('--'+opt,type=Path)
ap.add_argument('--before',action='store_true',help='合并前从原件库核对')
q=ap.parse_args();c=q.public/'sources/cloud';root=c/'text/2455'
def h(x):return hashlib.sha256(x if isinstance(x,bytes)else x.encode()).hexdigest()
def read(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def table(name,dig):
    b=Path(__file__).with_name('hunter-'+name+'-225.csv').read_bytes()
    assert h(b)==dig;return read(b)
def rows(name):return [r for r in read((c/(name+'.csv')).read_bytes())if r['编号']=='2455']
def plain(s):return html.unescape(re.sub(r'<[^>]*>','',s)).strip()
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',html.unescape(s)).casefold())
def link(repo,url):
    rev,p=url.split('/blob/')[1].split('/',1)
    return subprocess.check_output(['git','-C',repo,'show',rev+':'+unquote(p.split('#')[0])])
def body(s):return ('\n'.join(s)+'\n').encode()
parts=table('parts','6aaba0278c58a3e4ba144790326966e2d8e0c0474171b26cce80a6d65fe83312')
fig=table('figures','ffbd844623a590aee2994de409d3e3e9b443f0e2d7fba5d6a10b60acdb85c363')
titles=rows('hunter-012');oldparts=rows('chapters-012')
mods=rows('edits-012');wit={r['文件']:r for r in rows('witnesses-012')}
snap,=rows('lookups-129');ed,=rows('editions-012')
assert len(parts)==len(titles)==len(oldparts)==21 and len(fig)==11 and len(mods)==12
di=ed['整理SHA256'];assert di=='0e324f5900518d1a9571f5e472e2c9262a79edf5bc22f16573efc22c74325a9d'
if q.private:
    f=q.private/'cloud/012/2455'
    src=(f/'00 存本.txt').read_bytes();assert h(src)==ed['基线SHA256']
    for name,r in wit.items():assert h((f/'来源'/name).read_bytes())==r['SHA256']
if q.before:
    assert q.private
    b=(f/'02 整理正文.txt').read_bytes()
else:
    b=(root/'manuscript.txt').read_bytes()
    assert rows('catalog')[0]['分类']=='A' and len(rows('ready'))==1 and rows('text/index')[0]['选本SHA256']==di
    job,=[r for r in read((q.public/'production/list.csv').read_bytes())if r['编号']=='2455']
    assert job['可开始制作']=='是'and len(job['版本指纹'])>=12 and di.startswith(job['版本指纹'])
assert h(b)==di
t=b.decode();T=['']+t.splitlines();z=norm(t)
assert len(''.join(t.split()))==55851 and h(z)==ed['归一SHA256']
assert T[193]=='〔图注  〕' and T[1139]=='第一季 完'
assert [i for i,x in enumerate(T)if '曲'in x]==[39,41,47,63,573]
assert '曲折'in T[573]and not re.search('[*□�唱歌]|如图|见图|上图|下图|图示|配图',t)
assert t.count('“')==t.count('”')==475 and t.count('‘')==t.count('’')==11
assert [i for i,s in enumerate(T)if s.count('“')!=s.count('”')]==[987,989] and '(1379年）'in T[349]
bodies=[];prev=-1
for i,(p,u,r)in enumerate(zip(parts,titles,oldparts),1):
    a,j=int(p['选本起']),int(p['选本止']);assert a==prev+2;prev=j
    assert r['起行']==str(a)and r['止行']==str(j)
    assert p['题名']==r['题名']==u['题名']==T[a+2 if i==1 else a]and p['题录章址']==u['章址']
    assert p['顺序']==r['顺序']==u['顺序']==str(i)
    old=body(T[a:j+1]);add=b'\n'if i>1 else b'';current=add+old
    assert h(old)==p['原分章SHA256']==r['整理SHA256']and h(current)==p['公开分章SHA256']
    assert len(''.join(old.decode().split()))==int(p['非空白字符'])==int(r['整理字符'])
    assert p['第012批校引行']=='、'.join(r0['存本行']for r0 in mods if r0['分件']==str(i))
    if q.private:assert old==(f/'分章'/f'{i:03}.txt').read_bytes()
    if not q.before:assert current==(root/'chapters'/f'{i:03}.txt').read_bytes()
    bodies.append(current)
assert b''.join(bodies)==b
for p,r,a in zip(fig,rows('pictures-012'),rows('picture-check-129')):
    assert p['旧页行']==r['旧页行']and a['行']==p['快照行']and a['状态']=='404'
    l,j=int(p['选本前段']),int(p['选本后段'])
    assert h(T[l])==p['选本前段SHA256']and h(T[j])==p['选本后段SHA256']
    if p['选本图位']:
        i=int(p['选本图位']);assert (l,j)==(i-2,i+2)
        assert T[i].startswith('〔图注 ')and T[i].endswith('〕')and T[i][4:-1].strip()==p['原题']
    else:assert (l,j)==(131,133)and p['原图号']=='3'
if q.original or q.private:
    raw=link(q.original,snap['旧页'])if q.original else(f/'来源/旧页.txt').read_bytes()
    assert h(raw)==snap['旧页散列']==wit['旧页.txt']['SHA256']
    W=['']+raw.decode().splitlines()
    assert '赫连铁伐xyc'in W[10]and '5485007275'in W[11]and '谢雨晨'in W[16]and '36277551'in W[17]
    assert '未完结'in W[47]and '第一季 完'in W[1283]
    loc=[i for i in range(60,1284)if W[i].strip()and not W[i].startswith('<')and i!=212]
    assert len(loc)==570
    def clean(s):
        if s.startswith('[[Image:'):return '〔图注 '+s.split("'''")[1]+'〕'
        return s.split('<!--')[0].strip().strip('=')
    old=('\n\n'.join(clean(W[i])for i in loc)+'\n').encode()
    assert h(old)==ed['基线SHA256']
    if q.private:assert old==src
    R=['']+old.decode().splitlines()
    assert [i for i in range(1,len(T))if T[i]!=R[i]]==[int(r['存本行'])for r in mods]
    assert all(x.translate(str.maketrans('','','“”‘’'))==y.translate(str.maketrans('','','“”‘’'))for x,y in zip(R,T))
    for i,p in enumerate(parts,1):
        lo=loc[(int(p['选本起'])-1)//2];hi=loc[(int(p['选本止'])-1)//2]
        assert p['题录章址']in W[i+17]and p['实收旧页']==snap['旧页']+f'#L{lo}-L{hi}'
    for p in fig:
        i=int(p['旧页行'])
        assert h(W[i])==p['旧图位SHA256'] and re.search(r'文物猎人(\d+)',W[i])[1]==p['原图号']
        assert [max(x for x in loc if x<i),min(x for x in loc if x>i)]==[int(p[k])for k in ('旧页前段','旧页后段')]
        if p['选本图位']:assert clean(W[i])==T[int(p['选本图位'])]
        else:assert '凤凰山庄门口'in W[i]and 'thumb'not in W[i]
if q.snapshot:
    a=q.snapshot.read_bytes();assert h(a)==snap['HTML散列']
    htmlrows=['']+a.decode().splitlines()
    assert [i for i in range(529,1193)if '<h2'in htmlrows[i]]==[int(p['快照题行'])for p in parts]
    assert [plain(htmlrows[int(p['快照行'])])for p in fig]==[p['原题']for p in fig]
    assert plain(htmlrows[1192])=='第一季 完'
    if q.original or q.private:
        visible=[plain(s)for s in htmlrows[529:1193]if plain(s)]
        assert len(visible)==569 and visible==[s[4:-1].strip()if s.startswith('〔图注 ')else s for i,s in enumerate(R)if s and i!=193]
if q.north:
    lines=['']+link(q.north,wit['北朝题名与转站记录.txt']['来源']).decode().splitlines()
    assert '谢雨晨'in lines[10]and '文博院长的假条'in lines[18] and '36277551'in lines[52]
# 复核标题近似项，核定两段非空白文本中的最长归一同文。
def verify_max(s,n):
    v=norm(s)
    def hit(k):
        blocks={v[i:i+k]for i in range(len(v)-k+1)}
        return any(z[i:i+k]in blocks for i in range(len(z)-k+1))
    assert hit(n)and not hit(n+1)
for key,n in [('N0087',5),('2785-01',8),('2785-02',6)]:
    verify_max((c/'text'/key/'manuscript.txt').read_text(),n)
if q.private:
    lib=q.private/'library/临高启明同人底稿总集';refs=read((lib/'底稿索引.csv').read_bytes())
    saved,=[r for r in refs if r['卷号']=='2455'and r['原序']=='1']
    assert (lib/saved['文件']).read_bytes()==src
    rec=q.private/'records/audio'
    terms='文物猎人 文博院长的假条 文物局长的假条 赫连铁伐 谢雨晨 0e324f590051 796044 5485007275 36277551'.split()
    hits={}
    for name in '全书总表 八部制作清单 八部备份核验 公开稿件 底稿对照 逐集视频 投稿记录'.split():
        p=rec/(name+('.json'if name=='投稿记录'else'.csv'));s=p.read_text(encoding='utf-8-sig')
        assert not any(word in s for word in terms)
        names=[u['题名']for u in titles if u['题名']in s]
        assert names==(['密谈','余波']if name in ('底稿对照','逐集视频')else[])
        if names:hits[name]=[r for r in read(p.read_bytes())if any(word in r['标题']for word in names)]
    assert {(r['卷号'],r['分P'])for r in hits['逐集视频']}=={('1008','5'),('1008','6'),('1008','7'),('2013','5'),('2026','87')}
    assert {(r['卷号'],r['原序'])for r in hits['底稿对照']}=={('1008','05'),('2013','5'),('2026','87')}
    maxima={'520ff5cecb0512':6,'8ec6fa8dab0304':6,'c9a5d552419e2e':5,'4756091802dc08':6,'c4ce7634838ad1':6,'cc08022484bd50':6,'bede9f1d7851f4':5}
    for tag,size in maxima.items():
        ref,=[r for r in refs if r['SHA256'].startswith(tag)]
        blob=(lib/ref['文件']).read_bytes()
        assert h(blob)==ref['SHA256']
        verify_max(blob.decode('utf-8-sig'),size)
    p05,=[r for r in hits['底稿对照']if r['卷号']=='1008']
    assert p05['SHA256'].startswith('887f82ee6f002e')and p05['SHA256'][:14]not in maxima
    other=(q.private/'cloud/009/2785/02 整理正文.txt').read_bytes()
    assert h(other)=='ea966ae8bb804c6c5df3d465b0f08b85ba67a4047c227ea0b960c5bd1754bc6a'
    v=norm(other.decode());shared=z[29794:29832]
    assert shared==v[47839:47877]and shared in norm(T[775])and shared in norm(other.decode().splitlines()[1133])
    verify_max(other.decode(),38)
print('2455，第一季21章55851字，11处图位，12行引号。已核',','.join(k for k,v in vars(q).items()if v))
