"""核第068批钟利时三份独立选稿、钟摆示意图及母号保留范围。"""
from difflib import SequenceMatcher
import argparse,csv,re,subprocess
from pathlib import Path
from hashlib import sha256
from functools import lru_cache
from urllib.parse import unquote

here=Path(__file__).resolve().parent
digest='0c9022da7e9b26ab3109b6f5a3e24583e54e37a91083dc0b0fd2208f50cd1595'
a,b,d=ids=['2122-01', '2122-02', '2122-04']
old={
    '2122-01':'773cfc801e24a294348a9f96b0cb004693fd07cd0a446505d5557beed2f3350a',
    '2122-02':'907ef0a3b26fde450cbc7591a5bd4c12547c199041b88fc6cf755202cdf82e63',
    '2122-04':'1a4391f75b47f36b8c6364466586d5ba18b534ecdc605d6fb2efb743caa21ddc',
}
chosen={
    '2122-01':(4623,5,0,'4c925f140a07d14aa19bcc561571f06f9de02a1edf2441f96b3e84df8c1e8885'),
    '2122-02':(1271,1,1,'94fe31c9dfc4d5668bf6cf6b71b8009ea2ef265574654707d6253e34facb433c'),
    '2122-04':(4330,3,0,'1a4391f75b47f36b8c6364466586d5ba18b534ecdc605d6fb2efb743caa21ddc'),
}
appendix='7aa15628480e3ecb1ce60fef4832f5abfb5135ffc203e406590ec4df3953beae'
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
def strip_wiki(s):
    if s.startswith('[[Image:'):return '〔图注 '+s.split("'"*3)[1]+'〕'
    return s.strip("='").replace('{{Quote|','').strip('|').replace('}}','').strip()
