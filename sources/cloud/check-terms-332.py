"""第332批。核两部待校、关联稿和备校位置，不写选本。"""
import csv,hashlib,io,re,subprocess,sys
from pathlib import Path
from urllib.parse import quote
if not __debug__:raise SystemExit('请打开断言')
PUB='8880c215e47834ace26c392d147f7a60be007024'
WIKI='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
HOME=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b if isinstance(b,bytes)else b.encode()).hexdigest()
def get(p,r,f):return subprocess.check_output(['git','-C',str(p),'show',r+':'+f])
def read(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def build(p,v,w):
    def tab(f):return read(get(p,PUB,'sources/'+f+'.csv'))
    jobs={r['编号']:r for r in read(get(p,PUB,'production/list.csv'))}
    cat={r['编号']:r for r in tab('cloud/catalog')}
    texts={};refs={};e=[];cases=[]
    for k,batch,n in [('S0600','079',31),('S0605','019',13),('S0724','120',16),('S0638','013',5)]:
        d=v/'cloud'/batch/k;old=batch in ('120','013')
        b=(d/('00 存本.txt' if old else '02 整理正文.txt')).read_bytes()
        assert sha(b)==cat[k]['存本SHA256']
        ps=[f.read_bytes()for f in sorted((d/'分章').glob('*.txt'))]
        assert len(ps)==n and (b'\n'if old else b'').join(ps)==b
        texts[k]=b.decode().splitlines()
        refs[k]=[r for r in tab('cloud/chapters-'+batch) if r['编号']==k]
        assert len(refs[k])==n
        assert [r.get('整理SHA256',r.get('SHA256'))for r in refs[k]]==[sha(x)for x in ps]
    def add(k,author,edition,i,l,word,scope,url):
        assert word in l,(k,i,word)
        e.append(dict(编号或题名=k,署名=author,版本=edition,行=i,首位=l.index(word)+1,定位词=word,作用及限制=scope,原行SHA256=sha(l),来源=url))
    def point(k,i,word,scope):
        r,=[r for r in refs[k]if int(r['起行'])<=i<=int(r['止行'])]
        batch={'S0600':'079','S0605':'019','S0724':'120','S0638':'013'}[k]
        add(k,cat[k]['署名'],batch+'稿',i,texts[k][i-1],word,scope,r['来源'])
    assert cat['S0600']['署名']==cat['S0605']['署名']=='杜易斌'
    assert cat['S0724']['署名']=='duyiqun123456'
    assert {r['署名']for r in tab('cloud/bylines-195')if r['发文号']in ('10518636','12016681')}=={'duyiqun0203'}
    for i,t,why in [(77,'广州市**','同段全称与简称'),(77,'市**都不会','同段简称'),(99,'**的公务员','与农场、工厂等并列'),(101,'**公务员','归化民中专指一群人'),(103,'**肯定是有错的','民众问责对象未明说'),(121,'澳宋的**','行政效率和书写工具'),(131,'集体婚礼的出现也**了张乔','同一人物、同一场婚礼'),(131,'穿上红裙子','前一次回顾'),(149,'集体婚礼可把她给**到了','后一次回顾'),(149,'穿上红裙子','同一心愿再现')]:
        point('S0600',i,t,why)
    for i,t,why in [(3,'广州市政府','同署，全称明字'),(37,'市政府','同署，简称明字'),(83,'在政府里的','同署，公务员和任职机构'),(105,'彭孟阳的新婚妻子张乔','同署后续确认身份'),(189,'集体婚礼','同署追述集体婚礼')]:
        point('S0605',i,t,why)
    for i,t,why in [(455,'集体婚礼','异署，广州婚礼背景'),(467,'受刺激了','异署，另一人的反应，不移补张乔原话'),(487,'广州集体婚礼','异署，报载地点')]:point('S0724',i,t,why)
    for i,t,why in [(11,'全职的元老老师','外派新校'),(11,'**的老师','来校机会减少'),(23,'元老老师真的十分稀缺','人员不足'),(37,'教育口的全职元老','另指全职岗位')]:point('S0638',i,t,why)
    for batch,k,pid,idx,word,scope in [
        (12,'S0404',532464385,17,'兼职还是全职','同署，管理书号的部门，不是授课岗位'),
        (12,'S0443',532186167,9,'代课的元老老师','同署当年代课明字'),
        (12,'S0443',532183577,23,'索尼娅兼任','同署当年兼任明字，非教学'),
        (12,'S0443',532197619,3,'专职来主持工作','同署当年专职明字，非教学'),
        (13,'S0650',532186997,29,'不管专职还是兼的','异署，元老教师分工'),
        (5,'S0179',532301586,33,'一个全职、一个兼职','异署附录，学校师资计法'),
        (9,'S0289',532523009,19,'芳草地的兼职教师','异署，芳草地岗位称呼')]:
        rs=[r for r in tab(f'collection-{batch}-parts')if r['编号']==k and r.get('发文号',r.get('发文号或旧稿定位'))==str(pid)]
        candidates=[]
        for r in rs:
            for f in (v/'library').glob('*/分书/'+k+' */*/*.txt'):
                b=f.read_bytes()
                if sha(b)!=r['分件 SHA-256']:continue
                ls=b.decode('utf-8-sig').splitlines()
                if len(ls)>=idx and word in ls[idx-1]:candidates.append((r,ls[idx-1]))
        (r,line),=candidates
        add(k,cat[k]['署名'],str(pid)+'原分件',idx,line,word,scope,r['阅读地址'])
    name='data/wikitext/初级教育.txt';wiki=get(w,WIKI,name).decode().splitlines()
    assert 'agp456'in wiki[7]
    for word,why in [('兼课的元老','忙于本职，来校机会不定'),('其它老师临时代课','同段明确另有临时顶替')]:
        add('初级教育','agp456','原书库',184,wiki[183],word,why,f'https://github.com/lzjluzijie/lgqm/blob/{WIKI}/{quote(name)}#L184')
    slots=tab('cloud/places-173');terms=[]
    for k in ('S0600','S0638'):
        assert jobs[k]['可开始制作']=='待核' and cat[k]['分类']=='B'
        assert jobs[k]['版本指纹']==cat[k]['存本SHA256'][:12]
        terms+=[k,cat[k]['作品'],cat[k]['署名'],jobs[k]['版本指纹'],cat[k]['来源'].split('#pid')[-1]]
        rows=[r for r in slots if r['编号']==k]
        assert len(rows)==(8 if k=='S0600'else 1)
        for r in rows:
            i=int(r['选本行']);c=int(r['行内首位']);l=texts[k][i-1]
            assert sha(l)==r['选本行SHA256'] and l[c-1:c+1]=='**'
            if k=='S0638':word='兼职';scope='另有兼课、代课、兼任等候选，保留双星'
            elif i<131:word='政府';scope={77:'同署机关名强旁证',99:'任职机关并列',101:'所指任职群体',103:'问责对象仍可有别解',121:'行政机构语义仍可有别解'}[i]
            else:word='刺激';scope='同场景两次重复语义，异署明字用于另一角色'
            test=l[:c-1]+word+l[c+1:]
            assert test[:c-1]+'**'+test[c+1:]==l
            cases.append(dict(编号=k,选本行=i,起位=c,末位=c+1,原字='**',备校词=word,依据限制=scope,原行SHA256=sha(l),单处试读行SHA256=sha(test),来源=r['固定阅读位置']))
    files=[f for f in (v/'records/audio').glob('*')if f.suffix in ['.csv','.json']]
    assert len(files)==7
    for f in files:
        s=f.read_text(encoding='utf-8-sig');assert not [x for x in terms if x in s]
    return {'terms-332.csv':cases,'context-332.csv':e}
if __name__=='__main__':
    if len(sys.argv)!=4:raise SystemExit('用法：python3 check-terms-332.py 公库 私库 原书库')
    for f,rows in build(*map(Path,sys.argv[1:])).items():
        assert read((HOME/f).read_bytes())==[{k:str(v)for k,v in r.items()}for r in rows],f
        print(f,len(rows))
    print('两号仍B，九处备校按单处回退，无正文改动')
