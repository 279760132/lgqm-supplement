"""核对北朝三篇和旧稿异源。可以只复核公开表，亦可在本地追加原件。"""
import argparse
import csv
from hashlib import sha256
from pathlib import Path
import re
import subprocess
from urllib.parse import unquote

here = Path(__file__).resolve().parent
digest = 'a7fd79339c2e392a5ed3474d25526c25c66b557430f1b6661ad88e6de24e0f4d'
known = {
    'N0083':'7841d099cb785a1ad1d7ac1ad1a58d37e14116b5b40ba1ae99ca4357a2274412',
    'N0084':'f5f0bc09582341a4c6410d2ffcfa427efdb05e0ac0e320c6658787b66448b5f5',
    'N0085':'167c64041b193be86ac0b8d8060f03a70c466d905527a9aa630e36db14ab4b9d'}
edited = dict(known, N0084='1bd3c02eefcff3824c054ad08f2c3066c0d41ec84d02169a977ef3c77b195f36')
early = 'c40c12097440b183cb2e827f4fd994c49d36a89d0c4ec72b9480ac64eab31bbf'

def records(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))

def sha(data):
    return sha256(data).hexdigest()

def check(ok,note):
    if not ok:
        raise ValueError(note)

def norm(t):
    return ''.join(c for c in t if c.isalnum()).casefold()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cloud',type=Path,default=here)
    parser.add_argument('--sources',type=Path,nargs=2,metavar=('LGQM','BEICHAO'))
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument('--archive',type=Path)
    choice.add_argument('--library',type=Path)
    args = parser.parse_args()
    archive = args.library.parent/'cloud' if args.library else args.archive
    file = here/'release-058.csv'
    check(sha(file.read_bytes())==digest,'证据表已变更')
    table = records(file)
    prior = next(x for x in records(args.cloud/'chapters-032.csv') if x['编号']=='2056' and x['顺序']=='2')
    check(prior['SHA256']=='78a8b61bc6889e366165ac826d4dd6dbf4c2a7f67352bf58840c915c863b0763','2056 第2件')
    check(any(x['编号']=='N0041' and x['署名']=='陆李仙' for x in records(args.cloud/'review-037.csv')),'N0041')
    found = set()
    for path in args.cloud.glob('review-[0-9][0-9][0-9].csv'):
        for row in records(path):
            key = row.get('编号')
            if key in known and row.get('存本SHA256')==edited[key]:
                found.add(key)
    check(found==set(known),'三篇选本')
    print('本批指纹可在公库历史复查',len(found),'项，证据表',len(table),'段')
    if args.sources:
        cache = {}
        spans = {}
        for row in table:
            repo,ref,path,lo,hi = re.fullmatch(r'https://github.com/lzjluzijie/(lgqm|beichao)/blob/([a-f0-9]{40})/([^#]+)#L(\d+)-L(\d+)',row['出处']).groups()
            path = unquote(path)
            if path not in cache:
                data = subprocess.check_output(['git','-C',args.sources[repo=='beichao'],'show',ref+':'+path])
                cache[path] = data.decode().splitlines()
            lines = cache[path]
            check(1<=int(lo)<=int(hi)<=len(lines),'行号范围')
            part = '\n'.join(lines[int(lo)-1:int(hi)])+'\n'
            check(sha(part.encode())==row['行段SHA256'],row['出处'])
            spans[Path(path).stem,int(lo)] = part
        for k,pair in zip(known,[('540926',14),('547832',12),('548766',12)]):
            check(sha(spans[pair].encode())==known[k],k+' 选本')
        dialogue = spans['547832',12].splitlines()
        dialogue[-1] = dialogue[-1].replace(':','：').replace(',','，')
        check(sha(('\n'.join(dialogue)+'\n').encode())==edited['N0084'],'N0084 末行全角标点')
        check(spans['548766',12]==spans['美洲独立运动成功的深刻原因',36],'N0085 旧页')
        check(norm(spans['444551',14])==norm(spans['李小娘脱险记',36]),'2505 旧页')
        a = norm(spans['223214',138].split('吧',1)[1])
        b = norm(spans['223380',102].split('第X章 回乡',1)[1])
        check(len(a)==200 and a==b and sha(a.encode())==early,'2056 回乡')
        print(f'复算 {len(table)}/{len(table)} 段，2056 早帖及单发同文 200 字')
    if archive:
        part = (archive/'032/2056/分章/002.txt').read_bytes()
        check(sha(part)==prior['SHA256'] and sha(norm(part.decode())[5:].encode())==early,'2056 原件')
        for k in known:
            versions = list(archive.glob('*/'+k+'/02 整理正文.txt'))
            check(versions,k+' 存稿缺失')
            if versions:
                check(any(sha(p.read_bytes())==edited[k] for p in versions),k+' 存稿')
        if args.library:
            part = next(args.library.glob('*续校/未完*/2505 */02*txt')).read_bytes()
            check(sha(part)=='9a348410b178dde590ead9aad31528a4b4251bb8113187ec610110d8651bb261','2505 存稿')
            if args.sources:
                check(norm(part.decode())==norm(spans['444551',14]),'2505 归一同文')
        print('已核旧存稿')

if __name__=='__main__':
    main()
