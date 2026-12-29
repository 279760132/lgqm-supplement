"""核第070批2364与2504原段、选段、另帖及待续标记。"""
import argparse, csv, re, subprocess
from pathlib import Path
from functools import lru_cache
from hashlib import sha256
from urllib.parse import unquote

here=Path(__file__).resolve().parent
digest='9b7c316ae9465acc68115a002c43321899a112bce134c400967c2d2a1b92f8ea'
orig={'2364': '2239b726dd4c15c007b90af6b49959bde409999afbe9492b1f9f514b980ee767', '2504': '17ba28adefa0d2b6bf120b5890716b5da7dd865e53777533895d8998a373920c'}
chosen={'2364': (20676, 12, 8, 'cb361f9e2da8ac293d9fa70323decaa89bbbfb42daab0947e01067dc41993489'), '2504': (7324, 3, 2, '8e818223345e6472e74aea8edbff5b392dfc6c3fd2fb233bc270408b40d553cc')}
annex={'2364': ['481b176115596ccee95f7443afd132bb37a43827f2ed06414757beef1d58c64a', '3c11f8f8d797b6555ac5fd950958100717b203ebfa66bbc287d294f7dee88704', 'd0a44ab5214cfac36b08ba2ff981668b2ef08c5cedf6dd3c60766426c332dae9', 'e486bf5f050f0327de407441b01172dfb05c488194bde169ad907bb8d41e4f55', '74e7b7a294c69b2977961fff2b118a9e226b3189a766553d573cad4f6de4ccdf', 'f151f22e288ae9bdd8c8958aab62b6d5fe27295a15d502afcb5fdac7d24229fb', '827dc3207ea48c392381afd723ca1ca0d9e4e7c36f4b51739c781785739cd0cd', 'e7e510583b5df14f7a63d712d5e0621150048e12601e8348f9e775ae32395d0d'], '2504': ['055c92fe6fd703393bedb12a289bceabeb8da66bae566db179e504cc3c0b07df', 'a7af5efd77e8c5675ae4df0e31637e8a420ab78b6f9492d00f8c5b450ca294d1']}
def check(ok,note):
    if not ok:raise ValueError(note)
def sha(data):return sha256(data).hexdigest()
def pack(lines):return ('\n'.join(lines)+'\n').encode()
def core(data):return ''.join(data.decode().split())
def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
@lru_cache(None)
def source(repo,ref,path):
    return subprocess.check_output(['git','-C',repo,'show',ref+':'+path]).decode().splitlines()
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cloud',type=Path,default=here)
    p.add_argument('--sources',type=Path,nargs=2,metavar=('LGQM','BEICHAO'))
    p.add_argument('--sjk',type=Path)
    g=p.add_mutually_exclusive_group()
    g.add_argument('--library',type=Path)
    g.add_argument('--archive',type=Path)
    args=p.parse_args()
    if args.sjk and not args.sources:p.error('--sjk 与 --sources 一起使用')
    table=here/'release-070.csv'
    check(sha(table.read_bytes())==digest,'证据表变更')
    rows=read(table)
    check(len(rows)==45,'证据数')
    review=args.cloud/'review-070.csv'
    if review.exists():
        found=set()
        for x in read(review):
            k=x['编号']
            if k not in chosen:continue
            check(k not in found,k+' 重号')
            check((*[int(x[s])for s in ['非空白字符','分件数','附录数']],x['存本SHA256'])==chosen[k],k+' 审核记录')
            found.add(k)
        check(found==set(chosen),'审核记录缺号')
        print('第070批两份审核记录通过')
    groups={k:[x for x in rows if x['编号']==k and x['用途']=='分件拟题']for k in chosen}
    for k,group in groups.items():
        check(len(group)==chosen[k][1],k+' 分件数')
        last=0
        for x in group:
            i,j,y,z=[int(x[s])for s in ['原起','原止','选起','选止']]
            check(y==(last+2 if last else 1)and z-y==j-i and 0<=z-y,k+' 选本行段')
            last=z
    print('公开证据表通过，15个叙事行段，30个旁证行段')
    if args.sources:
        repos={'旧页':args.sources[0],'北朝':args.sources[1],'镜像':args.sjk}
        records={};posts={};count=0
        for x in rows:
            parts=[]
            for label,repo in repos.items():
                url=x[label]
                if not (repo and url):continue
                probe=r'https://github.com/lzjluzijie/(lgqm|beichao|lgqm-sjk)/blob/([0-9a-f]{40})/([^#]+)#L(\d+)-L(\d+)'
                name,ref,file,i,j=re.fullmatch(probe,url).groups()
                lines=source(repo,ref,unquote(file))
                i,j=int(i),int(j)
                check(1<=i<=j<=len(lines),url)
                data=pack(lines[i-1:j])
                check(sha(data)==x[label+'SHA256'],url)
                parts.append(core(data))
                count+=1
                if x['用途']=='分件拟题'and label=='旧页':
                    clean=pack(['\n\n'.join(s.strip()for s in lines[i-1:j]if s.strip())])
                    check(sha(clean)==x['原段SHA256'],url+' 与原段不符')
                    records[x['编号'],int(x['原起'])]=clean.decode().splitlines()
                elif x['用途']=='核查旁证':
                    posts[x['依据或分题']]=core(data)
            check(len(set(parts))<=1,x['依据或分题']+' 跨源差异')
        check('WIKI' in posts['仅见申请收录至Wiki'],'指定收录请求')
        check('决定就更到这里'in posts['止笔及设定'],'止笔说明')
        check('完结情况=完结'in posts['旧页完结题录']and '未完待续'in posts['旧页待续原标']and '未完待续'in posts['三次连续发文及待续标记'],'完结冲突')
        check(core(pack(records['2364',55][10:33]))==posts['异帖所引原65至87行'],'异帖引文边界')
        print('已核源行段',count,'处，含同作引文及待续标记')
    if args.library or args.archive:
        for k,group in groups.items():
            if args.library:
                raw=next(args.library.glob('*总集/历史底稿/*xx/'+k+' *txt')).read_bytes()
                prev=next(args.library.glob('*续校/*文/'+k+'*'))
                check(sha((prev/'03 附录.txt').read_bytes())==annex[k][-1],k+' 续校附录')
                check((prev/'02 正文.txt').read_bytes()==(pack(raw.decode().splitlines()[:399])if k=='2364'else raw),k+' 续校正文')
            else:
                folder=args.archive/'070'/k
                raw=(folder/'00 存本.txt').read_bytes()
                ms=(folder/'02 整理正文.txt').read_bytes()
                check(sha(ms)==chosen[k][-1]and len(core(ms))==chosen[k][0],k+' 整理正文')
                chapters=sorted((folder/'分章').glob('*.txt'))
                check(len(chapters)==len(group)and b''.join(f.read_bytes()for f in chapters)==ms,k+' 分章拼合')
                check([sha(f.read_bytes())for f in sorted((folder/'附录').glob('*.txt'))]==annex[k],k+' 附录')
            check(sha(raw)==orig[k],k+' 总集原稿')
            for x in group:
                i,j,y,z=[int(x[s])for s in ['原起','原止','选起','选止']]
                check(sha(pack(raw.decode().splitlines()[i-1:j]))==x['原段SHA256'],k+' 原段')
                if args.archive:
                    check(sha(pack(ms.decode().splitlines()[y-1:z]))==x['选段SHA256'],k+' 选段')
        print('已核两份私存'+('选稿、分件及附录' if args.archive else '历史原稿及续校本'))
if __name__=='__main__':main()
