"""核第068批末目录转存、历史主线目录与第069批2275同源证据。"""
import io
from collections import Counter
import argparse
import csv
from collections import defaultdict
from functools import lru_cache
from hashlib import sha256
import html
from pathlib import Path
import re
import subprocess
from urllib.parse import unquote

here = Path(__file__).resolve().parent
legacy_id='1a5f08012ee11fd8f0dbd1486971fd472598b3e94eb80f2c87abb82222887e12'
evidence_id='71343108adaabb2726cd59301436afdde822ea9323de2672ca4c75a31b50e222'
ready_id='758c3b5b934a22ab43a1549e03d6b9207a15f623013406bbd80babebc77cbc7c'
ref='1405a0760204e78a820105f392ed8e6fde1689b2'
original='7cc6e09250e285efda9a0b1716ddc2a23cd43fa020c991eaa4165cf6810d1040'
selected='9556a87f07be5640b56758b11ebdb35f1b65b5f7e70a4fa52e89f2fb7ee401cd'
def check(ok,note):
    if not ok:
        raise ValueError(note)

def sha(b):
    return sha256(b).hexdigest()

def norm(t):
    return ''.join(c for c in t if c.isalnum()).casefold()

@lru_cache(None)
def rows(p):
    with p.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))

def by_id(data):
    return {x['编号']:x for x in data}

def snapshot(cloud):
    index = by_id(rows(cloud/'release-033.csv'))
    for n in range(34,69):
        index.update(by_id(rows(cloud/f'release-additions-{n:03}.csv')))
    check(by_id(rows(cloud/'review-048.csv'))['2868']['分类']=='G','2868 退选')
    del index['2868']
    index = {k:dict(v,旧署=v['署名']) for k,v in index.items()}
    for k in ('2108','2491','2591','2879'):
        r = by_id(rows(cloud/'review-038.csv'))[k]
        check(r['存本SHA256']==index[k]['选本SHA256'],k+' 分署选本')
        index[k].update(核稿批次='038',署名=r['署名'])
    for k in ('S0786','S0787','S0788','S0789'):
        r = by_id(rows(cloud/'release-042.csv'))[k]
        check(r['选本SHA256']==index[k]['选本SHA256'],k+' 日报选本')
        index[k]['署名'] = r['现署名']
    r = by_id(rows(cloud/'release-046.csv'))['2246']
    check(r['批前存本SHA256']==index['2246']['选本SHA256'],'2246 署名')
    index['2246']['署名'] = r['本批署名']
    return index

@lru_cache(None)
def tables(cloud,tag,group):
    key = ('ready-parts' if group=='分章' else 'ready-annex') if tag=='013' else ('chapters' if group=='分章' else 'annex')
    p = cloud/f'{key}-{tag}.csv'
    found = defaultdict(list)
    if p.exists():
        for x in rows(p):
            found[x['编号']].append(x)
    return found

def public_state(cloud):
    root=cloud.parents[1]
    same=sha((cloud/'ready.csv').read_bytes())==ready_id
    if not same and subprocess.run(['git','-C',root,'cat-file','-e',ref+'^{commit}'],capture_output=True).returncode:
        return None
    @lru_cache(None)
    def text(path):
        if same:return (root/path).read_text(encoding='utf-8-sig')
        return subprocess.check_output(['git','-C',root,'show',ref+':'+path]).decode('utf-8-sig')
    def get(path):return by_id(csv.DictReader(io.StringIO(text(path))))
    ready=get('sources/cloud/ready.csv')
    cat=get('sources/cloud/catalog.csv')
    prod=get('production/list.csv')
    check(ready.keys()=={k for k,x in cat.items()if x['分类']=='A'}=={k for k,x in prod.items()if x['可开始制作']=='是'},'068资格不一致')
    return ready,cat,prod,text

def holdings(cloud,state,archive):
    index=snapshot(cloud)
    if state:check(index.keys()==state[0].keys(),'068转公书目缺漏')
    total=[0,0,0,0]
    for k,x in index.items():
        tag=x['核稿批次']
        chap=tables(cloud,tag,'分章')[k]
        annex=tables(cloud,tag,'附录')[k]
        count=sum(int(r['非空白字符'])for r in chap)
        check(bool(chap),k+' 无分件')
        total=[x+y for x,y in zip(total,[1,count,len(chap),len(annex)])]
        if state:
            row=state[0][k];pr=state[2][k]
            check(row['署名']==x['署名'] and row['作品']==x['作品']==pr['作品'],k+' 书目')
            check(int(row['非空白字符'])==count and row['存本SHA256']==x['选本SHA256'] and row['存本SHA256'].startswith(pr['版本指纹']) and len(pr['版本指纹'])>=12,k+' 选本')
            page=html.unescape(state[3]('sources/cloud/ready/'+tag+'.md'))
            section=page.split('\n## '+k+'\n')[1].split('\n## ')[0]
            check(all(row[t] in section for t in ('作品','署名','存本SHA256','来源')),k+' 目录')
        if archive:
            root=(archive/tag/'开工' if tag=='013'else archive/tag)/k
            ms=next(root.glob('*整理正文.txt')).read_bytes()
            check(sha(ms)==x['选本SHA256']and len(''.join(ms.decode().split()))==count,k+' 正文')
            for group,parts in [('分章',chap),('附录',annex)]:
                paths=sorted((root/group).glob('*.txt'))
                data=[p.read_bytes()for p in paths]
                check(len(paths)==len(parts) and all(int(p.stem)==int(z['顺序']) and sha(b)==z['SHA256']for p,b,z in zip(paths,data,parts)),k+group)
                if group=='分章':check(b''.join(data)==ms,k+' 分章合并')
    check(total==[744,6901762,3230,972],'068快照合计')
    check([k for k,x in index.items()if x['公开范围']=='正文及分章']==['2390'],'068公开范围')
    package=cloud/'text/2390'
    check(sha((package/'manuscript.txt').read_bytes())==index['2390']['选本SHA256'],'2390')
    for row in tables(cloud,'024','分章')['2390']:
        check(sha((package/'chapters'/('%03d.txt'%int(row['顺序']))).read_bytes())==row['SHA256'],'2390分章')
    print('068书目、字符、分章及附录',total,'另核当期名册',bool(state),'私存',bool(archive))

