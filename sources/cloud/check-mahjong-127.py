"""离线复核第127批两页边界及同系列跨篇姓名。仅输出位置计数和校验值。"""
from pathlib import Path
import argparse
import csv
import hashlib
import io
import json
import re
import subprocess
from urllib.parse import unquote

if not __debug__:
    raise SystemExit('请启用断言')

HERE=Path(__file__).resolve().parent
WK='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
PR='efe488ed64f90297fa7ba0fd9c3ed9ce09ad6904'
K='2278-06-02'
Z='2294'
BEFORE='a704739c87490bc6bc9b0eda1c0d6ee07076b5a2f259daf02115894b6ae9ff48'
AFTER='949c2cadb5a507dcf5c602274945574deceb515a853ef810d86af75bdf63dd1d'
OTHER='ba4325866fd07e166ec5e3353adc32c406ff6171defdf6e7c466c49e5cbb0962'
NAMES=('周韦森','周伟森','吴子俊','吴子杰')
MAP={K:{756:485,758:486,760:487,842:528,**dict(zip(range(845,858,2),range(531,538))),862:541,878:549,894:557},Z:{200:115,202:116,206:118}}
EDIT=[
(756,627,3,75,'周伟森','周韦森','同段首名及第八篇鱼哥称谓、自注'),
(758,629,5,1,'周伟森','周韦森','同段后名及第八篇鱼哥称谓、自注'),
(760,631,7,1,'周伟森','周韦森','同人应邀及第八篇鱼哥称谓、自注'),
(862,713,89,56,'。','……','114稿句号对应旧页72位。思亲语意悬止后接同人动作'),
(878,729,105,163,'吴子杰','吴子俊','同段发言与失言动作相接。874、1252、1276至1278及894互证')]
def sha(v):
    return hashlib.sha256(v if isinstance(v,bytes)else v.encode()).hexdigest()

def git(repo,ref,path):
    return subprocess.check_output(['git','-C',str(repo),'show',ref+':'+path])

def csvrows(blob):
    return list(csv.DictReader(io.StringIO(blob.decode('utf-8-sig'))))

def loadref(original,public):
    src={k:['']+git(original,WK,'data/wikitext/'+title+'.txt').decode().splitlines()
         for k,title in [(K,'在临高启明同人系列'),(Z,'大国重器')]}
    t=src[K]
    assert '女权运动（一）' in t[1134] and '我笔下的周韦森'in t[1416]
    for i in (1150,1160,1276):
        assert '鱼哥' in t[i] and '周韦森'in t[i+2]
    assert '周韦森'in t[1252] and '吴子俊'in t[1252] and '吴子俊'in t[1276]
    assert '吴子俊'in t[874] and '谷子杰'in t[874] and '吴子俊'in t[894]
    assert t[878].index('吴子俊')<t[878].index('说到这里吴子杰')
    assert [sum(l.count(n)for l in t[751:895])for n in NAMES]==[33,3,25,1]
    assert [sum(l.count(n)for l in t[1134:])for n in NAMES]==[38,0,7,0]
    def rows(path):
        return csvrows(git(public,PR,path))
    before={r['编号']:r for r in rows('production/list.csv')}
    assert all(before[k]['可开始制作']=='待核'and before[k]['版本指纹']==h[:12] for k,h in [(K,BEFORE),(Z,OTHER)])
    assert '第一篇'in before['2278']['底稿范围'] and '片段1'in before['2278-06']['底稿范围']
    markers=rows('sources/cloud/markers-114.csv')
    assert len(markers)==9
    for r in markers:
        i,a,b=map(int,[r['旧页行'],r['起位'],r['止位']])
        assert r['编号']==K and sha(t[i][a-1:b])==r['原片段SHA256']
    assert t[862][59]=='“' and t[862][70:72]=='”。'
    assert sha(re.sub(r'\W+','',t[857]))==sha(t[862][60:70])
    assert len(src[Z][202])==417
    return src

def make_edges(doc,src):
    out=[]
    for k in (K,Z):
        d=doc[k]
        q=d['查询']['archived_snapshots']['closest']
        url=q['url'].replace('http://web.archive.org/','https://web.archive.org/')
        assert q['available'] and q['status']=='200'
        assert url.startswith('https://web.archive.org/web/'+q['timestamp']+'/')
        assert d['修订']==('9061'if k==K else '20874')
        for i,n in MAP[k].items():
            val=src[k][i]
            _,ln,sig,matches=next(r for r in d['定位']if r[0]==i)
            assert [n,len(val),sha(val),True,True]in matches and (ln,sig)==(len(val),sha(val))
            node,=[r for r in d['节点'] if r[1]=='p'and r[4]==[i]]
            assert not node[5] and sha(val+'\n')==node[3]
            out.append([k,i,n,ln,sig,node[0],node[1],node[2],node[3],d['修订'],d['页SHA256'],url])
        if k==K:
            div,=[r for r in d['节点']if r[0]==437]
            assert div[1:3]==['div',92] and div[4]==list(range(845,858,2))
            assert div[5]==[['p',len(src[K][i])+1]for i in div[4]]
            out.append([k,'845–857','531–537','','',437,'div',92,div[3],d['修订'],d['页SHA256'],url])
    return out

