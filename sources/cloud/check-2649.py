"""核实2649原序、五话、另署插篇与背景说明。仅离线读档，省略源正文。"""
import argparse
import csv
import difflib
from hashlib import sha256
from pathlib import Path
import re
import subprocess
from urllib.parse import unquote

here = Path(__file__).resolve().parent
digest = 'c4a0421c71aff8410bb2f3c46d19e07409cd3f8d1af837d73210cc6d34d7d764'
orig = 'e38c1b12dd9e89bb7b8cc79c93d7ce934a2615d62a671bee44ba35e2ce9d9f68'
edited = '2315a480a8e8c7fc8cc91f8762645af80cf8d3b8d889e44d1ea4cd5e3b2137ce'

def check(ok,note):
    if not ok:
        raise ValueError(note)

def sha(data):
    return sha256(data).hexdigest()

def block(lines):
    return ('\n'.join(lines)+'\n').encode()

def norm(s):
    return ''.join(c for c in s if c.isalnum()).casefold()

def wiki_text(lines):
    s = re.sub(r'<[^>]+>|\{\{Quote\||\}\}', '', ''.join(lines))
    return re.sub(r'\[\[[^|\]]+\|([^\]]+)\]\]',r'\1',s)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cloud',type=Path,default=here)
    parser.add_argument('--sources',type=Path,nargs=2,metavar=('LGQM','BEICHAO'))
    parser.add_argument('--library',type=Path)
    args = parser.parse_args()
    file = here/'versions-2649.csv'
    check(sha(file.read_bytes())==digest,'证据表')
    with file.open(encoding='utf-8-sig',newline='') as f:
        rows = list(csv.DictReader(f))
    check(len(rows)==8 and sum(bool(x['北朝来源']) for x in rows)==6,'分段范围')
    if args.library:
        book = next(args.library.glob('*续校/未完*/2649 */02*txt')).read_bytes()
        check(sha(book)=='2a1af9b28d07838cc55ad7b8c7d1fd163715d0285d6e0db94a34503a59917b26','2649 旧稿')
        saved = book.decode().splitlines()
        check(sha(block(saved[256:269]))==orig,'分录前原稿')
        check(sha(block(saved[256:269]).replace(b'.', b''))==edited,'N0086 词内句点')
        versions = list((args.library.parent/'cloud').glob('*/N0086/02 整理正文.txt'))
        if versions:
            check(any(sha(p.read_bytes())==edited for p in versions),'N0086 存稿')
    cache = {}
    def span(row,kind):
        repo,ref,path,a,b = re.fullmatch(r'https://github.com/lzjluzijie/(lgqm|beichao)/blob/([a-f0-9]{40})/([^#]+)#L(\d+)-L(\d+)',row[kind+'来源']).groups()
        path = unquote(path)
        if path not in cache:
            cache[path] = subprocess.check_output(['git','-C',args.sources[repo=='beichao'],'show',ref+':'+path]).decode().splitlines()
        lines = cache[path][int(a)-1:int(b)]
        check(sha(block(lines))==row[kind+'行段SHA256'],row['区段']+kind)
        return lines
    order = 1
    for row in rows:
        a,b = map(int,row['续校行'].split('–'))
        check(a==order,'续校行号')
        order = b+2
        if args.library:
            part = saved[a-1:b]
            check(sha(block(part))==row['续校段SHA256'] and sha(norm(''.join(part)).encode())==row['续校归一SHA256'],'续校稿 '+row['区段'])
        if not args.sources:
            continue
        lines = span(row,'旧页')
        old = norm(wiki_text(lines))
        check(sha(old.encode())==row['续校归一SHA256'] and len(old)==int(row['续校归一字数']),row['区段']+' 旧页归一')
        if a==255:
            check('I是翔龙' in lines[0] and '{{Quote|' in lines[2],'独立署名及引文')
            original = '\n\n'.join(l.strip() for l in lines[3:-1] if l.strip())+'\n'
            check(sha(original.encode())==orig and original.count('.')==9,'独立分录')
            check(sha(original.replace('.','').encode())==edited,'排版')
        if row['北朝来源']:
            north = norm(''.join(span(row,'北朝')).split('编辑 ')[-1])
            check(sha(north.encode())==row['北朝归一SHA256'] and len(north)==int(row['北朝归一字数']),'北朝 '+row['区段'])
            if a in (149,397):
                check(north==old,'第二、四话')
            if a==471:
                edits = [(i,j,k,l) for op,i,j,k,l in difflib.SequenceMatcher(None,north,old,autojunk=False).get_opcodes() if op!='equal']
                check(edits==[(378,379,378,379),(442,443,442,443),(2445,2445,2445,2446),(3080,3082,3081,3082)],'第五话差异位置')
    check(order==571,'分段尾行')
    if args.sources:
        post = cache['content/beichao/660008.md']
        check('satellitetjc' in post[13] and '4727543047' in post[15] and 'satellitetjc 于' in post[659],'署名')
        check(norm(original) not in norm(''.join(post)),'未见插篇')
    print('2649 八段及N0086指纹核查通过，来源',bool(args.sources),'旧稿',bool(args.library))

if __name__=='__main__':
    main()
