"""核第075批两篇独立选本、原帖目录与转载范围。"""
from argparse import ArgumentParser
from hashlib import sha256
from difflib import SequenceMatcher
from pathlib import Path
from functools import lru_cache
from urllib.parse import unquote
import csv, re, subprocess

here=Path(__file__).resolve().parent
digest='68cbf1bdaae9aa2677df0556e736b313485fb7ff8acea2ccc8f17026f49b441a'
orig={'2689': 'de7d2da97be2e71b2d5cc31977a14a9aa0fec61487ab5f9363d7b60a63d32ddc', '2877': '60506e546e66221a9e2a9c1db66edf5589a1166d4e188b79e4100ff0a60a4697'}
chosen={'2689': (1258, 1, 1, '3767cf8634fd5969f9de2ed2c63fd96a9bb3e73cb2bfa93d8b3ff689dab27ae4'), '2877': (779, 1, 0, '1fc920350a5aa05c018b69d9d7a210a694804341c171342a3a880d5b84555ffb')}
annexes={'2689': ['1fea5b4c2c002b787455c3f522b8f412c03fcd757def117ffd816335f07c2945'], '2877': []}
a,b='2689','2877'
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
            part=pack(['\n\n'.join(lines[j].strip()for j in ix)])
            check(sha(part)==x['存段SHA256'],k+' 存段')
            blocks[k].append(part)
        else:
            source_segments[k,x['用途'],i]=data
    original={k:b'\n'.join(parts)for k,parts in blocks.items()}
    def seg(k,kind,i):return source_segments[k,kind,i].decode().splitlines()
    marker=seg(a,'附录',61)[0].split('<!--')[0]
    check(marker.startswith('第一回完')and [sha(pack([marker]))]==annexes[a],'2689 结束声明')
    original[a]+=b'\n'+pack([marker])
    check({k:sha(v)for k,v in original.items()}==orig,'原稿')
    for k in chosen:
        check('未完结'in seg(k,'题录',1)[25],k+' 旧页状态')
    check('1810357745'in seg(a,'汇集帖',166)[0]and '1576026775'in seg(a,'近题',274)[0],'田横两题帖号')
    check('孤岛田横'in seg(a,'同署线索辨析',778)[0]and 'pl04058471'in seg(a,'同署线索辨析',1)[2],'2244 同题异署')
    check('阵焕'in seg(b,'异作人名',1165)[0],'2877 异作人名')
    check('457516'in seg('S0829','出处及许可',1)[16]and '印刷所'in seg('S0829','同署他帖',62)[4],'S0829 同名发言')
    out={a:original[a].decode().splitlines()[:19],b:original[b].decode().splitlines()}
    check(out[a][14].count('灵戒')==1 and out[a][16].count('灵戒')==2,'2689 灵戒三处')
    check(out[b][0].startswith('安队')and '治安军第三联队'in out[b][6]and '治安队有吃有住'in out[b][8],'2877 首字内证')
    out[a][4]=out[a][4].replace('两个个','两个').replace('等侯','等候')
    out[a][8]+='’'
    out[a][18]=out[a][18].replace('灵结','灵戒')
    out[b][0]='治'+out[b][0]
    out[b][4]=out[b][4].replace('换成日语就很常见就，','换成日语就很常见，')
    out[b][8]+='。'
    for k in chosen:
        ms=pack(out[k])
        row=next(x for x in rows if x['编号']==k and x['旧页取行'])
        check(sha(ms)==row['选段SHA256']==chosen[k][-1]and length(ms)==int(row['非空白字符'])==chosen[k][0],k+' 校后本')
        check(all(s.count(l)==s.count(r)for s in out[k]for l,r in ['“”','‘’','（）','《》']),k+' 引号')
    print('来源行段及镜像',count,'项，旧稿、选本、附录与异署对照通过')
    revision=next(x['出处'].split('/blob/')[1][:40]for x in rows if x['镜像'])
    names=('孤岛田横','永远的龙鹰','汉家天子使')
    pattern='^('+'|'.join(names)+') 于 .*发表了'
    headers=subprocess.check_output(['git','-C',args.sources[1],'grep','-nE',pattern,revision,'--','content/beichao']).decode().splitlines()
    check(len(headers)==155 and len(set(x.split(':')[1]for x in headers))==60,'同名发言统计')
    candidates=[]
    for rec in headers:
        _,path,i,title=rec.split(':',3)
        check(title.startswith(names[2]+' 于 '),'发言人')
        thread=source(args.sources[1],revision,path)
        for j in range(int(i),len(thread)):
            if thread[j]=='---------':break
            if re.search('转载|转发|自由使用|授权|随便用|侵权|版权|电子书|同人集|印刷|出版|盗用|琼州髦事|广东三司|授仙法|田横传授|高队的一天|灵戒|五百流通券|阵焕|转载请|欢迎.{0,8}转|拿去用',thread[j]):
                candidates.append((Path(path).stem,j+1))
    check(candidates==[('600924',66)],'需重新复核同名发言')
    print('固定备份60帖155处同名发言核查通过')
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
    table=here/'release-075.csv'
    check(sha(table.read_bytes())==digest,'证据表变更')
    rows=read(table)
    check(len(rows)==17 and sum(bool(x['旧页取行'])for x in rows)==2,'证据与选段数')
    review=args.cloud/'review-075.csv'
    if review.exists():
        seen=set()
        for x in read(review):
            k=x['编号']
            if k not in chosen:continue
            check(k not in seen and (*[int(x[s])for s in ['非空白字符','分件数','附录数']],x['存本SHA256'])==chosen[k],k+' 当批选本')
            check(x["分类"]=="A"and x["可开始制作"]=="是",k+" 制作状态")
            seen.add(k)
        check(seen==set(chosen),'审核缺号')
        print('当批两份审核记录通过')
    print('公开证据表通过，共17条，2个分件')
    if args.sources:verify_sources(args,rows)
    if args.library:
        for k in (a,b):
            raw=next(args.library.glob('*总集/历史底稿/*xx/'+k+' *txt')).read_bytes()
            check(sha(raw)==orig[k],k+' 总集')
            revised=next(args.library.glob('*续校/*文/'+k+'*/02 正文.txt')).read_bytes()
            check(raw==revised,k+' 续校本')
            alt='2244'if k==a else'2157'
            compare=next(args.library.glob('*总集/历史底稿/*xx/'+alt+' *txt')).read_bytes()
            longest=SequenceMatcher(None,norm(raw),norm(compare),autojunk=False).find_longest_match().size
            check(longest<=5,k+' 他作同文范围')
        print('总集、续校本及同署另题比对通过')
    if args.archive:
        for k in chosen:
            folder=args.archive/'075'/k
            raw=(folder/'00 存本.txt').read_bytes()
            ms=(folder/'02 整理正文.txt').read_bytes()
            check(sha(raw)==orig[k]and sha(ms)==chosen[k][-1],k+' 当批档案')
            parts=sorted((folder/'分章').glob('*.txt'))
            check(len(parts)==chosen[k][1]and b''.join(q.read_bytes()for q in parts)==ms,k+' 分章')
            check([sha(q.read_bytes())for q in sorted((folder/'附录').glob('*.txt'))]==annexes[k],k+' 附录')
        print('私存两份选稿、分件和附录通过')
if __name__=='__main__':main()
