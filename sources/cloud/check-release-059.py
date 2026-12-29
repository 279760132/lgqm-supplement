"""复算058末各核稿批次的合计及逐项指纹。后续批次换版不影响快照。"""
import argparse
import csv
from collections import defaultdict
from functools import lru_cache
from hashlib import sha256
import html
from pathlib import Path
import re
import subprocess
from urllib.parse import unquote

here = Path(__file__).resolve().parent
ledger_id = '8f551abc352c3576b0d6c95e95301b81f2b04fa593d130e8cca960dcfe724229'
evidence_id = '623fbd5db0a56a86cd4d0b818084d8955d9a7ba7943064fcb6abc90fbd65e476'
ready_id = '448241d754d68e2eaed9f263c019e41c8a9a4d82e214954aaeaf5582039a0770'

def check(ok,note):
    if not ok:
        raise ValueError(note)

def sha(b):
    return sha256(b).hexdigest()

def norm(t):
    return ''.join(c for c in t if c.isalnum()).casefold()

@lru_cache(None)
def rows(p):
    with p.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))

def by_id(data):
    return {x['编号']:x for x in data}

def snapshot(cloud):
    index = by_id(rows(cloud/'release-033.csv'))
    for n in range(34,59):
        index.update(by_id(rows(cloud/f'release-additions-{n:03}.csv')))
    check(by_id(rows(cloud/'review-048.csv'))['2868']['分类']=='G','2868 退选')
    del index['2868']
    index = {k:dict(v,旧署=v['署名']) for k,v in index.items()}
    for k in ('2108','2491','2591','2879'):
        r = by_id(rows(cloud/'review-038.csv'))[k]
        check(r['存本SHA256']==index[k]['选本SHA256'],k+' 分署选本')
        index[k].update(核稿批次='038',署名=r['署名'])
    for k in ('S0786','S0787','S0788','S0789'):
        r = by_id(rows(cloud/'release-042.csv'))[k]
        check(r['选本SHA256']==index[k]['选本SHA256'],k+' 日报选本')
        index[k]['署名'] = r['现署名']
    r = by_id(rows(cloud/'release-046.csv'))['2246']
    check(r['批前存本SHA256']==index['2246']['选本SHA256'],'2246 署名')
    index['2246']['署名'] = r['本批署名']
    return index

@lru_cache(None)
def tables(cloud,tag,group):
    key = ('ready-parts' if group=='分章' else 'ready-annex') if tag=='013' else ('chapters' if group=='分章' else 'annex')
    p = cloud/f'{key}-{tag}.csv'
    found = defaultdict(list)
    if p.exists():
        for x in rows(p):
            found[x['编号']].append(x)
    return found

