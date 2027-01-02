"""第435批 两篇待校的发文字词、旧论及可逆试校。"""
import argparse,csv,hashlib,io,json,re,subprocess
from datetime import datetime
from pathlib import Path
if not __debug__:raise SystemExit('需要启用断言')
ROOT=Path(__file__).resolve().parent
P='6a65022c4a01498e3a27304b846449f8e4a75ede'
N='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
def sha(b):return hashlib.sha256(b if isinstance(b,bytes)else b.encode()).hexdigest()
def read(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def get(p,r,f):return subprocess.check_output(['git','-C',str(p),'show',r+':'+f])
def build(p,v,north):
    def tab(f):return read(get(p,P,'sources/'+f+'.csv'))
    jobs={r['编号']:r for r in read(get(p,P,'production/list.csv'))}
    cat={r['编号']:r for r in tab('cloud/catalog')}
    terms=['董亦直','王赐','杜易斌','五仙观','学社','张乔','彭孟阳']
    assert {k for k,r in jobs.items()if '学社'in r['作品']or'王赐'in r['作品']or'五仙观'in r['作品']}=={'S0183','S0600','S0605'}
    chunks={};orig={};records={};markers=[];examples=[];trials=[];sets=[]
    for k,batch,n in [('S0600','079',31),('S0183','016',6)]:
        d=v/'cloud'/batch/k;orig[k]=(d/'02 整理正文.txt').read_bytes()
        assert sha(orig[k])==cat[k]['存本SHA256']and jobs[k]['版本指纹']==sha(orig[k])[:12]
        assert jobs[k]['可开始制作']=='待核' and cat[k]['分类']=='B'
        assert all(jobs[k][t]=='未见'for t in ('已生成音频','已制成视频','已上传B站'))
        cs=[r for r in tab('cloud/chapters-'+batch)if r['编号']==k]
        bs=[t.read_bytes()for t in sorted((d/'分章').glob('*.txt'))]
        assert len(cs)==n and [sha(b)for b in bs]==[r['SHA256']for r in cs]and b''.join(bs)==orig[k]
        chunks[k]=cs;terms.extend([k,jobs[k]['版本指纹']])
    files=[f for f in (v/'records/audio').glob('*')if f.suffix in ('.csv','.json')]
    assert len(files)==7
    for f in files:
        s=f.read_text(encoding='utf-8-sig')
        if f.suffix=='.json':s=json.dumps(json.loads(s),ensure_ascii=False)
        assert not [t for t in terms if t in s]
    inv={s[1]:v/'library'/fn for fn,s in json.loads((v/'inventory/library.json').read_text()).items()if s[2]=='plain'and fn.endswith('.txt')}
    for name in [f'collection-{i}-parts'for i in range(3,15)]+['collection-final-parts','continued-parts','forum-chapters']:
        for r in tab(name):
            digest=next((z for col,z in r.items()if 'sha'in col.lower()and z),'')
            pid=next((z for col,z in r.items()if '发文号'in col and z),'')
            dt=next((z for col,z in r.items()if col in ('日期','发文时间','页面时间')and z),'')
            if not re.fullmatch('532[0-9]{6}',pid)or not digest or not dt.startswith('2019-'):continue
            stamp=datetime.strptime(dt.split()[0],'%Y-%m-%d')
            if stamp.month<7:continue
            assert digest not in records
            b=inv[digest].read_bytes();assert sha(b)==digest
            records[digest]=(r['编号'],pid,dt,b.decode('utf-8-sig'),r.get('阅读地址')or r.get('原帖位置')or '')
    assert len(records)==220 and len({v[0]for v in records.values()})==24 and len({v[1]for v in records.values()})==199
    for k in ('S0600','S0183'):
        assert sum(a==k for a,pid,dt,t,url in records.values())=={'S0600':30,'S0183':9}[k]
    for w in '政府 市府 当局 官府 机关 国家 行政 部门 官员 官吏 基层 公务员 官方 体制 市长 衙门 无耻 廉耻 无礼 下流 暴露 放荡 淫乱 轻佻 诱惑 风骚 淫荡'.split():
        hits=[(k,pid,t.count(w))for k,pid,dt,t,url in records.values()if w in t]
        sets.append(dict(词=w,范围分件=220,命中分件=len(hits),命中发文=len({pid for k,pid,q in hits}),见次=sum(q for k,pid,q in hits),S0600见次=sum(q for k,pid,q in hits if k=='S0600'),S0183见次=sum(q for k,pid,q in hits if k=='S0183'),发文号=' '.join(sorted(set(pid for k,pid,q in hits)))))
    assert sets[0]['见次']==0
    # 次年元旦的对照不列入前半年的统计。
    extra,=[z for z in tab('continued-parts')if z['发文号']=='532231137']
    digest=extra['整理后 SHA256'];b=inv[digest].read_bytes();assert sha(b)==digest
    records[digest]=(extra['编号'],extra['发文号'],extra['日期'],b.decode(),extra['原帖位置'])
    def mark(pid,i,j,x,why):
        (sig,(k,pid,dt,b,url)),=[(h,r)for h,r in records.items()if r[1]==str(pid)and len(r[3].splitlines())>=i and r[3].splitlines()[i-1].startswith(x,j-1)]
        l=b.splitlines()[i-1]
        m=''
        if k in chunks:
            c,=[c for c in chunks[k]if c['来源'].endswith('#pid'+pid)]
            m=int(c['起行'])+i-1
            t=orig[k].decode().splitlines()[m-1]
            clean=lambda q:re.sub(r'[^\w*]','',q)
            assert clean(l)==clean(t),(k,m)
        markers.append(dict(编号=k,发文号=pid,日期=dt,原分件行=i,首位=j,定位词=x,选本行=m,判据=why,原件SHA256=sig,行SHA256=sha(l),来源=url))
    for row in [
      (532185993,9,115,'从基层干起','前文已经点题'),
      (532185994,7,14,'96学社','按成立日期提议'),(532185994,7,222,'93学社','同段改写数字'),
      (532185994,11,10,'69学社','张家玉提议倒序'),(532185994,15,62,'六九学社','张家玉解释'),
      (532185994,23,137,'93学社','同段查账'),(532185994,23,165,'69学社','同段民间组织'),(532185994,23,212,'93学社','同段对举芳草地'),
      (532185997,1,132,'**','紧随广州市'),(532185997,1,157,'**','同一行紧随市'),
      (532185998,11,18,'**','与农场、工厂等按单位并列'),(532185998,13,163,'**','接公务员'),(532185998,13,224,'官吏','同段可见'),
      (532185998,15,16,'基层公务员','紧接官吏身份区分'),(532185998,15,28,'疍吏','官吏对举'),(532185998,15,33,'官员','与前词对比'),
      (532185998,15,73,'疍吏','后接同位解释'),(532185998,15,78,'基层公务员','明确基层身份'),(532185998,15,93,'从基层干起','反述明国情形'),
      (532185998,15,151,'疍吏','与师爷并列'),(532185998,15,196,'**','问责对象需复核'),(532185998,17,24,'从基层干起','正述澳宋规矩'),
      (532185998,19,84,'部门','各机构按需发布岗位'),(532185999,1,11,'国家公务员','考试全名明写'),(532185999,7,51,'行政','指行政工作'),
      (532185999,13,5,'**','公务文书及效率'),(532186001,7,288,'93学社','为彭孟阳入社婚事出主意'),(532186002,7,10,'69学社','彭孟阳向张乔转述同一入社条件'),
      (532211939,1,200,'胥吏','异作明写，与疍吏读音不同'),(532213497,9,156,'不知廉耻','舞者引起的道德指责'),
      (532213762,7,126,'**','衣裙修饰语'),(532213762,9,105,'不知廉耻','同一人再次喊出'),
      (532231137,101,12,'厚颜**','别作亦遮，不作无耻明文'),
    ]:mark(*row)
    for i,j,x,why in [(532209570,33,'临高**','社会工作'),(532209570,47,'各国**','军队开放岗位'),(532222356,9,'明朝**','记载来航'),(532222473,13,'明朝当局','当局亦可明写'),(532224402,3,'明朝**','限制行动'),(532225726,39,'县**','县一级关系')]:
        t,=[r[3]for r in records.values()if r[1]==str(i)and x in r[3]]
        mark(i,j,t.splitlines()[j-1].index(x)+1,x,why+'，异作不作明字对照')
    u=orig['S0600'].decode().splitlines()
    assert u[102].count('疍吏')==3 and u[102].count('官员')==4
    assert u[330].count('96学社')==5 and '69学社'in u[312]
    assert '彭' in u[142]and '93学社'in u[142] and '69学社'in u[158]and '彭孟阳'in u[160]
    a=get(north,N,'content/beichao/795433.md').decode().splitlines()
    assert a[195].startswith('> ')and a[125].startswith(a[195][2:].split(' ...')[0])
    assert any(r['署名']=='duyiqun0203'for r in tab('cloud/bylines-195'))
    for i,key,who,why in [(80,'duyiqun0203','duyiqun0203','账号与发言时间'),(84,'公务员考试','duyiqun0203','论如何选人'),(118,'平一指','平一指','回复人'),(126,'选胥吏','平一指','科举和公务员考试的区分'),(192,'duyiqun0203','duyiqun0203','接话账号'),(194,'平一指','引用题头','被引者'),(196,'选胥吏','引用平一指','引用文本，不归到回复者'),(200,'从基层干起','duyiqun0203','本人答语，与S0600三处同词')]:
        l=a[i-1];j=l.index(key)
        examples.append(dict(主题=795433,行=i,首位=j+1,署名或性质=who,定位词=key,用途=why,原行SHA256=sha(l),来源=f'https://github.com/lzjluzijie/beichao/blob/{N}/content/beichao/795433.md#L{i}'))
    for k,i,positions,x,y,why in [('S0600',103,[28,73,151],'疍吏','胥吏','三处合试，读作xū lì；据官与吏、基层公务员和师爷三组关系，未获同句异本'),('S0183',43,[126],'**','无耻','仅备校，前后两处不知廉耻，衣裙形容词仍有其他可能')]:
        lines=orig[k].decode().splitlines(True);old=lines[i-1];l=old
        for j in positions:
            assert l.startswith(x,j-1)
            l=l[:j-1]+y+l[j-1+len(x):]
        lines[i-1]=l;test=sha(''.join(lines))
        for j in positions:
            assert lines[i-1].startswith(y,j-1)
            lines[i-1]=lines[i-1][:j-1]+x+lines[i-1][j-1+len(y):]
        assert ''.join(lines).encode()==orig[k]
        trials.append(dict(编号=k,行=i,首位='、'.join(map(str,positions)),原形=x,备校=y,界限=why,原行SHA256=sha(old.rstrip('\n')),备校行SHA256=sha(l.rstrip('\n')),试读全稿SHA256=test,回退全稿SHA256=sha(orig[k])))
    return {'clerks-positions-435.csv':markers,'clerks-discussion-435.csv':examples,'clerks-usage-435.csv':sets,'clerks-readings-435.csv':trials}
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    for name in ('public','private','beichao'):ap.add_argument(name,type=Path)
    args=ap.parse_args()
    for f,rs in build(args.public,args.private,args.beichao).items():
        assert read((ROOT/f).read_bytes())==[{k:str(v)for k,v in r.items()}for r in rs],f
        print(f,len(rs))
