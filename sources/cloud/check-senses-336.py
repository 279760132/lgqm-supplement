"""第336批 S0635。离线核原分件、异作词例、逐项试校与回退。"""
import csv,io,re,hashlib,subprocess,sys
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
HOME=Path(__file__).resolve().parent
PUB='53b8ca0312e59a7411af8abe3c49c9ba65a8d54f'
KEY='S0635'
def sha(b):return hashlib.sha256(b if isinstance(b,bytes)else b.encode()).hexdigest()
def read(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def build(p,v):
    def tab(f):
        return read(subprocess.check_output(['git','-C',str(p),'show',PUB+':'+f+'.csv']))
    jobs={r['编号']:r for r in tab('production/list')}
    cat={r['编号']:r for r in tab('sources/cloud/catalog')}
    d=v/'cloud/016'/KEY
    old=(d/'00 存本.txt').read_bytes()
    assert old==(d/'02 整理正文.txt').read_bytes()
    assert sha(old)==cat[KEY]['存本SHA256'] and sha(old)[:12]==jobs[KEY]['版本指纹']
    assert cat[KEY]['分类']=='B' and jobs[KEY]['可开始制作']=='待核'
    assert all(jobs[KEY][x]=='未见'for x in ['已生成音频','已制成视频','已上传B站'])
    ls=old.decode().splitlines();assert len(ls)==205 and ls[-1]=='完'
    assert len(''.join(old.decode().split()))==13977
    refs=[r for r in tab('sources/cloud/chapters-016')if r['编号']==KEY]
    parts=[r for r in tab('sources/collection-12-parts')if r['编号']==KEY]
    assert len(refs)==10 and len(parts)==12
    assert [r['楼层或旧稿行']for r in parts[9:]]==['66','64','73']
    chunks=[]
    for i,r in enumerate(parts):
        n=r['顺序'].zfill(3)
        b=(d/('分章'if i<10 else '附录')/(n+'.txt')).read_bytes()
        if i<10:
            assert sha(b)==refs[i]['SHA256']
            chunks.append(b)
            if i<9:b=b[:-1]
        assert sha(b)==r['分件 SHA-256']
    assert b''.join(chunks)==old
    assert all(x in (d/'附录'/n).read_text()for n,x in [('001.txt','表弟'),('002.txt','暂时没有写出来')])
    assert '表弟' not in old.decode()
    assert ls[62][24:29]=='XXXXX' and ls[62][34:38]=='XXXX'
    assert old.decode().count('林拓海')==58 and old.decode().count('林托海')==5
    assert [i for i,l in enumerate(ls,1)if '**' in l]==[43,145,157]
    evidence=[];edits=[]
    def add(k,pid,who,b,i,term,why,url,offset=0):
        t=b.decode('utf-8-sig').splitlines()[i-1]
        col=t.index(term,offset)+1
        evidence.append(dict(编号=k,署名=who,发文号=pid,分件行=i,首位=col,定位词=term,证据范围=why,分件SHA256=sha(b),行SHA256=sha(t),来源=url))
    def my(i,w,note):
        j,=[j for j,r in enumerate(refs)if int(r['起行'])<=i<=int(r['止行'])]
        r=parts[j];b=chunks[j][:-1]if j<9 else chunks[j]
        add(KEY,r['分件署名'],r['发文号或旧稿定位'],b,i-int(refs[j]['起行'])+1,w,note,refs[j]['来源'])
    for i,w,note in [
        (43,'达到了**','炮弹出膛与争吵程度相连'),(59,'争吵和咒骂','从船长一侧重述争吵，未写程度词'),
        (63,'XXXXX','距离代号照录'),(63,'XXXX。','速度代号照录'),(103,'吹拂','本篇海风另用吹拂，明写'),
        (137,'发抖','落水后已出现寒冷反应'),(145,'格外的冷','先写冷'),(145,'围观','转写被看'),
        (145,'**辣的','末字留辣'),(145,'害羞','下文点明情绪'),(157,'**着丽萨的体感','海风及人的体感'),(157,'哆嗦','接清醒'),
        (7,'林拓海','同段另见林托海'),(65,'林拓海','同段另见林托海'),(79,'林舰长','81行答话所指'),
        (89,'林拓海','91行大副所属舰'),(105,'林拓海','115行舰长回应救人议论'),(125,'林拓海','仍在舰桥现场'),
        (205,'完','第66楼结尾')]:my(i,w,note)
    for k,col,pid,pre,i,w,note in [
        ('S0443',12,532185387,'2ba21ba9efe',1,'顶峰','同署同期另一作，顶峰明写'),
        ('S0650',13,532186997,'7eb40e9ae9e',73,'刺-激','同站当年拆写第一处，未证存在过滤规则'),
        ('S0650',13,532186997,'7eb40e9ae9e',73,'刺-激','同段第二处，不另计独立来源'),
        ('S0650',13,532187002,'6c26e53f9c4',75,'拔出','反查同作者明字'),
        ('S0650',13,532187002,'6c26e53f9c4',93,'拔-出-来','同一件也用连字符，拆字不等于遮字'),
        ('S0183',12,532213762,'57fcba4c159',1,'感官的**','同署另一作，原形不解字'),
        ('S0183',12,532215072,'a4bac016180',1,'痛觉**到','同署另一作主结局，双星未解'),
        ('S0183',12,532215072,'a4bac016180',9,'冲击','同一发文明写冲击'),
        ('S0183',12,532217251,'00aabe02648',27,'感官**','同署另一作另结局，非原版同句'),
        ('S0442',0,532230634,'65771c44a3a',7,'大-炮','同署拆写，与S0635明字对照'),
        ('S0563',3,532271811,'ca11057cbb4',3,'冷水刺激下清醒','同站翌年，冷感与清醒用例'),
        ('S0359',10,532402590,'7c3133d2fa8',31,'被人看得火辣辣','同站异署，围观与尴尬搭配'),
        ('S0162',5,532440561,'37a5cccd304',3,'刺激','同署异作有该词，非感官同句'),
        ('S0133',12,532611321,'3952bd22c52',5,'火辣辣的眼神','同署后作修饰眼神')]:
        rows=tab('sources/'+(f'collection-{col}-parts'if col else 'forum-chapters'))
        key='分件 SHA-256' if col else '校读分件 SHA-256'
        r,=[r for r in rows if r['编号']==k and r[key].startswith(pre)]
        assert str(pid) in r['阅读地址']
        f,=[f for f in (v/'library').glob(f'*/分书/{k} */*/*.txt')if sha(f.read_bytes())==r[key]]
        add(k,pid,cat[k]['署名'],f.read_bytes(),i,w,note,r['阅读地址'],10 if '同段第二处' in note else 0)
    my(49,'大炮','同作者本篇明写大炮')
    prior=tab('sources/cloud/evidence-320')
    assert [(r['编号或帖号'],r['定位短语'])for r in prior[:3]]==[('S0358','基建**'),('790612','基建高潮'),('S0358','基建高潮')]
    original,=(v/'library').glob('*/分书/S0358 */对照/原楼整理稿.txt')
    assert sha(original.read_bytes())==prior[0]['原件SHA256']
    for i,orig,word,why in [
        (43,'**','高潮','同站异作明确双星对照，另案非本篇'),
        (145,'**','火辣','同署词例与同站围观语境，仍有热辣等别解'),
        (157,'**','刺激','同署感官语例未得明字，分写词不足定字')]+[(i,'托','拓','林舰长异写，按同一人物试读')for i in (7,65,81,91,115)]:
        l=ls[i-1];start=l.index('林托海')+1 if orig=='托' else l.index(orig)
        t=l[:start]+word+l[start+len(orig):]
        assert t[:start]+orig+t[start+len(word):]==l
        j,=[j for j,r in enumerate(refs)if int(r['起行'])<=i<=int(r['止行'])]
        edits.append(dict(编号=KEY,行=i,首位=start+1,末位=start+len(orig),原形=orig,备校=word,范围=why,原行SHA256=sha(l),试读行SHA256=sha(t),来源=refs[j]['来源']))
    terms=[KEY,'命运的相逢','命运相逢','董亦直','林托海','林拓海','伊斯特维斯','thread-3369-',sha(old)[:12]]
    terms.extend(r['发文号或旧稿定位']for r in parts)
    terms.extend(sha(b)[:12]for b in chunks)
    archive=[f for f in (v/'records/audio').glob('*')if f.suffix in ('.csv','.json')]
    assert len(archive)==7
    for f in archive:
        t=f.read_text(encoding='utf-8-sig');assert not [x for x in terms if x in t],f.name
    return {'senses-336.csv':edits,'evidence-336.csv':evidence}
if __name__=='__main__':
    if len(sys.argv)!=3:raise SystemExit('用法：python3 check-senses-336.py 公库 私库')
    for name,rs in build(*map(Path,sys.argv[1:])).items():
        assert read((HOME/name).read_bytes())==[{k:str(x)for k,x in r.items()}for r in rs]
        print(name,len(rs))
    print('S0635 十件及附注与历史指纹一致，八处备校可逆，原稿未改')
