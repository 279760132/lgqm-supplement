"""依次传私存、补遗、原书库根目录，可选第四项为2178-04分书目录或减号，第五项为灰机修订14581本地存页。"""
import csv,json,io,hashlib,re,sys,unicodedata,subprocess
from pathlib import Path
from difflib import SequenceMatcher
if not __debug__:raise SystemExit('请启用断言')
BASE='736967cebb75580498ff1748cf36c70b68cee5a0'
OLD='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
K='2178-04'
D='767cfb90cbb37ed29d29cd972a8fcdae1cec250ea81ad59be733362103caa47b'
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
        manifest=[r for r in read(public/'chapters-394.csv') if r['编号']==K]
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
    prior=csvdata(git(p,BASE,'sources/cloud/ranks-coverage-249.csv'))
    used={int(r['原序位']):r['选本']for r in prior if r['选本']}
    assert len(prior)==95 and len(used)==52 and len(set(used.values()))==14
    nums=[4, 8, 14, 16, 17, 21, 22, 32, 36, 37, 38, 39, 51, 54, 55, 57, 60, 61, 73, 75]
    assert not set(nums)&used.keys()
    distribution=[['原序位','原题','003起行','003止行','003分件SHA256','选本','处理']]
    for r in prior:
        n=int(r['原序位'])
        b=(m/f'分件/{n:03}.txt').read_bytes()
        assert h(b)==r['003分件SHA256']
        if n in nums:
            assert r['处理']=='保留母集'
            r['选本']=K
        distribution.append([n,r['原题'],r['003起行'],r['003止行'],h(b),r['选本'],'本批选读' if n in nums else '此前选读' if r['选本'] else '保留母集'])
    assert sum(r[-1]=='保留母集'for r in distribution)==23
    assert set(used.values()) <= set(cat) and all(jobs[k]['已生成音频']==('是'if k in ['2178-81','2178-95']else'未见')for k in used.values())
    import html
    assert len(manifest)==len(nums)==20
    assert old[1].find('同人作品版权声明')>=0 and '完结' in old[26] and '趣闻,段子'in old[24]
    if archive:
        page=archive.read_bytes()
        assert h(page)=='75f1d53c3c675134d6928fbb650325f9b8a0e1ea8809b072bb99068542897bb0'
        web=['']+page.decode().splitlines()
        assert '1452696488'in web[446]and '3896533911'in web[450]
    def clean(lines):
        x=[html.unescape(re.sub('<[^>]+>','',t)).strip().strip('=') for t in lines]
        return [t for t in x if t]
    series={int(r['原序位']):r for r in csvdata(git(p,BASE,'sources/cloud/series-194.csv'))}
    spans=[['原序','题名','原页起','原页止','存页起','存页止','母稿起','母稿止','分件SHA256','去向','原页','存页']]
    parts=[];tokens=[];allb=[];first=1
    for n in sorted(nums+[42]):
        u=series[n];w=prior[n-1]
        assert u['署名']=='1452696488'and u['署名依据']=='页头署名'
        lo,hi,sl,sh=map(int,[u['旧页起行'],u['旧页止行'],u['存页起行'],u['存页止行']])
        begin,end=map(int,[w['003起行'],w['003止行']])
        b=(m/f'分件/{n:03}.txt').read_bytes()
        assert h(b)==u['003分件SHA256']==w['003分件SHA256']
        assert b==('\n'.join(a[begin:end+1])+'\n').encode()
        rows=clean(old[lo:hi+1])
        if n==21:
            assert '[[祥瑞御免|马]]'in rows[1]
            rows[1]=rows[1].replace('[[祥瑞御免|马]]','马')
        if archive:assert rows==clean(web[sl:sh+1]),n
        if n==51:assert rows.pop()=='总算过半了' and old[622]=='总算过半了'
        assert ('\n\n'.join(rows)+'\n').encode()==b
        spans.append([n,u['分题'],lo,hi,sl,sh,begin,end,h(b),K if n!=42 else '叉号未解',u['旧页'],u['存页直达']])
        if n==42:
            assert '互×'in a[211] and a[211]==old[500]
            continue
        assert not re.search('作者[:：]|改编|转载|图:|[*×□■�]|http|File:',b.decode(),re.I)
        assert all(b.decode().count(i)==b.decode().count(j)for i,j in ['“”','《》','（）'])
        j=len(parts)+1
        assert b==(chapter/f'{j:03}.txt').read_bytes()
        last=first+len(b.splitlines())-1
        r=manifest[j-1]
        assert [r[k] for k in ['编号','顺序','分件名','起行','止行','非空白字符','SHA256','来源']]==[K,str(j),u['分题'],str(first),str(last),str(count(b)),h(b),u['旧页']]
        first=last+1
        parts.append(b);allb.append(h(b));tokens.append(norm(''.join(rows[1:])))
    base=b''.join(parts)
    assert base==whole.read_bytes() and h(base)==D and count(base)==1930
    assert len(set(tokens))==20 and all(x not in y for x in tokens for y in tokens if x!=y)
    print('95件，前选52，本批20，余23。1930字。',flush=True)
    targets=[['编号','版本指纹','音频']+[str(n)+'最长同文'for n in nums]]
    inv={row[1]:v/'library'/name for name,row in json.loads((v/'inventory/library.json').read_text()).items()if name.endswith('.txt')and row[2]=='plain'}
    for k,r in sorted(cat.items()):
        if k=='2178' or not r['存本SHA256']:continue
        if not (re.search('笑话|段子|野史|黑历史|坦克|军粮|税务|铁甲|战车|装甲|军衔|广场|元帅|军功|上将|军官|退役|轶事|军事|后勤',r['作品']) or k in ('2867',)):continue
        digest=r['存本SHA256']
        public=p/'sources/cloud/text'/k/'manuscript.txt'
        f=public if public.exists()and h(public.read_bytes())==digest else inv.get(digest)or next(f for f in (v/'cloud').glob('*/'+k+'/*.txt')if h(f.read_bytes())==digest)
        b=f.read_bytes()
        assert h(b)==digest
        z=norm(b.decode())
        lengths=[SequenceMatcher(None,z,t,autojunk=False).find_longest_match().size for t in tokens]
        assert max(lengths)<15,(k,lengths)
        targets.append([k,digest,jobs[k]['已生成音频'],*lengths])
    assert set(used.values())<={t[0] for t in targets[1:]}
    print('相关选本',len(targets)-1)
    root=one(v,'*/*/底稿对照.csv').parent
    tables={p.name:read(p)for p in root.glob('*.csv')}
    tables['投稿记录']=json.loads((root/'投稿记录.json').read_text())
    tables['成品排重']=read(one(v,'*/*复核/成品排重.csv'))
    tables['旧排除']=read(one(v,'*/*十四辑/已制核查.csv'))
    tables['制作候选与排除']=[r for r in read(one(v,'*/*复核/制作候选与排除.csv')) if r['安排']in ('已有成品记录','与正篇重合，单列留档','平行版本','异文留档')]
    keys='元老院的黑历史 1452696488 3896533911 铁甲舰与军中逸闻 船身的铆钉 军官那个大那个小 军粮没有泡菜根本'.split()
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
    return {'stories-coverage':distribution,'stories-overlap':targets,'stories-lines':spans}
if __name__=='__main__':
    for name,table in verify(*map(Path,sys.argv[1:])).items():
        with Path(__file__).with_name(name+'-394.csv').open(encoding='utf-8-sig',newline='') as f:
            assert list(csv.reader(f))==[list(map(str,r))for r in table]
