"""2632 三处原形、跨篇对照、同帖反例与历史成品核验。仅离线读取。"""
import csv,hashlib,io,subprocess,sys,json,gzip,re
from pathlib import Path
from urllib.parse import quote
if not __debug__:raise SystemExit('请打开断言')
HOME=Path(__file__).resolve().parent
P='785a662f2dfee3223be02d35baa784c65907ae77'
W='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
N='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
KEY='2632'
def git(p,*args):return subprocess.check_output(['git','-C',str(p),*args])
def sha(b):return hashlib.sha256(b if isinstance(b,bytes)else b.encode()).hexdigest()
def read(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
refs={698606:(9943045,69519,'52f94c35fa7e0ef81832c4ef0ca877bb35e8a762261cebacd24df4b97e66869e'),
      27551:(571226,5945,'db1f6998a65a73012d669fa404d289d215c9150371ed838c986cbd30a16fbb21'),
      95716:(2321000,8560,'902f50e1d80940a05ddbec9f816711de27e7cc07848a1d3603b14e078ba336b6')}
def raw(f):
    seen=set()
    with gzip.open(f) as stream:
        for b in stream:
            if not any(str(i).encode() in b for i in refs):continue
            d=json.loads(b);k=int(d['tid'])
            if k not in refs:continue
            pid,uid,h=refs[k]
            post,=[r for r in d['posts'] if int(r['pid'])==pid]
            x=post['content']
            assert int(post['uid'])==uid and sha(x)==h
            if k==95716:assert '速去指挥部集合'in x and '全军集合'in x
            if k==27551:assert x.count('集合')==2
            if k==698606:assert '阴道前壁膨出'in x
            seen.add(k)
    assert seen==set(refs)
    print('北朝原归档三楼原节点核验通过')
def build(public,v,w,n):
    def tab(f):return {r['编号']:r for r in read(git(public,'show',P+':'+f+'.csv'))}
    cat=tab('sources/cloud/catalog')
    jobs=tab('production/list')
    d=v/'cloud/027/2632'
    b=(d/'00 存本.txt').read_bytes()
    assert b==(d/'02 整理正文.txt').read_bytes()==(d/'分章/001.txt').read_bytes()
    assert sha(b)==cat[KEY]['存本SHA256']==read((d/'目录.csv').read_bytes())[0]['SHA256']
    assert jobs[KEY]['版本指纹']==sha(b)[:12] and jobs[KEY]['可开始制作']=='待核' and jobs[KEY]['已生成音频']=='未见'
    assert cat[KEY]['分类']=='B' and cat[KEY]['署名']=='dby250'
    s=b.decode().splitlines()
    assert len(s)==89 and sum(len(''.join(l.split()))for l in s)==12975
    ev=[];edits=[]
    def proof(label,i,l,term,why,url,tid=None):
        assert term in l,(label,i,term)
        ev.append(dict(版本=label,行=i,首位=l.index(term)+1,定位词=term,依据和限度=why,原行SHA256=sha(l),来源=url,北朝发文号=refs[tid][0] if tid else '',原节点SHA256=refs[tid][2]if tid else ''))
    def old(name,entries):
        path='data/wikitext/'+name+'.txt'
        t=git(w,'show',W+':'+path).decode().splitlines()
        for i,word,why in entries:proof('旧页'+name,i,t[i-1],word,why,f'https://github.com/lzjluzijie/lgqm/blob/{W}/{quote(path)}#L{i}')
        return t
    wk=old(cat[KEY]['作品'],[(7,'dby250','署名'),(8,'3746','搬运题名北朝帖号'),(16,'2011-07-01','旧页首发日期'),(22,'完结','旧页完结栏'),
        (37,'叫上','正文7，明写叫上'),(39,'通知手术室','正文9，钟声传讯'),(43,'通知手术室','正文13，同一钟声'),
        (71,'**前壁膨出','正文41，病例术语第一处'),(87,'通知手术室','正文57，另一次直接发令'),(93,'**后穹隆','正文63，病例术语第二处'),
        (95,'外科出身','正文65，紧邻人员不足的叙述'),(97,'**所有','正文67，发令对象'),(97,'不值班的全部','正文67，后句有条件限定'),(99,'四小时后','正文69，处置结果，无命令复述')])
    assert wk[30:119]==s
    assert [(i,m.start()+1)for i,l in enumerate(s,1) for m in re.finditer(r'\*+',l)]==[(41,166),(63,257),(67,126)]
    def north(tid,h,who,entries):
        path=f'content/beichao/{tid}.md'
        t=git(n,'show',N+':'+path).decode().splitlines()
        assert t[h-1].startswith(who+' 于 ')
        for i,word,why in entries:
            assert not t[i-1].startswith('>') and '---------'not in t[h:i]
            proof('北朝'+str(tid)+' '+who,i,t[i-1],word,why,f'https://github.com/lzjluzijie/beichao/blob/{N}/{path}#L{h}-L{i}',tid)
        return t
    north(698606,532,'军部走狗斯诺登',[(540,'阴道前壁膨出','2017年另一题下的回复，术语旁证，非原作作者或同篇异本')])
    z=north(95716,2628,'tgb874',[(2644,'指挥部集合','同楼原词明确'),(2650,'全军集合','相隔六行的同楼用例')])
    y=old('莱州城事',[(8,'95716','旧页回指北朝帖'),(21,'2013-01-24','迟于2632'),(237,'指挥部**','此行双星只对应集合'),(243,'全军集合','反例，同一页的第二处不遮')])
    pub=git(public,'show',P+':sources/cloud/text/2766/manuscript.txt')
    assert sha(pub)==cat['2766']['存本SHA256']
    assert y[236].replace('**','集合')==z[2643]==pub.decode().splitlines()[144]
    assert y[242]==z[2649]==pub.decode().splitlines()[150]
    z=north(27551,348,'dby250',[(382,'吹集合号','同署另作，名词中见该词'),(382,'一起集合','同署另作，动词用法，不直接带宾语')])
    y=old('草坪上有怪黍蜀',[(278,'一起集合','同署另篇旧页明写，仅与27551计一例')])
    assert z[381].count('集合')==y[277].count('集合')==2
    for name,i,word,why in [('新兵记事——新训45天',69,'集合所有新兵','集合可带所有加人员名词'),
        ('食品安全',100,'通知所有','后接可联系到的医药系元老，无逐字复述'),
        ('今始为君开',1613,'召集所有人','同句后有集合，两词并用'),
        ('临高复制启明——之“民初英雄_4_',131,'集中所有不当值人员','同类限定，语序不同')]:
        old(name,[(i,word,why)])
    for i,c,word,why in [(41,166,'阴道','另一作者的完整专名可对读'),(63,257,'阴道','同领域术语推校，无同篇原字，穹隆照留'),
        (67,126,'集合','另篇旧页有遮例，亦有明写反例'),(67,126,'通知','本篇正文9、13、57均有明写'),(67,126,'召集','异篇见带所有人用例'),(67,126,'集中','异篇见不当值人员用例')]:
        l=s[i-1];tmp=l[:c-1]+word+l[c+1:]
        assert tmp[:c-1]+'**'+tmp[c+1:]==l
        edits.append(dict(编号=KEY,原稿行=i,旧页行=i+30,首位=c,末位=c+1,原形='**',备校词=word,依据和限制=why,原行SHA256=sha(l),单处试读行SHA256=sha(tmp),处理='不入正文'))
    files=[f for f in (v/'records/audio').glob('*')if f.suffix in ['.csv','.json']]
    assert len(files)==7
    hits=[]
    for f in files:
        t=f.read_text(encoding='utf-8-sig')
        assert not any(a in t.lower() for a in ['病患的长龙','十三州县的医疗','dby250',sha(b)[:12]])
        hits.extend(l.split(',')[0]for l in t.splitlines()if '2632'in l)
    assert sorted(hits)==['1008','2019']
    return {'wards-346.csv':edits,'usage-346.csv':ev}
if __name__=='__main__':
    if len(sys.argv)not in (5,6):raise SystemExit('用法：python3 check-wards-346.py 公库 私存 原书库 北朝库 [北朝原归档.gz]')
    for f,rs in build(*map(Path,sys.argv[1:5])).items():
        assert read((HOME/f).read_bytes())==[{k:str(x) for k,x in r.items()}for r in rs],f
        print(f,len(rs))
    if len(sys.argv)==6:raw(sys.argv[5])
    print('2632 正文89行、三处双星、六个单处试读与七份项目记录已核；保留B')