def verify(cloud,archive):
    ledger = here/'ledger-059.csv'
    check(sha(ledger.read_bytes())==ledger_id,'分批账')
    index = snapshot(cloud)
    ready = cloud/'ready.csv'
    baseline = sha(ready.read_bytes())==ready_id
    pages = {}
    if baseline:
        now = by_id(rows(ready))
        production = by_id(rows(cloud.parents[1]/'production/list.csv'))
        check(set(index)==set(now)=={k for k,x in production.items() if x['可开始制作']=='是'},'058名册')
    raw = {}
    totals = [0,0,0,0]
    tags = {x['核稿批次'] for x in index.values()}
    check(tags=={x['核稿批次'] for x in rows(ledger)},'核稿批次')
    for item in rows(ledger):
        tag = item['核稿批次']
        keys = sorted(k for k,x in index.items() if x['核稿批次']==tag)
        names = [k for k in keys if index[k]['旧署']!=index[k]['署名']]
        public = [k for k in keys if index[k]['公开范围']=='正文及分章']
        check(','.join(names)==item['历史署名已补号'] and ','.join(public)==item['已公开选本号'],tag+' 署名或公开范围')
        body = []
        subtotal = [len(keys),0,0,0]
        for k in keys:
            row = index[k]
            fields = []
            if archive:
                folder = (archive/tag/'开工' if tag=='013' else archive/tag)/k
                manuscript = (folder/('整理正文.txt' if tag=='013' else '02 整理正文.txt')).read_bytes()
                check(sha(manuscript)==row['选本SHA256'],k+' 整稿')
                if k in ('N0023','N0024','N0035','S0456','2560','2887'):
                    raw[k] = norm(manuscript.decode())
            for i,group in enumerate(('分章','附录'),2):
                pieces = tables(cloud,tag,group)[k]
                subtotal[i] += len(pieces)
                if group=='分章':
                    check(bool(pieces),k+' 无正文分件')
                    count = sum(int(x['非空白字符']) for x in pieces)
                    subtotal[1] += count
                fields.append(','.join(x['SHA256'] for x in pieces))
                if archive:
                    files = sorted((folder/group).glob('*.txt'))
                    check(len(files)==len(pieces),k+group+'数量')
                    data = []
                    for p,x in zip(files,pieces):
                        piece = p.read_bytes()
                        check(int(p.stem)==int(x['顺序']) and sha(piece)==x['SHA256'],k+group+p.stem)
                        data.append(piece)
                    if group=='分章':
                        check(b''.join(data)==manuscript and len(''.join(manuscript.decode().split()))==count,k+' 合稿')
            if baseline:
                x = now[k]
                check((x['作品'],x['署名'],x['存本SHA256'],x['非空白字符'])==(row['作品'],row['署名'],row['选本SHA256'],str(count)),k+' 书目')
                check(production[k]['作品']==x['作品'] and production[k]['版本指纹']==x['存本SHA256'][:12],k+' 制作表')
                if tag not in pages:
                    pages[tag] = html.unescape((cloud/'ready'/f'{tag}.md').read_text(encoding='utf8'))
                section = pages[tag].split('## '+k+'\n')[1].split('\n## ')[0]
                check(all(x[f] in section for f in ('作品','署名','来源','存本SHA256')),k+' 目录')
            body.append('\t'.join([k,row['作品'],row['署名'],str(count),row['选本SHA256'],row['公开范围'],*fields])+'\n')
        check(subtotal==[int(item[s]) for s in ('选本数','非空白字符','分章数','附录数')],tag+' 分批合计')
        check(sha(''.join(body).encode())==item['组指纹SHA256'],tag+' 组指纹')
        totals = [x+y for x,y in zip(totals,subtotal)]
    check(totals==[709,6658532,3129,945],'总计')
    package = cloud/'text/2390'
    check(sha((package/'manuscript.txt').read_bytes())==index['2390']['选本SHA256'],'2390 公开包')
    for x in tables(cloud,'024','分章')['2390']:
        check(sha((package/'chapters'/('%03d.txt'%int(x['顺序']))).read_bytes())==x['SHA256'],'2390 分章')
    print('058快照',totals,'另核当期制作表及书目',baseline,'私存复验',bool(archive))
    return raw

def evidence(sources,raw,archive):
    table = here/'release-059.csv'
    check(sha(table.read_bytes())==evidence_id,'证据表')
    if not sources:
        return
    cache = {}
    for item in rows(table):
        repo,ref,path,lo,hi = re.fullmatch(r'https://github.com/lzjluzijie/(lgqm|beichao)/blob/([a-f0-9]{40})/([^#]+)#L(\d+)-L(\d+)',item['证据']).groups()
        path = unquote(path)
        if path not in cache:
            cache[path] = subprocess.check_output(['git','-C',sources[repo=='beichao'],'show',ref+':'+path]).decode().splitlines()
        lines = cache[path]
        check(1<=int(lo)<=int(hi)<=len(lines),'越界')
        span = '\n'.join(lines[int(lo)-1:int(hi)])+'\n'
        check(sha(span.encode())==item['行段SHA256'],item['证据'])
    old = cache['content/beichao/595512.md']
    check(old[9:421]==old[829:1241],'2237 重复块')
    print('已复算',len(rows(table)),'段，2237重复块一致')
    if archive:
        piece = (archive/'023/2237/分章/005.txt').read_text(encoding='utf8').splitlines()
        line = old[1355]
        check(norm(''.join(piece[1:]))==norm(line[213:595]),'2237 问答内故事')
        for tid,ks in [(19444,['S0456','2560','2887']),(768413,['N0023','N0024','N0035'])]:
            text = norm(''.join(cache[f'content/beichao/{tid}.md']))
            grams = {raw[k][i:i+15] for k in ks for i in range(len(raw[k])-14)}
            check(not any(text[i:i+15] in grams for i in range(len(text)-14)),str(tid)+' 另帖重合')
        print('六份同署稿与另帖的连续十五字检查通过')

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cloud',type=Path,default=here)
    p.add_argument('--sources',type=Path,nargs=2,metavar=('LGQM','BEICHAO'))
    a = p.add_mutually_exclusive_group()
    a.add_argument('--archive',type=Path)
    a.add_argument('--library',type=Path)
    args = p.parse_args()
    archive = args.library.parent/'cloud' if args.library else args.archive
    evidence(args.sources,verify(args.cloud.resolve(),archive),archive)

if __name__=='__main__':
    main()
