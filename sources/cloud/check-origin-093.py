"""2862三版目录和S0261历史关系，只核定位置和散列。"""
from pathlib import Path
import csv,io,sys,re,hashlib,subprocess
from urllib.parse import quote
here=Path(__file__).resolve().parent
pr='dccb2a5c71e02889ea2a65afcf2d396f09737a25'
wr='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
nr='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
sr='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
sha0='8edff7c09799c3d94411549b929affb1606abc15be0c65f24cae5d469593311e'
hash0='ed7c3537357036b540032567911bc5e87daa469db14305de6cc5cada7f5d2c04'
def digest(b):return hashlib.sha256(b).hexdigest()
def read(root,rev,f):return subprocess.check_output(['git','-C',root,'show',rev+':'+f]).decode('utf-8-sig')
def table(s):return list(csv.DictReader(io.StringIO(s)))
def raw(a,b,c):return digest(('\n'.join(a[b-1:c])+'\n').encode())
def ref(i,j):return f'https://github.com/lzjluzijie/beichao/blob/{nr}/content/beichao/666813.md#L{i}-L{j}'
def wiki(i,j):return f'https://github.com/lzjluzijie/lgqm/blob/{wr}/data/wikitext/{quote("风起逍遥")}.txt#L{i}-L{j}'
bounds=[(1,84,34,38,118,10,20,180),(85,150,122,125,187,538,548,672),(151,236,192,195,277,706,716,880),(237,300,281,285,345,1000,1010,1130),(301,364,350,354,414,1258,1268,1388),(365,416,420,423,471,1472,1482,1578),(417,526,477,480,586,1832,1842,2054),(527,596,592,595,661,2436,2446,2578),(597,650,668,671,721,2954,2960,3052),(651,703,730,733,782,3102,3112,3212)]
flags={1:'19、43、49、51',4:'247、255',5:'303、323、325',6:'369、373',8:'533、593',9:'635、643',10:'657、687'}
fields='编号 分件 续校起 续校止 旧页题 旧页起 旧页止 北朝楼首 北朝起 北朝止 非空正文段 旧页段SHA256 北朝段SHA256 续校分件SHA256 留意位置 旧页 北朝'.split()
def portions(book,north,source=None):
    old=read(book,wr,'data/wikitext/风起逍遥.txt').splitlines()
    forum=read(north,nr,'content/beichao/666813.md').splitlines()
    assert digest('\n'.join(old).encode())==hash0
    assert '忧国骑士' in old[6] and '伊格德拉修' in old[9] and '未完结'in old[25]
    assert '暂修版'in forum[185] and all(x in forum[1787]for x in ['贴吧ID伊格德拉修','忧国骑士'])
    assert '2017-9-1' in forum[3103] and '往后' in forum[3217]
    if source is not None:
        assert digest(source)==sha0
        prior=source.decode().splitlines()
        assert len(prior)==703
    for j,(i,z,h,a,b,n,c,d)in enumerate(bounds,1):
        assert old[h-1]==f'=={j}.==' and forum[n-1].startswith('忧国骑士 于 ')
        assert f'**{j}.**'in forum[c-5] and (not j-1 or bounds[j-2][1]+1==i)
        p=[(x,digest(old[x-1].rstrip().encode()))for x in range(a,b+1)if old[x-1].strip()]
        q=[(x,digest(forum[x-1].strip().encode()))for x in range(c,d+1)if forum[x-1].strip()]
        assert len(p)==len(q)
        dif=[(o,f)for(o,x),(f,y)in zip(p,q) if x!=y]
        assert dif==([(767,3180)]if j==10 else [])
        if j==10:
            l=old[766];r=forum[3179]
            assert len(l)==len(r)and [i for i,(x,y)in enumerate(zip(l,r),1)if x!=y]==[53]
        piece=''
        if source is not None:
            assert [s for _,s in p]==[digest(t.encode())for t in prior[i:z]if t.strip()]
            piece=raw(prior,i,z)
        yield list(map(str,['2862',j,i,z,h,a,b,n,c,d,len(p),raw(old,a,b),raw(forum,c,d),piece,flags.get(j,''),wiki(h,b),ref(n,d)]))
def run(book,north,pub,private=None):
    src=next((private/'library').glob('*续校/未完或缺文/2862 */02*txt')).read_bytes() if private else None
    data=table((here/'origin-093.csv').read_text(encoding='utf-8-sig'))
    assert len(data)==10 and sum(int(x['非空正文段'])for x in data)==342
    for x,y in zip(data,portions(book,north,src)):
        if not private:y[13]=x['续校分件SHA256']
        assert fields==list(x)and list(x.values())==y
    def rows(name):
        return [r for r in table(read(pub,pr,'sources/'+name+'.csv')) if r['编号']=='S0261']
    parts=rows('collection-12-parts')
    assert len(parts)==23
    a=[r for r in parts if r['分区']=='附录']
    assert [z['发文号或旧稿定位']for z in a]==['532562707','532562831','532563641','532565431','532565828']
    assert a[0]['分件署名']=='安娜其'
    if private:
        d=next((private/'library').glob('*官坛*/分书/S0261*/附录'))
        for i in (1,3,5):
            f=next(d.glob(f'{i:03}*')).read_bytes()
            assert digest(f)==a[i-1]['分件 SHA-256']
            if i==1:assert all(x in f.decode().splitlines()[4]for x in ['风起逍遥','海述祖淳安当官记','帝国化学工业传奇'])
            if i==5:assert '全文已完结'in f.decode()
    overlap=[x for x in rows('cloud/intersections-040')if x['异号']=='2862']
    assert [x['分件']for x in overlap]==['2','4','6','7','8','9']
    assert sum(int(x['连续15字起算覆盖归一字'])for x in overlap)==14323
    assert all(not x['分P']and x['关系']=='历史分件'and x['原序']=='1' for x in overlap)
    assert len(rows('cloud/boundary-087'))==8
    print('2862 十件342段、S0261原23件记录与6件历史交集复核通过。'+('含续校及三件附录实存。'if private else''))
if __name__=='__main__':
    if not __debug__ or len(sys.argv)not in (4,5):sys.exit('python3 check-origin-093.py 原书库 北朝库 补遗库 [授权存档]')
    run(*map(Path,sys.argv[1:]))
