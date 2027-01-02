"""S0224-01。本地运行时传 私存根（或 -） 补遗根 [候选书目录] [--all]。"""
import argparse,csv,hashlib,html,io,json,re,subprocess,unicodedata
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
K='S0224'
B=K+'-01'
BASE="65ff7971cd23ac975f7b01ac6ae220928a76671f"
FP="3b7c107a492d5d63986d1128d51f00bb906997bf348424d3c508ef7b2598171d"
M="be8af1c57300b1cccca5376ad69ccb1be4df4a99a50147b5a9b16a67fed43b4f"
def sha(b):return hashlib.sha256(b if isinstance(b,bytes)else b.encode()).hexdigest()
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
    assert sorted(hits)==[],hits
    assert n==3523
    print('历史总集',n)
def longest(s,t):
    low=0;high=min(len(s),len(t))+1
    while high-low>1:
        n=(high+low)//2;index={s[j:j+n] for j in range(len(s)-n+1)}
        if any(t[j:j+n]in index for j in range(len(t)-n+1)):low=n
        else:high=n
    return low
def build(v,p,stage=None,all_files=False):
    def old(f):return subprocess.check_output(['git','-C',str(p),'show',BASE+':'+f])
    def rows(f):return [z for z in parse(old('sources/'+f+'.csv'))if z['编号']==K]
    jobs={z['编号']:z for z in parse(old('production/list.csv'))}
    cat={z['编号']:z for z in parse(old('sources/cloud/catalog.csv'))}
    assert cat[K]['存本SHA256']==M and jobs[K]['可开始制作']=='待核'
    assert all(jobs[K][w]=='未见'for w in ('已生成音频','已制成视频','已上传B站'))
    assert not ({B}&(jobs.keys()|cat.keys()))
    assert {k for k,t in cat.items()if t['署名']=='万鲸游'}=={K,'S0016','S0215','S0244','S0263'}
    ch=rows('cloud/chapters-042');an=rows('cloud/annex-042');six=rows('collection-6-parts')
    ref=rows('cloud/cannery-map-241');gaps=rows('cloud/cannery-gaps-241')
    assert len(ch)==len(ref)==38 and len(six)==40 and len(an)==11
    assert [r['章'] for r in gaps]==['15','19','28','29','35','38']
    assert all(x['署名']=='万鲸游'and x['作品']=='文澜罐头厂的诞生' for x in six)
    assert [x['发文号']for x in six[38:]]==['532427728','532593990']
    if stage:
        whole=stage/'02 整理正文.txt';folder=stage/'分章';aux=stage/'附录'
        toc=read(stage/'目录.csv');extras=read(stage/'附录目录.csv')
        entry,=read(stage/'来源与校记.csv')
    else:
        c=p/'sources/cloud';root=c/'text'/B;whole=root/'manuscript.txt';folder=root/'chapters';aux=root/'annex'
        toc=[r for r in read(c/'chapters-498.csv')if r['编号']==B]
        extras=[r for r in read(c/'annex-498.csv')if r['编号']==B]
        for name in ('catalog','ready'):
            entry,=[z for z in read(c/(name+'.csv'))if z['编号']==B]
            assert entry['存本SHA256']==FP and entry['分类']=='A'
    assert entry['编号']==B and entry['存本SHA256']==FP and entry['署名']=='万鲸游'
    assert len(toc)==18 and len(extras)==2
    b=whole.read_bytes();s=b.decode();a=['']+s.splitlines()
    pieces=[(folder/f'{j:03}.txt').read_bytes()for j in range(1,19)]
    assert b==b''.join(pieces)and sha(b)==FP and len(b)==81699 and len(norm(s))==24231
    assert len(''.join(s.split()))==27166 and len(a)==569 and len(set(t for t in a if t))==284
    assert all(not a[i]if i%2==0 else a[i]for i in range(569))
    assert not re.search(r'[*＊□█�]|[xX]{2}|见图|下图|插图|附图',s)
    assert [i for i,l in enumerate(a)if re.search('唱|哼|歌',l)]==[81,201,367,445]
    assert '哼了一声' in a[201] and a[445].endswith('离去。') and a[445].count('《')==1 and '小长假' in a[447]
    assert '钣金车间' in a[449]and '马口铁' in a[451]and '生产线' in a[29]
    assert '地摊文学' in a[531]and '回忆录' in a[535]and '酒精中毒'in a[541]
    assert '食品口'in a[507] and '食品口'in a[545] and '食品厂'in a[533]
    assert '冶金口'in a[517] and '冶金口'in a[551] and all('琼山'in a[i]for i in (495,551,559))
    assert '例会里里'in a[521] and '发机械口管理'in a[549]
    assert '批准'in a[553]and '动工'in a[557] and '一年时间才投产'in a[559]
    assert '摘录如下'in a[559]and '尚未竣工'in a[563]and a[567]=='……'
    stack=[];pairs=[];opening='“‘（《';closing='”’）》'
    for i,t in enumerate(a):
        for j,z in enumerate(t,1):
            if z in opening:stack.append((z,i,j))
            if z in closing:
                x,m,n=stack.pop()
                assert opening.index(x)==closing.index(z)
                pairs.append((x,m,n,i,j))
    assert not stack and [sum(r[0]==c for r in pairs)for c in opening[:2]]==[170,8]
    assert [(u,w)for _,u,_,w,_ in pairs if u!=w]==[(63,71),(81,83)]
    ax=[(aux/f'{i:03}.txt').read_bytes()for i in (1,2)]
    assert '从试制、建厂到投产'in ax[0].decode()and '杨狮虎'in ax[1].decode()
    for i,x in enumerate(ax):
        assert extras[i]==dict(an[i+9],编号=B,顺序=str(i+1))
        assert sha(x)==an[i+9]['SHA256']==six[i+38]['分件 SHA-256']
    plan=[['母号','顺序','标题','落点','042行','非空白字符','楼层','发文号','原提取未收行','六辑分件SHA256','042分件SHA256','固定来源']]
    loc=[['选本','章','042行','六辑行','楼内提取行','字数','行SHA256不含换行','核查','发文号']]
    notes={29:'提出生产线需求',63:'跨段发言起',71:'跨段发言止',81:'跨段发言起，设想动作',83:'跨段发言止',201:'语气动作',367:'用餐听歌动作',443:'准假',445:'题名与离开动作。原第33至39行只记位置',447:'转回凌果儿休假',449:'钣金车间',451:'钣金制品',495:'琼山选址和食品厂提案',507:'提及食品口',517:'原作冶金口，不改',521:'里字连写，照存',531:'地摊文学叙法',533:'承上，食品厂负责二厂建设',535:'回忆录出现不同叙法',541:'饮酒入院',545:'聚餐部门',549:'达成协议，发字照存',551:'部门异写与厂址',553:'正式批准',557:'动工',559:'投产及报刊摘引说明',561:'报道起',563:'报道回叙',565:'政策说明',567:'原章以省略号结束'}
    for j,(t,r,w)in enumerate(zip(ch,six,ref),1):
        l,u=int(t['起行']),int(t['止行'])
        assert t['来源']==r['阅读地址']==w['来源'] and t['来源'].endswith('#pid'+r['发文号'])
        assert t['SHA256']==w['042分件SHA256']and r['分件 SHA-256']==w['六辑分件SHA256']
        assert r['顺序']==t['顺序']==str(j)
        plan.append([K,j,t['分件名'],B if j<=18 else '母号余稿B',f'{l}–{u}',t['非空白字符'],r['楼层'],r['发文号'],w['原未收范围'],w['六辑分件SHA256'],t['SHA256'],t['来源']])
        if j>18:continue
        x=pieces[j-1]
        assert toc[j-1]==dict(t,编号=B) and sha(x)==t['SHA256'] and x.decode().splitlines()==a[l:u+1]
        for i in range(l,u,2):
            loc.append([B,j,i,i+2*(i>=447),i-l+1+8*(j==15 and i>=447),len(''.join(a[i].split())),sha(a[i]),notes.get(i,'原题' if i==l else '照录'),r['发文号']])
    assert len(loc)==285 and sum(row[5]for row in loc[1:])==27166
    result={'launch-map':plan,'launch-lines':loc}
    if str(v)=='-':
        assert not all_files
        return result
    if all_files:total(v,b)
    d=v/'cloud/042'/K
    body=(d/'02 整理正文.txt').read_bytes()
    assert sha(body)==M and b==b''.join(body.splitlines(True)[:568])
    assert all((d/f'分章/{j:03}.txt').read_bytes()==x for j,x in enumerate(pieces,1))
    assert all((d/f'附录/{j:03}.txt').read_bytes()==x for j,x in enumerate(ax,10))
    assert (d/'附录/001.txt').read_text().strip()[:-1]+'。'==a[445]
    full=['']+body.decode().splitlines()
    assert '供不应求'in full[569]and full[571]=='三亚特别市' and '船队'in full[577]
    assert '总厂和二厂最新生产'in full[603] and '相继投产'in full[725]
    assert '食品口的二厂'in full[1257]and '澄迈的二厂'in full[1257]
    assert [(i+1,z) for i,z in enumerate(full[881])if z in '“”']==[(50,'“'),(59,'”'),(103,'“'),(114,'”')]
    assert len(full[935])==295 and [full[935][n-1]for n in (54,256,275,276,291)]==list('“！！”唱')
    edge=[['编号','母行','核查','原行指纹不含换行','发文号','来源']]
    for i,msg in [(569,'另起供不应求'),(571,'新场景三亚'),(577,'船队抵达'),(603,'总厂和二厂已有产品，章尾引唱原位另核'),(725,'回指两厂已投产'),(881,'两处引句不能直接删，第二处为谓语'),(935,'54至276为长段发言，257至275另疑内嵌引唱，291位为动作标志，未判真实起点'),(1257,'二厂属食品口，另写澄迈，与早期口径对读')]:
        x,=[r for r in ch if int(r['起行'])<=i<=int(r['止行'])]
        edge.append([K,i,msg,sha(full[i]),x['来源'].split('#pid')[-1],x['来源']])
    result['launch-after']=edge
    lib,=v.glob('library/*官坛六辑')
    ind=[r for r in read(lib/'分件行号.csv')if r['编号']==K]
    assert len(ind)==40
    fixes=[['编号','章','选本行','六辑行','位次','六辑','042及本选','六辑原行SHA256','042行SHA256']]
    for j,r in enumerate(ind[:18],1):
        x=(lib/r['相对路径']).read_bytes()
        assert sha(x)==ref[j-1]['六辑分件SHA256']
        for q,t in enumerate(x.decode().splitlines(),int(r['连续稿起行'])):
            if q in (447,448):continue
            i=q-2*(q>448)
            assert len(t)==len(a[i])
            for m,(y,z)in enumerate(zip(t,a[i]),1):
                if y==z:continue
                assert (y in '“”'and z in '“”')or(i==445 and y in '：:'and z=='。')
                fixes.append([B,j,i,q,m,y,z,sha(t),sha(a[i])])
    result['launch-punct']=fixes
    proj=[['编号','项目范围','条数','关联或最长连续同文字数','依据']]
    keys=('文澜罐头厂','凌果儿','杨狮虎','thread10494',FP[:12],M[:12])+tuple(r['发文号']for r in six[:18])
    root=v/'records/audio'
    tables={f.name:read(f)for f in root.glob('*.csv')}
    tables['投稿记录']=json.loads((root/'投稿记录.json').read_text())
    for pat,title in [('*/*复核/成品排重.csv','成品排重'),('*/*十四辑/已制核查.csv','旧排除'),('*/*复核/制作候选与排除.csv','制作候选与排除')]:
        f,=v.glob(pat)
        tables[title]=[r for r in read(f)if title!='制作候选与排除'or r['安排']in ('已有成品记录','与正篇重合，单列留档','平行版本','异文留档')]
    for title,rs in sorted(tables.items()):
        assert not any(any(key in txt for key in (*keys,'万鲸游'))for r in rs for txt in [norm(str(r))]),title
        proj.append([B,title,len(rs),'无','题名、人物、同署、帖号、发文号和指纹'])
    for k in ('S0016','S0215','S0244','S0263'):
        n='无可比稿'
        if k!='S0016':
            dig=cat[k]['存本SHA256']
            f=next(y for y in [p/'sources/cloud/text'/k/'manuscript.txt',*(v/'cloud').glob('*/'+k+'/*.txt')] if y.exists()and sha(y.read_bytes())==dig)
            n=longest(norm(s),norm(f.read_text()))
            assert n<10
        proj.append([B,k,1,n,cat[k]['作品']+'，项目音频'+jobs[k]['已生成音频']])
    result['launch-project']=proj
    return result
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    for k in ('private','public'):ap.add_argument(k,type=Path)
    ap.add_argument('stage',type=Path,nargs='?')
    ap.add_argument('--all',action='store_true')
    args=ap.parse_args()
    for name,rows in build(args.private,args.public,args.stage,args.all).items():
        with Path(__file__).with_name(name+'-498.csv').open(encoding='utf-8-sig',newline='')as f:
            assert list(csv.reader(f))==[list(map(str,r))for r in rows],name
        print(name,len(rows)-1)
    print('S0224-01 已核18章，27166非空白字符，两项附录。母号B。')
