"""Validate the public metadata and the unchanged 14th collection, without manuscripts."""
import csv
import hashlib
import re
from collections import Counter
from pathlib import Path

base = Path(__file__).resolve().parent

def require(condition, message):
    if not condition:
        raise ValueError(message)

def read(name):
    with (base/name).open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    require(all(None not in x and None not in x.values() for x in rows), name)
    return rows

def by_id(rows):
    data = {r['编号']: r for r in rows}
    require(len(data) == len(rows), '重复编号')
    return data

def main():
    for line in (base/'SHA256SUMS').read_text().splitlines():
        value, name = line.split('  ', 1)
        require(Path(name).name == name, name)
        require(hashlib.sha256((base/name).read_bytes()).hexdigest() == value, name)
    catalog = by_id(read('catalog.csv'))
    checks = by_id(read('checks.csv'))
    legacy = by_id(read('../reading-collection-14.csv'))
    require(len(legacy) == 426, '十四辑校读数')
    require(sum(int(x['非空白字符']) for k,x in checks.items() if k in legacy)==4174977, '校读字符')
    for k, row in legacy.items():
        require(row['校读正文 SHA-256']==checks[k]['原存本SHA256'], k)
        require(row['作品']==catalog[k]['作品'], k)
    original = set(re.findall(r'^\| (S\d{4}) \|', (base.parent/'remaining-leads-14.md').read_text(), re.M))
    pending = re.findall(r'^\| (S\d{4}) \|', (base/'leads.md').read_text(), re.M)
    require(len(original)==506 and original=={k for k,x in catalog.items() if x['基线']=='十四辑线索'}, '原线索')
    require(len(pending)==len(set(pending)) and set(pending)=={k for k,x in catalog.items() if x['云端存档']=='仅线索'}, '待取表')
    require(sum(x['基线']=='十四辑待核' for x in catalog.values())==89, '待核组')
    editions=by_id(read('editions-003.csv'))
    for k,row in catalog.items():
        require(row['来源'].startswith('https://') and row['分类'] in set('ABCDEFGH'), k)
        if row['云端存档']=='仅线索':
            require(not row['非空白字符'] and not row['存本SHA256'], k)
        elif k in checks:
            require(row['非空白字符']==(editions[k]['整理字符'] if k in editions else checks[k]['非空白字符']), k)
            if row['存本SHA256']!=checks[k]['原存本SHA256']:
                require(row['存本SHA256'] in (base/'notes.md').read_text(), k)
        if row['分类']=='A':
            require('待核' not in row['制作核查'] and row['存本SHA256'] and k in checks, k)
    for ch,name in zip('ABCD',['ready','proof','missing','serials']):
        require(read(name+'.csv')==[x for x in catalog.values() if x['分类']==ch], name)
    parts=read('chapters.csv')
    for k,n in [('2381',20), ('2298',7), ('S0631',3), ('S0074',1), ('S0143',2), ('S0081',1)]:
        seq=[x for x in parts if x['编号']==k]
        require([int(x['次序']) for x in seq]==list(range(1,n+1)), k)
        require(sum(int(x['非空白字符']) for x in seq)==(9905 if k=='S0631' else int(catalog[k]['非空白字符'])), k)
    audit = by_id(read('review-002.csv'))
    require(len(audit)==89 and sum(int(x['正文分件数']) for x in audit.values())==1039, '分件复核')
    for k,x in audit.items():
        require(checks[k]['原存本SHA256']==x['基线合稿SHA256'], k)
    review = read('chapters-002.csv')
    require(len(read('quotes-002.csv'))==7 and len(review)==45, '第二批')
    for k,n in [('2846',5),('2159',23),('S0451',12),('S0639',5)]:
        seq=[r for r in review if r['编号']==k]
        require([int(r['章序'])for r in seq]==list(range(1,n+1)),k)
        require(sum(int(r['非空白字符'])for r in seq)==int(checks[k]['非空白字符']),k)
    groups={'2178':set(range(1,97))-{85},'2796':set(range(1,48))-{29},
            'W0120':set(range(1,8)),'S0294':{1,2,3}}
    parts=read('chapters-003.csv')
    require(set(groups)==set(editions)==set(by_id(read('sources-003.csv'))),'003来源')
    require(len(parts)==151 and all(re.fullmatch('[0-9a-f]{64}',x['SHA256']) for x in parts),'003分件')
    for k,nums in groups.items():
        ed=editions[k]
        seq=[x for x in parts if x['编号']==k]
        require([int(x['原序位']) for x in seq]==sorted(nums),k)
        require(len(seq)==int(ed['分件数']),k)
        require(sum(int(x['非空白字符']) for x in seq)==int(ed['整理字符']),k)
        require(ed['基线SHA256']==checks[k]['原存本SHA256'] and ed['基线字符']==checks[k]['非空白字符'],k)
        require(ed['整理SHA256']==catalog[k]['存本SHA256'],k)
    tie=by_id(read('tieba-003.csv'))
    more=by_id(read('evidence-003.csv'))
    require(len(tie)==30 and len(more)==24 and len(set(tie)|set(more))==50,'003线索')
    require(set(tie)|set(more)<=original,'原线索编号')
    for k,r in tie.items():
        require(r['原帖']==catalog[k]['来源'] and r['作品']==catalog[k]['作品'],k)
    print(len(catalog), Counter(x['分类'] for x in catalog.values()), '未取',len(pending))

if __name__=='__main__':
    main()