def legacy(cloud,state,library):
    p=here/'legacy-069.csv'
    check(sha(p.read_bytes())==legacy_id,'旧目录组指纹')
    for row in rows(p):
        name=row['历史目录']
        if name=='十四辑':
            source=rows(cloud.parent/'reading-collection-14.csv')
            group={x['编号']:x['校读正文 SHA-256']for x in source}
            if library:check(rows(next(library.glob('*十四辑/合并校读426份.csv')))==source,'十四辑公私对表')
        elif library:
            folder=next(library.glob('*底稿'+name+'/主线可开工'))
            group={f.parent.name.split(' ')[0]:sha(f.read_bytes())for f in folder.glob('*/02 正文.txt')}
        else:continue
        check(len(group)==int(row['条数']),name+' 数量')
        check(sha(''.join(k+'\t'+group[k]+'\n'for k in sorted(group)).encode())==row['历史组SHA256'],name+' 稿件')
        if state:
            catalog,production=state[1:3]
            check(group.keys()<=production.keys(),name+' 旧号漏载')
            extra=sorted(group.keys()-catalog.keys())
            check(','.join(extra)==row['仅在制作表的已制编号'] and all(production[k]['已生成音频']=='是'for k in extra),name+' 旧号')
            stats=Counter(catalog[k]['分类'] if k in catalog else '项目已制' for k in group)
            check(all(stats[z]==int(row[z])for z in (*'ABCDEFGH','项目已制')),name+' 分类')
        print(name,len(group),'项')

def sources(args):
    p=here/'release-069.csv'
    check(sha(p.read_bytes())==evidence_id,'定位表')
    if not args.sources:return
    repos={'lgqm':args.sources[0],'beichao':args.sources[1],'lgqm-sjk':args.sjk}
    @lru_cache(None)
    def read(repo,commit,path):
        return subprocess.check_output(['git','-C',repo,'show',commit+':'+unquote(path)]).decode().splitlines()
    evidence={}
    for x in rows(p):
        repo,commit,path,i,j=re.fullmatch(r'https://github.com/lzjluzijie/(beichao|lgqm|lgqm-sjk)/blob/([0-9a-f]{40})/(.+)#L(\d+)-L(\d+)',x['出处']).groups()
        if not repos[repo]:continue
        lines=read(repos[repo],commit,path)[int(i)-1:int(j)]
        check(sha(nl(lines))==x['行段SHA256'],x['出处'])
        evidence[repo,Path(unquote(path)).stem,int(i)]=lines
    def w(i):return evidence['lgqm','土著军工的努力，郑家篇',i]
    raw=w(38)+['']+w(64)
    check('pagebreak' in w(60)[0] and len(raw)==45 and raw[:3]==evidence['beichao','704779',4][-3:],'篇章分界')
    check(sha(nl(raw))==original,'旧页与总集')
    check(raw[42].count('钱太冲')==1 and raw[44].count('钱太冲')==4 and ''.join(raw[:42]).count('钱太聪')==13,'姓名异文')
    for i,l,r,z in [(7,116,117,''),(11,35,36,'花'),(11,101,102,'回'),(25,96,98,''),(29,26,27,'边'),(31,8,9,''),(35,20,22,'告诉'),(35,104,105,''),(41,24,25,'')]:
        t=raw[i-1];raw[i-1]=t[:l]+z+t[r:]
    check(sha(nl(raw))==selected,'选本文字')
    print('许可及两件来源',len(evidence),'处，旧稿与校订稿复算相合')

def nl(ls):return ('\n'.join(ls)+'\n').encode()
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cloud',type=Path,default=here)
    p.add_argument('--sources',type=Path,nargs=2,metavar=('LGQM','BEICHAO'))
    p.add_argument('--sjk',type=Path)
    g=p.add_mutually_exclusive_group()
    g.add_argument('--library',type=Path)
    g.add_argument('--archive',type=Path)
    args=p.parse_args()
    if args.sjk and not args.sources:p.error('--sjk 须与 --sources 一起使用')
    archive=args.library.parent/'cloud'if args.library else args.archive
    state=public_state(args.cloud)
    holdings(args.cloud,state,archive)
    legacy(args.cloud,state,args.library)
    sources(args)
    review=args.cloud/'review-069.csv'
    if args.library:
        check(sha(next(args.library.glob('*总集/历史底稿/22xx/2275 *txt')).read_bytes())==original,'2275原号')
    if review.exists():
        row=by_id(rows(review))['2275']
        check(row['存本SHA256']==selected and row['分件数']=='2' and row['非空白字符']=='2707','2275批次选本')
        if archive:
            d=archive/'069/2275'
            check(sha((d/'00 存本.txt').read_bytes())==original,'2275存本')
            full=(d/'02 整理正文.txt').read_bytes()
            check(sha(full)==selected and b''.join(x.read_bytes()for x in sorted((d/'分章').glob('*.txt')))==full,'2275分件')
        print('2275归档记录通过')
if __name__=='__main__':main()
