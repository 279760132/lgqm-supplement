"""依次传私存、补遗、原书库根目录，可选第四项为2178-26分书目录。"""
import csv,json,io,hashlib,re,sys,unicodedata,subprocess
from pathlib import Path
from difflib import SequenceMatcher
if not __debug__:raise SystemExit('请启用断言')
BASE='fae3210ff83609de1608733d4924226b30cf6e62'
OLD='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
K='2178-26'
D='6f2263cf67048cae455b792e2dc55b46098ef71d8c5021cc4c8dd37a75c5818f'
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
    if d is None:
        public=p/'sources/cloud'
        book=public/'text'/K
        whole=book/'manuscript.txt'
        chapter=book/'chapters'
        manifest=[r for r in read(public/'chapters-205.csv') if r['编号']==K]
    else:
        whole=d/'02 整理正文.txt'
        chapter=d/'分章'
        manifest=read(d/'目录.csv')
    cat={r['编号']:r for r in csvdata(git(p,BASE,'sources/cloud/catalog.csv'))}
    jobs={r['编号']:r for r in csvdata(git(p,BASE,'production/list.csv'))}
    m=v/'cloud/003/2178'
    raw=(m/'02 整理正文.txt').read_bytes()
    assert h(raw)==cat['2178']['存本SHA256']=='aa53ee49f317a1ea709f0c47f25b1ed43714b887f3243d06fe5f762d346afd4b'
    a=['']+raw.decode().splitlines()
    old=['']+git(o,OLD,'data/wikitext/元老院的黑历史.txt').decode().splitlines()
    assert '1452696488' in old[10] and '3896533911'in old[11]
    prior=csvdata(git(p,BASE,'sources/cloud/levy-coverage-194.csv'))
    used={int(r['原序位']):r['选本']for r in prior if r['选本']}
    assert len(prior)==95 and len(used)==46 and len(set(used.values()))==11
    assert not {26,67,85}&used.keys()
    distribution=[['原序位','原题','003起行','003止行','003分件SHA256','选本','处理']]
    for r in prior:
        n=int(r['原序位'])
        b=(m/f'分件/{n:03}.txt').read_bytes()
        assert h(b)==r['003分件SHA256']
        if n in (26,67):
            assert r['处理']=='保留母集'
            r['选本']=K
        distribution.append([n,r['原题'],r['003起行'],r['003止行'],h(b),r['选本'],'本批选读' if n in (26,67) else '此前选读' if r['选本'] else '保留母集'])
    assert sum(r[-1]=='保留母集'for r in distribution)==47
    assert set(used.values()) <= set(cat) and all(jobs[k]['已生成音频']==('是'if k in ['2178-81','2178-95']else'未见')for k in used.values())
    assert len(manifest)==2
    parts=[];plain=[];allb=[];tokens=[]
    for j,n,lo,hi,s,e,first,last in [(1,26,319,323,125,127,1,3),(2,67,807,811,335,337,4,6)]:
        src=old[lo:hi+1]
        assert not any(re.search('File:|http|图:|引唱|[*×□■�]',t,re.I)for t in src)
        story=[re.sub('<[^>]*>','',line).strip('=')for line in src]
        story=[line for line in story if line]
        original=('\n\n'.join(story)+'\n').encode()
        assert original==(m/f'分件/{n:03}.txt').read_bytes()==('\n'.join(a[s:e+1])+'\n').encode()
        plain.append(original)
        b=original
        assert b==(chapter/f'{j:03}.txt').read_bytes()
        r=manifest[j-1]
        assert [r[k]for k in ['编号','顺序','分件名','起行','止行','非空白字符','SHA256']]==[K,str(j),a[s],str(first),str(last),str(count(b)),h(b)]
        assert r['来源'].endswith(f'#L{lo}-L{hi}')
        parts.append(b);allb.extend([h(b),h(original)])
        tokens.append(norm(''.join(story[1:])))
    text=b''.join(parts)
    base=b''.join(plain)
    assert h(text)==D and count(text)==207
    assert text==base==whole.read_bytes()
    assert old[323]==a[127] and old[811]==a[337]
    assert old[327]=='==黑历史二十七==' and old[818]=='==黑历史六十八=='
    assert used[45]==used[71]=='2178-45'
    assert '同人作品版权声明' in old[1] and '趣闻,段子' in old[24] and '完结' in old[26]
    assert not any(re.search('作者[:：]|改编|改写|转载|灵感|来源|转自|转帖|借鉴|限制|版权|不得|禁止',line)
                   for line in old[319:327]+old[807:818])
    assert '灵感' in old[371] and old[362]=='==黑历史三十=='
    assert a[127][18:22]=='宋朝地图' and a[127][53:57]=='江南士子' and a[127][67:71]=='无言以对'
    assert a[337][82:84]=='菜单' and a[337][114:122]=='50流通劵就交公'
    assert any('广播' in z for z in (v/'cloud/103/2178-45/02 整理正文.txt').read_text().splitlines())
    assert 53 not in used and old[644]==a[273]
    rival=(v/'cloud/054/2594/02 整理正文.txt').read_bytes()
    assert h(rival)==cat['2594']['存本SHA256']
    b=['']+rival.decode().splitlines()
    assert a[273][62:70]==b[35][12:20] and '落入' in b[31] and '铐之' in b[35]
    assert '掉水里' in a[273] and '送往新澳洲' in a[273]
    other=['']+git(o,OLD,'data/wikitext/香料岛.txt').decode().splitlines()
    assert '1452696488' in other[10] and cat['2867']['署名']==cat['2178']['署名']=='1452696488'
    by=(v/'cloud/101/2867/02 整理正文.txt').read_bytes()
    assert h(by)==cat['2867']['存本SHA256']
    assert [by.decode().count(q)for q in ('流通卷','流通劵')]==[18,1]
    for ln in (other[59],by.decode().splitlines()[8]):
        assert '10流通卷' in ln and '8流通劵' in ln
    currency=git(o,OLD,'data/wikitext/1636版银元流通券票样.txt').decode().splitlines()
    assert '银元流通券' in currency[42] and '法定货币' in currency[42]
    print('95件，前选46，本批2，余47。两篇207字。',flush=True)
    targets=[['编号','版本指纹','音频','26最长同文','67最长同文']]
    inv={row[1]:v/'library'/name for name,row in json.loads((v/'inventory/library.json').read_text()).items()if name.endswith('.txt')and row[2]=='plain'}
    for k,r in sorted(cat.items()):
        if k=='2178' or not r['存本SHA256']:continue
        if not (re.search('笑话|段子|野史|黑历史|地图|契卡|礼物|送礼|廉洁|贪污|宝石|鉴定|外事|流通券|流通卷|宣传|假货|黑历史',r['作品']) or k in ('2867',)):continue
        digest=r['存本SHA256']
        f=inv.get(digest)or next(f for f in (v/'cloud').glob('*/'+k+'/*.txt')if h(f.read_bytes())==digest)
        b=f.read_bytes()
        assert h(b)==digest
        z=norm(b.decode())
        lengths=[SequenceMatcher(None,z,t,autojunk=False).find_longest_match().size for t in tokens]
        assert max(lengths)<15
        targets.append([k,digest,jobs[k]['已生成音频'],*lengths])
    assert set(used.values())<={t[0] for t in targets[1:]}
    print('相关选本',len(targets)-1)
    root=one(v,'*/*/底稿对照.csv').parent
    tables={p.name:read(p)for p in root.glob('*.csv')}
    tables['投稿记录']=json.loads((root/'投稿记录.json').read_text())
    tables['成品排重']=read(one(v,'*/*复核/成品排重.csv'))
    tables['旧排除']=read(one(v,'*/*十四辑/已制核查.csv'))
    tables['制作候选与排除']=[r for r in read(one(v,'*/*复核/制作候选与排除.csv')) if r['安排']in ('已有成品记录','与正篇重合，单列留档','平行版本','异文留档')]
    keys='元老院的黑历史 1452696488 3896533911 黑历史二十六 黑历史六十七 宋朝地图 江南士子们 礼物超过50 鉴定者就如同 地图与礼物'.split()
    keys.extend(x[:12]for x in [*allb,D,h(base)])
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
    return {'index-coverage':distribution,'index-overlap':targets}
if __name__=='__main__':
    for name,table in verify(*map(Path,sys.argv[1:])).items():
        with Path(__file__).with_name(name+'-205.csv').open(encoding='utf-8-sig',newline='') as f:
            assert list(csv.reader(f))==[list(map(str,r))for r in table]
