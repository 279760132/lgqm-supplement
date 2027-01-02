"""S0102 第327批。复验原件、同站用例、分章及可逆校读。"""
import argparse,csv,io,hashlib,re,subprocess,unicodedata
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
PUB='3fe07db0ab60505f2a192bbfde6ac65e883f3bdf'
OLD='d0d7fe3176529ccd0d4cf2ce7a52736c5d0e3738fbdc047fdb8f1fd93cf89389'
NEW='5fb949c97bc908475873c54af1c35bb4afaf02fc27768f03c50c42cd5fa12880'
HOME=Path(__file__).resolve().parent
KEY='S0102'
def sha(b):return hashlib.sha256(b if isinstance(b,bytes)else b.encode()).hexdigest()
def read(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def compare(rs,expected):assert rs==[{k:str(v)for k,v in r.items()}for r in expected]
def norm(t):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',t).lower())
def build(p,v):
    def get(name):return subprocess.check_output(['git','-C',str(p),'show',PUB+':'+name])
    def tab(f):return read(get(f+'.csv'))
    def select(f):return [r for r in tab(f) if r['编号']==KEY]
    jobs={r['编号']:r for r in tab('production/list')}
    cat={r['编号']:r for r in tab('sources/cloud/catalog')}
    assert jobs[KEY]['可开始制作']=='待核' and jobs[KEY]['版本指纹']==OLD[:12]
    assert all(jobs[KEY][x]=='未见'for x in ['已生成音频','已制成视频','已上传B站'])
    assert jobs[KEY]['成品依据']=='项目清单未命中' and not jobs[KEY]['制作范围'] and not jobs[KEY]['BV']
    assert cat[KEY]['存本SHA256']==OLD and cat[KEY]['分类']=='B'
    assert {k for k,r in cat.items() if r['署名']=='chn79'}=={KEY,'S0106'}
    assert 'thread-21532-' in cat['S0106']['来源'] and cat['S0106']['分类']=='E'
    records=select('sources/collection-6-parts');oldrefs=select('sources/cloud/chapters-109')
    assert len(records)==30 and len(oldrefs)==28
    d=v/'cloud/109'/KEY
    old=(d/'02 整理正文.txt').read_bytes()
    assert sha(old)==OLD and old.count(b'*')==2
    lines=old.decode().splitlines();assert len(lines)==6013
    assert lines[502][6:8]=='**' and lines[-1]=='（全文完）'
    new=old.replace(b'**','人祸'.encode())
    assert sha(new)==NEW and len(''.join(new.decode().split()))==212010
    current=new.decode().splitlines()
    assert current[502][6:8]=='人祸'
    recover=current.copy();recover[502]=current[502][:6]+'**'+current[502][8:]
    assert ('\n'.join(recover)+'\n').encode()==old
    for a,b in ['“”','‘’','（）','《》']:
        assert new.decode().count(a)==new.decode().count(b)
    evidence=[];chapters=[];parts=[];base=[];raw=[];body=[];toc=[];refs=[]
    def point(r,b,iKey,word,why,whole=''):
        linesrc=b.decode().splitlines();s=linesrc[iKey-1]
        assert s.count(word)==1,(iKey,word)
        evidence.append(dict(编号=r['编号'],发文号=r['发文号'],楼层=r['楼层'],原分件行=iKey,首位=s.index(word)+1,选本行=whole,定位词=word,证据范围=why,原分件SHA256=sha(b),原行SHA256=sha(s),来源=r['阅读地址']))
    for j,r in enumerate(records,1):
        t=r['分区'];assert r['署名']=='chn79' and 'thread-21535-' in r['阅读地址']
        sub='分件' if j<=28 else '附录'
        original,=(v/'library').glob(f'*/分书/{KEY} */{sub}/{int(r["顺序"]):03} *.txt')
        b=original.read_bytes()
        assert sha(b)==r['分件 SHA-256']
        if j>28:
            assert b==(d/'附录'/f'{j-28:03}.txt').read_bytes()
            assert r['楼层']==('22' if j==29 else '99')
            point(r,b,1,'AI扩写' if j==29 else '分了两楼','作者提供详纲、AI扩写后修改' if j==29 else '第七日分楼说明')
            continue
        ref=oldrefs[j-1]
        assert int(ref['顺序'])==j and ref['来源']==r['阅读地址']
        src=(d/'分章'/f'{j:03}.txt').read_bytes()
        assert sha(src)==ref['SHA256']
        assert src.replace(b'\n',b'')==b.replace(b'\n',b'')
        assert len(src)-len(b)=={15:12,24:2}.get(j,0)
        base.append(src);raw.append(b)
        first=int(ref['起行']);last=int(ref['止行'])+(j<28)
        chunk=src.replace(b'**','人祸'.encode())+(b'\n'if j<28 else b'')
        assert chunk==('\n'.join(current[first-1:last])+'\n').encode()
        parts.append(chunk)
        chapters.append(dict(ref,止行=last,SHA256=sha(chunk)))
        toc.append(dict(编号=KEY,顺序=j,发文号=r['发文号'],楼层=r['楼层'],题名=ref['分件名'],原件SHA256=sha(b),校读前分件SHA256=sha(src),本次分件SHA256=sha(chunk),来源=r['阅读地址']))
    assert b'\n'.join(base)==old and b''.join(parts)==new
    assert b'\n'.join(raw)==(v/'cloud/011'/KEY/'00 存本.txt').read_bytes()
    assert len(set(r['发文号'] for r in records))==30
    assert records[-3]['楼层']=='114'
    for j,i,w,why in [
        (2,215,'才致天罚','冷凝云转述天罚之说'),
        (2,215,'满朝文武，离心离德','同一处转向群臣和人心'),
        (2,217,'欺瞒和怠政','具体解释人为后果'),
        (4,501,'此非陛下之过','王承恩否认应由崇祯自责'),
        (4,503,'是天灾？是**？是百官误我？','一对双音名词后追问群臣责任，按语境推校'),
        (4,503,'还是……朕','末一问转向自身德行'),
        (4,505,'贪腐无能','王承恩归因人事，未复述原问缺词'),
        (4,507,'勤俭爱民','崇祯重复对方评语'),
        (21,4177,'是庆幸？是后怕？','两组双音词，续以长问及还是'),
        (27,5527,'是幽禁？是圈养？','王承恩另一段连问后接还是'),
        (26,5145,'第十五章','第八日'),
        (27,5487,'第十五章','余波与渡口，原重号不改'),
        (28,6013,'（全文完）','114楼收束')]:
        pos=i-int(oldrefs[j-1]['起行'])+1
        assert raw[j-1].decode().splitlines()[pos-1]==lines[i-1]
        point(records[j-1],raw[j-1],pos,w,why,i)
    for idx,seq in [(23,'一二三四'),(24,'五六七')]:
        assert ''.join(re.findall(r'^([一二三四五六七])、',base[idx].decode(),re.M))==seq
    assert lines[1858]==lines[2010] and lines[1860]!=lines[2012]
    alt,=[r for r in tab('sources/collection-13-parts') if r['编号']=='S0100' and r['发文号或旧稿定位']=='532643692']
    alt.update(发文号=alt['发文号或旧稿定位'],楼层=alt['楼层或旧稿行'])
    f,=(v/'library').glob('*/分书/S0100 */分件/006 *.txt');other=f.read_bytes()
    assert sha(other)==alt['分件 SHA-256']
    point(alt,other,35,'天灾人祸','异署《禅让大典》论崇祯个人责任，明写合词')
    point(alt,other,37,'从天灾引向了“人祸”','同楼拆开讨论政治制度，不能作本篇原字')
    slots=norm(new.decode())
    evidence_other=norm(other.decode())
    assert not any(evidence_other[j:j+25] in slots for j in range(len(evidence_other)-24))
    terms=[KEY,'崇祯·1644','崇祯1644','chn79','暗流与心锁','南渡与回响','八日倒计时','余波与渡口','紫禁城外的皇帝','朱由检在临高','thread-21535-',OLD[:12],NEW[:12]]
    terms+=[r['分件名']for r in chapters]+[sha(b)[:12]for b in parts+base]+[r['发文号']for r in records]
    for f in (v/'records/audio').glob('*'):
        if f.suffix in ('.csv','.json'):
            txt=f.read_text(encoding='utf-8-sig')
            assert not [w for w in terms if w in txt],f.name
            refs.append(f.name)
    assert len(refs)==7
    edits=[dict(编号=KEY,行=503,首位=7,末位=8,原形='**',编辑推校='人祸',等级='同篇对举及上下文推校，未获作者未遮同句',原行SHA256=sha(lines[502]),校行SHA256=sha(current[502]),原稿SHA256=OLD,选本SHA256=NEW)]
    return {'chongzhen-327.csv':edits,'dialogue-327.csv':evidence,'pieces-327.csv':toc},chapters,parts,new
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    for key in ['public','private']:ap.add_argument(key,type=Path)
    ap.add_argument('--draft',type=Path,help='可选，指定S0102选本目录')
    a=ap.parse_args();tables,chapters,parts,body=build(a.public,a.private)
    for name,rs in tables.items():compare(read((HOME/name).read_bytes()),rs)
    if a.draft:
        full=a.draft/'02 整理正文.txt';folder=a.draft/'分章'
        compare(read((a.draft/'目录.csv').read_bytes()),chapters)
    else:
        d=a.public/'sources/cloud/text'/KEY;full=d/'manuscript.txt';folder=d/'chapters'
        compare([r for r in read((HOME/'chapters-327.csv').read_bytes())if r['编号']==KEY],chapters)
    assert full.read_bytes()==body and [f.read_bytes()for f in sorted(folder.glob('*.txt'))]==parts
    print(KEY,'两份作者说明、28件与公开选本复核完成，反向复原109稿，212010个非空白字符',sha(body))
