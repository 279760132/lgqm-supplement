"""离线复核S0877及同册用例，不输出正文。"""
import argparse,csv,hashlib,io,json,re,subprocess
from pathlib import Path
if not __debug__:
    raise SystemExit('启用断言后再运行')
ROOT=Path(__file__).resolve().parent
PUB='3159427d24108d00b60cd2b9bc60a60b7dd05314'
PRIV='1359dcba892f6c3e313081dbbcc0710e0e82c2e9'
WK='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
K='S0877'
D='“帝国词典”里的一些名词'
BASE='a9a07f759c06defa429c7f8a3dcaccfa80a4530642400cc4eb65250169e9eac1'
PAGE='f9317400a880e82a80fa7ca9abd64ce10c4db8347e36f27d4e0abd954163c88f'
OTHERS={288:(383,69,283,'真红骑士','船型年份、艘数'),419:(525,104,417,'真红骑士','人数'),428:(534,106,425,'真红骑士','相对纪年'),512:(623,128,510,'海盗','三项发行年份'),522:(634,131,519,'海盗','发行年份'),876:(994,221,874,'tr19821201','常见用法内两个人名位置')}
MAIN={1097:(1208,282,1),1107:(1216,285,3),1113:(1223,287,5),1119:(1230,289,7),1125:(1237,291,9),1131:(1244,293,11),1133:(1245,294,13)}
DETAILS=[
 '开战年，释义','开战年，第一节','远征军首领，率军进发','到达新加坡之月','到达新加坡之日','远征军首领，设大本营',
 '远征军首领，已反叛','讨伐军进攻之月','讨伐军进攻之日','舰队，负责外围警戒',
 '远征军首领，接收部队','远征军首领，进军临高','远征军首领，围城','突袭组织者，牺牲自己','远征军首领，遇袭身亡',
 '重建新帝国的纪年，不能指作开战年']
def sha(x):
    return hashlib.sha256(x if isinstance(x,bytes)else x.encode()).hexdigest()
def git(repo,rev,f):
    return subprocess.check_output(['git','-C',str(repo),'show',rev+':'+f])
def rows(b):
    return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def wiki(repo,title):
    return ['']+git(repo,WK,'data/wikitext/'+title+'.txt').decode().splitlines()
def clean(t):
    return t.replace("'''",'')
def loadhtml(raw):
    from lxml import html
    root=html.fromstring(raw.decode()).get_element_by_id('mw-content-text')
    root=(root.xpath('.//*[@class="mw-parser-output"]')or[root])[0]
    u=['']+root.text_content().splitlines()
    p=[None]+root.xpath('.//p')
    assert re.search('"wgRevisionId":(\\d+)',raw.decode())[1]=='11575'
    assert '完结情况'in u[9] and u[10].startswith('完结') and u[1205]=='作者：铁十字旗下'
    assert [u[n]for n in [1203,1214,1221,1228,1235,1242]]==['大反乱','爆发','登陆场大屠杀','临高围城战','之后的战斗','大反乱的影响']
    data={}
    for i,(j,z,*_)in {**OTHERS,**MAIN}.items():
        e=p[z]
        assert e.text_content()==u[j]+'\n'
        elements=[t.tag for t in e.iterdescendants()]
        assert elements==(['b']if i in [288,419,428,1097]else[])
        data[str(i)]=[j,z,sha(u[j]),sha(u[j]+'\n'),elements]
    return {'页面':sha(raw),'修订号':'11575','段落':data}

