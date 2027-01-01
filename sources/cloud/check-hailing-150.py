"""核灰机目录980、海陵劳刑营一篇。离线运行，正文与分章限授权存档。"""
from pathlib import Path
from urllib.parse import quote
from difflib import SequenceMatcher
import re,csv,html,hashlib,io,subprocess,json,sys,unicodedata,argparse
if not __debug__:raise SystemExit('请启用断言')
PUB='618aa4274874ee64c7aa3bf63f9449f4777eb02f'
PRIV='e302d051b9212650c4fc9a9bda49aae81599e16c'
NORTH='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
K='S0896';NAME='走进海陵劳刑营';WHO='革命球';PID='5358206680'
URL='https://web.archive.org/web/20190814005926/http://lgqm.huijiwiki.com:80/wiki/'+quote(NAME)
PAGE='ccefb3cb9cbc554c586db341f009c3cac463ad57202eecce41ae9b6f04e08a5f'
HOME=Path(__file__).parent
HH='编号,顺序,分件名,起行,止行,非空白字符,SHA256,来源'
HA='编号,顺序,分件名,非空白字符,SHA256,来源'
INTRO=[436,*range(439,449),620]
HEAD=[('劳刑修正案与访营缘起',459,471),('登岛与入营',476,491),('监舍与膳食',492,511),('工分与生产',515,536),('三人访谈与报道结语',538,547)]
FIX=[
(461,'在是','是','损失与无法补偿之间叠用虚词，取判断句，删除在'),
(468,'恶人而目的','恶人为目的','同句前半以改造犯人为目的，校平行结构'),
(469,'劳改的有期的','劳改是有期的','与470无期的判断句相对，校首个的为是'),
(471,'千万海陵岛','前往海陵岛','478记者乘船前往海陵岛，据下文同一行程校字'),
(479,'为名有，','为名，','以经营农庄为名接后文行动，去衍有'),
(480,'一边身体','一遍身体','检查次数，后半句又检查身体'),
(480,'关到在','关在','隔离区前处所词重复，留在'),
(488,'劳动能力成年','劳动能力的成年','补连接定语与成年男性的助词，属编校'),
(491,'接下里','接下来','吴某同记者分开后转狱警带路，校时间连接词'),
(519,'还能可以','还可以','能和可以重复，保留前文可以用工分的用法'),
(524,'开工作','开工','同句早上六点开工、晚上六点下工平行'),
(532,'最好十个的','最好的十个','对照533最差的五个小组，调助词次序'),
(532,'组 。','组。','去句号前空格'),
(536,'提高了','提高','前有能，按一般作用读，去完成助词'),
(542,'并对记者没有','对记者并没有','并与没有连读，调整副词位置')]
def sha(b):return hashlib.sha256(b if isinstance(b,bytes)else b.encode()).hexdigest()
def size(b):return len(''.join(b.decode().split()))
def nm(s):return ''.join(c for c in unicodedata.normalize('NFKC',s).casefold()if c.isalnum())
def read(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def git(p,h,f):return subprocess.check_output(['git','-C',p,'show',h+':'+f])
def clean(s):return html.unescape(re.sub('<[^>]*>','',s)).strip()
def source(src):
    data=(src/'idx980.tmp').read_bytes()
    assert sha(data)==PAGE and '"wgRevisionId":16812'in data.decode()
    raw=['']+data.decode().splitlines();vals=list(map(clean,raw))
    q=json.loads((src/'idx980.json').read_bytes())['archived_snapshots']['closest']
    assert q['available']and q['status']=='200'and q['url'].replace('http://web.','https://web.')==URL
    assert 'tieba.baidu.com/p/'+PID in raw[444]
    assert not re.search(r'<(?:img|audio|video|canvas|figure)\b|<h[1-5]>',''.join(raw[455:552]),re.I)
    return [[i,sha(raw[i]),vals[i]]for i in sorted(INTRO+list(range(459,548)))if vals[i]]
def pieces(rows):
    t={n:s for n,_,s in rows}
    assert '版权归'in t[436]and NAME in t[436]and t[440].startswith(WHO)
    assert t[445].startswith('完结')and t[446].startswith('2017-10-06')
    assert '未经特别声明'in t[620]and 'CC BY-SA 3.0'in t[620]
    assert '记者花来氏'in t[471]and '前往海陵岛'in t[478]and '劳改营'in t[478]
    assert '三个生产大队'in t[531] and '一顿肉'in t[534]and '没有的两个'in t[535]
    assert '三名劳刑犯'in t[538]and '文某说'in t[543]and '本社'in t[545]
    ns=[[i for i in range(lo,hi+1)if i in t]for _,lo,hi in HEAD]
    assert [len(l)for l in ns]==[12,16,17,22,10]
    assert sorted(INTRO+sum(ns,[]))==list(t)and len(t)==len(rows)
    raw=('\n'.join(t[i]for i in sum(ns,[]))+'\n').encode()
    assert size(raw)==4233
    assert not re.search(r'[*█□�]|歌曲|唱|演奏|歌词|插图|图说|禁止转载|作者授权',raw.decode())
    edits=[];diff=[];u=t.copy()
    for n,old,new,why in FIX:
        assert u[n].count(old)==1
        orig=u[n];pos=orig.index(old);u[n]=orig[:pos]+new+orig[pos+len(old):]
        assert u[n][:pos]+old+u[n][pos+len(new):]==orig
        edits.append([n,orig,u[n],why])
        diff.append([K,n,pos+1,old,new,why,sha(orig),sha(u[n])])
    parts=[('\n\n'.join(u[n]for n in ids)+('\n\n'if i<5 else'\n')).encode()for i,ids in enumerate(ns,1)]
    full=b''.join(parts)
    assert len(set(l for l in full.decode().splitlines()if l))==77
    for a,b in ('“”','《》','（）','‘’'):
        assert all(s.count(a)==s.count(b) for s in full.decode().splitlines())
    aux=('\n'.join(t[i]for i in INTRO)+'\n').encode()
    partslist=[];p=1
    for j,(b,(name,lo,hi))in enumerate(zip(parts,HEAD),1):
        q=p+len(b.splitlines())-1
        partslist.append([K,j,name,p,q,size(b),sha(b),URL]);p=q+1
    annexlist=[[K,1,'权属、题署及页脚',size(aux),sha(aux),URL]]
    return raw,parts,aux,partslist,annexlist,edits,diff
FULL='0f803c456dbca38488330d2805d23895ff9606c57a8c63274503b86d6776f251'
RAW='f3ce017d8969a7d706ccaec7150c81454af2c6daeef7a514c2168a1c4ed41170'
OBJ='b4ba99a2bb763b41bb91618a62aa0033088fd0b352b3ad6e9115f7463b1f2818'
def same(path,rs):
    assert [list(r.values()) for r in read(path.read_bytes())]==[list(map(str,r))for r in rs],path.name
def check(pub,src=None,private=None,drafts=None,north=None):
    def by(name):return {r['编号']:r for r in read(git(pub,PUB,name))}
    prod=by('production/list.csv')
    cat=by('sources/cloud/catalog.csv')
    ready=by('sources/cloud/ready.csv')
    scope=by('sources/cloud/scope-147.csv')
    assert len(ready)==871 and len(scope)==111
    assert K not in cat and K not in prod and not any(r['版本指纹']and FULL.startswith(r['版本指纹']) for r in prod.values())
    rx=re.compile(r'走进海陵|海陵劳刑营|海陵劳改营|花来氏|劳刑修正案|5358206680|0f803c456dbc')
    assert not any(rx.search(' '.join(r.values())) for r in prod.values())
    assert {k for k,x in cat.items()if x['署名']==WHO}=={'2395','2395-01','2667'}
    assert prod['S0757']['已生成音频']=='是'and '1/1'in prod['S0757']['制作范围']
    same(HOME/'hailing-150.csv',[[K,980,NAME,WHO,PID,16812,URL,444,620,PAGE,OBJ,5,4228,FULL,'单篇五段组，目录题为编排说明']])
    if north:
        s=git(north,NORTH,'content/beichao/753128.md').decode().splitlines()
        assert s[165]=='| 22 | 走进海陵劳刑营 | 13票 |'
    if private:
        d=(private/'cloud/135/directory.tmp').read_bytes()
        assert sha(d)=='08b5febc59c7850d09e8dabadba79aaa4d3e38e0b5727728230d7cf938e6cecf'
        cols=[clean(x)for x in d.decode().splitlines()[13087:13097]]
        assert cols[:3]==['980',NAME,WHO]and cols[5:8]==['2017-10-06','2017-10-06','完结']
        for f in ['全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json']:
            z=git(private,PRIV,'records/audio/'+f).decode('utf-8-sig')
            assert not rx.search(z) and WHO not in z
        if drafts is None: drafts=private/'cloud/150'
    rec=source(src)if src else None
    if drafts:
        folder=drafts/K
        f=(folder/'原件/16812.csv').read_bytes();assert sha(f)==OBJ
        local=[[int(x),h,z]for x,h,z in (r.values()for r in read(f))]
        if rec:assert rec==local
        rec=local
    if rec:
        raw,parts,aux,ch,an,edits,delta=pieces(rec)
        full=b''.join(parts);s=nm(full.decode())
        assert sha(raw)==RAW and sha(full)==FULL and size(full)==4228 and size(aux)==242
        assert len({s[i:i+12]for i in range(len(s)-11)})==len(s)-11
        same(HOME/'hailing-edits-150.csv',delta)
        if drafts:
            assert raw==(folder/'00 存本.txt').read_bytes() and full==(folder/'02 整理正文.txt').read_bytes()
            assert parts==[f.read_bytes()for f in sorted((folder/'分章').glob('*.txt'))]
            assert [aux]==[f.read_bytes()for f in sorted((folder/'附录').glob('*.txt'))]
            same(folder/'原件/校记.csv',edits);same(folder/'目录.csv',ch);same(folder/'附录目录.csv',an)
        if private:
            inv={x[1]:private/'library'/f for f,x in json.loads((private/'inventory/library.json').read_text()).items()if f.endswith('.txt')and x[2]=='plain'}
            for k,m in [('S0757',5),('2353',4),('2395',2),('2395-01',2),('2667',5),('S0417',4)]:
                h=cat[k]['存本SHA256'];b=inv[h].read_bytes();assert sha(b)==h
                assert all(SequenceMatcher(None,nm(txt.decode()),nm(b.decode()),autojunk=False).find_longest_match().size==m for txt in [raw,full])
            tok={s[i:i+8]for i in range(len(s)-7)}
            for k,r in ready.items():
                if k in scope:
                    b=(private/'cloud'/scope[k]['核稿批次']/k/'02 整理正文.txt').read_bytes()
                else:
                    path='sources/cloud/text/'+k+'/manuscript.txt';f=pub/path
                    b=f.read_bytes()if f.is_file()else b''
                    if sha(b)!=r['存本SHA256']:b=git(pub,PUB,path)
                assert sha(b)==r['存本SHA256']
                other=nm(b.decode())
                assert all(other[i:i+8]not in tok for i in range(len(other)-7)),k
                if k=='2226':assert s[3183:3190]==other[2944:2951]
    print('书目、制作基线通过。已附数据',*[k for k,v in [('快照',src),('项目存档与871份开工稿',private),('原件分件',drafts),('北朝票选',north)]if v])
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for x in ('pub','--private','--src','--drafts','--north'):p.add_argument(x,type=Path)
    check(**vars(p.parse_args()))
