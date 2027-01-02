"""S0644 原件、同署用语、竞争读法与同项目近题核查。只读四个本地副本。"""
import csv,hashlib,io,json,re,subprocess,sys
from pathlib import Path
from urllib.parse import quote
if not __debug__:raise SystemExit('请打开断言')
HOME=Path(__file__).resolve().parent
P='8a70e37af1243b0403580e4340565236c3883123'
W='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
N='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
KEY='S0644'
def git(p,*args):return subprocess.check_output(['git','-C',str(p),*args])
def sha(b):return hashlib.sha256(b if isinstance(b,bytes)else b.encode()).hexdigest()
def read(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def build(public,v,w,n):
    def tab(f):return read(git(public,'show',P+':'+f+'.csv'))
    cat={r['编号']:r for r in tab('sources/cloud/catalog')}
    jobs={r['编号']:r for r in tab('production/list')}
    ids=[k for k,r in cat.items() if re.search('举个栗子|bart|尚2',r['署名'],re.I)]
    assert len(ids)==24
    assert {k for k in ids if not cat[k]['存本SHA256']}=={'S0620','S0626'}
    inventory={v1[1]:v/'library'/name for name,v1 in json.loads((v/'inventory/library.json').read_text()).items() if name.endswith('.txt') and v1[2]=='plain'}
    def text(k):
        h=cat[k]['存本SHA256']
        if cat[k]['分类']=='A':
            b=git(public,'show',P+f':sources/cloud/text/{k}/manuscript.txt')
        elif h in inventory:b=inventory[h].read_bytes()
        else:b=next(f.read_bytes() for f in (v/'cloud').glob(f'*/{k}/*.txt') if sha(f.read_bytes())==h)
        assert sha(b)==h
        return b
    copies={k:text(k)for k in ids if cat[k]['存本SHA256']}
    assert len(copies)==22
    b=copies[KEY];s=b.decode().splitlines()
    assert len(s)==181 and s[46][4:6]==s[128][33:35]=='**'
    d,=(v/'library').glob('*/分书/S0644 *')
    parts=sorted((d/'分件').glob('*.txt'))
    assert b'\n'.join(f.read_bytes()for f in parts)==b
    rs=[r for r in tab('sources/collection-13-parts')if r['编号']==KEY]
    assert [r['发文号或旧稿定位']for r in rs]==['532189422','532189844','532189421','532189841']
    for r,f in zip(rs,parts+sorted((d/'附录').glob('*.txt'))):assert sha(f.read_bytes())==r['分件 SHA-256']
    phrases=['插进话来','接过话来','搭上话来','插上话来','插入话来','插进来问','插进来说','插进了话头来','接过话茬','接过话头','会升职吗','感受到元老院的光辉','释然的快感','光辉普照大地']
    paths=git(n,'grep','-liE','^bart 于 ',N,'--','content/beichao/*.md').decode().splitlines()
    corpus={};posts=[]
    for path in paths:
        tid=int(Path(path).stem)
        lines=git(n,'show',path).decode().splitlines()
        corpus[tid]=lines
        for j,l in enumerate(lines):
            if not re.match('^bart 于 ',l,re.I):continue
            t=[]
            for z in lines[j+1:]:
                if z=='---------':break
                if z.strip()and not z.startswith('>'):t.append(z)
            posts.append('\n'.join(t))
    assert len(posts)==968
    counts=[];ev=[];edits=[]
    for phrase in phrases:
        hits=[k for k,bk in copies.items()if phrase in bk.decode()]
        freq=sum(t.count(phrase)for t in posts)
        if phrase in phrases[:5]:assert not hits and not freq
        counts.append(dict(检索词=phrase,北朝同署发文逐字命中次数=freq,项目选本命中编号='|'.join(hits),选本范围='第338批实有22件，合辑和分件可能重合'))
    def proof(label,num,l,w0,why,url):
        assert w0 in l,(label,num,w0)
        ev.append(dict(版本=label,行=num,首位=l.index(w0)+1,定位词=w0,证据及限制=why,原行SHA256=sha(l),来源=url))
    for i,word,why in [(13,'初号班同学聚会','聚会中的两人'),(43,'开心就好','前一轮谈饮料'),(45,'开心不起来','转入内心活动'),
        (47,'会升职吗','突然改问升迁'),(49,'总参谋长','谢伟思作答'),(87,'换了个话题','另一处明写转题'),(95,'打断他','另一处明写打断'),
        (117,'不再说话了','双方沉默，未重复前问'),(127,'交通压力','公共马车背景'),(129,'感受到','否定句中所缺感受名词'),
        (131,'不要拥挤','实际拥挤妨碍行动'),(177,'抓错了人','反转'),(181,'蒸包局欢迎您','末句')]:
        proof('S0644第十三辑正文',i,s[i-1],word,why,rs[0 if i<120 else 1]['阅读地址'])
    def north(t,i,word,why):
        path=f'content/beichao/{t}.md'
        lines=corpus[t]if t in corpus else git(n,'show',N+':'+path).decode().splitlines()
        head=next(l for l in reversed(lines[:i-1])if ' 于 'in l and '发表了：'in l)
        assert head.startswith('bart 于 ' if t!=673543 else 'xiaoxindehua 于 ')
        assert not lines[i-1].startswith('>')
        proof('北朝'+str(t),i,lines[i-1],word,why,f'https://github.com/lzjluzijie/beichao/blob/{N}/{path}#L{i}')
    for t,i,word,why in [
        (757873,382,'谢伟思比划着插进来说','同一人物，发言者与《重逢》该句不同'),
        (757873,608,'接过话茬','同作者也有接过的说法'),
        (757873,630,'接过话头','接续发言，非同句'),
        (779150,382,'插进来问','另一人物插问'),
        (673543,1060,'插进话来','异署四字用例，不是同作'),
        (750077,264,'感受到元老院的光辉','同署出现相近结构，未接待核名词'),
        (768982,1686,'释然的快感','同署形容心理感受的用例，不同情节')]:north(t,i,word,why)
    for name,i,word,why in [('真相',7,'bart','北朝署名'),('真相',16,'举个栗子','另署知乎账号'),('真相',1047,'插进了话头来','紧接冒号问句，缺字处没有此完整词组'),
        ('初号班',189,'插进来说','与北朝同句，不重复计证'),('初号班',299,'接过话茬','与北朝同句'),('初号班',321,'接过话头','与北朝同句'),
        ('尚羽经历考',233,'插进来问','与北朝同句'),('审判熊文灿',900,'释然的快感','与北朝同句')]:
        path='data/wikitext/'+name+'.txt'
        l=git(w,'show',W+':'+path).decode().splitlines()[i-1]
        proof('旧页'+name,i,l,word,why,f'https://github.com/lzjluzijie/lgqm/blob/{W}/{quote(path)}#L{i}')
    for i,c,word,why in [(47,5,'插进','同署插问句法支持，接过等仍可讨论'),(129,34,'快感','同署心理感受名词用例，不能排除喜悦、自豪等')]:
        l=s[i-1];tmp=l[:c-1]+word+l[c+1:]
        assert tmp[:c-1]+'**'+tmp[c+1:]==l
        edits.append(dict(编号=KEY,篇目='重逢'if i==47 else '抓贼',行=i,首位=c,末位=c+1,原形='**',备校词=word,范围=why,原行SHA256=sha(l),单处试读行SHA256=sha(tmp),来源=rs[0 if i==47 else 1]['阅读地址']))
    assert jobs[KEY]['可开始制作']=='待核' and jobs[KEY]['已生成音频']=='未见'
    assert jobs[KEY+'-04']['已生成音频']==jobs['2621']['已生成音频']=='是'
    assert jobs['2399']['已生成音频']=='未见'
    names=['S0644','抓贼','举个栗子','谢伟思','季鉴','周深',sha(b)[:12],'532189422','532189844']
    files=[f for f in (v/'records/audio').glob('*')if f.suffix in ['.csv','.json']]
    assert len(files)==7
    overlaps=[]
    for f in files:
        t=f.read_text(encoding='utf-8-sig')
        assert not [q for q in names if q in t]
        overlaps.extend(l for l in t.splitlines() if '重逢'in l)
    assert len(overlaps)==2 and all('父子的重逢'in l and '琉球之风'in l for l in overlaps)
    return {'bart-340.csv':edits,'usage-340.csv':ev,'phrases-340.csv':counts}
if __name__=='__main__':
    if len(sys.argv)!=5:raise SystemExit('用法：python3 check-bart-340.py 公库 私存 原书库 北朝库')
    for f,rs in build(*map(Path,sys.argv[1:])).items():
        assert read((HOME/f).read_bytes())==[{k:str(x)for k,x in r.items()}for r in rs],f
        print(f,len(rs))
    print('S0644 原范围与双星保留，北朝968条、项目22件及七份制作记录已核')
