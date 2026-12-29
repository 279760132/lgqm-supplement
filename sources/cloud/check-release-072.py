"""核第072批两篇旧号及近题线索，按固定来源复算。"""
from argparse import ArgumentParser
from hashlib import sha256
from difflib import SequenceMatcher
from pathlib import Path
from functools import lru_cache
from urllib.parse import unquote
import csv, re, subprocess

here=Path(__file__).resolve().parent
digest='d2b8a17fa703c0085402fdb1bc9a2d4befe92d12687a23a521cc5d80126b70a5'
orig={'2916': '25f63ba7d7a53a525e9171a566ef8ee3184d142792a49f01391a915b7e4af34d', '2922': '1d89b0932a3e4450cc0450bbb6c7e32528ada0049993b14be67146bffc5d659b'}
chosen={'2916': (1206, 5, 0, '9bccffe477463b747378b689923a4568bd49df62edf42806cb103c230ab0dd2f'), '2922': (1306, 1, 0, '1d89b0932a3e4450cc0450bbb6c7e32528ada0049993b14be67146bffc5d659b')}
a,b,c='2916','2922','S0826'
def check(ok,note):
    if not ok:raise ValueError(note)
def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
def sha(data):return sha256(data).hexdigest()
def pack(lines):return ('\n'.join(lines)+'\n').encode()
def norm(data):return ''.join(x for x in data.decode() if x.isalnum()).casefold()
def length(data):return len(''.join(data.decode().split()))
def clean(s):return s.strip().replace("'''","").replace("''","").replace("[[","").replace("]]","").strip()
def longest(x,y):return SequenceMatcher(None,norm(x),norm(y),autojunk=False).find_longest_match().size
@lru_cache(None)
def source(repo,ref,path):
    return subprocess.check_output(['git','-C',repo,'show',ref+':'+path]).decode().splitlines()
def fetch(repos,url,expected):
    name,ref,path,i,j=re.fullmatch(r'https://github.com/lzjluzijie/(lgqm|beichao|lgqm-sjk)/blob/([0-9a-f]{40})/([^#]+)#L(\d+)-L(\d+)', url).groups()
    lines=source(repos[name],ref,unquote(path))
    i,j=int(i),int(j)
    check(1<=i<=j<=len(lines),url)
    data=pack(lines[i-1:j])
    check(sha(data)==expected,url)
    return data,i
def clear_links(s):
    rule=r'\[([^\]]+)\]\(https?://[^)]+\)'
    bounds=[(z.start()+1,z.end(),len(z[1])) for z in re.finditer(rule,s)]
    check(bounds==[(457,730,4),(780,1043,2),(1493,1756,2)],'三处跳转标记边界')
    return re.sub(rule,r'\1',s)
def verify_posts(args,rows):
    repos={'lgqm':args.sources[0],'beichao':args.sources[1],'lgqm-sjk':args.sjk}
    n=0
    blocks={a:[],b:[]}
    known={}
    for x in rows:
        k=x['编号']
        data,i=fetch(repos,x['出处'],x['行段SHA256'])
        n+=1
        if x['镜像'] and args.sjk:
            alt,_=fetch(repos,x['镜像'],x['镜像SHA256'])
            check(norm(alt)==norm(data),x['出处']+' 镜像差异')
            n+=1
            if k==b and i==12:
                check(''.join(clear_links(alt.decode()).split())==clear_links(data.decode()).strip(),'镜像链接')
        if x['旧页取行']:
            ordinals=[int(j)-i for j in x['旧页取行'].split(',')]
            source_lines=data.decode().splitlines()
            check(all(0<=j<len(source_lines) for j in ordinals),x['出处'])
            part=pack(['\n\n'.join(clean(source_lines[j])for j in ordinals)])
            check(sha(part)==x['旧页去格式段SHA256'],x['出处']+' 旧页去格式')
            check(sha(part)==x['选段SHA256'] and length(part)==int(x['非空白字符']),x['出处']+' 选段')
            blocks[k].append(part)
        if k==b and x['用途']=='异署'and i==12:
            post=clear_links(data.decode().strip())
        if k==a and i==163:
            by=clean(data.decode().splitlines()[0])
        if x['用途']=='异题':
            known[k,i]=data.decode()
    for k,parts in blocks.items():
        ms=b'\n'.join(parts)
        check(sha(ms)==chosen[k][-1]and length(ms)==chosen[k][0],k+' 选本合并')
    check(sha((by+'\n\n').encode()+blocks[a][-1])==orig[a],a+' 总集还原')
    check(sha(blocks[b][0])==orig[b]and ''.join(blocks[b][0].decode().splitlines())==post,b+' 北朝与旧页同文')
    for k,i,j,name in [(b,212,252,'轻音体柔戴嫣萝'),(c,376,502,'一坛蒸馏水')]:
        title=next(x['作品']for x in rows if x['编号']==k)
        check(name in known[k,i] and title in known[k,i]and title in known[k,j],k+' 半年及年度列题')
    ref=next(x['出处'].split('/blob/')[1][:40]for x in rows if '/beichao/'in x['出处'])
    names={'盗泉子':100,'左右互撸李富贵':51,'轻音体柔戴嫣萝':0}
    pattern='^('+'|'.join(names)+') 于 .*发表了'
    match=subprocess.check_output(['git','-C',args.sources[1],'grep','-E',pattern,ref,'--','content/beichao']).decode().splitlines()
    check(len({line.split('.md:')[0]for line in match})==40,'同署帖数')
    for by,count in names.items():
        check(sum('.md:'+by+' 于 'in line for line in match)==count,by+' 发言头')
    print('固定来源行段',n,'处，北朝同名发言头、异署同文和两题分列均通过')
