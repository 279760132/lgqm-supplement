"""依次传私存、补遗、原书库根目录，可选第四项为2178-40分书目录或减号，第五项为灰机修订14581本地存页。"""
import csv,json,io,hashlib,re,sys,unicodedata,subprocess
from pathlib import Path
from difflib import SequenceMatcher
if not __debug__:raise SystemExit('请启用断言')
BASE='3a68a930ec600e978d53f57949f17296d40dcef2'
OLD='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
K='2178-40'
D='04b34da7d6038529ccacc03247cc0661f7683f16dc01cf4f36ad1aa68fc9044a'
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
        manifest=[r for r in read(public/'chapters-214.csv') if r['编号']==K]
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
    prior=csvdata(git(p,BASE,'sources/cloud/index-coverage-205.csv'))
    used={int(r['原序位']):r['选本']for r in prior if r['选本']}
    assert len(prior)==95 and len(used)==48 and len(set(used.values()))==12
    assert not {40,41,42,85}&used.keys()
    distribution=[['原序位','原题','003起行','003止行','003分件SHA256','选本','处理']]
    for r in prior:
        n=int(r['原序位'])
        b=(m/f'分件/{n:03}.txt').read_bytes()
        assert h(b)==r['003分件SHA256']
        if n in (40,41):
            assert r['处理']=='保留母集'
            r['选本']=K
        distribution.append([n,r['原题'],r['003起行'],r['003止行'],h(b),r['选本'],'本批选读' if n in (40,41) else '此前选读' if r['选本'] else '保留母集'])
    assert sum(r[-1]=='保留母集'for r in distribution)==45
    assert set(used.values()) <= set(cat) and all(jobs[k]['已生成音频']==('是'if k in ['2178-81','2178-95']else'未见')for k in used.values())
    assert len(manifest)==2
    parts=[];plain=[];allb=[];tokens=[]
    for j,n,lo,hi,s,e,first,last in [(1,40,476,480,199,201,1,3),(2,41,486,494,203,207,4,6)]:
        src=old[lo:hi+1]
        assert not any(re.search('File:|http|图:|引唱|[*×□■�]',t,re.I)for t in src)
        story=[re.sub('<[^>]*>','',line).strip('=')for line in src]
        story=[line for line in story if line]
        original=('\n\n'.join(story)+'\n').encode()
        assert original==(m/f'分件/{n:03}.txt').read_bytes()==('\n'.join(a[s:e+1])+'\n').encode()
        plain.append(original)
        if n==40:
            t=story[1]
            assert t[21:23]=='吧在' and t[59:71]=='将敌军击退赶来的上万敌军'
            assert t[158:160]=='更本' and t[103:105]=='多余'
            story[1]=t[:22]+'。'+t[22:64]+'（'+t[64:71]+'）'+t[71:]
        else:
            assert story[-1]=='。' and story[1][22:24]=='多余'
            story=[story[0],story[1]+story[2]]
        b=('\n\n'.join(story)+'\n').encode()
        assert norm(original.decode())==norm(b.decode())
        assert b==(chapter/f'{j:03}.txt').read_bytes()
        r=manifest[j-1]
        assert [r[k]for k in ['编号','顺序','分件名','起行','止行','非空白字符','SHA256']]==[K,str(j),a[s],str(first),str(last),str(count(b)),h(b)]
        assert r['来源'].endswith(f'#L{lo}-L{hi}')
        parts.append(b);allb.extend([h(b),h(original)])
        tokens.append(norm(''.join(story[1:])))
    text=b''.join(parts)
    base=b''.join(plain)
    assert h(text)==D and count(text)==219 and count(base)==216
    assert h(base)=='909d0d4e90c5683b93893009dc15f7787d5293360fb80c3e10ccc8f4ed68e4a6'
    assert text==whole.read_bytes()
    assert old[480]==a[201] and old[490]==a[205] and old[494]=='</div>。' and a[207]=='。'
    assert old[497]=='==黑历史四十二==' and old[506]=='==黑历史四十三=='
    assert '同人作品版权声明' in old[1] and '趣闻,段子' in old[24] and '完结' in old[26]
    assert not any(re.search('作者[:：]|改编|改写|转载|灵感|来源|转自|转帖|借鉴|限制|版权|不得|禁止',line)
                   for line in old[476:497])
    assert '第三营' in a[201] and '补给点' in a[201] and '该营' in a[205]
    assert '宣传部门' in a[211] and '该次战役' in a[211] and '×' in a[211]
    assert not any(t in a[211]for t in ('该营','指挥官','第三营','补给点'))
    assert '根本无法' in old[666] and '根本不' in old[169] and '根本不' in old[776]
    assert old[490].count('时间')==2
    assert used[45]==used[71]=='2178-45' and used[6]=='2178-06'
    priorparts={i:(m/f'分件/{i:03}.txt').read_text() for i in (6,45,71)}
    assert '3755910' in priorparts[6] and '投诚' in priorparts[6]
    assert '广播' in priorparts[45] and '报纸' in priorparts[45]
    assert '粮价' in priorparts[71] and '地图' in priorparts[71]
    prior_series={int(r['原序位']):r for r in csvdata(git(p,BASE,'sources/cloud/series-194.csv'))}
    for i in (40,41,42):
        entry=prior_series[i]
        assert entry['署名']=='1452696488' and entry['署名依据']=='页头署名'
        assert entry['003分件SHA256']==h((m/f'分件/{i:03}.txt').read_bytes())
    if archive:
        import html
        page=archive.read_bytes()
        assert h(page)=='75f1d53c3c675134d6928fbb650325f9b8a0e1ea8809b072bb99068542897bb0'
        lines=['']+page.decode().splitlines()
        assert '1452696488' in lines[446]and '3896533911'in lines[450]
        for u,w in [(926,476),(929,480),(935,486),(938,490),(942,494),(945,497)]:
            assert html.unescape(re.sub('<[^>]+>','',lines[u]))==re.sub('<[^>]+>','',old[w]).strip('=')
        print('灰机14581分题、句号及署名通过')
    print('95件，前选48，本批2，余45。两题219字。',flush=True)
    targets=[['编号','版本指纹','音频','40最长同文','41最长同文']]
    inv={row[1]:v/'library'/name for name,row in json.loads((v/'inventory/library.json').read_text()).items()if name.endswith('.txt')and row[2]=='plain'}
    for k,r in sorted(cat.items()):
        if k=='2178' or not r['存本SHA256']:continue
        if not (re.search('笑话|段子|野史|黑历史|广州|弹药|军需|刺刀|补给|后勤|第三营|黑历史|奔袭|驰援|轶事|海军陆战|军械|后勤',r['作品']) or k in ('2867',)):continue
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
    keys='元老院的黑历史 1452696488 3896533911 黑历史四十一 第三营驰援 海军补给点 第三营远程奔袭 赶来的上万敌军 该营的指挥官在战场上'.split()
    keys.extend(x[:12]for x in [*allb,D,h(base)])
    def hit(r):
        s=norm(' '.join(str(y) for y in r.values()))
        return any(k in s for k in keys)or re.search('黑历史四十(?![一二三四五六七八九])',s) is not None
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
    return {'relief-coverage':distribution,'relief-overlap':targets}
if __name__=='__main__':
    for name,table in verify(*map(Path,sys.argv[1:])).items():
        with Path(__file__).with_name(name+'-214.csv').open(encoding='utf-8-sig',newline='') as f:
            assert list(csv.reader(f))==[list(map(str,r))for r in table]
