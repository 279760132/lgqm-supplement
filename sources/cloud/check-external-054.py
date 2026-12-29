"""核对第054批外仓许可记录和S0825三版十五则，不下载文件。"""
import argparse
import csv
import hashlib
from pathlib import Path
import re
import subprocess
import unicodedata
from urllib.parse import unquote

HERE = Path(__file__).resolve().parent
ORIGINAL = 'd0792c9149e555cbb346868e5d5db5d8b63b2bad'
IDS = {'2141', 'S0715', 'S0716', 'S0728', 'S0729', 'S0797', 'S0798', 'S0825'}

def require(ok, label):
    if not ok:
        raise ValueError(label)

def sha(b):
    return hashlib.sha256(b).hexdigest()

def rows(f):
    with f.open(encoding='utf-8-sig',newline='') as stream:
        return list(csv.DictReader(stream))

def norm(text):
    return ''.join(c for c in unicodedata.normalize('NFKC', text).casefold() if c.isalnum())

def check_source(root, row):
    repo = row['来源仓']
    prefix = 'https://github.com/'+repo+'/blob/'+row['核查提交']+'/'
    require(row['出处'].startswith(prefix), repo)
    name, marker = unquote(row['出处'][len(prefix):]).split('#L')
    a,b = map(int,marker.split('-L'))
    require(1<=a<=b, marker)
    if root is None:
        return
    owner = repo.split('/')[0]
    # 存放来源原件时可保留仓名，或在同级文件前加账号以区分同名说明。
    f = root/repo/name
    if not f.exists():
        f = root/((owner+'-' if owner!='qwqqq6' else '')+Path(name).name)
    blob = f.read_bytes()
    lines = blob.decode().splitlines()
    require(sha(blob)==row['文件SHA256'] and b<=len(lines), name)
    part = '\n'.join(lines[a-1:b])+'\n'
    require(sha(part.encode())==row['行段SHA256'], name+marker)

def check_comparison(lg, parts):
    files = (['0001/%04d'%i for i in range(45,48)] +
             ['0002/%04d'%i for i in range(1,184)] + ['1003/0004'])
    old = [norm(subprocess.check_output(['git','-C',lg,'show',
          ORIGINAL+':content/'+name+'.md']).decode()) for name in files]
    def matches(text):
        best = 0
        for n in range(3,8):
            fragments = [text[i:i+n] for i in range(len(text)-n+1)]
            if not any(f in s for f in fragments for s in old):
                break
            best = n
        return best
    lengths = [matches(norm(item[3])) for item in parts]
    require(lengths==[4,4,4,6,5,4,4,4,4,3,4,3,4,4,4], '与来源187节最长连续同文')

def check_books(directory, editions, item, lg):
    data = []
    for name in ('初版','中版','新编'):
        lines = (directory/'对照'/(name+'别传原档.txt')).read_text().splitlines()
        require(len(lines)==15, name)
        data.append([line.split('|') for line in lines])
    stories = []
    for i,(x,old,mid,new) in enumerate(zip(editions,*data),1):
        require(len(old)==len(mid)==len(new)==4 and old[:3]==mid[:3]==new[:3],str(i))
        require(new[0]==x['触发号'] and new[2]==x['题名'],str(i))
        for v,k in zip((old,mid,new),('初稿','中稿','定稿')):
            require(sha((v[3]+'\n').encode())==x[k+'SHA256'],k+str(i))
        require(old[3]!=mid[3] and mid[3]!=new[3],str(i))
        text = new[2]+'\n\n'+new[3]+'\n'
        require(sha(text.encode())==x['分件SHA256'] and
                (directory/'分章'/f'{i:03}.txt').read_bytes()==(text+('\n'if i<15 else '')).encode(), '分件'+str(i))
        require(re.fullmatch(r'(?:“”)*',''.join(re.findall('[“”]',new[3]))) is not None, '引号'+str(i))
        stories.append(text)
    complete = '\n'.join(stories)
    require(len(''.join(complete.split()))==1577 and sha(complete.encode())==item['存本SHA256']
            and (directory/'02 整理正文.txt').read_bytes()==complete.encode(), 'S0825整稿')
    if lg:
        check_comparison(lg,data[2])

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cloud',type=Path,default=HERE)
    parser.add_argument('--sources',nargs=2,metavar=('LGQM','BEICHAO'),help='只读取第一库的187节')
    parser.add_argument('--evidence',type=Path,help='原仓说明文件的离线根目录')
    parser.add_argument('--archive',type=Path,help='获准读取的历批存档目录')
    parser.add_argument('--library',type=Path,help='历批存档同级的历史书库')
    parser.add_argument('--book',type=Path,help='单部S0825存档目录')
    args = parser.parse_args()
    f = HERE/'external-054.csv'
    g = HERE/'editions-S0825.csv'
    require(sha(f.read_bytes())=='3c29385e9043de974851c9af4bc940bdc0c7d17734168561f8f5c4ea7c41e11d','许可证据表')
    require(sha(g.read_bytes())=='b8fe311ed21f19a20249f411e83ec8370ef42cb283727d94f5c7a051f2fcaf66','别传版本表')
    evidence, editions = rows(f),rows(g)
    catalog = {x['编号']:x for x in rows(args.cloud/'catalog.csv')}
    require(len(evidence)==15 and {x['编号'] for x in evidence}==IDS,'范围')
    require(len(editions)==15 and len({x['题名'] for x in editions})==15,'版本数')
    for x in evidence:
        k = x['编号']
        require(x['公示']=='仅书目与证据',k)
        if k!='S0825':
            require(all(x[col]==catalog[k][col] for col in ('作品','存本SHA256','署名')),k)
        check_source(args.evidence,x)
    for i,x in enumerate(editions,1):
        require(x['编号']=='S0825' and x['顺序']==str(i) and x['来源'].endswith('#L'+str(i))
                and x['初至中']==x['中至今']=='改',x['题名'])
    archive = args.archive or (args.library.parent/'cloud' if args.library else None)
    book = args.book or (archive/'054/S0825' if archive else None)
    if book:
        check_books(book,editions,next(x for x in evidence if x['编号']=='S0825'),
                    args.sources[0] if args.sources else None)
    print('054复核8项、15处依据和三版十五则的题录。'+
          ('已核说明原件。' if args.evidence else '')+
          ('已核存档。' if book else '')+
          ('已比对原书库187节。' if book and args.sources else ''))

if __name__=='__main__':
    main()
