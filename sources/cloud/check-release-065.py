"""核验2257未选中段五题、北朝异本与旧图注。"""
import argparse,csv,re,subprocess
from pathlib import Path
from hashlib import sha256
from functools import lru_cache
from urllib.parse import unquote

here=Path(__file__).resolve().parent
digest='f056952ac7f4dd89a3476f0cb95e854413d5a263da5e8c51f5ef115cad41fe07'
a,b='2257-01','2257-02'
chosen={'2257-01': (15673, '023e814b2ba2f2ab0e6a29fd390b70b3945e08ddc9ef569334aea7303c8e928e'), '2257-02': (3182, '77c09de6278c41af0228b40b4d06190a81979eea5fa83afa81cf6f6d6e43cc6e')}
old={'2257-01': '99c45da5c5cc30684749c1698ed72af6f49dcd2c0cb6ff4c7a5d89e498422525', '2257-02': 'b46bf67b73b42069e79da2a1d10a76a7ae9acbc61c25dfc093c0af751462848b'}
parent='8d7bb61949903da27d3d86f992b14d2ef3e3125b73faea8927e2cd13e380caf3'
def nl(lines):return ('\n'.join(lines)+'\n').encode()
def verify(ok,where):
    if not ok:raise ValueError(where)
def norm(s):return ''.join(c for c in s if c.isalnum()).casefold()
def sha(b):return sha256(b).hexdigest()
def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
@lru_cache(None)
def source(repo,ref,path):
    return subprocess.check_output(['git','-C',repo,'show',ref+':'+path]).decode().splitlines()
def split(s):
 out=[]
 for j,t in enumerate(s,1):
  if not (148<=j<=552) or not t.strip() or t.startswith(('<','}}')):continue
  if t.startswith('[[Image:'):
   c=t.split("'''")[1]
   out.append((j,'〔图注 '+c+'〕'));continue
  for v in t.replace('{{Quote|','').replace('}}','').replace("'''",'').strip('=').strip().split('|'):
   if v.strip():out.append((j,v.strip()))
 return out

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cloud',type=Path,default=here)
    p.add_argument('--sources',type=Path,nargs=2,metavar=('LGQM','BEICHAO'))
    p.add_argument('--sjk',type=Path,help='另核同帖镜像，须与 --sources 一起指定')
    g=p.add_mutually_exclusive_group()
    g.add_argument('--library',type=Path)
    g.add_argument('--archive',type=Path)
    args=p.parse_args()
    if args.sjk and not args.sources:p.error('--sjk 须与 --sources 一起使用')
    table=here/'release-065.csv'
    verify(sha(table.read_bytes())==digest,'证据表变更')
    rows=read(table)
    verify(len(rows)==31,'证据段数')
    previous=args.cloud/'review-053.csv'
    if previous.exists():
        verify(any(x['编号']=='2257' and x['存本SHA256']==parent for x in read(previous)),'原四题选本')
    seen={}
    for f in args.cloud.glob('review-[0-9][0-9][0-9].csv'):
        for x in read(f):
            k=x.get('编号')
            if k in chosen and x.get('存本SHA256')==chosen[k][1]:seen.setdefault(k,f.stem[-3:])
    print(f'证据表 {len(rows)} 段，公开历史可复验的选本 {len(seen)} 项')
    if args.sources:
        repos={'beichao':args.sources[1],'lgqm':args.sources[0],'lgqm-sjk':args.sjk}
        raw={};mirror={}
        for x in rows:
            url=x['出处']
            target,ref,path,i,j=re.fullmatch(r'https://github.com/lzjluzijie/(beichao|lgqm|lgqm-sjk)/blob/([0-9a-f]{40})/(.+)#L([0-9]+)-L([0-9]+)',url).groups()
            if not repos[target]:continue
            path=unquote(path)
            lines=source(repos[target],ref,path)
            verify(1<=int(i)<=int(j)<=len(lines),url)
            text='\n'.join(lines[int(i)-1:int(j)])+'\n'
            verify(sha(text.encode())==x['行段SHA256'],url)
            store=mirror if target=='lgqm-sjk' else raw
            store[Path(path).stem,int(i)]=text
        wiki=source(repos['lgqm'],'a4f7b3385a6ddd115abd1633f8e205a67c60076f','data/wikitext/吧城琐记.txt')
        full=split(wiki)
        verify(len(full)==196,'中段196行非空')
        indexed={93+2*i:z for i,z in enumerate(full)}
        for x in rows:
            if not x['总集行']:continue
            i,j=map(int,x['总集行'].split('-'))
            verify(x['出处'].endswith(f'#L{indexed[i][0]}-L{indexed[j][0]}'),i)
            offset=144 if x['编号']==a else 92
            verify(x['选本行']==('附录' if i==143 else f'{i-offset}-{j-offset}'),i)
        for k,i,j in [(a,145,483),(b,93,143)]:
            lines=[indexed[t][1]for t in range(i,j+1,2)]
            verify(sha(nl(['\n\n'.join(lines)]))==old[k],k+' 分题原稿')
            if k==b:lines.pop()
            for t in ([263,335]if k==a else[137]):
                pos=(t-i)//2
                lines[pos]=re.sub('【[^】]+】','',lines[pos]).rstrip()
            content=nl(['\n\n'.join(lines)])
            verify((len(''.join(content.decode().split())),sha(content))==chosen[k],k+' 分题选本')
        verify(len({wiki[i-1].split('|')[0]for i in range(514,546,2)})==16,'图区对应独立文件')
        verify('开**况'in indexed[101][1] and '开发活动进行调查'in raw['安汶笔记',57],'遮字及近句')
        n=source(repos['beichao'],'d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa','content/beichao/673543.md')
        verify('种植情况。这倒是不难安排'in n[455] and '半日游'in n[751],'北朝异本')
        if args.sjk:
            for i,j,h in [(456,456,408),(642,642,576),(752,798,674),(808,808,730),(934,956,844),(962,980,872),(986,986,896),(1060,1060,960)]:
                verify(norm(''.join(n[i-1:j]))==norm(mirror['673543',h]),h)
        print('原库与镜像证据',len(rows)-(0 if args.sjk else 8),'段，旧页还原196段，十六图注保留')
    if args.library:
        p=next(args.library.glob('*总集/历史底稿/22xx/2257 *txt'))
        verify(sha(p.read_bytes())=='f1c48b1c56e33ed505bf2d4c8628a66ba2341baf810d6bbcab1d08421ffe5ff9','总集原稿')
        lines=p.read_text(encoding='utf-8-sig').splitlines()
        verify(sha(nl(lines[92:143]))==old[b] and sha(nl(lines[144:483]))==old[a],'总集边界')
    archive=args.library.parent/'cloud' if args.library else args.archive
    if archive:
        previous=archive/'053/2257/02 整理正文.txt'
        verify(sha(previous.read_bytes())==parent,'原2257选本未改')
        for k,tag in seen.items():
            root=archive/tag/k
            full=(root/'02 整理正文.txt').read_bytes()
            verify(sha(full)==chosen[k][1] and sha((root/'00 存本.txt').read_bytes())==old[k],k+' 私存')
            pieces=sorted((root/'分章').glob('*.txt'))
            verify(len(pieces)==(4 if k==a else 1)and b''.join(p.read_bytes()for p in pieces)==full,k+' 分件')
        print('已核原053四题，另核新分题',len(seen),'项')
if __name__=='__main__':main()