def tables(book,pub):
    w=wiki(book,D)
    assert '完结'in w[26] and 'WIKI编辑'in w[33]
    assert [i for i,l in enumerate(w)if '铁十字旗下'in l]==[1093]
    for title in ('香港堡垒','女武师的最后下落'):
        a=wiki(book,title)
        assert '铁十字旗下'in a[7]
        assert not re.search(r'XX|xx|××|未定|待定|暂定|待补|补写|待续',''.join(a))
    assert '常见用法'in w[876]
    assert not re.search(r'缺字|删节|待补|待定|暂定|待续|补写|未定',''.join(w[1091:1138]))
    old={r['编号']:r for r in rows(git(pub,PUB,'production/list.csv'))}
    assert old[K]['可开始制作']=='待核' and old[K]['版本指纹']==BASE[:12]
    for key,token in [('2580','XXX'),('2743','梁XX'),('N0048','双乘号'),('N0093','一六叉叉年'),('S0830','16XX')]:
        assert old[key]['可开始制作']=='是' and token in old[key]['底稿依据']
    def fixed(f):
        return [r for r in rows(git(pub,PUB,'sources/cloud/'+f))if r['编号']==K]
    rec,=fixed('snapshot-121.csv')
    assert rec['页面SHA256']==PAGE
    oldmarks=fixed('signs-106.csv')
    assert len(oldmarks)==16
    address='https://github.com/lzjluzijie/lgqm/blob/'+WK+'/data/wikitext/'+D+'.txt#L'
    paragraphs=[];positions=[]
    for i,(j,p,*etc)in {**OTHERS,**MAIN}.items():
        if i in OTHERS:
            n,author,role=etc
            assert author in w[n]
            r=''
        else:
            r=etc[0];author='铁十字旗下';role='释义及编年'
        plain=clean(w[i])
        mk=list(re.finditer(r'16xx|16XX|X+',plain))
        if i in MAIN:
            for m in mk:
                k=len(positions)
                o=oldmarks[k]
                assert int(o['行'])==i and o['符号']==m[0] and sha(w[i])==o['旧页原行SHA256']
                assert int(o['位'])==m.start()+1+(6 if i==1097 else 0)
                reading='一六叉叉'if m[0].startswith('16')else '叉'*len(m[0])
                positions.append([K,k+1,(r+1)//2,i,o['位'],j,r,m.start()+1,m.end(),m[0],reading,DETAILS[k],sha(plain),address+str(i)])
        paragraphs.append([i,j,p,author,role,r,len(mk),len(plain),sha(w[i]),sha(plain),sha(plain+'\n'),address+str(i),rec['地址']])
    assert len(positions)==16 and sum(r[6]for r in paragraphs[:6])==10
    assert 'XX舰队'in w[1113] and 'XX组织了一次突袭行动'in w[1119]and '格杀XXX'in w[1119]
    assert '四年'in w[1119] and '二十六年'in w[1125] and '三十年'in w[1097]
    text='\n\n'.join(clean(w[i])for i in MAIN)+'\n'
    assert sha(text)==BASE and len(''.join(text.split()))==1253
    chapters=fixed('chapters-104.csv')
    assert len(chapters)==6
    parts=[(''.join(text.splitlines(keepends=True)[int(c['起行'])-1:int(c['止行'])])).encode()for c in chapters]
    assert b''.join(parts)==text.encode()and [sha(b)for b in parts]==[r['SHA256']for r in chapters]
    return paragraphs,positions,parts,('\n'.join(w[1091:1138])+'\n').encode()

def check(a):
    lines,marks,parts,raw=tables(a.original,a.public)
    for records,fn in [(lines,'dictionary-136.csv'),(marks,'readings-136.csv')]:
        assert [list(map(str,r))for r in records]==[list(r.values())for r in rows((ROOT/fn).read_bytes())]
    print('同册六段10处，选本七段16处，分件6，正文1253字',BASE)
    if a.private:
        p=a.private
        old=p/'cloud/104'/K
        for q in [old]+([a.candidate]if a.candidate else[]):
            assert (q/'00 存本.txt').read_bytes()==(q/'02 整理正文.txt').read_bytes()==b''.join(parts)
            assert (q/'对照/旧页1091至1137.txt').read_bytes()==raw
            assert all((q/'分章'/f'{j:03}.txt').read_bytes()==b for j,b in enumerate(parts,1))
            assert (q/'目录.csv').read_bytes()==(old/'目录.csv').read_bytes()
        snap,=[r for r in json.loads((p/'cloud/121/snapshot-121.json').read_text())if r['编号']==K]
        assert snap['页面SHA256']==PAGE and snap['修订']=='11575'
        for r in lines[6:11]:
            assert sha(snap['选行'][str(r[1])])==r[9]
        rx=re.compile('大反乱|铁十字旗下|钢铁苍穹下|登陆场大屠杀|临高围城战|大反乱的影响|帝国词典|S0877|a9a07f759c06')
        for tab in ('全书总表','八部制作清单','八部备份核验','公开稿件','底稿对照','逐集视频'):
            rs=rows(git(p,PRIV,'records/audio/'+tab+'.csv'))
            assert not any(rx.search(str(r))for r in rs),tab
        print('104分章与121五行通过，固定六表未见同题。')
    if a.evidence:
        doc=json.loads(a.evidence.read_text())
        assert doc['页面']==PAGE and doc['修订号']=='11575'
        assert doc['段落']=={str(r[0]):[r[1],r[2],r[9],r[10],['b']if r[0]in(288,419,428,1097)else[]]for r in lines}
        if a.html:
            live=loadhtml(a.html.read_bytes())
            assert live['段落']==doc['段落']
            print('页面全字节相同'if live['页面']==PAGE else'页面全字节有差异，所核段落相同')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for k in ('original','public'):
        parser.add_argument(k,type=Path)
    parser.add_argument('private',type=Path,nargs='?')
    for k in ('--candidate','--evidence','--html'):
        parser.add_argument(k,type=Path)
    check(parser.parse_args())
