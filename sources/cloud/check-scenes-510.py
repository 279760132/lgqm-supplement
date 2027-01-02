"""2178-01 离线复验。私存根或 -、补遗根，可加候选书目录及 --original 原书库根、--page 修订14581存页、--all。"""
import argparse,csv,hashlib,html,io,json,re,subprocess,unicodedata
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
K='2178';B='2178-01'
BASE='6bec5043cb6acbf3d3fc861ac8598121d46c3cde'
OLD='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
ARC='75f1d53c3c675134d6928fbb650325f9b8a0e1ea8809b072bb99068542897bb0'
FP='99ac3305682f2543484422cc87b30024aa32268efcd3d6ffd5d1f7ac12a6fb19'
M='aa53ee49f317a1ea709f0c47f25b1ed43714b887f3243d06fe5f762d346afd4b'
def git(p,r,f):return subprocess.check_output(['git','-C',str(p),'show',r+':'+f])
def plain(t):return html.unescape(re.sub('<[^>]+>','',t)).strip()
def parse(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def read(f):return parse(f.read_bytes())
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',html.unescape(s)).casefold())
def total(v,b):
    t=norm(b.decode())
    idx,=v.glob('library/*总集/底稿索引.csv')
    short={t[i:i+8]for i in range(len(t)-7)}
    long={t[i:i+15]for i in range(len(t)-14)}
    n=0;hits=[]
    for z in read(idx):
        if not z['文件']:continue
        raw=(idx.parent/z['文件']).read_bytes()
        assert sha(raw)==z['SHA256']
        y=norm(raw.decode('utf-8-sig'));n+=1
        if any(y[i:i+8]in short for i in range(0,len(y)-7,8)):
            if any(y[i:i+15]in long for i in range(len(y)-14)):hits.append((z['卷号'],z['原序']))
    assert sorted(hits)==[('2178','1')],hits
    assert n==3523
    print('历史总集',n)
def longest(s,t):
    low=0;high=min(len(s),len(t))+1
    while high-low>1:
        n=(high+low)//2;index={s[j:j+n] for j in range(len(s)-n+1)}
        if any(t[j:j+n]in index for j in range(len(t)-n+1)):low=n
        else:high=n
    return low
def sha(b):return hashlib.sha256(b if isinstance(b,bytes)else b.encode()).hexdigest()
def build(v,p,stage=None,original=None,page=None,all_files=False):
    def old(f):return git(p,BASE,'sources/cloud/'+f)
    cat={r['编号']:r for r in parse(old('catalog.csv'))}
    jobs={r['编号']:r for r in parse(git(p,BASE,'production/list.csv'))}
    assert B not in jobs and B not in cat
    assert cat[K]['存本SHA256']==M and jobs[K]['可开始制作']=='待核'
    prior=parse(old('stories-coverage-415.csv'))
    groups={int(r['原序位']):r['选本']for r in prior if r['选本']}
    nums=[1,42,94];used=set(groups.values())
    assert len(prior)==95 and len(groups)==79 and len(used)==17 and not set(nums)&groups.keys()
    assert set(r['编号']for r in jobs.values()if r['编号'].startswith('2178-'))==used
    assert {n for n,t in groups.items() if jobs[t]['已生成音频']=='是'}=={81,82,83,95,96}
    assert all(jobs[t]['已生成音频']=='未见'for t in used-{K+'-81',K+'-95'})
    assert set(r['页面SHA256']for r in parse(old('snapshot-121.csv'))if r['编号']==K)=={ARC}
    source={int(r['原序位']):r for r in parse(old('series-194.csv'))}
    cov=[['原序位','原题','003起行','003止行','003分件SHA256','选本','处理']]
    private=str(v)!='-'
    if private:
        m=v/'cloud/003/2178'
        raw=(m/'02 整理正文.txt').read_bytes()
        assert sha(raw)==M
        a=['']+raw.decode().splitlines()
        x=(m/'00 原校读稿.txt').read_bytes()
        assert sha(x)=='34d74eb842f87db0d61453f366b812a4e5311172b1cac84c325a69ac66e9d6a0'
        x=['']+x.decode().splitlines()
        assert '东辑事厂'in x[5]and a[5]=='黑历史二'
        assert [i for i,t in enumerate(a)if '×'in t]==[211]
        assert [i for i,t in enumerate(a)if '真相'in t]==[687]
        assert a[687]=='真相五：' and '预备役' in a[689]
        assert '广州战役'in a[201]and '该营'in a[205] and '军事工程' in a[215]
    for r in prior:
        n=int(r['原序位'])
        assert r['003分件SHA256']==source[n]['003分件SHA256']
        if private:
            assert sha((m/f'分件/{n:03}.txt').read_bytes())==r['003分件SHA256']
        cov.append([n,r['原题'],r['003起行'],r['003止行'],r['003分件SHA256'],B if n in nums else r['选本'],'本批选读'if n in nums else '此前选读'if r['选本']else '保留母集'])
    assert [r[0]for r in cov[1:]if not r[-2]]==[25,35,43,44,52,53,69,78,84,86,87,88,93]
    if stage:
        folder=stage/'分章';whole=stage/'02 整理正文.txt';toc=read(stage/'目录.csv')
        entry,=read(stage/'来源与校记.csv')
    else:
        c=p/'sources/cloud';folder=c/'text'/B/'chapters';whole=folder.parent/'manuscript.txt'
        toc=[r for r in read(c/'chapters-510.csv')if r['编号']==B]
        for name in ('catalog','ready'):
            entry,=[r for r in read(c/(name+'.csv'))if r['编号']==B]
            assert entry['存本SHA256']==FP and entry['分类']=='A'
    assert entry['编号']==B and entry['存本SHA256']==FP and entry['署名']=='1452696488'
    parts=[(folder/f'{j:03}.txt').read_bytes()for j in range(1,4)]
    base=b''.join(parts)
    assert len(toc)==3 and base==whole.read_bytes() and sha(base)==FP and len(base)==1079
    assert len(''.join(base.decode().split()))==357 and len(norm(base.decode()))==332
    assert not re.search(r'[*＊�□█]|唱|歌词|曲谱',base.decode())
    prior40=old('text/2178-40/manuscript.txt')
    assert sha(prior40)==cat['2178-40']['存本SHA256']
    assert '广州战役'in prior40.decode().splitlines()[2]and '宣传部门' not in prior40.decode()
    o=None
    if original or private:
        o=git(original,OLD,'data/wikitext/元老院的黑历史.txt')if original else (m/'01 原页.txt').read_bytes()
        if private:assert o==(m/'01 原页.txt').read_bytes()
        assert sha(o)=='4c7384386290447039efebfb0cc9c91acbcd6642458704d0d28f9aeac4afd8e7'
        o=['']+o.decode().splitlines()
        assert '1452696488'in o[10] and '3896533911'in o[11] and '完结'in o[26]
        assert all('特供女仆镇楼.jpg'in o[i]for i in [4,34])
        assert '东辑事厂'in o[44] and '广州战役'in o[480]and '该营'in o[490]
        assert '真相五'in o[1410] and '预备役'in o[1412] and '乔伊西奥多拉'in o[1433]
        assert not re.search(r'\[\[(?:image|file):',''.join(o[1419:1430]),re.I)
    if page:
        assert sha(page.read_bytes())==ARC
        w=['']+page.read_text().splitlines()
        assert '特供女仆镇楼' in plain(w[558]) and '<img' in w[558]and '东辑事厂' in w[564]
        assert '广州战役'in w[929]and '该营'in w[938]and '真相五'in w[1670]and '预备役'in w[1673]
        assert '<img' not in ''.join(w[1680:1688])and '外篇之一'in w[1688]
    lines=[['编号','分件','原序','原题','旧题行','旧文行','修订14581题行','修订14581文行','初校题行','初校文行','003题行','003文行','510题行','510文行','字符','字节','分件SHA256','字句改动','旧页','存页']]
    body={};tokens=[]
    for j,(n,h,t,g,q,z,l)in enumerate([(1,36,40,559,562,1,1),(42,497,500,945,948,215,209),(94,1419,1423,1680,1683,699,691)],1):
        b=parts[j-1];head,empty,txt=b.decode().splitlines();body[n]=txt
        u=source[n];item=toc[j-1];cnt=len(''.join(b.decode().split()))
        assert b==(head+'\n\n'+txt+'\n').encode() and empty==''
        assert head==u['分题']==item['分件名']and u['署名']=='1452696488'and u['署名依据']=='页头署名'
        assert u['旧页起行']==str(h)and u['存页起行']==str(g)and item['来源']==u['旧页']
        assert sha(b)==u['003分件SHA256']==item['SHA256']
        assert [int(item[k]) for k in ['顺序','起行','止行','非空白字符']]==[j,3*j-2,3*j,cnt]
        if private:
            assert b==(m/f'分件/{n:03}.txt').read_bytes()
            assert a[l:l+3]==x[z:z+3]==[head,'',txt]
        if o:assert o[h]=='=='+head+'==' and o[t]==txt
        if page:assert plain(w[g])==head and plain(w[q])==txt
        tokens.append(norm(txt))
        lines.append([B,j,n,head,h,t,g,q,z,z+2,l,l+2,3*j-2,3*j,cnt,len(b),sha(b),0,u['旧页'],u['存页直达']])
    changes=[['原序','003行','510行','字位','原字或定位','正文改动','判断或建议','全文行SHA256']]
    for n,at,key,reason in [
        (1,1,'镇楼图','旧4与34同一文件名，图题在修订558，先于559题头。未以图补文'),
        (1,37,'刑罚','由来转向用途，45位起剧名，无另加书名号'),
        (1,51,'被得到','初校、旧页及存页均同，保留冗词'),
        (1,57,'该剧','剧中人物受罚，不把剧中事作史事'),
        (1,79,'上诉','86位驳回，89位交代结局。旧44另署短评不接入'),
        (42,1,'在该次战役中','参2178-40首题，旧480、存929、003第201行广州战役。第16位起同语重出照录'),
        (42,12,'宣传部门','主语转向宣传部门，第34、75位分述两项'),
        (42,117,'原来','与第127位现在对举'),
        (42,125,'×','U+00D7照符读叉，编辑建议。不判遮字机制，不补动词'),
        (94,49,'宣传图集','文字所述对象，旧页1419至1429无内嵌图'),
        (94,62,'因','计划与事实对举，可参应义。保留因，未获应字异本'),
        (94,74,'事实是','前说与实际图集对照，讽刺落点在实际所绘'),
        (94,93,'不经','第100位还字承接并列，备读不仅。存经，异读仅作编辑建议')]:
        t=body[n];assert t.startswith(key,at-1),(n,key,at)
        y=lines[nums.index(n)+1];changes.append([n,y[11],y[13],at,key,'无',reason,sha(t)])
    assert body[42].count('在该次战役中')==2 and body[42].startswith('在该次战役中',15)
    assert body[42][123:125]=='互×'and body[42][126:128]=='现在'and body[94][99]=='还'
    result={'scenes-coverage':cov,'scenes-lines':lines,'scenes-edits':changes}
    if not private:return result
    proj=[['编号','项目范围','条数','第1题连续同文字数','第42题连续同文字数','第94题连续同文字数','依据']]
    keys=('元老院的黑历史','1452696488','3896533911','特供女仆','马甲审卢炫','反清宣传图集','舰娘宣传',FP[:12],M[:12])+tuple(sha(u)[:12]for u in parts)
    root=v/'records/audio'
    tables={f.name:read(f)for f in root.glob('*.csv')}
    tables['投稿记录']=json.loads((root/'投稿记录.json').read_text())
    for pat,title in [('*/*复核/成品排重.csv','成品排重'),('*/*十四辑/已制核查.csv','旧排除'),('*/*复核/制作候选与排除.csv','制作候选与排除')]:
        f,=v.glob(pat)
        tables[title]=[r for r in read(f)if title!='制作候选与排除'or r['安排']in ('已有成品记录','与正篇重合，单列留档','平行版本','异文留档')]
    for title,rs in sorted(tables.items()):
        assert not any(any(key in txt for key in keys)for r in rs for txt in [norm(str(r))]),title
        proj.append([B,title,len(rs),'','','','书名、同署、角色、分题关键词、帖号与指纹未见对应成品'])
    assert len(tables)==10
    assert {k for k,r in jobs.items() if any(key in norm(str(r))for key in keys)}==used|{K}
    for k in sorted(used|{'2867','2594','S0783','S0805'}):
        digest=cat[k]['存本SHA256']
        if k!='2867':b=old('text/'+k+'/manuscript.txt')
        else:
            b=next(z.read_bytes()for z in (v/'cloud').glob('*/'+k+'/*.txt')if sha(z.read_bytes())==digest)
        assert sha(b)==digest,k
        z=norm(b.decode());lengths=[longest(t,z)for t in tokens]
        assert max(lengths)<15,(k,lengths)
        proj.append([B,k,1,*lengths,cat[k]['作品']+'，项目音频'+jobs[k]['已生成音频']])
    result['scenes-project']=proj
    if all_files:total(v,base)
    return result
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    for k in ('private','public'):ap.add_argument(k,type=Path)
    ap.add_argument('stage',type=Path,nargs='?')
    ap.add_argument('--original',type=Path)
    ap.add_argument('--page',type=Path)
    ap.add_argument('--all',action='store_true')
    args=ap.parse_args()
    if str(args.private)=='-'and args.all:ap.error('--all 需要私存根')
    for name,rows in build(args.private,args.public,args.stage,args.original,args.page,args.all).items():
        with Path(__file__).with_name(name+'-510.csv').open(encoding='utf-8-sig',newline='')as f:
            assert list(csv.reader(f))==[list(map(str,r))for r in rows],name
        print(name,len(rows)-1)
    print('2178-01 三题357字。母集已选82，余13。')
