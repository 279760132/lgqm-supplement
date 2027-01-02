"""S0224-30。本地运行时传 私存根（或 -） 补遗根 [候选书目录] [--all]。"""
import argparse,csv,hashlib,html,io,json,re,subprocess,unicodedata
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
K='S0224'
A=K+"-01";B=K+"-30"
BASE="6c8c8a6c087c7ecd2faf8b5f26c28497666591ba"
FP="676777197462786ce619fdf32c6234ec9f355aa2cb0c79b9abdfe74fd7f6382e"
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
    assert {k for k,t in cat.items()if t['署名']=='万鲸游'}=={K,A,'S0016','S0215','S0244','S0263'}
    ch=rows('cloud/chapters-042');an=rows('cloud/annex-042');six=rows('collection-6-parts')
    ref=rows('cloud/cannery-map-241');gaps=rows('cloud/cannery-gaps-241')
    assert len(ch)==len(ref)==38 and len(six)==40 and len(an)==11
    assert [r['章'] for r in gaps]==['15','19','28','29','35','38']
    assert all(x['署名']=='万鲸游'and x['作品']=='文澜罐头厂的诞生' for x in six)
    assert [x['发文号']for x in six[38:]]==['532427728','532593990']
    if stage:
        whole=stage/'02 整理正文.txt';folder=stage/'分章';toc=read(stage/'目录.csv')
        entry,=read(stage/'来源与校记.csv')
    else:
        c=p/'sources/cloud';folder=c/'text'/B/'chapters';whole=folder.parent/'manuscript.txt'
        toc=[r for r in read(c/'chapters-506.csv')if r['编号']==B]
        for name in ('catalog','ready'):
            entry,=[z for z in read(c/(name+'.csv'))if z['编号']==B]
            assert entry['存本SHA256']==FP and entry['分类']=='A'
    assert entry['编号']==B and entry['存本SHA256']==FP and entry['署名']=='万鲸游'
    assert {k for k,r in jobs.items()if '文澜罐头厂'in r['作品']}=={A,K}
    b=whole.read_bytes();s=b.decode();a=dict(enumerate(s.splitlines(),937))
    pieces=[(folder/f'{j:03}.txt').read_bytes()for j in range(1,10)]
    assert b==b''.join(pieces)and sha(b)==FP and len(b)==43497 and len(norm(s))==12909
    assert len(''.join(s.split()))==14445 and len(a)==339 and len(set(t for t in a.values()if t))==170
    assert all(bool(line)==bool(i%2)for i,line in a.items())
    assert not re.search(r'[*＊□█�]|[xX]{2}|见图|下图|插图|附图',s)
    assert [i for i,l in a.items()if re.search('唱|哼|歌',l)]==[1015,1177,1271]
    assert '唱跳rap'in a[1015] and '节目'in a[1015] and '电报'in a[1015]
    assert a[1177][52]=='《' and a[1177][62]=='》'and a[1177][80:82]=='母亲' and a[1177][90:92]=='她说'
    assert [a[1177][j-1] for j in (97,104)]==['“','”']and a[1177].endswith('懂了。') and '一晃几年'in a[1181]
    assert '八音盒'in a[1267]and '没有人声'in a[1271] and a[1271].endswith('歌词。')
    assert '青松'in a[1269] and '升起'in a[1269] and '青松'in a[1273]
    assert all(a[i][n-1:n+3]=='开枝散叶'for i,n in [(1267,32),(1269,112),(1273,44)])
    assert '大结局'in a[1249] and '百年'in a[1251] and a[1275].endswith('！')
    assert [i for i,l in a.items()if 'X'in l]==[955,1057]
    assert '装X'in a[955]and 'X光'in a[1057]
    assert '三厂'in a[949]and '总厂'in a[949]and '三厂的建设'in a[997]
    assert '停工检修'in a[1007]and '停工检修'in a[1027]and '救了我一命'in a[1073]and '溘然长逝'in a[1111]
    assert all(w in a[1121]for w in ('25名','16人','41人'))and '烈士'in a[1125]and '再也没有发生过重大事故'in a[1137]
    assert '马口铁'in a[1165] and '林某'in a[1233]and '张某'in a[1233]and '十年'in a[1237]
    assert all(l.count(op)==l.count(cl)for l in a.values()for op,cl in ('“”','‘’','《》','（）'))
    assert [s.count(z)for z in '“‘《（']==[85,1,1,2]
    front=old('sources/cloud/text/'+A+'/manuscript.txt')
    assert sha(front)==cat[A]['存本SHA256'] and len(front.splitlines())==568
    frontlines=['']+front.decode().splitlines()
    assert '骑兵军'in frontlines[113] and '大帐'in frontlines[113]and '大账'in a[1195]
    assert '杨广'in frontlines[339]and '大只广'in frontlines[339] and '杨广'in a[1125]
    assert longest(norm(front.decode()),norm(s))==8
    annex=[old(f'sources/cloud/text/{A}/annex/{i:03}.txt')for i in (1,2)]
    assert [sha(x)for x in annex]==[r['SHA256']for r in an[-2:]]
    other=old('sources/cloud/text/S0401-01/manuscript.txt')
    assert sha(other)==cat['S0401-01']['存本SHA256']==cat['S0401']['存本SHA256']
    assert norm(s)[6384:6411]==norm(other.decode())[2398:2425]and longest(norm(s),norm(other.decode()))==27
    assert '大只广'in a[1131] and '棺木'in a[1131]and '飞行员'in other.decode().splitlines()[90]and '衣冠'in other.decode().splitlines()[92]
    plan=[['母号','章号','原题','去向','042起','042止','已选起','已选止','字数','楼层','发文号','原提取未收行','六辑分件SHA256','042分件SHA256','固定来源']]
    loc=[['选本','章','042行','选本行','六辑行','原提取楼内行','非空白字符','行SHA256','核查','发文号']]
    notes={939:'广州入秋晨运',941:'羊城封城',949:'广州三厂与临高总厂分工',955:'白桃罐头，X保留字母',963:'怒气备读',973:'改变分发方案',981:'发放',991:'通讯方案之一',993:'通讯方案之二',995:'通讯方案之三。图纸照片为举例',997:'三厂建设暂停，杨颖与杨师傅',1007:'总厂超负荷与停工检修问题',1011:'年会主题',1015:'展无涯电报评价去年的节目',1027:'批准三天后检修',1039:'大只广救人',1057:'X光医学用语',1073:'凌果儿当面致谢',1111:'大只广辞世',1117:'处理决议题署',1121:'伤亡数两批死亡合计41人',1125:'杨广获追认',1129:'决议后原省略号',1131:'葬礼，同S0401的27字仪式描述',1137:'重建与安全改进',1139:'三厂准备投产',1145:'三厂开业',1161:'广州分店回指旧店',1165:'店旁器皿作坊',1169:'担忧仿冒',1177:'歌名与母亲评语、人物领悟，章末另段仅计位置',1181:'数年后另起',1195:'营中会面',1217:'饭点配送',1221:'自热产品',1225:'讲述打假经历',1233:'回指样板街店主，林某张某照录',1237:'定案',1247:'转而主张疏导',1251:'百年后',1255:'参观纪念馆',1257:'经营变迁及厂址异说',1267:'八音盒题字',1269:'青松升起',1271:'人物回想，后有原引唱位置',1273:'青松比拟工业',1275:'叙述结束'}
    for j,(t,r,w)in enumerate(zip(ch,six,ref),1):
        l,u=int(t['起行']),int(t['止行'])
        assert t['来源']==r['阅读地址']==w['来源']and t['来源'].endswith('#pid'+r['发文号'])
        assert t['SHA256']==w['042分件SHA256']and r['分件 SHA-256']==w['六辑分件SHA256']
        dest=A if j<=18 else B if j>=30 else '母稿待校'
        start=l if j<=18 else l-936 if j>=30 else ''
        end=u if j<=18 else u-936 if j>=30 else ''
        plan.append([K,j,t['分件名'],dest,l,u,start,end,t['非空白字符'],r['楼层'],r['发文号'],w['原未收范围'],w['六辑分件SHA256'],t['SHA256'],t['来源']])
        if j<=18:assert sha(b''.join(front.splitlines(True)[l-1:u]))==t['SHA256']
        if j<30:continue
        x=pieces[j-30]
        assert toc[j-30]==dict(t,编号=B,顺序=str(j-29),起行=str(start),止行=str(end)) and sha(x)==t['SHA256']
        assert x==b''.join(b.splitlines(True)[start-1:end])and w['六辑正文图标签数']=='0'
        for i in range(l,u+1,2):
            loc.append([B,j,i,i-936,i+8+2*(i>=1179)+2*(i>=1273),i-l+1+14*(i>=1273),len(''.join(a[i].split())),sha(a[i]),notes.get(i,'原题'if i==l else'照录'),r['发文号']])
    assert len(loc)==171 and sum(r[6]for r in loc[1:])==14445
    assert sum(int(r['非空白字符'])for r in ch[18:29])==17014
    result={'memorial-map':plan,'memorial-lines':loc}
    if str(v)=='-':
        assert not all_files
        return result
    if all_files:total(v,b)
    d=v/'cloud/042'/K
    body=(d/'02 整理正文.txt').read_bytes()
    assert sha(body)==M and front+b''.join(body.splitlines(True)[568:936])+b==body
    assert all(sha((d/f'分章/{i:03}.txt').read_bytes())==r['SHA256']for i,r in enumerate(ch,1))
    assert all(sha((d/f'附录/{i:03}.txt').read_bytes())==r['SHA256']for i,r in enumerate(an,1))
    assert (d/'附录/008.txt').read_text().strip()[:-1]+'。'==a[1271]
    full=['']+body.decode().splitlines()
    assert [(i+1,z)for i,z in enumerate(full[881])if z in '“”']==[(50,'“'),(59,'”'),(103,'“'),(114,'”')]
    assert full[881][100:102]=='只好'and full[881][114:]=='了。'
    assert [full[935][n-1]for n in (54,256,275,276,291)]==list('“！！”唱')
    edge=[['编号','母行','章节','叙事关系','行SHA256','发文号','来源']]
    for i,msg in [(603,'19章末另有移出段'),(659,'检修报告未获支持'),(667,'论坛争论'),(681,'人物称谓及受众事项单核'),(757,'相约同去'),(763,'后续才解决供货问题'),(785,'广州停工'),(789,'困于广州'),(793,'另叙临高厂'),(829,'会后留人'),(835,'约购新衣'),(867,'下章才交代三套新装'),(881,'50至59及103至114两处引句，后者是句内谓语'),(883,'就座点菜'),(933,'未准停工检修'),(935,'257至275另核是否引唱及起点'),(939,'另起广州晨跑'),(997,'重述停工原因'),(1007,'重提不准停工'),(1027,'批准检修'),(1177,'母亲评语与领悟'),(1181,'后章转年'),(1269,'青松开枝散叶'),(1271,'记起歌词，仅存动作'),(1273,'青松比拟工业'),(1275,'全篇结束')]:
        x,=[r for r in ch if int(r['起行'])<=i<=int(r['止行'])]
        edge.append([K,i,x['顺序'],msg,sha(full[i]),x['来源'].split('#pid')[-1],x['来源']])
    result['memorial-links']=edge
    lib,=v.glob('library/*官坛六辑')
    ind=[r for r in read(lib/'分件行号.csv')if r['编号']==K]
    assert len(ind)==40
    fixes=[['编号','章','母稿行','六辑行','位次','六辑','042及本选','六辑原行SHA256','042行SHA256']]
    for j,r in enumerate(ind[29:38],30):
        x=(lib/r['相对路径']).read_bytes()
        assert sha(x)==ref[j-1]['六辑分件SHA256']
        for q,t in enumerate(x.decode().splitlines(),int(r['连续稿起行'])):
            if q in (1187,1283):
                assert len(t)==5 and t==(d/f"附录/{7 if q==1187 else 9:03}.txt").read_text().strip()
                continue
            if q==1284:assert t=='';continue
            i=q-8-2*(q>1187)-2*(q>1283)
            assert len(t)==len(a[i])
            for m,(y,z)in enumerate(zip(t,a[i]),1):
                if y==z:continue
                assert (y in '“”'and z in '“”')or(i==1271 and y=='：'and z=='。')
                fixes.append([B,j,i,q,m,y,z,sha(t),sha(a[i])])
    assert len(fixes)==54 and len({r[2]for r in fixes[1:]})==28
    result['memorial-punct']=fixes
    proj=[['编号','项目范围','条数','关联或最长连续同文字数','依据']]
    keys=('文澜罐头厂','凌果儿','杨狮虎','thread10494',FP[:12],M[:12])+tuple(r['发文号']for r in six[29:38])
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
    result['memorial-project']=proj
    return result
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    for k in ('private','public'):ap.add_argument(k,type=Path)
    ap.add_argument('stage',type=Path,nargs='?')
    ap.add_argument('--all',action='store_true')
    args=ap.parse_args()
    for name,rows in build(args.private,args.public,args.stage,args.all).items():
        with Path(__file__).with_name(name+'-506.csv').open(encoding='utf-8-sig',newline='')as f:
            assert list(csv.reader(f))==[list(map(str,r))for r in rows],name
        print(name,len(rows)-1)
    print('S0224-30 已核9章，14445非空白字符。母号B。')
