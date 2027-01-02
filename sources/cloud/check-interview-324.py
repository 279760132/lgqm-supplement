"""第324批 S0775。只读复原两种原稿、核两件选本及史述词例。"""
import argparse,csv,io,hashlib,subprocess
from pathlib import Path
from urllib.parse import quote
if not __debug__:raise SystemExit('请开启断言')
PUB='42e13a9a460513d86c3dc1a71ab07c5454edde2d'
WIKI='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
OLD='d29d8786b9de593f6ac37de641cff78397b115b5be84d85072bf87819e13b5bb'
NEW='0470fdd4e36fe73aa0b6ec415bc6e33524531c3a22dc02ac43e12d83a0001274'
HOME=Path(__file__).resolve().parent
KEY='S0775'
TITLE='临高时报头版头条：熊文灿等7名甲级战犯伏法认罪'
def sha(b):return hashlib.sha256(b if isinstance(b,bytes) else b.encode()).hexdigest()
def get(repo,rev,f):return subprocess.check_output(['git','-C',str(repo),'show',rev+':'+f])
def read(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def compare(rs,expected):assert rs==[{k:str(v)for k,v in r.items()}for r in expected]
def build(p,v,w):
    def tab(f):return read(get(p,PUB,f+'.csv'))
    catalog={r['编号']:r for r in tab('sources/cloud/catalog')}
    assert catalog[KEY]['存本SHA256']==OLD and catalog[KEY]['分类']=='B'
    jobs={r['编号']:r for r in tab('production/list')}
    assert jobs[KEY]['版本指纹']==OLD[:12] and jobs[KEY]['可开始制作']=='待核'
    assert all(jobs[KEY][x]=='未见' for x in ['已生成音频','已制成视频','已上传B站'])
    assert not jobs[KEY]['制作范围'] and not jobs[KEY]['BV']
    d=v/'cloud/037'/KEY
    def wiki(name):return get(w,WIKI,'data/wikitext/'+name+'.txt')
    out=[]
    def point(name,i,phrase,reason):
        b=wiki(name);l=b.decode().splitlines()[i-1];assert l.count(phrase)==1
        out.append(dict(题名=name,旧页行=i,起列=l.index(phrase)+1,定位=phrase,对照范围=reason,行SHA256=sha(l),旧页SHA256=sha(b),来源=f'https://github.com/lzjluzijie/lgqm/blob/{WIKI}/data/wikitext/{quote(name)}.txt#L{i}'))
    b=wiki(TITLE);assert b==(d/'对照/旧页.txt').read_bytes()
    ls=b.decode().splitlines()
    for i,word,note in [(10,'战忽局一处','旧页署名'),(11,'5346542093','贴吧题目与主题号'),(26,'完结情况','标完结'),(40,'启明星报记者','采访人身份按内文保留'),(48,'大家好！启：','招呼后转回提问，按037拆行'),(62,'其余省缺待定','名单按原注'),(68,'16XX年','年份不补'),(68,'X人','人数不补'),(72,'骄傲自满、**轻敌的思想','唯一双星，旧页303至304位'),(72,'忽视了地主阶级猖狂反扑的危险','解释轻敌的后果')]:
        point(TITLE,i,word,note)
    assert '2017-09-28' in ls[18] and '2017-09-29' in ls[19] and ls[25].strip().endswith('= 完结')
    point('梧州大战',197,'骄傲轻敌','同平台另一作有此说法，未与骄傲自满并列')
    point('财经篇 呵护无限可能的萌芽',394,'麻痹大意','旧库贴吧题页也有麻痹明文，不认定全站遮词')
    t='\n\n'.join(ls[i-1].replace("'"*3,'') for i in [40,46,48,50,52,54,56,58,62,64,66,68,70,72])+'\n'
    assert t.encode()==(d/'00 存本.txt').read_bytes()
    old=t.replace('大家好！启：','大家好！\n\n启：')
    assert sha(old)==OLD and old.encode()==(d/'02 整理正文.txt').read_bytes()
    rows=old.splitlines()
    assert len(rows)==29 and rows[18].count('省缺待定')==2 and '同上'in rows[18]
    assert rows[24][108:110]=='XX' and rows[24][435]=='X'
    assert rows[28][296:298]=='**' and old.count('*')==2
    assert rows[28].index('骄傲自满、')==291
    wb=next(r for r in tab('sources/cloud/wayback-121')if r['编号']==KEY)
    assert wb['修订号']=='16778' and wb['快照行']=='42'
    assert wb['快照行SHA256']==sha(rows[28]) and wb['旧行SHA256']==sha(ls[71])
    curr=old.replace('**','麻痹')
    assert curr.replace('骄傲自满、麻痹轻敌','骄傲自满、**轻敌')==old
    assert sha(curr)==NEW and len(''.join(curr.split()))==2227
    edits=[dict(编号=KEY,行=29,首位=297,末位=298,原形='**',编辑推校='麻痹',等级='文义和句式推校，非本篇未遮原字',原行SHA256=sha(rows[28]),校行SHA256=sha(curr.splitlines()[28]),原稿SHA256=OLD,选本SHA256=NEW)]
    files=[f.read_bytes()for f in sorted((d/'分章').glob('*.txt'))]
    assert len(files)==2 and b''.join(files)==old.encode()
    chapters=read((d/'目录.csv').read_bytes())
    assert [sha(f) for f in files]==[r['SHA256'] for r in chapters]
    files[1]=files[1].replace(b'**','麻痹'.encode());chapters[1]['SHA256']=sha(files[1])
    assert b''.join(files)==curr.encode()
    terms=[KEY,'战忽局一处','临高时报','甲级战犯','伏法认罪','5346542093','启明星报记者','熊文灿等','熊文灿',OLD[:12],NEW[:12]]+[sha(f)[:12] for f in files]
    refs=[f for f in (v/'records/audio').glob('*') if f.suffix in ['.csv','.json']]
    assert len(refs)==7
    for f in refs:
        txt=f.read_text(encoding='utf-8-sig')
        assert not [x for x in terms if x in txt],f.name
    return {'interview-324.csv':edits,'locations-324.csv':out},chapters,files,curr.encode()
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    for arg in ['public','private','wiki']:ap.add_argument(arg,type=Path)
    ap.add_argument('--draft',type=Path)
    ap.add_argument('--refs',type=Path,help='可选，四份091词例固定Git对象所在目录')
    a=ap.parse_args();tables,chapters,parts,body=build(a.public,a.private,a.wiki)
    for name,rows in tables.items():compare(read((HOME/name).read_bytes()),rows)
    if a.draft:
        file=a.draft/'02 整理正文.txt';folder=a.draft/'分章'
        compare(read((a.draft/'目录.csv').read_bytes()),chapters)
    else:
        root=a.public/'sources/cloud/text'/KEY;file=root/'manuscript.txt';folder=root/'chapters'
        compare([r for r in read((HOME/'chapters-324.csv').read_bytes())if r['编号']==KEY],chapters)
    assert file.read_bytes()==body and [f.read_bytes()for f in sorted(folder.glob('*.txt'))]==parts
    if a.refs:
        for r in read((HOME/'terms-324.csv').read_bytes()):
            b=(a.refs/r['缓存文件']).read_bytes()
            assert sha(b)==r['文件SHA256']
            assert subprocess.check_output(['git','hash-object','--stdin'],input=b).decode().strip()==r['Git对象']
            l=b.decode('utf-8-sig').splitlines()[int(r['行'])-1]
            assert sha(l)==r['行SHA256'] and l.index(r['词例'])+1==int(r['起列'])
        print('四个史述与通报对象校验通过')
    print(KEY,'两件相接，037稿可逆恢复，2227个非空白字符',sha(body))
