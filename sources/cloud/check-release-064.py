"""复验S0035限卷选本、原始发文与九辑分件。只在本地读取授权存档。"""
import argparse,csv,json
from pathlib import Path
from hashlib import sha256
here=Path(__file__).resolve().parent
target='0a0ce11bf9f7ed4f62b71ce15e684f43e42f55349d91d990d88b39c62c2cf526'
table='f6a6fab17e1bc104836ee8cd81ab62d3d4143c7f3a983ced92018083f7cf5ad5'
def verify(value,place):
    if not value:raise ValueError(place)
def sha(data):return sha256(data).hexdigest()
def read(p):
    with p.open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def clean(s):
    return ('\n\n'.join(x.strip()for x in s.splitlines()if x.strip())+'\n').encode()
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cloud',type=Path,default=here)
    g=p.add_mutually_exclusive_group()
    g.add_argument('--library',type=Path)
    g.add_argument('--archive',type=Path)
    args=p.parse_args()
    csvpath=here/'release-064.csv'
    verify(sha(csvpath.read_bytes())==table,'证据表')
    data={int(x['旧楼层']):x for x in read(csvpath)}
    main=[2,22,23,24,25,26]
    verify(list(data)==[1,*main,27,28,29,32],'原帖次序')
    verify(sum(int(data[i]['非空白字符'])for i in main)==30454,'卷一字数')
    records=args.cloud.parent/'collection-9-parts.csv'
    if records.exists():
        old=[x for x in read(records)if x['编号']=='S0035']
        verify(len(old)==10,'原九辑十件')
        for x in old:
            item=data[int(x['楼层'])]
            for a,b in [('发文号','发文号'),('分区','分区'),('顺序','顺序'),('阅读地址','出处'),('分件 SHA-256','分件SHA256')]:
                verify(x[a]==item[b],a)
    review=args.cloud/'review-064.csv'
    registered=False
    if review.exists():
        match=[x for x in read(review)if x['编号']=='S0035']
        verify(len(match)==1 and match[0]['存本SHA256']==target,'064选本')
        registered=True
    print('六件正文、五件附录，卷一30454字')
    if not(args.library or args.archive):return
    base=args.library.parent if args.library else args.archive.parent
    folder=args.library or base/'library'
    raw=base/'records/sources/lg45/22369.json'
    if args.library or raw.exists():
        post=json.loads(raw.read_text(encoding='utf-8'))
        verify('卷一完共五章'in post['title'],'作者声明')
        posts={int(x['n']):x for x in post['posts']}
        verify(set(posts)==set(data)-{32},'原帖所存发文')
        parts={}
        for i,x in posts.items():
            item=data[i]
            s=x['txt']
            verify(x['author']=='Explo~sion' and str(x['pid'])==item['发文号']and sha(s.encode())==item['原帖提取文字SHA256'],i)
            if i in main:
                if i>=23:
                    verify(s.splitlines()[0].strip()=='卷一 · 髡影初现',i)
                    s=s[s.index('\n'):]
                parts[i]=clean(s)
                verify(sha(parts[i])==item['分件SHA256'],i)
            if i in [27,28,29]:
                verify(sha(clean(s.splitlines()[-1] if i==28 else s))==item['分件SHA256'],i)
        body=b'\n'.join(parts[i]for i in main)
        verify(sha(body)==target,'原帖合本')
        lines=body.decode().splitlines()
        verify(len(lines)==447 and len(set(x for x in lines if x))==224 and '此书分四卷'in lines[42] and '十年收束'in lines[428] and lines[446]=='（卷一 终）','卷界')
        for i in main:
            row=data[i]
            verify(('\n'.join(lines[int(row['整稿起行'])-1:int(row['整稿止行'])])+'\n').encode()==parts[i],i)
        print('原始十条发文及整卷重建通过')
    if args.library:
        nine=next(folder.glob('*九辑/分书/S0035 *'))
        verify(sha(next(nine.glob('02 *txt')).read_bytes())==target,'九辑整卷')
        for i,x in data.items():
            if i==28:continue
            local=nine/('分件'if i in main else '附录')
            verify(sha(next(local.glob(f"{int(x['顺序']):03} *txt")).read_bytes())==x['分件SHA256'],i)
        print('九辑十件及合本通过')
    if registered:
        path=(args.archive or base/'cloud')/'064/S0035'
        body=(path/'02 整理正文.txt').read_bytes()
        pieces=sorted((path/'分章').glob('*.txt'))
        verify(sha(body)==target and len(pieces)==6 and b''.join(v.read_bytes() for v in pieces)==body,'064正文及分章')
        for i in [1,32,27,29,28]:
            x=data[i]
            verify(sha((path/'附录'/f"{int(x['顺序']):03}.txt").read_bytes())==x['分件SHA256'],i)
        print('064私存正文、六章及五附录通过')
if __name__=='__main__':main()
