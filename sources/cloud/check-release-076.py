"""核第076批四题拟史、异本与第075批末公开范围。"""
from argparse import ArgumentParser
from hashlib import sha256
from difflib import SequenceMatcher
from pathlib import Path
from functools import lru_cache
from urllib.parse import unquote
import csv, re, subprocess

here=Path(__file__).resolve().parent
digest='221f3991e076e0a472bd9ba24ab1d2ae16bf2ede143aee23477720b4c7fe4047'
orig={'S0833': '558e4fb8c0992efa1b433edc33b863c03c2217d5972b6091d4fdebdbde7b9207'}
chosen={'S0833': (2032, 4, 4, '0362e437ff48f7258f2a47ce0610bf358874296cfee02d5ac633e58531bd119f')}
annexes={'S0833': ['846c96c1fa9877d55b7e7700756f5059f31d11df00fb021eed8f5379defe44fd', '62aaf42735277fc2c817ed5daefa61ab01727f65339f3138d116d9d9d9d10049', '7bb3726e6247ee648fde2b407df8f63ea8ea4c5ff4d5ba09c65293b363165567', '5b89d93763596b104ca9f1509f1f31bc4212d1a75db8a2a33ef919291701d232']}
a,b='S0833','2110'
def check(ok,note):
    if not ok:raise ValueError(note)
def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
def sha(data):return sha256(data).hexdigest()
def pack(lines):return ('\n'.join(lines)+'\n').encode()
def norm(data):return ''.join(x for x in data.decode() if x.isalnum()).casefold()
def length(data):return len(''.join(data.decode().split()))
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
def verify_sources(args,rows):
    repos={'lgqm':args.sources[0],'beichao':args.sources[1],'lgqm-sjk':args.sjk}
    count=0
    blocks={k:[]for k in chosen}
    source_segments={}
    for x in rows:
        k=x['编号']
        data,i=fetch(repos,x['出处'],x['行段SHA256'])
        count+=1
        if x['镜像']:
            if args.sjk:
                alt,_=fetch(repos,x['镜像'],x['镜像SHA256'])
                check(norm(alt)==norm(data),x['出处']+' 镜像')
                count+=1
        if x['旧页取行']:
            ix=[int(t)-i for t in x['旧页取行'].split(',')]
            lines=data.decode().splitlines()
            check(all(0<=j<len(lines)for j in ix),k+' 行号')
            part=pack(['\n\n'.join(lines[j].strip("= ")for j in ix)])
            check(sha(part)==x['存段SHA256'],k+' 存段')
            blocks[k].append(part)
        else:
            source_segments[k,x['用途'],i]=data
    original={k:b'\n'.join(parts)for k,parts in blocks.items()}
    edits={34: [('即是旧式地主', '即使旧式地主'), ('但但是', '但是')], 36: [('更加报团', '更加抱团'), ('不过的和', '不断地和'), ('打扎抢烧', '打砸抢烧')], 46: [('收到了工业化式的生产的影响', '受到了工业化式的生产的影响')], 48: [('士大夫年前', '士大夫面前')], 52: [('宋帝的支持支持', '宋帝的支持下'), ('禁卫军从和', '禁卫军和')], 294: [('交汇掉', '交汇点')], 296: [('逃离的京师的', '逃离京师的')], 298: [('附近的市政', '附近的市镇')], 300: [('瓜分的狂潮之后的几个月之后', '瓜分的狂潮几个月之后')], 302: [('宋帝排出', '宋帝派出')], 306: [('真的像扣押', '真的想扣押')]}
    check(sha(original[a])==orig[a],'四题原稿')
    check('= 完结'in source_segments[a,'旧页题录',1].decode().splitlines()[25],'旧页完结')
    check('张岱临高见闻录'in source_segments[a,'参考链接',4].decode(),'参考帖')
    spans=[(14,20),(32,38),(44,54),(292,310)]
    ix=[i for x,y in spans for i in range(x,y+1,2)]
    text=original[a].decode().splitlines()
    check([source_segments[a,'北朝连载',x]for x,y in spans]==blocks[a],'北朝四题和旧页逐字相同')
    for j,i in enumerate(ix):
        v=text[j*2]
        for old,new in edits.get(i,[]):
            check(v.count(old)==1,'编辑校读 '+str(i))
            v=v.replace(old,new)
        if i not in [x for x,y in spans]and v[-1] not in '。！？':v+='。'
        text[j*2]=v
    ms=pack(text)
    check(sha(ms)==chosen[a][-1]and length(ms)==chosen[a][0],'四题校读本')
    for x in rows:
        if not x['旧页取行']:continue
        part=pack(text[int(x['原选起'])-1:int(x['原选止'])])
        check(sha(part)==x['选段SHA256']and length(part)==int(x['非空白字符']),'分件 '+x['分件或核查事项'])
    check([sha(pack(source_segments[a,'作者说明',i].decode().splitlines()[-1:]))for i in (102,158,208,220)]==annexes[a],'作者说明')
    short=norm(source_segments[b,'旧号异本',41])
    long=norm(source_segments[b,'旧号选本',36])
    check(long==norm(source_segments[b,'北朝合集',24]),'2110 原选归一')
    seq=SequenceMatcher(None,short,long,autojunk=False)
    check((len(short),len(long),sum(m.size for m in seq.get_matching_blocks()))==(1326,1339,1325),'2110 与旧618九段')
    print('原站与镜像行段',count,'处，S0833四题及附记通过，2110九段归一相似度',format(seq.ratio(),'.2%'))
