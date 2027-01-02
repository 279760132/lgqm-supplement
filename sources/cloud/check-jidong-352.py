"""第352批 S0308 全稿、异作用例与备校。只读两库。"""
from pathlib import Path
import csv,hashlib,io,re,sys,subprocess
if not __debug__:raise SystemExit('请启用断言')
PUB='6f2efbfb394b4ef342da2371ef96d7898800ce6f'
KEY='S0308'
HOME=Path(__file__).resolve().parent
def read(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def sha(b):return hashlib.sha256(b if isinstance(b,bytes)else b.encode()).hexdigest()
def build(p,v):
    def tab(name):return read(subprocess.check_output(['git','-C',str(p),'show',PUB+':'+name+'.csv']))
    jobs={r['编号']:r for r in tab('production/list')}
    cat={r['编号']:r for r in tab('sources/cloud/catalog')}
    j=jobs[KEY]
    assert j['可开始制作']=='待核' and cat[KEY]['分类']=='B'
    assert all(j[c]=='未见' for c in ('已生成音频','已制成视频','已上传B站'))
    assert [k for k,r in jobs.items() if '冀东'in r['作品']or '崇祯十一年春'in r['作品']]==[KEY]
    files=[f for f in (v/'records/audio').glob('*')if f.suffix in ('.csv','.json')]
    assert len(files)==7
    for f in files:
        t=f.read_text(encoding='utf-8-sig').lower()
        assert not any(w.lower()in t for w in [KEY,'冀东','周言俊','周言克','侯君昭','某一天','LWE001',j['版本指纹'],'532216811'])
    d=v/'cloud/015'/KEY
    rs=[r for r in tab('sources/continued-parts')if r['编号']==KEY]
    assert len(rs)==8 and [r['发文号']for r in rs[:3]]==['532216810','532216811','532216813']
    parts=[];raw=[]
    for i,r in enumerate(rs):
        kind='分件'if i<3 else '附录'
        k=int(r['顺序'])
        old,=(v/'library').glob(f'*/分书/{KEY} */{kind}/{k:03} *.txt')
        b=old.read_bytes();assert sha(b)==r['整理后 SHA256']
        new=(d/('分章'if i<3 else '附录')/f'{k:03}.txt').read_bytes()
        assert new==b+(b'\n'if i<2 else b'')
        if i<3:parts.append(new);raw.append(b)
        else:assert b'**'not in b
    b=b''.join(parts)
    assert b==(d/'00 存本.txt').read_bytes()==(d/'02 整理正文.txt').read_bytes()
    assert sha(b)==cat[KEY]['存本SHA256'] and sha(b)[:12]==j['版本指纹']
    s=b.decode().splitlines()
    assert len(s)==257 and s[42][166:168]=='**'and b.count(b'*')==2
    ev=[];tries=[];witness=[]
    def pt(k,b,i,term,why,url=None):
        l=b.decode().splitlines()[i-1];assert term in l,(k,i,term)
        ev.append(dict(编号=k,署名=cat[k]['署名'],选本行=i,首位=l.index(term)+1,定位词=term,证据和界限=why,原行SHA256=sha(l),选本SHA256=sha(b),来源=url or cat[k]['来源']))
    for i,term,why in [(43,'公人的名头','为周言俊谋得身份'),(43,'安**县衙充作耳目','安与县衙间两星，目的是获取消息'),
        (45,'送自家子弟进官府干活','县令眼中的周家举动'),(93,'老三的官面身份','用于出行办事'),(93,'跟衙门请假','已在衙门任职'),
        (219,'老三在衙门干活','说明熟悉文书表格'),(257,'（完）','末件收束')]:
        ix=1 if i<=76 else 2
        assert s[i-1]==raw[ix].decode().splitlines()[i-(19 if ix==1 else 77)]
        pt(KEY,b,i,term,why,rs[ix]['原帖位置'])
    for word,why in [('插在','与耳目目的相合，同署另作见安插的奸细'),('排在','同署另见安排在，能表达职务安排'),('置在','同样可表示安置人物，无本句明证')]:
        tmp=s[42][:166]+word+s[42][168:]
        assert tmp[:166]+'**'+tmp[168:]==s[42]
        tries.append(dict(编号=KEY,发文号=rs[1]['发文号'],原件行=25,选本行=43,首位=167,末位=168,原形='**',备校词=word,依据及限度=why,原行SHA256=sha(s[42]),单处试读行SHA256=sha(tmp),处理='仅备校，原字未核'))
    active=[k for k,r in cat.items() if r['分类']=='A']
    assert len(active)==969
    targets=''.join(f'{PUB}:sources/cloud/text/{k}/manuscript.txt\n'for k in active).encode()
    stream=io.BytesIO(subprocess.check_output(['git','-C',str(p),'cat-file','--batch'],input=targets))
    data={KEY:b}
    for k in active:
        h,typ,size=stream.readline().split()
        t=stream.read(int(size))
        assert typ==b'blob'and stream.read(1)==b'\n' and sha(t)==cat[k]['存本SHA256'],k
        data[k]=t
    assert not stream.read(1)
    for k,loc in [('N0011','040/N0011/00 存本.txt'),('S0049','013/S0049/02 整理正文.txt'),('S0635','016/S0635/00 存本.txt')]:
        data[k]=(v/'cloud'/loc).read_bytes()
        assert sha(data[k])==cat[k]['存本SHA256']
    own=[k for k,r in cat.items() if r['署名'].upper()=='LWE001']
    assert set(own)=={'S0308','2274','S0427','N0011'}
    for k in own:
        t=data[k].decode()
        witness.append(dict(编号=k,题名=cat[k]['作品'],署名=cat[k]['署名'],选本SHA256=sha(data[k]),双星=t.count('**'),安插=t.count('安插'),安排在=t.count('安排在'),安置在=t.count('安置在'),来源=cat[k]['来源']))
    assert sum(r['双星']for r in witness)==1
    for i,term,why in [(935,'插在','实物位置，非任职'),(981,'安排在','同署写过夜场所'),(1339,'安插的奸细','同署写刺探用途')]:
        pt('2274',data['2274'],i,term,why)
    for k,i,term,reason,pid,url in [
      ('S0049',575,'安插在北京的眼线','明文有插在','532646368','21803-1'),
      ('S0049',1503,'安排在上半夜','同稿也明写排在，用于时间','532646637','21803-2'),
      ('S0635',35,'安排在了','同年11月4日第三更，分派船只','532222722','3369-1')]:
        pt(k,data[k],i,term,reason,f'https://lgqmonline.top/thread-{url}-1.html#pid{pid}')
    pattern=re.compile(r'安([插排置顿放留])在[^。？！；…“”\n]{0,24}?(耳目|眼线|奸细|内应|细作|暗探|卧底|间谍|密探|线人|探子|暗桩)')
    hits=[]
    for k in active:
        for i,l in enumerate(data[k].decode().splitlines(),1):
            for m in pattern.finditer(l):
                hits.append((k,i,m[1],m[2]))
                pt(k,data[k],i,'安'+m[1]+'在','异作同段搭配'+m[2]+'，未复述本句')
    assert sorted(hits)==[('2038',47,'插','细作'),('2455',469,'插','眼线'),('S0102',3329,'插','眼线')],hits
    return {'jidong-352.csv':ev,'readings-352.csv':tries,'lwe-352.csv':witness}
if __name__=='__main__':
    if len(sys.argv)!=3:raise SystemExit('用法：python3 check-jidong-352.py 公库 私存')
    for name,rows in build(*map(Path,sys.argv[1:])).items():
        assert read((HOME/name).read_bytes())==[{k:str(v)for k,v in r.items()}for r in rows],name
        print(name,len(rows))
    print('S0308 原三件、五附记、七份成品记录、同署四件、公开969件已核，未改稿')
