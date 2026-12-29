"""核第074批三篇旧号、异本边界和十五项同署转载线索。"""
from argparse import ArgumentParser
from hashlib import sha256
from difflib import SequenceMatcher
from pathlib import Path
from functools import lru_cache
from urllib.parse import unquote
import csv, re, subprocess

here=Path(__file__).resolve().parent
digest='688fc858a3d6ec3e0364da57a372e65e492d3ffa192384f11cc76a36be746380'
orig={'2644': 'f3893aceee4ab0f3b4f1077268bf5e0146f5c6536a5f1839de0b8b39ad5cd0aa', '2293': '970afd5a6434d42df4d5a2e760d7965749a1fbde3934c4f16662cb0ad274f366', '2933': 'fb5af862ff04ba1ec67bc628a28aec82407d8acf669c746420a830a67fd80552'}
chosen={'2644': (63328, 6, 2, '1054161a56dbedbbe93f88945a7c1697a6cf48827d492f27010e526f45d2c4f7'), '2293': (3059, 2, 0, '970afd5a6434d42df4d5a2e760d7965749a1fbde3934c4f16662cb0ad274f366'), '2933': (581, 1, 0, 'fb5af862ff04ba1ec67bc628a28aec82407d8acf669c746420a830a67fd80552')}
annexes={'2644': ['3292fae254584f4e3f4f6b4dec7e1f1730d2b5262f30ff4933f7ef58ed183bec', '04e41f06d71a1487b19c2a624dcc33748c02fa3e03e85b7459e7fcd5611fa0be'], '2293': [], '2933': []}
a,b,c='2644','2293','2933'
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
def clean(s):return s.strip().replace("'''","").strip('=').replace('{{Quote|','').removesuffix('|').removesuffix('}}')
def stats(x,y):
    m=SequenceMatcher(None,norm(x),norm(y),autojunk=False).get_matching_blocks()
    return max(z.size for z in m),sum(z.size for z in m if z.size>=16)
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
            part=pack(['\n\n'.join(clean(lines[j])for j in ix)])
            check(sha(part)==x['存段SHA256'],k+' 存段')
            blocks[k].append(part)
        else:
            source_segments[k,x['用途'],i]=data
    original={k:b'\n'.join(parts)for k,parts in blocks.items()}
    def seg(k,kind,i):return source_segments[k,kind,i].decode().splitlines()
    def post(i):return seg(a,'作者原帖',i)
    lead=seg(a,'旧页题录',40)
    front=pack(['\n\n'.join(clean(lead[i-40])for i in [*range(40,51,2),*range(59,92,2)])])
    check([sha(front),sha(pack(post(2566)[2:]))]==annexes[a],'2644 署名和停更附录')
    check('仅授权北朝论坛、临高启明百度贴吧'in post(10)[2]and '联系作者本人'in post(10)[4],'2644 许可')
    check('本文到此结束'in post(24)[-1]and '待续'in post(2540)[-1]and '不能更新'in post(2566)[-1],'2644 分件界线')
    intact={**original,a:front+b'\n'+original[a]}
    check({k:sha(v) for k,v in intact.items()}==orig,'旧页复原三部原稿')
    lines=original[a].decode().splitlines()
    check(lines[-1]==post(2540)[0].replace('\u200b','?')and lines[-1].count('?')==1,'2644 问号位置')
    lines[-1]=post(2540)[0].replace('\u200b','')
    sel={**original,a:pack(lines)}
    first=pack(original[b].decode().splitlines()[:49])
    second=pack(original[b].decode().splitlines()[50:])
    for i,total in [(346,(132,775)),(906,(132,775)),(508,(199,774))]:
        ref=source_segments[b,'异本',i]
        check(stats(first,ref)==(4,0)and stats(second,ref)==total,'2293 异版分件核对')
    check('未完结'in seg(c,'旧页题录',1)[13]and '盗泉子'in seg(c,'北朝题录',1030)[0],'2933 署名与未完标签')
    for k,ms in sel.items():
        check(sha(ms)==chosen[k][-1]and length(ms)==chosen[k][0],k+' 合稿')
        for x in rows:
            if x['编号']!=k or not x['旧页取行']:continue
            part=pack(ms.decode().splitlines()[int(x['原选起'])-1:int(x['原选止'])])
            check(sha(part)==x['选段SHA256']and length(part)==int(x['非空白字符']),k+' 选段')
    for x in rows:
        if x['用途'] not in ['同署他帖','同署发言头']:continue
        i=int(x['出处'].split('#L')[1].split('-')[0])
        txt=source_segments[x['编号'],x['用途'],i].decode()
        if x['用途']=='同署他帖':
            check(('知乎'in txt and '非商业转载'in txt)or('源代码'in txt and '许可证'in txt),x['编号']+' 许可对象')
        else:check(txt.startswith(x['署名或答复者']+' 于 '),'同署发言头')
    print('来源行段及镜像',count,'项，旧稿、选本、附录与异本对照通过')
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
    table=here/'release-074.csv'
    check(sha(table.read_bytes())==digest,'证据表变更')
    rows=read(table)
    check(len(rows)==46 and sum(bool(x['旧页取行'])for x in rows)==9,'证据与选段数')
    review=args.cloud/'review-074.csv'
    if review.exists():
        seen=set()
        for x in read(review):
            k=x['编号']
            if k not in chosen:continue
            check(k not in seen and (*[int(x[s])for s in ['非空白字符','分件数','附录数']],x['存本SHA256'])==chosen[k],k+' 当批选本')
            check(x["分类"]==("H"if k==a else"D")and x["可开始制作"]=="否",k+" 制作状态")
            seen.add(k)
        check(seen==set(chosen),'审核缺号')
        print('当批三份审核记录通过')
    print('公开证据表通过，共46条，9个分件')
    if args.sources:verify_sources(args,rows)
    if args.library:
        for k in (a,b,c):
            raw=next(args.library.glob('*总集/历史底稿/*xx/'+k+' *txt')).read_bytes()
            check(sha(raw)==orig[k],k+' 总集')
            revised=next(args.library.glob('*续校/*文/'+k+'*/02 正文.txt')).read_bytes()
            lines=revised.decode().splitlines()
            if k==a:check(sha(pack(lines[:45]))==annexes[a][0],'2644 续校卷首说明')
            check(sha(pack(lines[46:])if k==a else revised)==chosen[k][-1],k+' 续校存本')
        other=next(args.library.glob('*总集/历史底稿/*xx/2814 *txt')).read_text().splitlines()
        ref=next(x for x in rows if x['用途']=='异本'and '#L346-'in x['出处'])
        check(sha(pack(other[308:343]))==ref['行段SHA256'],'2814 对应旧段')
        print('总集原稿、续校稿及2814异本文字通过')
    if args.archive:
        for k in chosen:
            folder=args.archive/'074'/k
            raw=(folder/'00 存本.txt').read_bytes()
            ms=(folder/'02 整理正文.txt').read_bytes()
            check(sha(raw)==orig[k]and sha(ms)==chosen[k][-1],k+' 当批档案')
            parts=sorted((folder/'分章').glob('*.txt'))
            check(len(parts)==chosen[k][1]and b''.join(q.read_bytes()for q in parts)==ms,k+' 分章')
            check([sha(q.read_bytes())for q in sorted((folder/'附录').glob('*.txt'))]==annexes[k],k+' 附录')
        print('私存三份选稿、分件和附录通过')
if __name__=='__main__':main()