def overlap(x,y):
    return SequenceMatcher(None,norm(x.decode()),norm(y.decode()),autojunk=False).find_longest_match().size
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
    table=here/'release-068.csv'
    verify(sha(table.read_bytes())==digest,'证据表变更')
    rows=read(table)
    verify(len(rows)==42,'证据段数')

    seen=set()
    tag='068'
    review=args.cloud/f'review-{tag}.csv'
    if review.exists():
        for x in read(review):
            k=x.get('编号')
            if k not in ids:continue
            verify(k not in seen,k+' 重号')
            verify((*[int(x[z]) for z in ('非空白字符','分件数','附录数')],x['存本SHA256'])==chosen[k],k+' 审核记录')
            seen.add(k)
        verify(seen==set(ids),'三项缺漏')
    print('证据表',len(rows),'行，可校验当批选稿',len(seen),'项')
    derived={}
    if args.sources:
        repos={'beichao':args.sources[1],'lgqm':args.sources[0],'lgqm-sjk':args.sjk}
        witness={};count=0
        for x in rows:
            if x['来源层']=='总集历史段':continue
            url=x['出处']
            repo,ref,file,i,j=re.fullmatch(r'https://github.com/lzjluzijie/(beichao|lgqm|lgqm-sjk)/blob/([0-9a-f]{40})/([^#]+)(?:#L([0-9]+)-L([0-9]+))?',url).groups()
            if not repos[repo]:continue
            file=unquote(file)
            if i:
                lines=source(repos[repo],ref,file)
                verify(1<=int(i)<=int(j)<=len(lines),url)
                content=nl(lines[int(i)-1:int(j)])
                witness[x['来源层'],int(i)]=content.decode().splitlines()
            else:
                verify(file.endswith('.jpg'),'图片类型')
                content=subprocess.check_output(['git','-C',repos[repo],'show',ref+':'+file])
            verify(sha(content)==x['行段或文件SHA256'],url)
            count+=1
        verify('重发到第七章' in witness['北朝',1010][-1]and '17楼' in witness['北朝',1010][-1],'回档')
        verify('WIKI' in witness['北朝',1018][2] and '尽管拿去' in witness['北朝',1018][-1],'答复对象')
        grouped={k:[]for k in ids}
        for i in range(15,len(rows),3):
            first,second,third=rows[i:i+3]
            k=first['编号']
            def extract(row):
                firstline=int(row['出处'].split('#L')[1].split('-')[0])
                return [s.strip()for s in witness[row['来源层'],firstline]if s.strip()]
            chapter=[strip_wiki(v)for v in extract(first)]
            original=extract(second)
            if args.sjk:verify([norm(z)for z in original]==[norm(z)for z in extract(third)],k+' 镜像')
            if first['依据或分题']=='澳洲寒食':
                verify(chapter[2]=='钟利时','引语署名')
                comp=[chapter[0],chapter[1]+'——'+chapter[2],*chapter[3:]]
            else:comp=chapter
            verify(original==comp,k+' 署名、分题对照')
            j=len(grouped[k])*2+1
            verify(first['分稿行']==f'{j}-{j+len(chapter)*2-2}',k+' 起讫行')
            grouped[k].extend(chapter)
        annex=[strip_wiki(x)for x in witness['旧页',115]if x.strip()]
        verify(sha(nl(['\n\n'.join(annex)]))==appendix,'五色图注及设计声明')
        for k in ids:
            native=grouped[k]+(annex if k==b else [])
            verify(sha(nl(['\n\n'.join(native)]))==old[k],k+' 历史分稿')
            out=grouped[k].copy()
            if k==a:
                verify(out[27]==witness['旧页',511][0] and out[27]==witness['北朝',572][0].strip(),'叠字同误')
                out[27]=out[27].replace('天文钟的的功能','天文钟的功能')
            derived[k]=nl(['\n\n'.join(out)])
            verify(sha(derived[k])==chosen[k][3],k+' 由源复算')
        print('原始证据',count,'处，复现三稿与图解')
    if args.library:
        hist=next(args.library.glob('*总集/历史底稿/21xx/2122 *txt'))
        verify(sha(hist.read_bytes())=='89799b704982ef95b976e578c7056fc3b62025d9ad686fb8ed5cbe0e5ac8783b','历史母稿')
        ls=hist.read_text(encoding='utf-8').splitlines()
        verify(sha(nl(ls[90:305]))==rows[14]['行段或文件SHA256'],'第三至第五部分仅核既有段落指纹')
        for k,i,j in [(a,389,495),(b,57,89),(d,307,387)]:
            verify(sha(nl(ls[i-1:j]))==old[k],k+' 历史边界')
    archive=args.library.parent/'cloud' if args.library else args.archive
    if archive:
        previous=(archive/'027/2122/02 整理正文.txt').read_bytes()
        verify(sha(previous)=='1ea26f5b662673eaa3e8b0bf3fbd038f0e195d3d3e3b00ca7fd7bdb7c8386e71','原第一部分')
        for k in seen:
            root=archive/tag/k
            full=(root/'02 整理正文.txt').read_bytes()
            verify(sha(full)==chosen[k][3] and sha((root/'00 存本.txt').read_bytes())==old[k],k+' 私存')
            parts=sorted((root/'分章').glob('*.txt'))
            verify(len(parts)==chosen[k][1] and b''.join(p.read_bytes() for p in parts)==full,k+' 分件')
            verify([sha(p.read_bytes())for p in sorted((root/'附录').glob('*.txt'))]==([appendix]if k==b else []),k+' 附录')
            derived[k]=full
        if derived:
            verify([overlap(derived[k],previous)for k in ids]==[6,4,5],'原稿比较')
            if args.library:
                book=next(args.library.glob('*总集/*/1001 */正文/0051 *txt')).read_bytes()
                verify([overlap(derived[k],book)for k in ids]==[3,3,3],'项目1001')
        print('母号第一部分未变，新核云档',len(seen),'份')
if __name__=='__main__':main()
