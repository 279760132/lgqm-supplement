"""离线对照原楼、分件、附录及旧库。依次传补遗、私存、原书库根目录。"""
import csv, hashlib, re, subprocess, sys
from pathlib import Path
if not __debug__:
    raise SystemExit('需启用断言')
WIKI = 'a4f7b3385a6ddd115abd1633f8e205a67c60076f'
def sha(t):
    return hashlib.sha256(t if isinstance(t,bytes) else t.encode()).hexdigest()
def cnt(t):
    return len(''.join(t.split()))
def rows(p):
    with p.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))
def verify(pub, v, orig):
    d = v/'cloud/079/S0443'
    s = (d/'02 整理正文.txt').read_bytes().decode()
    assert sha(s)=='5ecc453610107d64949e50bfc12f733d83cda0863b86c48f3f4d13d148a07d1b' and cnt(s)==37642
    a = ['']+s.splitlines(keepends=True)
    h, = v.glob('library/*/分书/S0443 */02*.txt')
    b = h.read_bytes().decode()
    assert sha(b)=='dbb1587bfa929e2e666f9eaa5473f21e66b0bddf3c56e567522332c4379b9a4d'
    before = ['']+b.splitlines(keepends=True)
    assert a[249][210]=='‘' and a[249][219]=='’'
    assert before[249][210]=='“' and before[249][219]=='”'
    before[249]=before[249][:210]+'‘'+before[249][211:219]+'’'+before[249][220:]
    assert a==before
    assert [(i,j) for i,l in enumerate(a) for j,c in enumerate(l,1) if c=='*']==[(31,120),(31,121),(51,239),(51,240)]
    parts=rows(d/'目录.csv')
    posts=[r for r in rows(pub/'sources/collection-12-parts.csv') if r['编号']=='S0443' and r['分区']=='正文']
    assert len(parts)==len(posts)==25
    names=['索尼娅','林汉隆','索尼亚','林翰龙']
    assert [s.count(n) for n in names]==[426,106,20,4]
    breaks=[['编号','建议段序','原件序','原楼','发文号','079起行','079止行含尾空行','非空白字符','段SHA256',*names,'位置说明','来源']]
    readings=[['编号','发文号','079行','起位','止位','原写','同指常写','读法建议','原行SHA256不含换行']]
    first=[(1,10,'首帖起，女仆群像'),(11,20,'转入相见回忆，异写起'),(21,26,'妹妹翻身，恢复常写'),(27,34,'转衣柜及出街，仅建议换气')]
    full=[]
    for j,(r,p) in enumerate(zip(parts,posts),1):
        assert int(r['顺序'])==int(p['顺序'])==j and p['分件署名']=='董亦直'
        link=r['来源']
        assert link==p['阅读地址'] and link.endswith('#pid'+p['发文号或旧稿定位'])
        lo,hi=int(r['起行']),int(r['止行'])
        t=(d/f'分章/{j:03}.txt').read_bytes().decode()
        assert t==''.join(a[lo:hi+1]) and sha(t)==r['SHA256'] and cnt(t)==int(r['非空白字符'])
        for u,w,desc in first if j==1 else [(lo,hi,'依原发文')]:
            seg=''.join(a[u:w+1])
            full.append(seg)
            breaks.append(['S0443',len(full),j,p['楼层或旧稿行'],p['发文号或旧稿定位'],u,w,cnt(seg),sha(seg),*[seg.count(n) for n in names],desc,link])
    assert ''.join(full)==s and len(full)==28 and [cnt(t) for t in full[:4]]==[902,1235,1505,1524]
    assert sum(full[1].count(n) for n in names[:2])==0
    for i,l in enumerate(a):
        for m in re.finditer('索尼亚|林翰龙',l):
            assert i in (11,13,15,17,19)
            k=names.index(m.group())-2
            readings.append(['S0443',posts[0]['发文号或旧稿定位'],i,m.start()+1,m.end(),m.group(),names[k],['suǒ ní yà','lín hàn lóng'][k],sha(l.rstrip('\r\n'))])
    assert len(readings)==25
    annex=rows(d/'附录目录.csv')
    assert len(annex)==10
    for j,r in enumerate(annex,1):
        t=(d/f'附录/{j:03}.txt').read_bytes().decode()
        assert sha(t)==r['SHA256'] and cnt(t)==int(r['非空白字符'])
        if j==1:
            assert r['来源'].endswith('#pid532178876') and cnt(t)==528
            assert t[155:157]=='**' and t.rstrip()[:155]+'情色'+t.rstrip()[157:]==a[73].rstrip()
        if j==8: assert '2-3节内结束' in t
        if j==9: assert '写完了' in t
    d=v/'cloud/102/S0863'
    t=(d/'02 整理正文.txt').read_bytes().decode()
    assert sha(t)=='71cf29541ffcdeeb3a94b04826c49bdd8e828d6920aeee3ca0b21f6f40036f2b' and t.encode()==(d/'00 存本.txt').read_bytes()
    a=['']+t.splitlines(keepends=True)
    old=['']+subprocess.check_output(['git','-C',str(orig),'show',WIKI+':data/wikitext/图片也会删，好智能呀.txt']).decode().splitlines()
    for i,k in zip([1,3,5,7,9,11],[37,39,41,43,49,51]):
        assert a[i].strip()==old[k].strip()
    one,two=[(d/f'分章/{i:03}.txt').read_bytes().decode() for i in (1,2)]
    assert t==one+two and one==''.join(a[:9]) and cnt(one)==372 and cnt(two)==83
    assert a[1][57:59]==a[1][88:90]==a[1][127:129]=='真髡'
    assert a[1][100]==a[3][26]==a[11][41]=='曰' and a[1][158]==a[9][3]=='学'
    assert [(i,j) for i,l in enumerate(a) for j,c in enumerate(l,1) if c=='*']==[(5,84)]
    changes=[(1,50,'羚','髡','同段58、89、128位起三见真髡，指授业者'),
             (1,117,'曰','日','夜前作时间名词，与三处反向混用相参'),
             (1,147,'字','学','下一句解释几何，159位学与之相应'),
             *((i,3,'日','曰','报姓名，与3行27位及11行42位命名用字对读') for i in [3,5,7]),
             (7,10,'字','学','9行4位习得同类技能用学，7行后有传授动作')]
    assert [(i,j) for i,l in enumerate(a) for j,c in enumerate(l,1) if c=='?']==[(1,78),(1,148),(3,14),(5,12),(7,24)]
    edits=[['编号','102行','原库行','起位','底字','试校字','本篇内证，未入正文','底行SHA256不含换行','试校行SHA256不含换行']]
    trial=a.copy()
    for i,j,c,r,why in changes:
        assert trial[i][j-1]==c
        trial[i]=trial[i][:j-1]+r+trial[i][j:]
    undo=trial.copy()
    for i,j,c,r,why in changes:
        edits.append(['S0863',i,i+36,j,c,r,why,sha(a[i].rstrip('\r\n')),sha(trial[i].rstrip('\r\n'))])
        assert undo[i][j-1]==r
        undo[i]=undo[i][:j-1]+c+undo[i][j:]
    assert undo==a
    hashes=[['编号','范围','非空白字符','原件SHA256','试校SHA256','回退SHA256']]
    for label,start,stop in [('第一件',1,9),('第二件未改',9,12),('母稿',1,12)]:
        hashes.append(['S0863',label,cnt(''.join(a[start:stop])),*[sha(''.join(q[start:stop])) for q in [a,trial,undo]]])
    return {'breaks':breaks,'readings':readings,'mo-edits':edits,'mo-trials':hashes}
if __name__=='__main__':
    for name,table in verify(*map(Path,sys.argv[1:])).items():
        with Path(__file__).with_name(name+'-165.csv').open(encoding='utf-8-sig',newline='') as f:
            assert list(csv.reader(f))==[list(map(str,r)) for r in table]
        print(name,len(table)-1)
