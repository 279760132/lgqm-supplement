"""2435 图例、船名和正文范围离线复验。参数为补遗库 私存根 [原库]。"""
import csv,hashlib,io,re,sys,subprocess
from pathlib import Path
if not __debug__:raise SystemExit("请启用断言")
BASE="8d202e700c85365f56f42a4368e09567b490a53e"
WIKI="a4f7b3385a6ddd115abd1633f8e205a67c60076f"
K="2435"
def h(a):return hashlib.sha256(a if isinstance(a,bytes)else a.encode()).hexdigest()
def tab(b):return list(csv.DictReader(io.StringIO(b.decode("utf-8-sig"))))
def build(p,v,o=None):
    def git(d,rev,path):return subprocess.check_output(["git","-C",str(d),"show",rev+":"+path])
    def rows(a,k=K):return [z for z in tab(git(p,BASE,"sources/cloud/"+a+".csv")) if z['编号']==k]
    jobs={r['编号']:r for r in tab(git(p,BASE,"production/list.csv"))}
    c,=rows("catalog")
    assert c["署名"]=="QDD" and c["分类"]=="B" and jobs[K]["可开始制作"]=="待核"
    assert all(jobs[K][f]=="未见"for f in ("已生成音频","已制成视频","已上传B站"))
    assert {k for k,r in jobs.items() if re.search("王语嫣|宿务惨案|南吕宋",r["作品"])}=={K}
    assert jobs["1024"]["已生成音频"]=="是"
    rec=v/"records/audio"
    files=[f for f in rec.glob("*")if f.suffix in (".csv",".json")]
    assert len(files)==7
    for path in files:
        t=path.read_text(encoding="utf-8-sig").lower()
        assert not any(x in t for x in ["宿务惨案","南吕宋","王语嫣","蓝刃特遣","蒋卫生",jobs[K]["版本指纹"]])
    qdd=[r for r in tab((rec/"底稿对照.csv").read_bytes())if r["作者"]=="QDD"]
    assert {r["卷号"]for r in qdd}=={"1021","1022","1023","1024"}
    d=v/"cloud/040"/K;e=v/"cloud/016"/K
    b=(d/"02 整理正文.txt").read_bytes();a=(d/"附录/001.txt").read_bytes()
    assert h(b)==c["存本SHA256"]and h(b)[:12]==jobs[K]["版本指纹"]
    assert b==(d/"00 存本.txt").read_bytes()==(e/"02 整理正文.txt").read_bytes()
    assert a==(e/"附录/001.txt").read_bytes()and a+b==(e/"00 存本.txt").read_bytes()
    assert h(a+b)==rows("editions-016")[0]["基线SHA256"]
    for i in ("016","040"):
        base=v/"cloud"/i/K
        assert b==(base/"分章/001.txt").read_bytes()
        assert h(a)==rows("annex-"+i)[0]["SHA256"]
    aux=['']+a.decode().splitlines();text=['']+b.decode().splitlines()
    assert text[1]=='宿务惨案' and len(text)==180 and len(aux)==63
    assert text[51][44:46]==text[51][78:80]=='**'and b.count(b'*')==4
    assert text[155][33:36]=='11岁'
    assert not any(re.search('附图|下图|上图|地图|图例|图示|见图',l)for l in text)
    apos=[38,40,44,46,49,50,51,53,55,57,59,61,63,65,67,68,70,72,74,76,78,80,82,84,86,88,90,92,94,96,98]
    bpos=[101]+[i+100+(i>=33)+(i>=137)+(i>=147)for i in range(3,180,2)]
    wiki=c["来源"]
    other="https://github.com/lzjluzijie/lgqm/blob/"+WIKI+"/data/wikitext/帝国化学工业传奇.txt"
    if o:
        raw=git(o,WIKI,"data/wikitext/"+c["作品"]+".txt")
        assert h(raw)=="d0b69df67a9b7577915de126c69a09cd3e0aac40d6cc46ba6d3df7561042c980"
        w=['']+raw.decode().splitlines()
        assert w[42]in w[4]and len(re.findall(r'\[\[File:',raw.decode()))==2
        assert w[42].endswith('_1_1.png|200px]]')and '未完结'in w[27] and 'tid=4448'in w[16]
        assert [i for i in range(37,283)if w[i].strip() and i not in [37,42,47,48,99]]==apos+bpos
        assert all(w[i]==aux[2*j+1]for j,i in enumerate(apos))
        assert w[101]=='=='+text[1]+'==' and all(w[i]==text[2*j+1]for j,i in enumerate(bpos)if j)
        q=git(o,WIKI,"data/wikitext/帝国化学工业传奇.txt")
        assert h(q)=='a41f3bfedfe9df95a56380ad810de0bfcf40779e4eca72f61a85a7649ec8f11d'
        ql=['']+q.decode().splitlines()
        assert any('官方论坛 = QDD'in t for t in ql[:30])
    layout=[['编号','部分','040行','016合本行','旧页行','核读','选本行SHA256','旧页']]
    labels={3:'说明图画位置，图未取得',5:'目标区域',7:'不攻马尼拉说明',11:'三档圆圈图例',13:'岛屿南岸据点更名',29:'新英湾号与北门江号',33:'船量词待校',57:'目标城市',59:'马尼拉为援军出发地'}
    for part,x,ids,offset in [('附录',aux,apos,0),('存篇',text,bpos,62)]:
        assert [i for i,l in enumerate(x)if l]==list(range(1,len(ids)*2,2))
        for j,wid in enumerate(ids):
            i=2*j+1
            note=labels.get(i,'大纲及说明')if part=='附录'else {1:'独立节题，旧页以二级标题标示',3:'进入港口',51:'两处双星未动',157:'地名与附录13行相接',179:'后续交代'}.get(i,'受众风险段，只核位置'if 147<=i<=177 else '叙事')
            layout.append([K,part,i,i+offset,wid,note,h(x[i]),wiki+'#L'+str(wid)])
    assert aux[11].startswith("大圈")and aux[11][19:21]=='中圈'and aux[11][35:37]=='小圈'
    assert '民都洛岛'in aux[13] and '圣琼斯'in aux[13] and aux[13][33:36]==text[157][61:64]=='新儋州'
    assert aux[5][7:10]=='米沙鄢'and aux[7].count('不打马尼拉')==3
    assert aux[57][12:15]==aux[59][5:8]=='宿务港'
    assert aux[29][51:60]=='新英湾号和北门江号'and aux[29].count("1024飞剪船")==2
    assert aux[29][222]=='艘'and aux[33][13:18]=='搜h800'
    candidates=[['参照编号','部位','件内行','起位','原字','校读或含义','行SHA256','原库行或发文号','来源']]
    def hit(k,g,i,at,l,term,note,origin,url):
        assert l[at-1:at-1+len(term)]==term
        candidates.append([k,g,i,at,term,note,h(l),origin,url])
    hit(K,'附录',29,61,aux[29],'1024飞剪船','船型，非前船名称的一部分',67,wiki+'#L67')
    hit(K,'附录',29,223,aux[29],'艘','本段量词',67,wiki+'#L67')
    hit(K,'附录',33,14,aux[33],'搜','据同署相同型号备校艘，保持h小写',70,wiki+'#L70')
    for seq,i,old,keys in [(1,45,4775,[(50,'艘H800'),(267,'艘H800')]),(3,109,5143,[(245,'北门江号'),(250,'新英湾号')]),(8,1,5858,[(100,'1024飞剪船'),(115,'北门江号'),(127,'新英湾号')])]:
        f,=v.glob(f'library/*总集/原卷与补遗/1024 */正文/{seq:04} *.txt')
        r,=[r for r in qdd if r['卷号']=='1024'and r['原序']==str(seq)and r['分类']=='正文']
        assert h(f.read_bytes())==r['SHA256']
        l=f.read_text().splitlines()[i-1]
        if o:assert ql[old]==l
        for at,term in keys:hit('1024','原序'+str(seq),i,at,l,term,'同署计量用例'if seq==1 else '同署船名和船型参照，不移字',old,other+'#L'+str(old))
    ref=v/'cloud/012/S0585'
    story=(ref/'02 整理正文.txt').read_bytes()
    assert h(story)==rows('catalog','S0585')[0]['存本SHA256']
    assert b'\n'.join(f.read_bytes()for f in sorted((ref/'分章').glob('*.txt')))==story
    for i,at,nm,note in [(21,636,'新儋州','故事内宿舍墙上地图'),(27,454,'新儋州','调查目的地'),(33,1,'北门江号','登船场景'),(69,91,'北门江号','返航安排')]:
        z,=[r for r in rows('chapters-012','S0585')if int(r['起行'])<=i<=int(r['止行'])]
        l=story.decode().splitlines()[i-1]
        if i==21:assert '宿舍'in l and '地图'in l and '红色的叉'in l
        hit('S0585','整稿',i,at,l,nm,note,z['发文号或分区'],z['来源'])
    trial=a.replace('搜h800'.encode(),'艘h800'.encode())
    assert a.count('搜h800'.encode())==1 and trial.replace('艘h800'.encode(),'搜h800'.encode())==a
    changes=[['编号','部分','行','起位','原字','试校','原附录SHA256','试校附录SHA256','原整存SHA256','试校整存SHA256'],[K,'附录',33,14,'搜','艘',h(a),h(trial),h(a+b),h(trial+b)]]
    return {'map-layout-398':layout,'map-ships-398':candidates,'map-trial-398':changes}
if __name__=='__main__':
    assert len(sys.argv)in (3,4)
    for key,table in build(*map(Path,sys.argv[1:])).items():
        with Path(__file__).with_name(key+'.csv').open(encoding='utf-8-sig')as f:
            assert list(csv.reader(f))==[list(map(str,r))for r in table]
    print('2435 附录31行、存篇90行、14处对照与单字回退核合。已直接核原库',len(sys.argv)==4)
