"""第418批。补遗根 私存根 原书库根 [本批查据目录 [两个中文对照文件]]。只读，不下载。"""
from pathlib import Path
import csv,io,hashlib,json,re,subprocess,sys
if not __debug__:raise SystemExit('请启用断言')
BASE='d12030d60b94912840ef2a492afb5c9d43d6e154'
K,L='S0907-02','S0294'
def h(b):return hashlib.sha256(b if isinstance(b,bytes)else b.encode()).hexdigest()
def table(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def git(p,r,f):return subprocess.check_output(['git','-C',str(p),'show',r+':'+f])
def build(p,v,o,d=None,*witness):
    d=d or v/'cloud/418'
    def tab(name):return table(git(p,BASE,name+'.csv'))
    def idx(name):return {x['编号']:x for x in tab(name)}
    jobs=idx('production/list');cat=idx('sources/cloud/catalog')
    def sha(b,k):assert h(b)==cat[k]['存本SHA256'] and jobs[k]['版本指纹']==h(b)[:12]
    for k in (K,L):
        assert cat[k]['分类']=='B'and jobs[k]['可开始制作']=='待核'
        assert all(jobs[k][i]=='未见'for i in ['已生成音频','已制成视频','已上传B站'])
    aliases=re.compile('危楼瀚海|落星辰|继续恶搞课文|5172777008|4d85b744f19f|6c359a4bcc1b|53222995[5-7]')
    assert {k for k,z in jobs.items()if aliases.search(z['作品']+z['版本指纹'])}=={K,'S0907-01',L}
    files=[f for f in (v/'records/audio').glob('*')if f.suffix in ('.csv','.json')]
    assert len(files)==7 and jobs['2007']['已生成音频']=='是'
    for f in files:
        t=f.read_text(encoding='utf-8-sig')
        if f.suffix=='.json':t=json.dumps(json.loads(t),ensure_ascii=False)
        assert not aliases.search(t)
    a=v/'cloud/153'/K
    b=(a/'02 整理正文.txt').read_bytes()
    sha(b,K)
    assert b==(a/'00 存本.txt').read_bytes()==(a/'分章/001.txt').read_bytes()
    orig=(a/'原页.json').read_bytes()
    assert h(orig)=='147ded718f448c94f2aedbd19cda51fab28f886019254827d4c1e30e4bb84515'
    meta=json.loads(orig);x=['']+b.decode().splitlines()
    assert meta['版本']=='15142'and len(x)==23 and cat[K]['署名']=='机器马马马'
    for i,t in enumerate(x[1:],1):assert meta['节点'][str(i+505 if i>1 else 505)]==(['p',t]if i>1 else ['h2',t])
    assert [(i,m.start()+1,len(m.group()))for i,t in enumerate(x) for m in re.finditer(r'\*+',t)]==[(3,40,2),(5,133,3)]
    ru=(d/'vanka.json').read_bytes();zh=(d/'readings.json').read_bytes()
    assert h(ru)=='4e2a059758da7d021af082d84ceef953193cf578e5bea0cc2a74590000bb55d3'
    assert h(zh)=='700c71c5b64b06bec1b48a4252077b28d09a938514d549503beb083b28fe2695'
    r={int(i):s for i,s in json.loads(ru).items()};q=json.loads(zh)
    assert len(q)==7 and len(r)==8
    links=list(dict.fromkeys(row[0]for row in q));assert len(links)==2
    refs=[['编号','对照版本','原文件行','行内首位','核对长度','位置','对象或净段指纹','短定位SHA256','来源']]
    for i,j,w,e in [(118,1,'Ванька Жуков','写信人'),(118,428,'темный образ','神像'),(118,483,'колодками','鞋楦'),(119,17,'Константин Макарыч','祖父名'),(120,113,'Константина Макарыча','祖父名变化形式'),(120,459,'опустив головы','两犬动作'),(120,482,'старая','年老，阴性单数'),(120,489,'Каштанка','第一只犬'),(120,500,'кобелек','第二只为公犬'),(120,508,'Вьюн','第二只犬名'),(125,24,'собакам','两犬旁证，改稿未照搬此段'),(125,33,'Каштанка','第一只犬复现'),(125,67,'обиженная','阴性形式'),(125,97,'Вьюн','第二只犬复现'),(135,39,'Ванька','叙述人名'),(135,442,'Иван Жуков','信内签名'),(137,12,'дедушке','收件关系'),(138,28,'прибавил','补写动作'),(138,39,'Константину Макарычу','收件姓名为祖父名的与格'),(140,163,'Вьюн','梦中第二只犬')]:
        assert r[i].startswith(w,j-1)
        refs.append([K,'俄文',i,j,len(w),e,h(r[i]),h(w),'https://ilibrary.ru/text/983/p.1/index.html'])
    assert not witness or len(witness)==2
    for url,obj,i,j,t,e in q:
        if witness:
            data=witness[links.index(url)].read_bytes()
            assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==obj
            assert data.decode().splitlines()[i-1].startswith(t,j-1)
        if e=='犬':
            assert t.startswith('走来走去。老母狗卡希旦卡')
            assert t.replace('老母狗卡希旦卡','***鲳鱼')==x[5][127:151]
        if e=='神像':assert t.replace('神像，神像','铁拳**徽章，徽章')in x[3]
        refs.append([K,'中译转载'+str(links.index(url)+1),i,j,len(t),e,obj,h(t),url+'#L'+str(i)])
    ties=[['编号','版本','行','首位','定位词','校核意见','原行SHA256','来源']]
    def mark(k,z,i,j,w,e,t,u):
        assert t.startswith(w,j-1),(k,i,w)
        ties.append([k,z,i,j,w,e,h(t),u])
    for i,j,w,e in [(2,4,'马大帅','写信人'),(3,38,'铁拳**徽章','对应原型神像，改写名称不移补'),(3,61,'楦头','保留原型场景物件'),(4,7,'马老帅','信中祖父称呼'),(5,36,'马老帅','叙述中祖父姓名'),(5,133,'***','原型可辅助辨认犬的属性，汉字另列备校'),(5,136,'鲳鱼','犬名已改，不换成原型犬名'),(5,139,'公狗泥鳅','第二只犬'),(16,13,'凡卡','叙述中的写信人'),(16,169,'马大帅','落款'),(18,5,'爷爷','收件关系'),(20,2,'马大帅','姓名与原型对应关系不同，不改'),(22,55,'泥鳅','梦中犬名呼应')]:
        mark(K,'153原页'+str(505+i),i,j,w,e,x[i],cat[K]['来源'])
    rev='d0792c9149e555cbb346868e5d5db5d8b63b2bad'
    for label,i,j,w in [('0006/0045',70,22,'铁拳爆菊徽章'),('0007/0425',16,27,'铁拳齿轮徽章')]:
        f='content/'+label+'.md'
        t=git(o,rev,f).decode().splitlines()[i-1]
        mark(label,'原书库',i,j,w,'154所见，不据正篇反填同人',t,'https://github.com/lzjluzijie/lgqm/blob/'+rev+'/'+f+'#L'+str(i))
    library={z[1]:v/'library'/name for name,z in json.loads((v/'inventory/library.json').read_text()).items() if z[2]=='plain'}
    for key,i,j,w in [('2635',69,105,'铁拳暴菊徽章'),('2814',1561,11,'铁拳五星徽章'),('2038',117,16,'铁拳五星徽章'),('2236',69,19,'铁拳爆菊徽章'),('2502',61,35,'铁拳爆菊徽章')]:
        f,=(v/'library').glob('*/历史底稿/*/'+key+' *.txt')
        t=f.read_bytes();assert h(t)in library
        mark(key,'历史底稿',i,j,w,'异作同框架用词，不视为同一枚徽章',t.decode().splitlines()[i-1],h(t))
    trials=[['编号','整理行','首位','原符','仅备校','说明','原行SHA256','备校行SHA256','备校全稿SHA256','逐项回退SHA256']]
    def trial(k,buf,i,j,old,new,e):
        lines=buf.decode().splitlines(keepends=True)
        z=lines[i-1]
        assert z.startswith(old,j-1)and len(old)==len(new)
        lines[i-1]=s=z[:j-1]+new+z[j-1+len(old):]
        trialhash=h(''.join(lines))
        lines[i-1]=s[:j-1]+old+s[j-1+len(new):]
        assert ''.join(lines).encode()==buf
        trials.append([k,i,j,old,new,e,h(z.rstrip('\n')),h(s.rstrip('\n')),trialhash,h(buf)])
    trial(K,b,5,133,'***','老母狗','俄文及中译短语支持。保留改编犬名，未见同篇明字')
    trial(K,b,20,3,'大','老','只示范若与原型同为祖父名时的一字差异，不能裁定改编意图')
    f=v/'cloud/003'/L
    b=(f/'02 整理正文.txt').read_bytes();sha(b,L)
    pieces=[g.read_bytes() for g in sorted((f/'分件').glob('*.txt'))]
    ch=[t for t in tab('sources/cloud/chapters-003')if t['编号']==L]
    assert len(pieces)==3 and b'\n'.join(pieces)==b and list(map(h,pieces))==[t['SHA256']for t in ch]
    assert '短篇'in(f/'03 作者收尾说明.txt').read_text()
    x=['']+b.decode().splitlines()
    assert len(x)==314 and b.count(b'**')==1
    for i,j,w,e in [(3,128,'永平城','场景所在地'),(213,1,'巨大','修饰下落物'),(213,36,'坠出一个空洞','下降阶段'),(249,33,'硕大无朋','修饰火球'),(251,10,'上升到','抬头追看上升的火球'),(251,57,'**','被遮修饰语，不能直接套下降阶段的空洞'),(267,4,'巨大','修饰声响'),(267,40,'被轰开的云层','另一人物看见同场景，未重复修饰语'),(275,39,'硕大无比','修饰后续火球')]:
        mark(L,'003',i,j,w,e,x[i],ch[0 if i<84 else 2]['固定来源'])
    refs2007=[r for r in table((v/'records/audio/底稿对照.csv').read_bytes())if r['卷号']=='2007']
    def get(no,kind):
        row,=[r for r in refs2007 if r['原序']==str(no)and r['分类']==kind]
        assert cat[L]['署名']in row['作者']
        b=library[row['SHA256']].read_bytes();assert h(b)==row['SHA256']
        return ['']+b.decode().splitlines(),row['阅读地址']
    s,u=get(23,'正文')
    mark('2007','原序23',125,31,'巨大的破洞','地板开口，用法相似，非云层',s[125],u)
    y,yurl=get(29,'续补底本')
    s,u=get(29,'正文')
    for i,j,w,e in [(233,3,'硕大无朋','火球，非洞'),(237,5,'硕大无朋','蘑菇云，非洞'),(239,96,'扬州','城名与永平异'),(241,10,'扬州','北墙另一现场')]:
        mark('2007','原序29',i,j,w,e,s[i],u)
        mark('2007','原序29续补底本',i+2,j,w,e,y[i+2],yurl)
    for w in ('巨大','硕大'):trial(L,b,251,57,'**',w,'等长反例，均有本篇明字，但未描述此洞，不能择一')
    return {'vanka-418':refs,'vanka-cross-418':ties,'vanka-trials-418':trials}
if __name__=='__main__':
    for k,rows in build(*map(Path,sys.argv[1:])).items():
        with Path(__file__).with_name(k+'.csv').open(encoding='utf-8-sig')as f:
            assert list(csv.reader(f))==[list(map(str,r))for r in rows]
        print(k,len(rows)-1)
