"""S0739 第三部的可逆校读。只读，需本地副本。"""
import argparse,csv,io,gzip,hashlib,json,re,subprocess,html
from pathlib import Path
if not __debug__:raise SystemExit('请打开断言')
HOME=Path(__file__).resolve().parent
PUB='6c222346bbfd4fc16980a89c33524f1a64e81b2f'
NORTH='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
KEY='S0739'
OLD='e072a512edcc86713aa6bfe3c68c01f8459d4377e5e98761828a5d8607295b55'
def sha(b):return hashlib.sha256(b if isinstance(b,bytes) else b.encode()).hexdigest()
def size(t):return len(''.join(t.split()))
def get(repo,ref,name):return subprocess.check_output(['git','-C',str(repo),'show',ref+':'+name])
def read(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def url(t,i):return f'https://github.com/lzjluzijie/beichao/blob/{NORTH}/content/beichao/{t}.md#L{i}'
# 各行按 Git 原版 Markdown 定位，反斜线仍计字符。PID 来自同帖历史原始导出。
PROOF=[
 (739873,92,0,'项目”也已上马','卷内先用项目上马'),
 (739873,112,11264539,'如**了电炉项目','同段另有如今，推校跨词处'),
 (739873,124,11264595,'头上戴的金冠','上句明指明帝'),
 (739873,124,11264595,'妄议**！','应答对象与皇帝相合'),
 (739873,136,11264654,'食堂食堂大妈','旧本原有误叠'),
 (739873,142,11264721,'澳宋XX年','贺词落款照原字母'),
 (767321,1050,12415503,'上马了埋弧电炉','同署番外回述同一项工程，非此句异本'),
 (785748,14,12689184,'**海市龙华镇','地名中的双星跨越时间词与上海的首字'),
 (785748,32,12689357,'今 上也是被和谐的词？','同帖读者拆字发问，非站方词表'),
 (785748,44,12689540,'今 上也是被和谐的词？','后帖引用，不另算独立证词'),
 (729276,5502,11558435,'如**杆子缴税','异作相同跨词现象，仅旁证'),
 (535167,150,5302802,'上了搪瓷项目','同站另例，上了某项目的搭配'),
 (618255,2656,0,'妄议朝政','异作明写，仅作反查'),
 (737938,662,0,'妄议国政','异作明写，仅作反查'),
 (720584,454,0,'妄议朝廷','异作明写，仅作反查'),
 (688434,2606,0,'妄议国事','异作明写，仅作反查')]
def source(n):
    texts={k:['']+get(n,NORTH,f'content/beichao/{k}.md').decode().splitlines()for k,*_ in PROOF}
    rows=[]
    for k,i,pid,word,desc in PROOF:
        s=texts[k][i]
        needle=word.replace('*',r'\*')
        assert s.count(needle)==1,(k,i,word)
        rows.append(dict(编号=KEY,北朝帖号=k,发文号=pid or '',源行=i,首位=s.index(needle)+1,定位词=word,
                         用途=desc,原行SHA256=sha(s),固定来源=url(k,i)))
    assert texts[767321][1048].startswith('晚到的约瑟 ')
    assert texts[785748][30].startswith('北境一书生 ') and texts[785748][44].startswith('> 北境一书生')
    return rows,[x.replace(r'\*','*')for x in texts[739873]]

def raw_check(path):
    assert sha(path.read_bytes())=='8014a9db5fc09b3957b2b0f187effd97bb3b636eb69b5d9b69a5be8d2c758d01'
    need={(tid,pid,word)for tid,i,pid,word,_ in PROOF if pid}
    found=set();cnt=[0,0,0]
    with gzip.open(path,'rt',encoding='utf-8')as stream:
        for line in stream:
            if not line.strip():continue
            q=json.loads(line);tid=int(q['tid'])
            for p in q['posts']:
                c=html.unescape(re.sub('<[^>]+>','',p.get('content')or''))
                for j,w in enumerate(['今上','今 上','如今有了']):cnt[j]+=c.count(w)
                for k,pid,w in need:
                    if tid==k and int(p['pid'])==pid and w in c:found.add((k,pid,w))
    assert need==found,need-found
    assert cnt==[0,2,7],cnt
    print('原始帖内位置和字面复核',cnt)

def build(p,v,n):
    def old(name):return read(get(p,PUB,name))
    jobs={r['编号']:r for r in old('production/list.csv')}
    assert jobs[KEY]['版本指纹']==OLD[:12] and jobs[KEY]['已生成音频']=='未见'
    assert all(r['已生成音频']=='未见' for r in jobs.values() if '神灯计划' in r['作品'])
    chapters=[r for r in old('sources/cloud/chapters-005.csv')if r['编号']==KEY]
    assert len(chapters)==12
    root=v/'cloud/005'/KEY
    oldbody=(root/'02 整理正文.txt').read_bytes()
    parts=[(root/'分章'/f'{i:03}.txt').read_bytes()for i in range(1,13)]
    assert sha(oldbody)==OLD and oldbody==b'\n'.join(parts)
    assert all(sha(b)==r['SHA256']for b,r in zip(parts,chapters))
    a=['']+oldbody.decode().splitlines(keepends=True)
    assert len(a)==768
    prior=(v/'cloud/143/lamp-143.json').read_bytes()
    assert sha(prior)=='04636b0f44c3f73bcc3ac949c0d913d1cc137a3467ab1a4587fcb185b364bdfe'
    meta=json.loads(prior)
    assert '许愿神灯（完）' in meta['题链'][2][0] and '739873' in meta['题链'][2][1]
    for w,i in [('557',139),('631',269),('920',767)]:
        assert sha(a[i].rstrip('\n'))==meta['核对段'][w]
    evidence,orig=source(n)
    for i,j in [(61,92),(139,112),(267,124),(269,124),(431,136),(511,142)]:
        assert a[i].rstrip('\n') in orig[j]
    assert '如今事情都发生了' in a[139] and '如今这么' in a[141]
    assert '篡明伪帝' in a[267] and '僭越大罪' in a[273]
    assert '食堂' in a[429] and '元老食堂' in a[431]
    assert '澳宋XX年' in a[511]
    assert [i for i,line in enumerate(a) if line.count('“')!=line.count('”')]==[127,131]
    edits=[];b=a[:]
    for i,col,prev,new,why,j in [
        (139,2,'**','今上','编辑推校，跨词读如今／上了电炉项目',112),
        (269,3,'**','今上','编辑推校，指称当今皇帝',124),
        (431,6,'食堂食堂','食堂','编辑校叠，同一职称前不重复场所名',136)]:
        pos=col-1
        assert a[i][pos:pos+len(prev)]==prev
        b[i]=a[i][:pos]+new+a[i][pos+len(prev):]
        assert b[i][:pos]+prev+b[i][pos+len(new):]==a[i]
        edits.append(dict(编号=KEY,存本行=i,首位=col,旧字=prev,校读=new,依据=why,原行SHA256=sha(a[i].rstrip('\n')),
                          校后行SHA256=sha(b[i].rstrip('\n')),原发=url(739873,j)))
    assert [(i,t.count('*'))for i,t in enumerate(b)if '*' in t]==[(207,1),(229,2),(361,2),(455,1)]
    full=''.join(b)
    assert full.count('“')==full.count('”')==232 and size(full)==39125
    out=[];files=[]
    for idx,r in enumerate(chapters,1):
        start=int(r['存本起行']);end=int(r['存本止行'])
        chunk=''.join(b[start:end+1]) + ('\n' if idx<12 else '')
        files.append(chunk.encode())
        out.append(dict(编号=KEY,顺序=idx,分件名=r['题目'],起行=start,止行=end,非空白字符=size(chunk),SHA256=sha(chunk),来源=r['来源']))
    assert b''.join(files)==full.encode()
    terms=['神灯计划','许愿神灯','739873',KEY,OLD[:12],sha(full)[:12],'晚到的约瑟']+[x['分件名'] for x in out]+[x['SHA256'][:12]for x in out]
    for f in (v/'records/audio').glob('*'):
        if f.suffix in ('.csv','.json'):
            txt=f.read_text(encoding='utf-8-sig')
            assert not [w for w in terms if w in txt],(f.name,[w for w in terms if w in txt])
    return {'lamp-314.csv':edits,'evidence-314.csv':evidence},out,files,full.encode()

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('public',type=Path);p.add_argument('private',type=Path);p.add_argument('north',type=Path)
    p.add_argument('--draft',type=Path,help='可选，校验指定的 S0739 选本暂存目录')
    p.add_argument('--threads',type=Path,help='可选，核对北朝原始发文号及全备份词形计数')
    a=p.parse_args()
    if a.threads:raw_check(a.threads)
    tables,rows,parts,body=build(a.public,a.private,a.north)
    for name,rs in tables.items():
        assert read((HOME/name).read_bytes())==[{k:str(x)for k,x in r.items()}for r in rs],name
    if a.draft:
        d=a.draft;full=d/'02 整理正文.txt';chapters=d/'分章'
        assert read((d/'目录.csv').read_bytes())==[{k:str(x)for k,x in r.items()}for r in rows]
    else:
        d=a.public/'sources/cloud/text'/KEY;full=d/'manuscript.txt';chapters=d/'chapters'
    assert sha(body)=='e47b82c81975e82ee8ae8c9e86ff5e92531d458b710e406492bf595f112b01f5'
    assert full.read_bytes()==body
    assert [f.read_bytes()for f in sorted(chapters.glob('*.txt'))]==parts
    print(KEY,'三处校读可逆，十二章连续一致，非空白字符',size(body.decode()),'SHA256',sha(body))
