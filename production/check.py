"""Read-only validation and counts. Run python3 production/check.py."""
import csv, re, sys
from collections import Counter
from datetime import date
from pathlib import Path

folder = Path(__file__).resolve().parent
headers = '编号 作品 可开始制作 已生成音频 已制成视频 已上传B站 底稿范围 底稿依据 版本指纹 制作范围 成品依据 BV 底稿核查日 制作核查日'.split()
def load(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))
def require(ok, msg):
    if not ok:
        sys.exit(msg)
rows = load(folder/'list.csv')
require(rows and list(rows[0]) == headers, '表头不符')
seen = set()
for i, r in enumerate(rows, 2):
    key = r['编号']
    def check(ok, msg):
        require(ok, f'行 {i} / {key}  {msg}')
    check(None not in r and None not in r.values(), '列数不符')
    check(key and key == key.strip() and key not in seen and r['作品'].strip(), '编号或书名缺失，或编号重复')
    seen.add(key)
    check(all(not v.lstrip().startswith(('=', '+', '-', '@')) and not re.search(r'/Users/|/Volumes/|/home/|/workspace/|[\r\n]|token=|cookie=', v, re.I) for v in r.values()), '检查隐私、换行或公式前缀')
    check(r['可开始制作'] in ('是','否','待核','仅补缺'), '开工状态')
    check(r['底稿依据'] and r['底稿范围'], '缺底稿范围或依据')
    for field in headers[3:6]:
        check(r[field] in ('是','否','未见','待核','部分'), field)
    for field in headers[-2:]:
        if r[field]:
            date.fromisoformat(r[field])
    check(r['底稿核查日'], '缺核稿日期')
    if r['可开始制作'] in ('是','仅补缺'):
        check(re.fullmatch('[a-f0-9]{12,64}', r['版本指纹']), '需选用稿指纹')
    if any(r[field] in ('是','部分') for field in headers[3:6]):
        check(r['制作范围'] and r['成品依据'] and r['制作核查日'], '需制作范围、依据及日期')
    if r['已上传B站'] in ('是','部分'):
        check(re.search('BV[0-9a-zA-Z]{10}', r['BV']), '需BV')
cloud = folder.parent/'sources/cloud/catalog.csv'
if cloud.exists():
    missing = {r['编号'] for r in load(cloud)} - seen
    require(not missing, '需增补云端编号 '+str(sorted(missing)))
print('书目记录', len(rows))
for h in headers[2:6]:
    print(h, dict(Counter(r[h] for r in rows)))
print('可新开且无已制记录', sum(r['可开始制作']=='是' and all(r[h] in ('未见','否') for h in headers[3:6]) for r in rows))
