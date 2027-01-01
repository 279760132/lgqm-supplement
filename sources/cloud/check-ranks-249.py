"""依次传私存、补遗、原书库根目录，可选第四项为2178-15分书目录或减号，第五项为灰机修订14581本地存页。"""
import csv,json,io,hashlib,re,sys,unicodedata,subprocess
from pathlib import Path
from difflib import SequenceMatcher
if not __debug__:raise SystemExit('请启用断言')
BASE='f8beba72d6211c173fb48128a5d98cd54f290463'
OLD='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
K='2178-15'
D='feece76403b82c853ac57433d6020d56bf753af00986502c6566346b11b3e4a9'
def h(b):return hashlib.sha256(b).hexdigest()
def norm(t):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',t).casefold())
def count(b):return len(''.join(b.decode().split()))
def git(p,r,f):return subprocess.check_output(['git','-C',str(p),'show',r+':'+f])
def csvdata(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def read(p):return csvdata(p.read_bytes())
def one(d,g):
    item,=d.glob(g)
    return item
def verify(v,p,o,d=None,archive=None):
    if d is None or str(d)=='-':
        public=p/'sources/cloud'
        book=public/'text'/K
        whole=book/'manuscript.txt'
        chapter=book/'chapters'
        manifest=[r for r in read(public/'chapters-249.csv') if r['编号']==K]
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
    prior=csvdata(git(p,BASE,'sources/cloud/relief-coverage-214.csv'))
    used={int(r['原序位']):r['选本']for r in prior if r['选本']}
    assert len(prior)==95 and len(used)==50 and len(set(used.values()))==13
    assert not {15,59,88}&used.keys()
    distribution=[['原序位','原题','003起行','003止行','003分件SHA256','选本','处理']]
    for r in prior:
        n=int(r['原序位'])
        b=(m/f'分件/{n:03}.txt').read_bytes()
        assert h(b)==r['003分件SHA256']
        if n in (15,59):
            assert r['处理']=='保留母集'
            r['选本']=K
        distribution.append([n,r['原题'],r['003起行'],r['003止行'],h(b),r['选本'],'本批选读' if n in (15,59) else '此前选读' if r['选本'] else '保留母集'])
    assert sum(r[-1]=='保留母集'for r in distribution)==43
    assert set(used.values()) <= set(cat) and all(jobs[k]['已生成音频']==('是'if k in ['2178-81','2178-95']else'未见')for k in used.values())
    assert len(manifest)==2
    parts=[];plain=[];allb=[];tokens=[]
    for j,n,lo,hi,s,e,first,last in [(1,15,202,208,77,81,1,5),(2,59,711,716,297,301,6,10)]:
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
    assert h(text)==D and count(text)==238 and base==text==whole.read_bytes()
    assert '同人作品版权声明' in old[1] and '趣闻,段子' in old[24] and '完结' in old[26]
    assert not any(re.search('作者[:：]|改编|改写|转载|灵感|来源|转自',t)for t in old[202:213]+old[711:722])
    assert [old[i]for i in [190,213,698,722]]==['==黑历史十四==','==黑历史十六==','==黑历史五十八==','==黑历史六十==']
    assert old[206]==a[79] and old[208]==a[81] and old[715]==a[299] and old[716]==a[301]
    assert a[79][19:21]=='元帅' and a[79][48:50]=='中将' and a[79][86:90]=='二级特晋' and a[81][3:5]=='战死'
    assert a[299][9:11]=='定型' and a[299][59:61]=='趴窝' and a[299][74:77]=='广场上'
    assert a[299][91:94]=='无伦是' and a[301][3:5]=='黝黑'
    assert a[145]==old[354] and a[377]==old[903]
    assert all(re.search(r'无[伦论]是.+?还是.+?都',a[j]) for j in (145,299))
    assert '无论是'in a[377] and '都'in a[377]
    assert a[623]==old[1308] and '非59'in a[623] and '作战须知'in a[623]
    assert used[91]=='2178-90' and '捐官制度'in (m/'分件/091.txt').read_text()
    assert all(t not in (m/'分件/091.txt').read_text() for t in ('二级特晋','五对轮'))
    prior_series={int(r['原序位']):r for r in csvdata(git(p,BASE,'sources/cloud/series-194.csv'))}
    for i in (15,59,88):
        entry=prior_series[i]
        assert entry['署名']=='1452696488' and entry['署名依据']=='页头署名'
        assert entry['003分件SHA256']==h((m/f'分件/{i:03}.txt').read_bytes())
    if archive:
        import html
        page=archive.read_bytes()
        assert h(page)=='75f1d53c3c675134d6928fbb650325f9b8a0e1ea8809b072bb99068542897bb0'
        lines=['']+page.decode().splitlines()
        assert '1452696488' in lines[446]and '3896533911'in lines[450]
        for u,w in [(697,202),(700,206),(701,208),(824,354),(1110,711),(1113,715),(1114,716),(1261,903)]:
            assert html.unescape(re.sub('<[^>]+>','',lines[u]))==re.sub('<[^>]+>','',old[w]).strip('=')
        print('灰机14581两题、两处同构校证及署名通过')
    print('95件，前选50，本批2，余43。两题238字。',flush=True)
    targets=[['编号','版本指纹','音频','15最长同文','59最长同文']]
    inv={row[1]:v/'library'/name for name,row in json.loads((v/'inventory/library.json').read_text()).items()if name.endswith('.txt')and row[2]=='plain'}
    for k,r in sorted(cat.items()):
        if k=='2178' or not r['存本SHA256']:continue
        if not (re.search('笑话|段子|野史|黑历史|坦克|战车|装甲|军衔|广场|元帅|军功|上将|军官|退役|轶事|军事|后勤',r['作品']) or k in ('2867',)):continue
        digest=r['存本SHA256']
        public=p/'sources/cloud/text'/k/'manuscript.txt'
        f=public if public.exists()and h(public.read_bytes())==digest else inv.get(digest)or next(f for f in (v/'cloud').glob('*/'+k+'/*.txt')if h(f.read_bytes())==digest)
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
    keys='元老院的黑历史 1452696488 3896533911 黑历史十五 黑历史五十九 军衔与战车 二级特晋 五对轮 退役老兵还是激进学生 元老院于1659年定型'.split()
    keys.extend(x[:12]for x in [*allb,D,h(base)])
    def hit(r):
        s=norm(' '.join(str(y) for y in r.values()))
        return any(k in s for k in keys)
    if len(tables)!=10:raise ValueError("缺少历史清单")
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
    return {'ranks-coverage':distribution,'ranks-overlap':targets}
if __name__=='__main__':
    for name,table in verify(*map(Path,sys.argv[1:])).items():
        with Path(__file__).with_name(name+'-249.csv').open(encoding='utf-8-sig',newline='') as f:
            assert list(csv.reader(f))==[list(map(str,r))for r in table]
