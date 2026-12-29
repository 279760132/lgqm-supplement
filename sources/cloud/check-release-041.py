"""达标书目逐号核验。可传入 --archive 指定已经授权读取的分批存稿目录。"""
import argparse
import csv
import hashlib
import re
import subprocess
from urllib.parse import unquote
from collections import Counter
from functools import lru_cache
from pathlib import Path


def check(ok, label):
    if not ok:
        raise ValueError(label)


def digest(b):
    return hashlib.sha256(b).hexdigest()


@lru_cache(None)
def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def indexed(data):
    table = {v['编号']: v for v in data}
    check(len(table) == len(data), '编号重复')
    return table


@lru_cache(None)
def sections(path):
    return path.read_text(encoding='utf-8-sig')


def audit(cloud, archive):
    ready = indexed(rows(cloud/'ready.csv'))
    prod = {k:v for k,v in indexed(rows(cloud.parent.parent/'production/list.csv')).items()
            if v['可开始制作'] == '是'}
    refs = re.findall(r'^\| \[([\w-]+)\]\((\d+)\.md#([\w-]+)\)', sections(cloud/'ready/README.md'), re.M)
    books = {k:tag for k,tag,anchor in refs if k.lower() == anchor.lower()}
    check(len(books) == len(refs) and books.keys() == ready.keys() == prod.keys(), '制作总表、达标表或编号链接不一致')
    # 同一批必须唯一。后续批次的重校须能追溯到上一个选本。
    statements = indexed(rows(cloud/'release-033.csv'))
    for path in sorted(cloud.glob('release-additions-*.csv')):
        tag = path.stem.split('-')[-1]
        review = indexed(rows(cloud/f'review-{tag}.csv'))
        changes = indexed(rows(cloud/f'editions-{tag}.csv'))
        for k, item in indexed(rows(path)).items():
            check(item['核稿批次'] == tag and review[k]['分类'] == 'A', k+' 核准批次')
            check(item['选本SHA256'] == review[k]['存本SHA256'], k+' 选本与核稿不同')
            if k in statements and statements[k]['选本SHA256'] != item['选本SHA256']:
                check(changes[k]['基线SHA256'] == statements[k]['选本SHA256'] and
                      changes[k]['整理SHA256'] == item['选本SHA256'], k+' 异版未衔接')
            statements[k] = item
        for k in review.keys() & statements.keys():
            if review[k]['分类'] != 'A':
                check(review[k]['可开始制作'] == '否' and
                      statements[k]['公开范围'] == '仅公开书目', k+' 退出开工凭据')
                check(changes[k]['基线SHA256'] == statements[k]['选本SHA256'] and
                      changes[k]['整理SHA256'] == review[k]['存本SHA256'], k+' 退出前后版本')
                del statements[k]
    check(statements.keys() == books.keys(), '公开范围与达标清单不一致')
    public = {p.name for p in (cloud/'text').iterdir() if p.is_dir()}
    check(public == {k for k,v in statements.items() if v['公开范围'] == '正文及分章'}, '公开正文目录')
    stats = Counter()
    for k, tag in sorted(books.items()):
        r = ready[k]
        fingerprint = r['存本SHA256']
        prefix = prod[k]['版本指纹']
        check(len(prefix) >= 12 and fingerprint.startswith(prefix) and r['分类']=='A', k)
        check(k in statements and statements[k]['选本SHA256'] == fingerprint, k+' 公开范围版本')
        page = sections(cloud/'ready'/(tag+'.md'))
        check(page.count('## '+k+'\n') == 1, k+' 目录节点')
        section = page.split('## '+k+'\n',1)[1].split('\n## ',1)[0]
        check(fingerprint in section and r['来源'] in section, k+' 目录指纹或出处')
        stored = None
        if archive:
            stored = (archive/tag/'开工' if tag == '013' else archive/tag)/k
        pub = cloud/'text'/k if k in public else None
        for part, label in [(True,'分章'), (False,'附录')]:
            if tag == '013':
                table = 'ready-parts-013.csv' if part else 'ready-annex-013.csv'
            else:
                table = ('chapters-' if part else 'annex-')+tag+'.csv'
            data = [x for x in rows(cloud/table) if x['编号']==k]
            if len(data) != int(statements[k][label+'复验数']):
                check(k in ('2108','2591') and part and tag=='038', k+' 分件数与历史核验不同')
                split = [x['分段SHA256'] for x in rows(cloud/'release-038.csv') if x['编号']==k]
                check(split == [v['SHA256'] for v in data], k+' 署名分段')
            check(data or not part, k+' 无分章')
            stats[label] += len(data)
            for i, v in enumerate(data,1):
                check(i == int(v['顺序']) and v['SHA256'] in section and v['来源'] in section, k+' 分件指纹或出处')
            for folder, name in [(stored, label), (pub if part else None,'chapters')]:
                if folder is None:
                    continue
                files = sorted((folder/name).glob('*.txt'))
                check(len(data)==len(files), k+' 分件数量')
                parts = []
                for v, p in zip(data, files):
                    raw = p.read_bytes()
                    check(digest(raw)==v['SHA256'] and len(''.join(raw.decode().split()))==int(v['非空白字符']), k+' 分件')
                    parts.append(raw)
                if part:
                    title = 'manuscript.txt' if name=='chapters' else ('整理正文.txt' if tag=='013' else '02 整理正文.txt')
                    body = (folder/title).read_bytes()
                    check(body == b''.join(parts) and digest(body)==fingerprint, k+' 分章合并')
                    check(len(''.join(body.decode().split()))==int(r['非空白字符']), k+' 字数')
        stats['字数'] += int(r['非空白字符'])
        stats['公开全文' if pub else '仅公开书目'] += 1
    print('含授权存稿核验' if archive else '仅核公开材料', len(books), dict(stats))