def amend(base,t):
    assert sha(base)==BEFORE
    lines=['']+base.decode().splitlines(keepends=True)
    assert len(lines)==122
    assert lines[87]==t[842][:62]+'。\n' and lines[89]==t[862][:55]+t[862][71:]+'\n'
    edits=[]
    for raw,history,n,pos,a,b,why in EDIT:
        s=lines[n].rstrip('\n')
        if n!=89:
            assert s==t[raw]
        v=pos-1
        assert s[v:v+len(a)]==a
        new=s[:v]+b+s[v+len(a):]
        assert new[:v]+a+new[v+len(b):]==s
        lines[n]=new+'\n'
        edits.append([K,raw,history,n,pos,a,b,why,sha(s),sha(new)])
    out=''.join(lines)
    assert [out.count(a)for a in NAMES]==[36,0,26,0]
    assert sha(out)==AFTER and len(''.join(out.split()))==4026
    return out.encode(),edits

def authenticate(doc,htmlpath):
    from lxml import html
    for k in (K,Z):
        html_bytes=(htmlpath/(k+'.html')).read_bytes()
        d=doc[k]
        outer=html.fromstring(html_bytes.decode()).get_element_by_id('mw-content-text')
        root=(outer.xpath('.//*[@class="mw-parser-output"]')or[outer])[0]
        text=root.text_content().splitlines()
        assert len(text)==d['行数'] and re.search(r'"wgRevisionId":(\d+)',html_bytes.decode())[1]==d['修订']
        nodes=root.xpath('.//p|.//h1|.//h2|.//h3|.//blockquote|.//li|.//pre|.//div')
        for i,tag,n,digest,anchors,children in d['节点']:
            el=nodes[i-1]
            assert el.tag==tag and sha(el.text_content())==digest
            assert [[a.tag,len(a.text_content())]for a in el.iterdescendants()if isinstance(a.tag,str)]==children
        for i,n,h,hits in d['定位']:
            for j,m,f,_,_ in hits:
                assert len(text[j-1])==m and sha(text[j-1])==f
        print(k,'页面字节相同'if sha(html_bytes)==d['页SHA256']else'页面字节有别，核对的段落及节点相同')

def check(args):
    src=loadref(args.original,args.public)
    def here(name):
        return list(csv.reader(io.StringIO((HERE/name).read_text(encoding='utf-8-sig'))))[1:]
    edits=here('mahjong-127.csv')
    assert len(edits)==len(EDIT)
    for r,e in zip(edits,EDIT):
        assert r[:8]==list(map(str,[K,*e]))
        if e[2]!=89:
            s=src[K][e[0]]
            assert sha(s)==r[8] and sha(s.replace(e[4],e[5]))==r[9]
    edges=here('boundaries-127.csv')
    assert [(r[0],r[1],r[2])for r in edges if r[6]=='p']==[(k,str(i),str(n)) for k in (K,Z)for i,n in MAP[k].items()]
    for r in edges:
        if r[6]=='p':
            s=src[r[0]][int(r[1])]
            assert len(s)==int(r[3])and sha(s)==r[4]and sha(s+'\n')==r[8]
    print('旧页及114标记9项相符，跨篇称谓及作者自注明确。两页段落',len(edges)-1,'处，分组1处。')
    if args.private:
        p=args.private
        root=args.batch or p/'cloud/127'
        doc=json.loads((root/'boundaries-127.json').read_text())
        assert edges==[list(map(str,r))for r in make_edges(doc,src)]
        if args.snapshots:
            authenticate(doc,args.snapshots)
        base=(p/'cloud/114'/K/'02 整理正文.txt').read_bytes()
        result,changes=amend(base,src[K])
        assert edits==[list(map(str,r))for r in changes]
        q=root/K
        assert (q/'00 存本.txt').read_bytes()==base
        assert (q/'02 整理正文.txt').read_bytes()==(q/'分章/001.txt').read_bytes()==result
        old,=(p/'library').glob('*总集/历史底稿/22xx/2278 *.txt')
        h=['']+old.read_text(encoding='utf-8-sig').splitlines()
        assert all(h[his].strip()==src[K][i]for i,his,n,*_ in EDIT if n!=89)
        old,=(p/'library').glob('*续校/仅可分卷或选篇/2294 */02*.txt')
        assert sha(old.read_bytes())==OTHER and old.read_text().splitlines()[114]==src[Z][202]
        rx=re.compile('不是麻将|临高启明同人系列|纪事本末|书友090822170836354|美妙生活中的不妙片段|周韦森|吴子俊|周伟森|吴子杰|哥们几个|一次普通的聚餐|大国重器|zoff',re.I)
        for tab in ('全书总表','八部制作清单','八部备份核验','公开稿件','底稿对照','逐集视频'):
            items=csvrows(git(p,'edcb3af918766169211c19db41ea84f2db571da1','records/audio/'+tab+'.csv'))
            assert not any(rx.search(str(r))for r in items)
        print(K,4026,AFTER,'四处姓名与一处标点可逆。2294末段417字相同，保留待核。')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ('original','public'):
        parser.add_argument(arg,type=Path)
    parser.add_argument('private',nargs='?',type=Path)
    parser.add_argument('--batch',type=Path)
    parser.add_argument('--snapshots',type=Path)
    check(parser.parse_args())
