"""S0743 复核。只读本地文本和历史 Git 对象，不访问网络。"""
import argparse,csv,hashlib,io,json,re,subprocess,unicodedata
from pathlib import Path

if not __debug__:raise SystemExit('请启用断言')
HERE=Path(__file__).resolve().parent
BASE='7204f9e0e42dcab271ea730fa4994670f91cf4c4'
K='S0743'
TITLE='农民工的儋州流放生活'
AUTHOR='没事乱溜达'
def h(b):return hashlib.sha256(b.encode()if isinstance(b,str)else b).hexdigest()
def norm(t):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',t).casefold())
def parse(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def read(p):return parse(p.read_bytes())
def one(seq):
 item,=seq
 return item
def historical(p,name):return subprocess.check_output(['git','-C',str(p),'show',BASE+':'+name])
def project(v,p,cat,jobs,body):
    root=v/'records/audio'
    tables={path.name:read(path)for path in root.glob('*.csv')}
    tables['投稿记录']=json.loads((root/'投稿记录.json').read_text())
    tables['成品排重']=read(one(v.glob('*/*复核/成品排重.csv')))
    tables['旧排除']=read(one(v.glob('*/*十四辑/已制核查.csv')))
    tables['制作候选与排除']=[r for r in read(one(v.glob('*/*复核/制作候选与排除.csv'))) if r['安排']in ('已有成品记录','与正篇重合，单列留档','平行版本','异文留档')]
    assert len(tables)==10
    tables['历史总目']=parse(historical(p,'catalog.csv'));tables['云端目录']=list(cat.values());tables['制作总表']=list(jobs.values())
    audit=[['编号','项目范围','记录数','题名及指纹相关','另见账号字样行数','说明']]
    names={K:[TITLE,'农民工的澹州流放生活','儋州流放','启航儋州','周春富','768413','12173022','12174655','12236647','12970679',h(body)[:12]]}
    for name,table in sorted(tables.items()):
        seq=[(r.get('编号',r.get('卷号','其他')),norm(str(r)))for r in table]
        for k,keys in names.items():
            auth=AUTHOR
            hits=[j for j,t in seq if any(w in t for w in keys)]
            by=[j for j,t in seq if auth in t and not any(w in t for w in keys)]
            assert hits==([K]if name=="制作总表"else[])
            assert sorted(by)=={"云端目录":["N0023","N0024","N0035"],"制作总表":["N0023"]}.get(name,[])
            audit.append([k,name,len(table),'、'.join(hits)or'无',len(by),'按题名、关键词、作者、人物、帖号及指纹'])
    return audit
def longest(s,t):
    low=0;high=min(len(s),len(t))+1
    while high-low>1:
        n=(high+low)//2;index={s[j:j+n] for j in range(len(s)-n+1)}
        if any(t[j:j+n]in index for j in range(len(t)-n+1)):low=n
        else:high=n
    return low

DIGEST='02ae7899aaeef116b3728526a759b9238091013e46126d00d184fb00d17cf910'
import gzip
from collections import Counter
AA='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
BB='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
URL=f'https://github.com/lzjluzijie/beichao/blob/{AA}/content/beichao/768413.md#L'
TEXT={
 1:('接到任命（拟题）',[14,16],[14,16]),
 7:('督工谈话（拟题）',[56,60,64,72],[54,56,58,62]),
 74:('海南往事（拟题）',[992,994,996],[856,858,860]),
 113:('启航儋州',list(range(1366,1389,2)),list(range(1174,1197,2)))}
NOTES={
 1:('原帖声明',[12],[12]),8:('写作进度',[82],[70]),10:('故事时间答复',[106],[90]),
 24:('任命设定',[296],[252]),76:('讨论补充',[1012],[874]),77:('后续设想',[1022],[882]),
 79:('环境及构思',[1048,1050,1052,1054],[904,906,908,910]),80:('拟选时机',[1060],[916]),
 106:('讨论及续写说明',[1304],[1120]),115:('更新说明',[1410],[1214])}
def strip(t):return ''.join(t.split())
def raw_check(path):
    from lxml import html
    def extract(p,i=0):
        tree=html.fragment_fromstring(p['content'],create_parent='div')
        for e in tree.xpath('.//div[@class="quote"]|.//blockquote|.//i[@class="pstatus"]'):e.drop_tree()
        parts=([e.text_content()for e in tree.xpath('./p')]if i==7 else tree.text_content().splitlines())
        return [s.strip() for s in parts if s.strip()]
    cnt=Counter();other=[];author_titles=[];worker=set()
    with gzip.open(path,'rb') as stream:
        for line in stream:
            if b'107140'not in line:continue
            z=json.loads(line);tid=z['tid']
            if tid==768413:topic=z
            if z['author']==107140 and re.search('儋州|周春富|流放|农民工|澹州|启航',z['title']):author_titles.append(tid)
            for p in z['posts']:
                if p['uid']!=107140:continue
                cnt[tid]+=1
                if tid==768413:continue
                t='\n\n'.join(extract(p))
                if re.search('周春富|启航儋州|儋州流放|流放生活|周春福|大只周|邻昌礁',t):other.append((tid,p['pid']))
                if '农民工'in t:worker.add(tid)
    assert sorted(other)==[(759985,12976949),(793843,12933342),(794940,12967221)]
    assert sorted(author_titles)==[723209,768413,793843] and worker=={699480,793178}
    assert len(cnt)==679 and sum(cnt.values())==6509
    ps=topic['posts'];assert len(ps)==topic['post_count']+1==115 and topic['author']==107140 and topic['title']=='非主流同人：'+TITLE
    assert len({p['pid']for p in ps})==115
    mine={i:p for i,p in enumerate(ps,1)if p['uid']==107140}
    assert [i for i,p in mine.items()if 'blockquote'not in p['content']]==[1,7,8,74,80,113]
    rows=[['编号','帖内序','PID','发文时间','最后编辑','北朝行','次导出行','归属','纯文SHA256']]
    files={};ls=[]
    for i,p in mine.items():
        lines=extract(p,i);text='\n\n'.join(lines)+'\n'
        if '周春富'in text:ls.append(i)
        root=html.fragment_fromstring(p['content'],create_parent='div')
        if i in TEXT:
            imgs=root.xpath('.//img')
            assert [(re.search(r'aid=(\d+)',e.get('file'))[1],e.get('alt'))for e in imgs]==([('663220',''),('663219','')]if i==7 else[])
            if i==7:
                assert [len([e for e in img.xpath('preceding::p')if e.text_content().strip()])for img in imgs]==[3,4]
        role='及'.join([f'{label}{list(group).index(i)+1}' for label,group in [('正文',TEXT),('附录',NOTES)]if i in group])or'讨论答复'
        edited=''.join(e.text_content().strip().split(' 于 ')[-1].removesuffix(' 编辑')for e in root.xpath('.//i[@class="pstatus"]'))
        if i in TEXT or i in NOTES:files[f'原件/{p["pid"]}.txt']=text.encode()
        rows.append([K,i,p['pid'],p['post_time'],edited,0,0,role,h(text)])
    assert ls==list(TEXT)
    return rows,files

def read_export(repo,ver,part):
    data=subprocess.check_output(['git','-C',str(repo),'show',ver+':content/'+part+'/768413.md'])
    lines=['']+data.decode().splitlines()
    pos=[0]+[i for i,t in enumerate(lines)if re.search(r' 于 20..-\d+-\d+ \d+:\d+:\d+ 发表了：',t)]
    assert len(pos)==116 and sum(lines[j].startswith(AUTHOR+' 于 ')for j in pos)==58
    return lines,pos
def sources(archive,bc,sjk):
    posts,files=raw_check(archive)
    a,ha=read_export(bc,AA,'beichao');b,hb=read_export(sjk,BB,'9025')
    for row in posts[1:]:
        k,i,pid,when,ed,*_=row
        assert a[ha[i]]==b[hb[i]]==f'{AUTHOR} 于 {when} 发表了：'
        row[5:7]=ha[i],hb[i]
        if i in TEXT:assert ed and ed in a[ha[i]+2]and ed in b[hb[i]+2]
    for doc,places in [(a,[68,76]),(b,[60,64])]:
        assert [re.search(r'aid=(\d+)',doc[n])[1]for n in places]==['663220','663219']
    for i,row in ((r[1],r)for r in posts[1:]if r[1]in TEXT or r[1]in NOTES):
        aa=[];bb=[]
        for group in (NOTES,TEXT):
            if i in group:
                _,l,r=group[i]
                aa.extend(a[j].split(' 编辑 ',1)[-1]if j==12 else a[j]for j in l)
                bb.extend(re.split('编辑 *',b[j],1)[-1]if j==12 else b[j]for j in r)
        assert strip(''.join(aa))==strip(''.join(bb)),i
        assert ('\n\n'.join(aa)+'\n').encode()==files[f'原件/{row[2]}.txt'],i
    assert [(x,y)for _,u,w in TEXT.values()for x,y in zip(u,w)if a[x]!=b[y]]==[(x,y)for _,u,w in TEXT.values()for x,y in zip(u,w)if len(a[x])!=len(b[y])]
    assert sum(a[x]!=b[y]for _,u,w in TEXT.values()for x,y in zip(u,w))==8
    return posts,files

def tab(rows):
    fp=io.StringIO(newline='');csv.writer(fp,lineterminator='\n').writerows(rows)
    return fp.getvalue().encode('utf-8-sig')
def pack(posts,originals,v,p):
    rows={int(r[1]):r for r in posts[1:]}
    assert len(rows)==58 and [int(rows[j][2])for j in TEXT]==[12173022,12174655,12236647,12970679]
    files=dict(originals);out={}
    index=[['编号','顺序','分件名','起行','止行','非空白字符','SHA256','来源']]
    notes=[['编号','顺序','分件名','非空白字符','SHA256','来源']]
    align=[['编号','分件','PID','合稿行','北朝行','次导出行','次导出多空白','非空白字符','逐行SHA256不含换行','校核']]
    joined=b'';n=1
    for collection,kind in [(TEXT,'分章'),(NOTES,'附录')]:
        for j,(i,(title,aa,bb)) in enumerate(collection.items(),1):
            _,_,pid,when,edited,src,_,role,digest=rows[i]
            unit=originals[f'原件/{pid}.txt']
            assert h(unit)==digest
            parts=unit.decode().rstrip('\n').split('\n\n')
            if i==1:parts=parts[1:]if kind=='分章'else parts[:1]
            assert len(aa)==len(parts)==len(bb)
            text='\n\n'.join(parts)+('\n\n'if kind=='分章'and j<4 else'\n')
            data=text.encode()
            files[f'{kind}/{j:03d}.txt']=data
            record=[K,j,title,len(strip(text)),h(data),URL+str(src)]
            if kind=='分章':
                joined+=data;m=n+len(text.splitlines())-1
                index.append(record[:3]+[n,m]+record[3:])
                for offset,(item,x,y)in enumerate(zip(parts,aa,bb)):
                    tip={64:'段后图663220，图无说明',72:'段后图663219，图无说明',992:'第2至3位疑用字，保留',994:'第121位起回指照片',1366:'原题',1386:'第121至123位疑衍，保留',1388:'末段离港'}.get(x,'')
                    align.append([K,j,pid,n+offset*2,x,y,{994:4,996:2,1370:8,1372:1,1376:2,1378:2,1382:2,1388:2}.get(x,0),len(strip(item)),h(item),tip])
                n=m+1
            else:
                notes.append(record)
                if i==1:assert '谢绝' in text and '引用转载'in text and '扮演者'in text
    s=joined.decode()
    assert len(strip(s))==2477 and len(s.splitlines())==41
    assert s.count('"')==8 and s.count('“')==s.count('”')==4
    assert not re.search('[*★�]',s)and len({t for t in s.splitlines()if t})==21
    assert s.splitlines()[12][1:3]=='凡是'and s.splitlines()[14][120:122]=='照片'and s.splitlines()[38][120:123]=='限闲置'
    files.update({'00 存本.txt':joined,'02 整理正文.txt':joined,'目录.csv':tab(index),'附录目录.csv':tab(notes)})
    cat={r['编号']:r for r in parse(historical(p,'sources/cloud/catalog.csv'))}
    jobs={r['编号']:r for r in parse(historical(p,'production/list.csv'))}
    assert K not in cat and jobs[K]['作品']==TITLE and [jobs[K][x]for x in ['可开始制作','已生成音频','已制成视频','已上传B站']]==['否','未见','未见','未见']
    audit=project(v,p,cat,jobs,joined)
    rel=[['编号','同署另作','题名','选本SHA256','最长归一同文']]
    for k in ('N0023','N0024','N0035'):
        b=(p/'sources/cloud/text'/k/'manuscript.txt').read_bytes()
        assert h(b)==cat[k]['存本SHA256'] and cat[k]['署名']==AUTHOR
        rel.append([K,k,cat[k]['作品'],h(b),longest(norm(s),norm(b.decode()))])
    out={'danzhou-posts':posts,'danzhou-project':audit,'danzhou-map':align,'danzhou-author':rel}
    return files,out
def check(v,p,d,src=None):
    if src:posts,orig=sources(*src)
    else:
        with (HERE/'danzhou-posts-246.csv').open(encoding='utf-8-sig',newline='')as f:posts=list(csv.reader(f))
        orig={f'原件/{r[2]}.txt':(d/f'原件/{r[2]}.txt').read_bytes()for r in posts[1:]if int(r[1]) in set(TEXT)|set(NOTES)}
    files,tables=pack(posts,orig,v,p)
    for name,data in files.items():
        if name.endswith('.csv'):assert parse(data)==read(d/name),name
        else:assert (d/name).read_bytes()==data,name
    for name,table in tables.items():assert parse(tab(table))==read(HERE/(name+'-246.csv')),name
    assert h(files['02 整理正文.txt'])==DIGEST
    print('S0743 4件逐字节合卷，2477字，10附记及13个作者发文纯文本核合。'+('北朝原归档和两导出另核。'if src else'仅核私档及项目记录。'))
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('private',type=Path);ap.add_argument('public',type=Path)
    ap.add_argument('--candidate',type=Path)
    ap.add_argument('--source',type=Path,nargs=3,metavar=('THREADS.GZ','BEICHAO','LGQM-SJK'))
    opt=ap.parse_args()
    check(opt.private,opt.public,opt.candidate or opt.private/'cloud/246'/K,opt.source)
