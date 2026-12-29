"""只读复核转载范围、分件署名与两篇檄文的同文定位。"""
from collections import Counter
from pathlib import Path
from hashlib import sha256
from urllib.parse import unquote
import argparse
import csv
import re
import subprocess

here = Path(__file__).resolve().parent
evidence_hash = '6b6325daa5a1cabb7cfd186ac1e165828175bdda47bdc1029dad53c8dc96ee2f'
table_hash = '83a79189e10e6573dac714733e943a18c7709d32664ab84847b08e7554f7ee70'

def check(ok, note):
    if not ok:
        raise ValueError(note)

def sha(data):
    return sha256(data).hexdigest()

def rows(p):
    with p.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))

def norm(text):
    return ''.join(c for c in text if c.isalnum()).casefold()

def matches(seq, offsets, col, label):
    for entry in offsets:
        start = int(entry[col])-1
        n = int(entry['字数'])
        snippet = seq[start:start+n]
        check(sha(snippet.encode())==entry['归一片段SHA256'], label+' '+entry['序'])

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cloud',type=Path,default=here)
    parser.add_argument('--sources',nargs=2,type=Path,metavar=('LGQM','BEICHAO'))
    parser.add_argument('--evidence',type=Path,help='按提交号及原路径存放的作者仓材料')
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument('--archive',type=Path)
    choice.add_argument('--library',type=Path)
    args = parser.parse_args()
    archive = args.library.parent/'cloud' if args.library else args.archive
    file = here/'external-057.csv'
    table = here/'parallel-n0082.csv'
    check(sha(file.read_bytes())==evidence_hash and sha(table.read_bytes())==table_hash,'表格指纹')
    evidence = rows(file)
    offsets = rows(table)
    lengths = [int(x['字数']) for x in offsets]
    check(len(offsets)==10 and sum(lengths)==262 and max(lengths)==38,'归一长度')
    chapters = [x for x in rows(args.cloud/'chapters-046.csv') if x['编号']=='2390-01']
    check(len(chapters)==7,'弘光笔记另版')
    series = rows(args.cloud/'editions-S0825.csv')
    check(len(series)==15 and [x['触发号'] for x in series[3:5]]==['J08cR','J08dR'],'别传触发号')
    episodes = [x for x in rows(args.cloud/'chapters-054.csv') if x['编号']=='S0825']
    check([x['题名'] for x in series]==[x['分件名'] for x in episodes],'十五则分件')
    titles = Counter(int(x['触发号'][1:3]) for x in series)
    check([titles[i] for i in range(1,13)]==[1,1,1,1,1,1,1,2,1,3,1,1],'逐幕分布')
    pieces = [x for x in rows(args.cloud/'chapters-039.csv') if x['编号']=='2220']
    notes = [x for x in rows(args.cloud/'annex-039.csv') if x['编号']=='2220']
    check(pieces[7]['来源']==notes[0]['来源']=='https://lgqmonline.top/thread-3409-2-1.html#pid532241997','檄文引注')
    expected = {
        'N0080': ('d762e262d3897c110a520db16b150ea6b07bd2315e112d11c87668c5260a6310',
                  '1aab80e32bfe8ea1d47eff820f097a9cf4fb4a8287629aba1a73f4da5faa9331'),
        'N0081': ('afd5fb2de46045f5fe16d15f9ca686eb87111197437c4256c51f5ee1ef87bb81',
                  'a33ca4cd8ba4ae3ba8a139a2a7c74a1ae4f2fac3ebb2671d0e5e7baa590fa3f3'),
        'N0082': ('b44375142713f3242bb89d1c1d4b82b0bb1faf6d3d0b04c397aeb725046a72e2',
                  'bed6cf04ff5837c44a7986dad1c356bff7f35d177b077a0a76a36cfa4ab88ae1'),
    }
    actual = {k:[] for k in expected}
    checked = 0
    cache = {}
    for row in evidence:
        repo,ref,path,a,b = re.fullmatch(r'https://github.com/[^/]+/([^/]+)/blob/([a-f0-9]{40})/([^#]+)#L(\d+)-L(\d+)',row['证据']).groups()
        path = unquote(path)
        key = repo,ref,path
        if key not in cache:
            if repo=='baisu-lingao':
                if not args.evidence:
                    continue
                source = (args.evidence/ref/path).read_bytes()
            elif args.sources:
                source = subprocess.check_output(['git','-C',args.sources[['lgqm','beichao'].index(repo)],'show',ref+':'+path])
            else:
                continue
            cache[key] = source.decode().splitlines()
        lines = cache[key]
        check(1<=int(a)<=int(b)<=len(lines), '越界')
        part = '\n'.join(lines[int(a)-1:int(b)])+'\n'
        check(sha(part.encode())==row['行段SHA256'],row['证据'])
        checked += 1
        k = row['编号']
        if k in expected and re.match(r'第\d+件',row['对象']):
            speaker = next(t.split(' 于 ')[0] for t in reversed(lines[:int(a)]) if ' 发表了：' in t and not t.startswith('>'))
            check(speaker==row['署名或声明方'],k+' 署名')
            piece = part
            if k=='N0080':
                piece = piece.replace('分割线','')
                piece = re.sub(r'\{:\d+\\?_\d+:\}','',piece)
            elif k=='N0081':
                piece = re.split(r'={10,}',piece.split('编辑 ',1)[1])[0]
            actual[k].append(norm(piece))
        if row['对象']=='飞艇分支':
            check([x.split('|')[0]+'R' for x in part.splitlines()]==[x['触发号'] for x in series[3:5]],'插话分支')
        if row['对象']=='作者分题预告':
            check(all(norm(x['分件名']) in norm(part) for x in chapters[3:]),'预告题名')
        if row['编号']=='N0082' and row['对象'].startswith('第1件'):
            matches(norm(part),offsets,'N0082归一起字','北朝檄文')
        if row['对象']=='旧页正文':
            matches(norm(part),offsets,'N0082归一起字','旧页檄文')
        if row['对象']=='被引同题原文':
            matches(norm(part),offsets,'讨髡匪檄归一起字','贴吧檄文')
    if args.sources:
        for k,v in actual.items():
            check(sha(''.join(v).encode())==expected[k][1],k+' 归一正文')
    if archive:
        for k,(body_hash,norm_hash) in expected.items():
            available = list(archive.glob('*/'+k+'/02 整理正文.txt'))
            if available:
                check(any(sha(p.read_bytes())==body_hash and sha(norm(p.read_text(encoding='utf8')).encode())==norm_hash for p in available),k+' 选本')
        folder = archive/'039/2220'
        doc = (folder/'02 整理正文.txt').read_bytes()
        old = next(x for x in rows(args.cloud/'review-039.csv') if x['编号']=='2220')
        check(sha(doc)==old['存本SHA256'],'2220 整稿')
        note = (folder/'附录/001.txt').read_bytes()
        check(sha(note)==notes[0]['SHA256'] and '讨髡匪檄' in note.decode().splitlines()[2],'2220 注二')
        matches(norm(doc.decode()),offsets,'2220归一起字','第八章')
        for i,r in enumerate(episodes,1):
            f = (archive/'054/S0825/分章'/f'{i:03}.txt').read_bytes()
            check(sha(f)==r['SHA256'],'S0825 分件')
            check(sha(f.rstrip(b'\n')+b'\n')==series[i-1]['分件SHA256'],'S0825 独立分件')
        print('已核2220整稿、檄文注、十段同文及S0825十五件。')
    print(f'证据表及同文表指纹一致，复算外部来源 {checked}/{len(evidence)} 段。')

if __name__=='__main__':
    main()