def evidence(cloud, sources):
    refs = {
        'beichao': 'd8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa',
        'lgqm-sjk': 'd739be8b7104ac65f39880cc9f0e01a2737dcb7a',
        'lgqm': 'a4f7b3385a6ddd115abd1633f8e205a67c60076f',
    }
    repos = dict(zip(refs, sources or ()))
    catalog = indexed(rows(cloud/'catalog.csv'))
    keys = set()
    count = 0
    data = rows(Path(__file__).with_name('release-041.csv'))
    for row in data:
        keys.update(row['关联编号'].split())
        names = []
        for link,sha in [('证据定位','行段SHA256'),('旧备份定位','旧备份行段SHA256')]:
            if not row[link]:
                check(link=='旧备份定位' and not row[sha], link)
                continue
            m = re.fullmatch(r'https://github.com/lzjluzijie/([^/]+)/blob/([a-f0-9]{40})/(.+)#L(\d+)-L(\d+)', row[link])
            check(m and refs.get(m[1]) == m[2] and re.fullmatch('[a-f0-9]{64}',row[sha]), link)
            name, commit, path = m[1], m[2], unquote(m[3])
            names.append(name)
            check(re.fullmatch(r'content/(beichao|9025)/\d+\.md|data/wikitext/《临高启明》大结局\.txt',path), path)
            start, end = int(m[4]), int(m[5])
            check(0 < start <= end, link)
            count += 1
            if repos:
                raw = subprocess.check_output(['git','-C',repos[name],'show',commit+':'+path])
                lines = raw.decode('utf-8').splitlines()
                block = '\n'.join(lines[start-1:end])+'\n'
                check(end <= len(lines) and digest(block.encode()) == row[sha], row[link])
                check(row['证据署名'].casefold() in block.casefold(), row[link])
        check(names in (['beichao','lgqm-sjk'],['lgqm']), names)
    check(len(data)==11 and count==21 and len(keys)==27 and keys.issubset(catalog), '关联出处')
    print('已逐段回验快照' if repos else '仅核定位格式和编号',len(data),'项',count,'处',len(keys),'个关联编号')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cloud',type=Path,default=Path(__file__).resolve().parent)
    parser.add_argument('--archive',type=Path)
    parser.add_argument('--sources',nargs=3,type=Path,metavar=('BEICHAO','SJK','LGQM'))
    args=parser.parse_args()
    audit(args.cloud,args.archive)
    evidence(args.cloud,args.sources)