def check_inventory(cloud,archive):
    def idx(path):return {x['编号']:x for x in read(path)}
    base=idx(cloud/'release-033.csv')
    for tag in range(34,72):
        base.update(idx(cloud/f'release-additions-{tag:03}.csv'))
    del base['2868']
    for k in ['2108','2491','2591','2879']:
        base[k]['核稿批次']='038'
    check([k for k,x in base.items()if x['公开范围']=='正文及分章']==['2390'],'071 公开全文')
    check(sha((cloud/'text/2390/manuscript.txt').read_bytes())==base['2390']['选本SHA256'],'公开全文指纹')
    total=[len(base),0,0,0]
    @lru_cache(None)
    def pieces(tag,name):
        if tag=='013':name={'chapters':'ready-parts','annex':'ready-annex'}[name]
        path=cloud/f'{name}-{tag}.csv'
        return read(path) if path.exists()else []
    for k,x in base.items():
        tag=x['核稿批次']
        chapters=[p for p in pieces(tag,'chapters')if p['编号']==k]
        annex=[p for p in pieces(tag,'annex')if p['编号']==k]
        check(chapters,k+' 目录')
        total[1]+=sum(int(z['非空白字符'])for z in chapters)
        total[2]+=len(chapters)
        total[3]+=len(annex)
        if archive:
            folder=(archive/tag/'开工' if tag=='013'else archive/tag)/k
            ms=next(folder.glob('*整理正文.txt')).read_bytes()
            check(sha(ms)==x['选本SHA256'],k+' 私存选稿')
            for sub,rows in [('分章',chapters),('附录',annex)]:
                data=[q.read_bytes()for q in sorted((folder/sub).glob('*.txt'))]
                check([sha(v)for v in data]==[r['SHA256']for r in rows],k+' '+sub)
                if sub=='分章':check(b''.join(data)==ms,k+' 分件拼合')
    check(total==[750,6936378,3263,986],'071选本历史快照')
    print('071书目、字数、分件及附录',total,'另核私存',bool(archive))
def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument('--cloud',type=Path,default=here)
    p.add_argument('--sources',type=Path,nargs=2,metavar=('LGQM','BEICHAO'))
    p.add_argument('--sjk',type=Path)
    g=p.add_mutually_exclusive_group()
    g.add_argument('--library',type=Path)
    g.add_argument('--archive',type=Path)
    args=p.parse_args()
    if args.sjk and not args.sources:p.error('--sjk 与 --sources 一起使用')
    table=here/'release-072.csv'
    check(sha(table.read_bytes())==digest,'证据表变更')
    rows=read(table)
    check(len(rows)==21 and sum(bool(x['旧页取行'])for x in rows)==6,'证据与选段数')
    review=args.cloud/'review-072.csv'
    if review.exists():
        found=set()
        for x in read(review):
            k=x['编号']
            if k not in chosen:continue
            check(k not in found and (*[int(x[s])for s in ['非空白字符','分件数','附录数']],x['存本SHA256'])==chosen[k],k+' 当批选本')
            found.add(k)
        check(found==set(chosen),'审核缺号')
        print('两项当批审核记录通过')
    if (args.cloud/'release-additions-071.csv').exists():
        check_inventory(args.cloud,args.archive)
    print('公开证据表通过，6件正文、界线及异署，另核两处近题线索')
    if args.sources:verify_posts(args,rows)
    if args.library:
        def get(k):return next(args.library.glob('*总集/历史底稿/*xx/'+k+' *txt')).read_bytes()
        for k in orig:check(sha(get(k))==orig[k],k+' 总集')
        for j,size in [('2170',5),('2504',6),('2770',4),('2469',5),('2213',12)]:
            check(longest(get(b),get(j))==size,j+' 与2922同文')
        print('总集两稿及五份近题同文通过')
    if args.archive:
        for k in chosen:
            folder=args.archive/'072'/k
            raw=(folder/'00 存本.txt').read_bytes()
            ms=(folder/'02 整理正文.txt').read_bytes()
            check(sha(raw)==orig[k]and sha(ms)==chosen[k][-1],k+' 当批档案')
            parts=sorted((folder/'分章').glob('*.txt'))
            check(len(parts)==chosen[k][1]and b''.join(q.read_bytes()for q in parts)==ms,k+' 分章')
            for x in rows:
                if x['编号']!=k or not x['旧页取行']:continue
                segment=pack(ms.decode().splitlines()[int(x['选起'])-1:int(x['选止'])])
                check(sha(segment)==x['选段SHA256'],k+' 选段')
        print('两份存本和六个分件通过')
if __name__=='__main__':main()
