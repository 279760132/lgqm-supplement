"""依次传私存、补遗、原书库根目录，可选第四项为2178-10分书目录。"""
import csv,json,io,hashlib,re,sys,unicodedata,subprocess
from pathlib import Path
from difflib import SequenceMatcher
if not __debug__:raise SystemExit('请启用断言')
BASE='38cc31379ee5a075dd4c6f8a85d904cb2aa48d72'
OLD='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
K='2178-10'
D='689bbc9e32b633eea6b4d445092dea0e7207fbacc359b783bb4850aa4de2de5e'
def h(b):return hashlib.sha256(b).hexdigest()
def norm(t):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',t).casefold())
def count(b):return len(''.join(b.decode().split()))
def git(p,r,f):return subprocess.check_output(['git','-C',str(p),'show',r+':'+f])
def csvdata(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def read(p):return csvdata(p.read_bytes())
def one(d,g):
    item,=d.glob(g)
    return item
def verify(v,p,o,d=None):
    if d is None:d=v/'cloud/176'/K
    cat={r['编号']:r for r in csvdata(git(p,BASE,'sources/cloud/catalog.csv'))}
    jobs={r['编号']:r for r in csvdata(git(p,BASE,'production/list.csv'))}
    m=v/'cloud/003/2178'
    raw=(m/'02 整理正文.txt').read_bytes()
    assert h(raw)==cat['2178']['存本SHA256']=='aa53ee49f317a1ea709f0c47f25b1ed43714b887f3243d06fe5f762d346afd4b'
    a=['']+raw.decode().splitlines()
    old=['']+git(o,OLD,'data/wikitext/元老院的黑历史.txt').decode().splitlines()
    assert '1452696488' in old[10] and '3896533911'in old[11]
    prior=csvdata(git(p,BASE,'sources/cloud/three-coverage-172.csv'))
    used={int(r['原序位']):r['选本']for r in prior if r['选本']}
    assert len(prior)==95 and len(used)==41 and len(set(used.values()))==8
    assert not {10,58,85}&used.keys()
    distribution=[['原序位','原题','003起行','003止行','003分件SHA256','选本','处理']]
    for r in prior:
        n=int(r['原序位'])
        b=(m/f'分件/{n:03}.txt').read_bytes()
        assert h(b)==r['003分件SHA256']
        if n in (10,58):
            assert r['状态']=='保留母集'
            r['选本']=K
        distribution.append([n,r['原题'],r['003起行'],r['003止行'],h(b),r['选本'],'本批选读' if n in (10,58) else r['状态']])
    assert sum(r[-1]=='保留母集'for r in distribution)==52
    assert all(jobs[k]['已生成音频']==('是'if k in ['2178-81','2178-95']else'未见')for k in used.values())
    manifest=read(d/'目录.csv')
    assert len(manifest)==2
    parts=[];allb=[];tokens=[]
    for j,n,lo,hi,s,e,first,last in [(1,10,141,146,49,53,1,6),(2,58,698,702,293,295,7,9)]:
        src=old[lo:hi+1]
        assert not any(re.search('File:|http|图:|引唱|[*×□■�]',t,re.I)for t in src)
        assert (d/f'对照/旧页{lo}至{hi}正文.txt').read_bytes()==('\n'.join(src)+'\n').encode()
        story=[re.sub('<[^>]*>','',line).strip('=')for line in src]
        story=[line for line in story if line]
        original=('\n\n'.join(story)+'\n').encode()
        assert original==(m/f'分件/{n:03}.txt').read_bytes()==('\n'.join(a[s:e+1])+'\n').encode()
        b=original+(b'\n' if j==1 else b'')
        assert b==(d/f'分章/{j:03}.txt').read_bytes()
        r=manifest[j-1]
        assert [r[k]for k in ['编号','顺序','分件名','起行','止行','非空白字符','SHA256']]==[K,str(j),a[s],str(first),str(last),str(count(b)),h(b)]
        assert r['来源'].endswith(f'#L{lo}-L{hi}')
        parts.append(b);allb.extend([h(b),h(original)])
        tokens.append(norm(''.join(story[1:])))
    text=b''.join(parts)
    assert h(text)==D and count(text)==305 and text==(d/'00 存本.txt').read_bytes()==(d/'02 整理正文.txt').read_bytes()
    assert '付波军' in a[51]and '有多有多么多么'in a[51]and '：:'in a[53]and '具体操作方法是。'in a[295]
    assert [i for i,l in enumerate(a)if '国债'in l or '秘密交易'in l]==[53,295]
    print('95件，前选41，本批2，余52。原字305。')
    targets=[['编号','版本指纹','音频','10最长同文','58最长同文']]
    inv={row[1]:v/'library'/name for name,row in json.loads((v/'inventory/library.json').read_text()).items()if name.endswith('.txt')and row[2]=='plain'}
    for k,r in sorted(cat.items()):
        if k=='2178' or not r['存本SHA256']:continue
        if not (re.search('笑话|段子|野史|黑历史|国债|食品|军粮|武器|荷兰人|军火库|海军史',r['作品']) or k in ('2867',)):continue
        digest=r['存本SHA256']
        f=inv.get(digest)or next(f for f in (v/'cloud').glob('*/'+k+'/*.txt')if h(f.read_bytes())==digest)
        b=f.read_bytes()
        assert h(b)==digest
        z=norm(b.decode())
        lengths=[SequenceMatcher(None,z,t,autojunk=False).find_longest_match().size for t in tokens]
        assert max(lengths)<15
        targets.append([k,digest,jobs[k]['已生成音频'],*lengths])
    # 合集四篇之间仅附录二与2399相同。以实际正文比较，不把题目近似当成制作覆盖。
    f=one(v,'library/*/分书/S0644 */02 *.txt')
    f1,f3=sorted(f.parent.glob('分件/*.txt'))
    f2=one(f.parent,'附录/002 *.txt')
    f4=one(v,'library/*/分书/S0644-04 */分件/001 *.txt')
    other=inv[cat['2399']['存本SHA256']]
    assert h(f.read_bytes())==cat['S0644']['存本SHA256']
    assert h(f4.read_bytes())==cat['S0644-04']['存本SHA256']
    assert h(other.read_bytes())==cat['2399']['存本SHA256']
    assert f1.read_bytes()+b'\n'+f3.read_bytes()==f.read_bytes()
    assert f1.read_text().splitlines()[46][4:6]=='**'
    assert f3.read_text().splitlines()[8][33:35]=='**' and len(f3.read_text().splitlines())==61
    p2=f2.read_text().splitlines()[2:]
    version=other.read_text().splitlines()
    assert len(p2)==len(version)==113
    assert [i for i,(x,y) in enumerate(zip(p2,version),1)if x!=y]==[33,75]
    for i,u in [(33,71),(75,14)]:
        x,y=p2[i-1],version[i-1]
        assert x[u-1:u+1]=='**'and x.replace('**',y[u-1:u+1])==y
    def lcs(a,b):return SequenceMatcher(None,norm(a.read_text()),norm(b.read_text()),autojunk=False).find_longest_match().size
    assert [[lcs(z,w)for w in (other,f4)]for z in (f1,f3)]==[[5,4],[7,5]]
    assert jobs['2399']['可开始制作']=='是' and jobs['2399']['已生成音频']=='未见'
    assert jobs['S0644-04']['已生成音频']=='是' and jobs['S0644-04']['已上传B站']=='是'
    print('四篇与2399、S0644-04选本及制作状态核合。')
    print('相关选本',len(targets)-1)
    root=one(v,'*/*/底稿对照.csv').parent
    tables={p.name:read(p)for p in root.glob('*.csv')}
    tables['投稿记录']=json.loads((root/'投稿记录.json').read_text())
    tables['成品排重']=read(one(v,'*/*复核/成品排重.csv'))
    tables['旧排除']=read(one(v,'*/*十四辑/已制核查.csv'))
    tables['制作候选与排除']=[r for r in read(one(v,'*/*复核/制作候选与排除.csv')) if r['安排']in ('已有成品记录','与正篇重合，单列留档','平行版本','异文留档')]
    keys='元老院的黑历史 1452696488 3896533911 付波军的武器 大明购买的食品 秘密交易与国债 用黑旗命令 说服其购买国债 黑历史五十八'.split()
    keys.extend(x[:12]for x in [*allb,D])
    def hit(r):
        s=norm(' '.join(str(y) for y in r.values()))
        return any(k in s for k in keys)
    for name,rs in tables.items():assert not any(hit(r)for r in rs),name
    assert {k for k,r in jobs.items()if hit(r)}==set(used.values())|{'2178'}
    grams={t[i:i+15]for t in tokens for i in range(len(t)-14)}
    idx=one(v,'*/*总集/底稿索引.csv')
    n=0;hits=[]
    for r in read(idx):
        f=idx.parent/r['文件']
        if not f.is_file():continue
        b=f.read_bytes()
        assert h(b)==r['SHA256']
        z=norm(b.decode('utf-8-sig'))
        if any(z[i:i+15] in grams for i in range(len(z)-14)):hits.append((r['卷号'],r['原序']))
        n+=1
    assert n==3523 and hits==[('2178','1')],hits
    print('历史项目表',len(tables),'总集',n,'命中',hits)
    return {'trade-coverage':distribution,'trade-overlap':targets}
if __name__=='__main__':
    for name,table in verify(*map(Path,sys.argv[1:])).items():
        with Path(__file__).with_name(name+'-176.csv').open(encoding='utf-8-sig',newline='') as f:
            assert list(csv.reader(f))==[list(map(str,r))for r in table]
