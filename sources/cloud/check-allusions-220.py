"""2294 只核区间、篇名及指纹。依次传私存、补遗、北朝、原书库根目录，可另传 ci.song.11000.json、thread.jsonl.gz。"""
import csv,gzip,hashlib,html,json,re,subprocess,sys
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
HERE=Path(__file__).resolve().parent
REV='b8594f81a89752241442f2ce267d6f66f96704ee'
BEI='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
OLD='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
CISHA='9a4f5082638f82339afbde99f1af7bae1719207f77d5516cb8f6d370c9c1d0c9'
LINK='https://github.com/chinese-poetry/chinese-poetry/blob/'+REV+'/%E5%AE%8B%E8%AF%8D/ci.song.11000.json'
def sha(b):return hashlib.sha256(b if isinstance(b,bytes)else b.encode()).hexdigest()
def chars(t):return ''.join(re.findall('[一-龥]',t))
def git(p,r,f):return ['']+subprocess.check_output(['git','-C',p,'show',r+':'+f]).decode().splitlines()
def verify(v,p,n,o,ref=None,archive=None):
    b,=v.glob('library/*续校/仅可分卷或选篇/2294 */02 正文.txt')
    raw=b.read_bytes()
    assert sha(raw)=='ba4325866fd07e166ec5e3353adc32c406ff6171defdf6e7c466c49e5cbb0962'
    t=raw.decode().splitlines()[114]
    original=git(o,OLD,'data/wikitext/大国重器.txt')
    post=git(n,BEI,'content/beichao/781976.md')
    assert '稼轩' in original[43] and original[43].strip() in post[24] and post[5]=='author: zoff'
    assert len(t)==417 and t==post[28][9376:9793]==original[202]
    with (p/'sources/cloud/banquet-203.csv').open(encoding='utf-8-sig')as f:prior=list(csv.DictReader(f))
    for j in prior:
        assert sha(t[int(j['首位'])-1:int(j['末位'])])==j['区间SHA256']
    assert [int(j['首位'])for j in prior[3:7]]==[302,310,322,348]
    assert t[347]==t[355]=='"' and t[393]=='”'
    if ref and str(ref)!='-':
        data=ref.read_bytes()
        assert sha(data)==CISHA
        anthology=json.loads(data)
        assert len(anthology)==1000
        poems=[chars(''.join(z['paragraphs']))for z in anthology if z['author']=='辛弃疾']
        assert len(poems)==523
        for j,label in [(226,'贺新郎'),(508,'破阵子')]:
            item=anthology[j-1]
            assert item['author']=='辛弃疾' and item['rhythmic']==label
        for i,j in [(302,309),(338,346)]:
            z=chars(t[i-1:j])
            assert all(z[u:u+2]not in y for y in poems for u in range(len(z)-1))
        print('古典文学语料本档一千首，辛弃疾署名523条，原文位置已验')
    else:ref=None
    if archive:
        postcount=0;threads=set();seen=[]
        grams={z[q:q+3] for z in (chars(t[301:309]),chars(t[337:346]))for q in range(len(z)-2)}
        with gzip.open(archive,'rb')as g:
            for line in g:
                if b'113590' not in line:continue
                tid=json.loads(line)
                for post0 in tid['posts']:
                    if str(post0['uid'])!='113590':continue
                    postcount+=1;threads.add(tid['tid'])
                    text=re.sub('<blockquote.*?</blockquote>','',post0['content'],flags=re.S)
                    z=chars(html.unescape(re.sub('<[^>]*>','',text)))
                    if any(s in z for s in grams):
                        seen.append([int(tid['tid']),int(post0['pid'])])
                        assert chars(t[301:365])in z and '稼轩'in z
        assert postcount==16 and len(threads)==5 and seen==[[781976,12582603]]
        print('作者五帖16发言，待核短句连续三字仅见原发')
    points=[
        (302,309,0,0,0,'衔接句待核'),
        (310,314,508,1,4,'破阵子前四字'),
        (315,318,508,9,12,'破阵子首段另四字'),
        (319,321,0,0,0,'两字及句末标点保留'),
        (322,325,226,52,54,'贺新郎上片末句前三字'),
        (326,327,226,55,56,'对应位置二字有异'),
        (328,337,226,57,64,'贺新郎上片末字接下片首七字'),
        (338,346,0,0,0,'衔接句待核'),
        (347,365,226,103,116,'贺新郎末十四字，第347位在半角引号之前')]
    out=[['编号','选本行','旧页行','存页行','首位','末位','北朝28行首位','北朝28行末位','区间SHA256','去标点字数','去标点SHA256','语料序号从1起','对照首字位','对照末字位','对照SHA256','判读','对照入口']]
    end=301
    for i,j,m,u,w,why in points:
        assert i==end+1;end=j
        lit=t[i-1:j];z=chars(lit)
        url=LINK+('#L3125-L3142' if m==226 else '#L7120-L7131') if m else ''
        if m:
            assert len(z)==w-u+1
            if ref:
                comp=chars(''.join(anthology[m-1]['paragraphs']))[u-1:w]
                if i==326:assert len(comp)==2 and all(f!=g for f,g in zip(comp,z))
                else:assert comp==z
                hh=sha(comp)
            elif i==326:hh='27a896ca594c421f812aa1352f1f6a003b56976ea13dd0afaccb51a4ec6812fd'
            else:hh=sha(z)
        else:hh=''
        out.append(list(map(str,['2294',115,202,116,i,j,9376+i,9376+j,sha(lit),len(z),sha(z),m or '',u or '',w or '',hh,why,url])))
    assert end==365
    return out
if __name__=='__main__':
    out=verify(*map(Path,sys.argv[1:]))
    with (HERE/'allusions-220.csv').open(encoding='utf-8-sig',newline='')as f:assert out==list(csv.reader(f))
    print('2294 末行第302至365位九段核合。未修改原稿。')