def baseline(cloud,archive):
    # 仅复验075批末已经公布的编号与指纹，后续批次可增收。
    files=[cloud/'release-033.csv']+[cloud/f'release-additions-{i:03}.csv'for i in range(34,76)]
    index={x['编号']:x for p in files for x in read(p)}
    index.pop('2868')
    for k in ('2108','2491','2591','2879'):index[k]['核稿批次']='038'
    check(len(index)==758,'075末达标范围')
    check([k for k,x in index.items()if x['公开范围']=='正文及分章']==['2390'],'075末公开范围')
    full=cloud/'text'/'2390'
    raw=(full/'manuscript.txt').read_bytes()
    check(sha(raw)==index['2390']['选本SHA256']and b''.join(x.read_bytes()for x in sorted((full/'chapters').glob('*.txt')))==raw,'2390 公开本')
    total=pieces=0
    if archive:
        for k,row in index.items():
            y=row['核稿批次']
            folder=(archive/y/'开工'if y=='013'else archive/y)/k
            raw=next(folder.glob('*整理正文.txt')).read_bytes()
            files=sorted((folder/'分章').glob('*.txt'))
            check(sha(raw)==row['选本SHA256']and b''.join(x.read_bytes()for x in files)==raw,k+' 075末复验')
            total+=length(raw)
            pieces+=len(files)
        check((total,pieces)==(6951657,3297),'075末总量')
        print('075末',len(index),'项，',pieces,'分件，',total,'非空白字符')
    print('075末公开记录及2390正文、分章通过')
def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument('--cloud',type=Path,default=here)
    p.add_argument('--sources',type=Path,nargs=2,metavar=('LGQM','BEICHAO'))
    p.add_argument('--sjk',type=Path)
    g=p.add_mutually_exclusive_group()
    g.add_argument('--library',type=Path)
    g.add_argument('--archive',type=Path)
    p.add_argument("--baseline-075",action="store_true")
    args=p.parse_args()
    if args.sjk and not args.sources:p.error('--sjk 与 --sources 一起使用')
    table=here/'release-076.csv'
    check(sha(table.read_bytes())==digest,'证据表变更')
    rows=read(table)
    check(len(rows)==28 and sum(bool(x['旧页取行'])for x in rows)==4,'证据与选段数')
    review=args.cloud/'review-076.csv'
    if review.exists():
        seen=set()
        for x in read(review):
            k=x['编号']
            if k not in chosen:continue
            check(k not in seen and (*[int(x[s])for s in ['非空白字符','分件数','附录数']],x['存本SHA256'])==chosen[k],k+' 当批选本')
            check(x["分类"]=="A"and x["可开始制作"]=="是",k+" 制作状态")
            seen.add(k)
        check(seen==set(chosen),'审核缺号')
        print('当批四题审核记录通过')
    print('公开证据表通过，共28条，4个分件')
    if args.sources:verify_sources(args,rows)
    if args.baseline_075:baseline(args.cloud,args.archive)
    if args.library:
        raw=next(args.library.glob('*总集/历史底稿/*xx/2110 *txt')).read_text().splitlines()
        ref=next(x for x in rows if x['用途']=='旧号选本'and '#L36-'in x['出处'])
        check(sha(pack(raw[10:27]))==ref['行段SHA256'],'2110 首篇九段')
        print('总集2110首篇范围通过')
    if args.archive:
        for k in chosen:
            folder=args.archive/'076'/k
            raw=(folder/'00 存本.txt').read_bytes()
            ms=(folder/'02 整理正文.txt').read_bytes()
            check(sha(raw)==orig[k]and sha(ms)==chosen[k][-1],k+' 当批档案')
            parts=sorted((folder/'分章').glob('*.txt'))
            check(len(parts)==chosen[k][1]and b''.join(q.read_bytes()for q in parts)==ms,k+' 分章')
            check([sha(q.read_bytes())for q in sorted((folder/'附录').glob('*.txt'))]==annexes[k],k+' 附录')
        print('私存四题选稿、分件和附录通过')
if __name__=='__main__':main()
