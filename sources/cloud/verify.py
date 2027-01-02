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
    pending = re.findall(r'^\| (S\d{4}(?:-\d+)?|N\d{4}-\d{2}) \|', (base/'leads.md').read_text(), re.M)
    require(len(original)==506 and original=={k for k,x in catalog.items() if x['基线']=='十四辑线索'}, '原线索')
    require(len(pending)==len(set(pending)) and set(pending)=={k for k,x in catalog.items() if x['云端存档']=='仅线索'}, '待取表')
    original_pending = len(original.intersection(pending))
    for directory in (base.parent, base.parent.parent):
        overview = (directory/'README.md').read_text()
        require(f'[{len(pending)} 条未取稿]' in overview, '首页未取数与线索表不符')
    require(f'{original_pending} 条未归档对应正文' in (base/'leads.md').read_text(), '原506条未取数')
    next_steps = (base/'next.md').read_text()
    require(f'尚有{original_pending}条未取得对应正文' in next_steps and
            f'[未取稿](leads.md)共{len(pending)}条' in next_steps, '下一批未取数')
    require(sum(x['基线']=='十四辑待核' for x in catalog.values())==89, '待核组')
    editions=by_id(read('editions-003.csv')+read('editions-005.csv')+read('editions-006.csv')+read('editions-007.csv')+read('editions-008.csv')+read('editions-009.csv')+read('editions-010.csv')+read('editions-011.csv')+read('editions-012.csv')+read('editions-013.csv')+read('quotes-013.csv')+read('editions-014.csv')+read('editions-015.csv')+read('editions-016.csv')+read('editions-017.csv')+read('editions-018.csv')+read('editions-019.csv')+read('editions-020.csv')+read('editions-021.csv'))
    for k,r in by_id(read('editions-022.csv')).items():
        if k in editions:
            require(k=='S0240-1' and editions[k]['整理SHA256']==r['基线SHA256'], k)
        editions[k]=r
    for k,r in by_id(read('editions-023.csv')).items():
        require(k not in editions, k)
        editions[k]=r
    new24=by_id(read('editions-024.csv'))
    for k,r in new24.items():
        if k in editions:
            require(k=='S0783' and r['基线SHA256']==editions[k]['整理SHA256'],k)
        editions[k]=r
    for k,r in by_id(read('editions-025.csv')).items():
        require(k not in editions,k)
        editions[k]=r
    for k,r in by_id(read('editions-026.csv')).items():
        require(k not in editions,k)
        editions[k]=r
    new27=by_id(read('editions-027.csv'))
    for k,r in new27.items():
        if k in editions:
            require(k=='S0474' and r['基线SHA256']==editions[k]['整理SHA256'],k)
        editions[k]=r
    new28=by_id(read('editions-028.csv'))
    for k,r in new28.items():
        if k in editions:
            require(k in ('S0003','S0551','2795') and r['基线SHA256']==editions[k]['整理SHA256'],k)
        editions[k]=r
    new29=by_id(read('editions-029.csv'))
    for k,r in new29.items():
        require(k not in editions,k)
        editions[k]=r
    new30=by_id(read('editions-030.csv'))
    for k,r in new30.items():
        require(k not in editions,k)
        editions[k]=r
    new31=by_id(read('editions-031.csv'))
    for k,r in new31.items():
        require(k not in editions,k)
        editions[k]=r
    new32=by_id(read('editions-032.csv'))
    for k,r in new32.items():
        require(k not in editions,k)
        editions[k]=r
    new33=by_id(read('editions-033.csv'))
    for k,r in new33.items():
        require(k not in editions,k)
        editions[k]=r
    new34=by_id(read('editions-034.csv'))
    for k,r in new34.items():
        require(k not in editions,k)
        editions[k]=r
    for k,r in by_id(read('editions-035.csv')).items():
        if k in editions:
            require(k=='S0737' and editions[k]['整理SHA256']==r['基线SHA256'],k)
        editions[k]=r
    for k,r in by_id(read('editions-036.csv')).items():
        if k in editions:
            require(k=='S0196' and editions[k]['整理SHA256']==r['基线SHA256'],k)
        editions[k]=r
    e37=by_id(read('editions-037.csv'))
    for k,r in e37.items():
        if k in editions:
            require(k in ('N0041','S0551','F15') and editions[k]['整理SHA256']==r['基线SHA256'],k)
        editions[k]=r
    e38=by_id(read('editions-038.csv'))
    require(set(e38)=={'2158','S0451'},'038校订项')
    for k,r in e38.items():
        require(editions[k]['整理SHA256']==r['基线SHA256'] and editions[k]['整理字符']==r['基线字符'],k)
        editions[k]=r
    e39=by_id(read('editions-039.csv'))
    require(set(e39)=={'S0153','2857','2220'},'039校订项')
    for k,r in e39.items():
        require(k not in editions,k)
        editions[k]=r
    e40=by_id(read('editions-040.csv'))
    require(set(e40)=={'2478','S0098'},'040校订项')
    for k,r in e40.items():
        require(k not in editions,k)
        editions[k]=r
    e41=by_id(read('editions-041.csv'))
    require(set(e41)=={'2113','2315','S0254','S0380','S0763'},'041校订项')
    for k,r in e41.items():
        if k in editions:
            require(k in ('S0380','S0763') and editions[k]['整理SHA256']==r['基线SHA256'] and editions[k]['整理字符']==r['基线字符'],k)
        else:
            require(r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        editions[k]=r
    e42=by_id(read('editions-042.csv'))
    require(set(e42)==set('S0100 S0322 S0179 S0429 S0224 S0282 S0209 S0259 2039'.split()),'042校订项')
    for k,r in e42.items():
        if k in editions:
            require(k in ('S0100','S0224') and editions[k]['整理SHA256']==r['基线SHA256'] and editions[k]['整理字符']==r['基线字符'],k)
        else:
            require(r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        editions[k]=r
    e43=by_id(read('editions-043.csv'))
    require(set(e43)==set('S0043 S0121-3 S0175 S0198 S0228 S0215 S0405 2419 2044 N0074 N0075'.split()),'043校订项')
    for k,r in e43.items():
        if k in editions:
            require(k in ('S0405','S0198') and editions[k]['整理SHA256']==r['基线SHA256'] and editions[k]['整理字符']==r['基线字符'],k)
        else:
            require(r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        editions[k]=r
    e44=by_id(read('editions-044.csv'))
    require(set(e44)==set('2573 2516 2733 S0668'.split()),'044校订项')
    for k,r in e44.items():
        if k in editions:
            require(k in ('2573','2516') and editions[k]['整理SHA256']==r['基线SHA256'] and editions[k]['整理字符']==r['基线字符'],k)
        else:
            require(r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        editions[k]=r
    require(catalog['2246']['署名']==by_id(read('release-046.csv'))['2246']['本批署名']=='忧国骑士 / 伊格德拉修','046补署')
    e45=by_id(read('editions-045.csv'))
    require(set(e45)==set('2066 2246 F06 F18 S0800'.split()),'045校订项')
    for k,r in e45.items():
        require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        editions[k]=r
    e46=by_id(read('editions-046.csv'))
    require(set(e46)=={'2182','2390-01','S0801'},'046校订项')
    for k,r in e46.items():
        baseline=editions[k]['整理SHA256'] if k=='2390-01' else checks[k]['原存本SHA256']
        require(r['基线SHA256']==baseline and r['归一SHA256']==checks[k]['归一SHA256'],k)
        editions[k]=r
    e47=by_id(read('editions-047.csv'))
    require(set(e47)=={'S0359','2062','2464','S0803'},'047校订项')
    for k,r in e47.items():
        if k=='S0359':
            require(editions[k]['整理SHA256']==r['基线SHA256'] and editions[k]['整理字符']==r['基线字符'],k)
        else:
            require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        editions[k]=r
    e48=by_id(read('editions-048.csv'))
    require(set(e48)=={'2132','2393','2868','2481-02'},'048校订项')
    for k,r in e48.items():
        require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        editions[k]=r
    e49=by_id(read('editions-049.csv'))
    require(set(e49)==set('2069 2497 2489 2175 2601 N0077 2390-02'.split()),'049校订项')
    for k,r in e49.items():
        if k=='2497':
            require(r['基线SHA256']==editions[k]['整理SHA256'] and r['基线字符']==editions[k]['整理字符'],k)
        else:
            require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        editions[k]=r
    e50=by_id(read('editions-050.csv'))
    require(set(e50)==set('2658 2754 S0805 S0807 S0808 2450'.split()),'050校订项')
    for k,r in e50.items():
        require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        editions[k]=r
    e51=by_id(read('editions-051.csv'))
    require(set(e51)==set('2157 2717 2406 2469 2452 2034 2090 2300 S0810 2300-02'.split()),'051校订项')
    for k,r in e51.items():
        baseline=by_id(read('quotes-013.csv'))[k]['整理SHA256'] if k=='2157' else checks[k]['原存本SHA256']
        require((k not in editions if k!='2157' else editions[k]['整理SHA256']==baseline) and r['基线SHA256']==baseline and r['归一SHA256']==checks[k]['归一SHA256'],k)
        editions[k]=r
    e52=by_id(read('editions-052.csv'))
    require(set(e52)==set('2606 2105 2317 S0817 S0818 S0820'.split()),'052校订项')
    for k,r in e52.items():
        require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        editions[k]=r
    e53=by_id(read('editions-053.csv'))
    require(set(e53)==set('2227 2633 2767 2719 S0373 2257 2067 2660 2077 2259 2310 2768'.split()),'053校订项')
    for k,r in e53.items():
        if k in editions:
            require(r['基线SHA256']==editions[k]['整理SHA256'],k)
        else:
            require(r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        editions[k]=r
    e54=by_id(read('editions-054.csv'))
    require(set(e54)==set('2394 S0003 S0238 S0254 2884 2936 2825 2385 2594 2898 2899'.split()),'054校订项')
    for k,r in e54.items():
        if k in editions:
            require(r['基线SHA256']==editions[k]['整理SHA256'],k)
        else:
            require(r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        editions[k]=r
    e55=by_id(read('editions-055.csv'))
    require(set(e55)==set('2115 2912 2913 2229 2882 2578 2298 2822 S0546 S0654 S0601'.split()),'055校订项')
    for k,r in e55.items():
        if k in editions:
            require(r['基线SHA256']==editions[k]['整理SHA256'],k)
        else:
            require(r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        editions[k]=r
    e56=by_id(read('editions-056.csv'))
    require(set(e56)==set('2295 2434 2579'.split()),'056校订项')
    for k,r in e56.items():
        if k in editions:
            require(r['基线SHA256']==editions[k]['整理SHA256'],k)
        else:
            require(r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        editions[k]=r
    e57=by_id(read('editions-057.csv'))
    require(set(e57)==set('S0783 N0080'.split()),'057校订项')
    for k,r in e57.items():
        if k in editions:
            require(r['基线SHA256']==editions[k]['整理SHA256'],k)
        else:
            require(r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        editions[k]=r
    e58=by_id(read('editions-058.csv'))
    require(set(e58)==set('S0124 S0783 N0084'.split()),'058校订项')
    for k,r in e58.items():
        if k=='S0783':
            require(r['基线SHA256']==e57[k]['整理SHA256'] and r['基线字符']==e57[k]['整理字符'] and r['整理SHA256']==by_id(read('catalog.csv'))[k]['存本SHA256'],k)
        elif k in editions:
            require(r['基线SHA256']==editions[k]['整理SHA256'],k)
        else:
            require(r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        editions[k]=r
    e59=by_id(read('editions-059.csv'))
    require(set(e59)=={'N0086','2649'},'059校订项')
    for k,r in e59.items():
        require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        require(r['整理SHA256']==catalog[k]['存本SHA256'],k)
        editions[k]=r
    e60=by_id(read('editions-060.csv'))
    require(set(e60)=={'N0087','N0089','S0152'},'060校订项')
    for k,r in e60.items():
        require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        require(r['整理SHA256']==catalog[k]['存本SHA256'],k)
        editions[k]=r
    e61=by_id(read('editions-061.csv'))
    require(set(e61)=={'2184','N0091'},'061校订项')
    for k,r in e61.items():
        require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        require(r['整理SHA256']==catalog[k]['存本SHA256'],k)
        editions[k]=r
    e62=by_id(read('editions-062.csv'))
    require(set(e62)=={'2542','N0093'},'062校订项')
    for k,r in e62.items():
        require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        require(r['整理SHA256']==catalog[k]['存本SHA256'],k)
        editions[k]=r
    e63=by_id(read('editions-063.csv'))
    require(set(e63)=={'2226','2785-01'},'063校订项')
    for k,r in e63.items():
        require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        require(r['整理SHA256']==catalog[k]['存本SHA256'],k)
        editions[k]=r
    e64=by_id(read('editions-064.csv'))
    require(set(e64)=={'2178-81'},'064分注')
    for k,r in e64.items():
        require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        require(r['整理SHA256']==catalog[k]['存本SHA256'],k)
        editions[k]=r
    e69=by_id(read('editions-069.csv'))
    prior69=by_id(read('review-065.csv'))['2257-02']['存本SHA256']
    require(prior69=='77c09de6278c41af0228b40b4d06190a81979eea5fa83afa81cf6f6d6e43cc6e','领事旧版')
    e65=by_id(read('editions-065.csv'))
    require(set(e65)=={'2565','2625','2257-01','2257-02','N0094','2501','2607'},'065选本')
    for k,r in e65.items():
        if k in ('2565','2625'):
            require(editions[k]['整理SHA256']==r['基线SHA256'] and editions[k]['整理字符']==r['基线字符'],k)
        else:
            require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        require(r['整理SHA256']==(prior69 if k=='2257-02' else catalog[k]['存本SHA256']),k)
        editions[k]=r
    e66=by_id(read('editions-066.csv'))
    require(set(e66)=={'N0085','N0095'},'066选本')
    for k,r in e66.items():
        require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        require(r['整理SHA256']==catalog[k]['存本SHA256'],k)
        editions[k]=r
    e67=by_id(read('editions-067.csv'))
    require(set(e67)=={'N0096','N0097'},'067选本')
    for k,r in e67.items():
        require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        require(r['整理SHA256']==catalog[k]['存本SHA256'],k)
        editions[k]=r
    e68=by_id(read('editions-068.csv'))
    require(set(e68)=={'2122-01','2122-02','2379'},'068选本')
    for k,r in e68.items():
        if k=='2379':
            require(editions[k]['整理SHA256']==r['基线SHA256'] and editions[k]['整理字符']==r['基线字符'],k)
        else:
            require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        require(r['整理SHA256']==catalog[k]['存本SHA256'],k)
        editions[k]=r
    e92=by_id(read('editions-092.csv'))
    require(set(e69)=={'2275','N0098','2257-02'},'069选本')
    for k,r in e69.items():
        if k=='2257-02':
            require(editions[k]['整理SHA256']==prior69 and r['基线SHA256']=='46757eae247930c6278e24a68174adc64f743973ea1cf17690f311d77f6e5c7e',k)
        else:
            require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        require(r['整理SHA256']==(e92[k]['基线SHA256'] if k=='2275' else catalog[k]['存本SHA256']),k)
        editions[k]=r
    e70=by_id(read('editions-070.csv'))
    require(set(e70)=={'2364','2504'},'070选本')
    for k,r in e70.items():
        require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        require(r['整理SHA256']==catalog[k]['存本SHA256'],k)
        editions[k]=r
    e71=by_id(read('editions-071.csv'))
    require(set(e71)=={'2920','2924','2570'},'071选本')
    for k,r in e71.items():
        require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        require(r['整理SHA256']==catalog[k]['存本SHA256'],k)
        editions[k]=r
    e72=by_id(read('editions-072.csv'))
    require(set(e72)=={'2916','2922'},'072选本')
    for k,r in e72.items():
        require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        require(r['整理SHA256']==catalog[k]['存本SHA256'],k)
        editions[k]=r
    e73=by_id(read('editions-073.csv'))
    require(set(e73)=={'2923','2925','2929','S0827','2307'},'073选本')
    for k,r in e73.items():
        require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        require(r['整理SHA256']==catalog[k]['存本SHA256'],k)
        editions[k]=r
    e74=by_id(read('editions-074.csv'))
    require(set(e74)=={'2644','2293','2933','S0829'},'074选本')
    for k,r in e74.items():
        require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        require(r['整理SHA256']==catalog[k]['存本SHA256'],k)
        editions[k]=r
    e75=by_id(read('editions-075.csv'))
    require(set(e75)=={'2689','2877','S0830'},'075选本')
    for k,r in e75.items():
        require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        require(r['整理SHA256']==catalog[k]['存本SHA256'],k)
        editions[k]=r
    e76=by_id(read('editions-076.csv'))
    require(set(e76)=={'S0832','S0833'},'076选本')
    for k,r in e76.items():
        require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        require(r['整理SHA256']==catalog[k]['存本SHA256'],k)
        editions[k]=r
    e77=by_id(read('editions-077.csv'))
    require(set(e77)=={'S0418-01','S0418-14'},'077选本')
    for k,r in e77.items():
        require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        require(r['整理SHA256']==catalog[k]['存本SHA256'],k)
        editions[k]=r
    e78=by_id(read('editions-078.csv'))
    require(set(e78)=={'N0004-55','S0639','S0834','S0835'},'078选本')
    for k,r in e78.items():
        require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        require(r['整理SHA256']==catalog[k]['存本SHA256'],k)
        editions[k]=r
    e80=by_id(read('editions-080.csv'))
    require(set(e80)==set('S0836 2890 S0358 2460-25'.split()),'080选本')
    e79=by_id(read('editions-079.csv'))
    require(set(e79)==set('2634 2405 2460-25 S0600 S0738 S0416 S0443'.split()),'079选本')
    for k,r in e79.items():
        if k=='S0738':
            require(editions[k]['整理SHA256']==r['基线SHA256'],k)
        else:
            require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'],k)
        require(r['归一SHA256']==checks[k]['归一SHA256'] and r['整理SHA256']==(e80[k]['基线SHA256'] if k=='2460-25' else catalog[k]['存本SHA256']),k)
        editions[k]=r
    e81=by_id(read('editions-081.csv'))
    require(set(e81)==set('S0837 S0838 S0839 S0840 S0841 S0358'.split()),'081选本')
    for k,r in e80.items():
        if k=='2460-25':
            require(editions[k]['整理SHA256']==r['基线SHA256'] and editions[k]['整理字符']==r['基线字符'],k)
        else:
            require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        require(r['整理SHA256']==(e81[k]['基线SHA256'] if k=='S0358' else catalog[k]['存本SHA256']),k)
        editions[k]=r
    for k,r in e81.items():
        if k=='S0358':
            require(editions[k]['整理SHA256']==r['基线SHA256'] and editions[k]['整理字符']==r['基线字符'],k)
        else:
            require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        require(r['整理SHA256']==catalog[k]['存本SHA256'],k)
        editions[k]=r
    e82=by_id(read('editions-082.csv'))
    require(set(e82)=={'2460-30','S0768','S0796'},'082选本')
    for k,r in e82.items():
        require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        require(r['整理SHA256']==catalog[k]['存本SHA256'],k)
        editions[k]=r
    e83=by_id(read('editions-083.csv'))
    require(set(e83)==set('2208 2283 2325 2369 2507 2511 2576 2756 2783 S0842 S0843'.split()),'083选本')
    for k,r in e83.items():
        require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        require(r['整理SHA256']==catalog[k]['存本SHA256'],k)
        editions[k]=r
    e84=by_id(read('editions-084.csv'))
    require(set(e84)=={'2512','2557'},'084选本')
    for k,r in e84.items():
        require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        require(r['整理SHA256']==catalog[k]['存本SHA256'],k)
        editions[k]=r
    e85=by_id(read('editions-085.csv'))
    require(set(e85)==set('2288 2355 2539 2199 2428 2505 2538 2902 2166 2645 2380 S0845 S0846 S0847'.split()),'085新增存稿')
    for k,r in e85.items():
        require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        require(r['整理SHA256']==catalog[k]['存本SHA256'],k)
        editions[k]=r
    rev85,=read('revision-085.csv')
    require(rev85['编号']=='S0261' and rev85['旧稿SHA256']==checks['S0261']['原存本SHA256'] and rev85['选本SHA256']==catalog['S0261']['存本SHA256'],'S0261指纹')
    require('S0261' not in editions and int(rev85['旧稿字符'])==int(rev85['选本字符'])+int(rev85['异文字符'])==78130,'S0261字数')
    editions['S0261']={'整理字符':rev85['选本字符'],'整理SHA256':rev85['选本SHA256'],'基线SHA256':rev85['旧稿SHA256']}
    e86=by_id(read('editions-086.csv'))
    require(set(e86)==set('2545 2554 2620 2628 S0848 S0849 S0850'.split()),'086新增存稿')
    for k,r in e86.items():
        require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        require(r['整理SHA256']==catalog[k]['存本SHA256'],k)
        editions[k]=r
    rev86=read('links2795-086.csv')
    require(len(rev86)==3 and rev86[0]['拼合后文本SHA256']==rev86[1]['拼合后文本SHA256'],'2795重排')
    require(rev86[2]['028段SHA256']==editions['2795']['整理SHA256'] and rev86[2]['拼合后文本SHA256']==by_id(read('editions-108.csv'))['2795']['基线SHA256'],'2795版本链')
    require(int(rev86[2]['非空白字符'])+int(rev86[1]['非空白字符'])==int(editions['2795']['整理字符']),'2795字数')
    editions['2795']=dict(editions['2795'],整理字符=rev86[2]['非空白字符'],整理SHA256=rev86[2]['拼合后文本SHA256'])
    e87=by_id(read('editions-087.csv'))
    require(set(e87)==set('2284 2321 2629 2720 2838 2500 2253 2636 S0851 S0852 S0853 S0854'.split()),'087新增存稿')
    for k,r in e87.items():
        require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        require(r['整理SHA256']==catalog[k]['存本SHA256'],k)
        editions[k]=r
    e88=by_id(read('editions-088.csv'))
    require(set(e88)==set('2712 2823 2805 2332 2490 2544 2885 S0683-01 2804 2324'.split()),'088新增存稿')
    for k,r in e88.items():
        require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        require(r['整理SHA256']==catalog[k]['存本SHA256'],k)
        editions[k]=r
    e89=by_id(read('editions-089.csv'))
    require(set(e89)=={'2053','2579-07','S0537-01'},'089存稿')
    for k,r in e89.items():
        if k=='2053':
            require(editions[k]['整理SHA256']==r['基线SHA256'],k)
        else:
            require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        require(r['整理SHA256']==catalog[k]['存本SHA256'],k)
        editions[k]=r
    e90=by_id(read('editions-090.csv'))
    require(set(e90)=={'2096','2270','2529','2579-02','2160-01','2280-01'},'090存稿')
    for k,r in e90.items():
        require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        require(r['整理SHA256']==catalog[k]['存本SHA256'],k)
        editions[k]=r
    e91=by_id(read('editions-091.csv'))
    require(set(e91)=={'2139','2254','2484','2193','2261','2535','2837','2619','N0013'},'091存稿')
    for k,r in e91.items():
        if k=='2619':
            require(r['基线SHA256']==editions[k]['整理SHA256']==new28[k]['整理SHA256'],k)
        else:
            require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        require(r['整理SHA256']==catalog[k]['存本SHA256'],k)
        editions[k]=r
    require(set(e92)=={'2174','2548','2652','2675','2816','2661','2563','2275','2800'},'092存稿')
    for k,r in e92.items():
        if k=='2275':
            require(r['基线SHA256']==editions[k]['整理SHA256']==e69[k]['整理SHA256'],k)
        else:
            require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        require(r['整理SHA256']==catalog[k]['存本SHA256'],k)
        editions[k]=r
    e93=by_id(read('editions-093.csv'))
    require(set(e93)==set('2292 2540 2244 2762 2061 2112 2383 2143 2465 2071 2651 2282 2083 2410 2304'.split()),'093存稿')
    for k,r in e93.items():
        require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        require(r['整理SHA256']==catalog[k]['存本SHA256'],k)
        editions[k]=r
    e94=by_id(read('editions-094.csv'))
    require(set(e94)==set('2337 2488 2893 2700 2616 2401 2787 2225 2046 2608 2361 2678'.split()),'094存稿')
    for k,r in e94.items():
        require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        require(r['整理SHA256']==catalog[k]['存本SHA256'],k)
        editions[k]=r
    e95=by_id(read('editions-095.csv'))
    require(set(e95)==set('2403 2808 2876 2168 2404 2588 2050 2134 2207 2289 2546 2587 2596 2722 2205'.split()),'095存稿')
    for k,r in e95.items():
        require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        require(r['整理SHA256']==catalog[k]['存本SHA256'],k)
        editions[k]=r
    e96=by_id(read('editions-096.csv'))
    require(set(e96)==set('2179 2276 2344 2376 2443 2663 2698 2731 2853 2200 2725 2301 2055 2260 2363 2835'.split()),'096存稿')
    for k,r in e96.items():
        require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        require(r['整理SHA256']==catalog[k]['存本SHA256'],k)
        editions[k]=r
    e97=by_id(read('editions-097.csv'))
    require(set(e97)==set('2769 2826 2871 2541 2669 2251 2615 2128 2164 2281 2354 2396 2778 2801 2850 2704 2271 2793'.split()),'097存稿')
    for k,r in e97.items():
        require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        require(r['整理SHA256']==catalog[k]['存本SHA256'],k)
        editions[k]=r
    e98=by_id(read('editions-098.csv'))
    require(set(e98)==set('2156 2551 2631 2339 2242 2356 2420 2524 2686 2806 2824 2030 2070 2087 2103'.split()),'098存稿')
    for k,r in e98.items():
        require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        require(r['整理SHA256']==catalog[k]['存本SHA256'],k)
        editions[k]=r
    e100=by_id(read('editions-100.csv'))
    require(set(e100)==set('2749 2692 2709 2711 2391 2155 2888 2120 2161 2238 2305 2316 2365 2366 2492 2547 2561 2571 2589 2664 2667 2916-05'.split()),'100存稿')
    for k,r in e100.items():
        require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        require(r['整理SHA256']==catalog[k]['存本SHA256'],k)
        editions[k]=r
    e101=by_id(read('editions-101.csv'))
    require(set(e101)==set('2188 2729 2784 2786 2861 2866 2867 2703-02 S0861 S0862'.split()),'101存稿')
    for k,r in e101.items():
        require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        require(r['整理SHA256']==catalog[k]['存本SHA256'],k)
        editions[k]=r
    e102=by_id(read('editions-102.csv'))
    require(set(e102)==set('2035 2064 2146 2348 2433 2655 2710 2736 2178-07 2178-64 S0863 S0864 S0865'.split()),'102存稿')
    for k,r in e102.items():
        require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        require(r['整理SHA256']==catalog[k]['存本SHA256'],k)
        editions[k]=r
    e103=by_id(read('editions-103.csv'))
    require(set(e103)==set('2093 2107 2498 2830 2340 2593 2048 2847 2178-45 2178-90 S0863-02 S0866 S0867 S0868 S0869 S0870'.split()),'103存稿')
    for k,r in e103.items():
        require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        require(r['整理SHA256']==catalog[k]['存本SHA256'],k)
        editions[k]=r
    e104=by_id(read('editions-104.csv'))
    require(set(e104)==set('2313 2178-02 S0871 S0872 S0873 S0874 S0875 S0876 S0877 S0878'.split()),'104存稿')
    for k,r in e104.items():
        require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        require(r['整理SHA256']==catalog[k]['存本SHA256'],k)
        editions[k]=r
    e109=by_id(read('editions-109.csv'))
    e105=by_id(read('editions-105.csv'))
    require(set(e105)==set('2106 2089 2480 S0879 S0880'.split()),'105存稿')
    for k,r in e105.items():
        require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        require(r['整理SHA256']==(e109[k]['基线SHA256'] if k=='S0880' else catalog[k]['存本SHA256']),k)
        editions[k]=r
    e106=by_id(read('editions-106.csv'))
    require(set(e106)==set('2807 2082 2414 2799 S0594-02 2622-02 2622-03 2207-02 2207-03'.split()),'106存稿')
    for k,r in e106.items():
        require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        require(r['整理SHA256']==catalog[k]['存本SHA256'],k)
        editions[k]=r
    e107=by_id(read('editions-107.csv'))
    require(set(e107)==set('2318'.split()),'107存稿')
    for k,r in e107.items():
        require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        require(r['整理SHA256']==catalog[k]['存本SHA256'],k)
        editions[k]=r
    e108=by_id(read('editions-108.csv'))
    require(set(e108)=={'2795'},'108选本')
    for k,r in e108.items():
        require(r['基线SHA256']==editions[k]['整理SHA256'] and r['基线字符']==editions[k]['整理字符'],k)
        require(r['整理SHA256']==by_id(read('editions-297.csv'))[k]['基线SHA256'] and r['整理字符']=='76839',k)
        editions[k]=r
    require(set(e109)=={'S0102','S0880','S0881'},'109版本')
    for k,r in e109.items():
        if k=='S0881':
            require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'],k)
        else:
            require(r['基线SHA256']==editions[k]['整理SHA256'] and r['基线字符']==editions[k]['整理字符'],k)
        require(r['归一SHA256']==checks[k]['归一SHA256'] and r['整理SHA256']==(by_id(read('editions-327.csv'))[k]['基线SHA256'] if k=='S0102' else catalog[k]['存本SHA256']),k)
        editions[k]=r
    e110=by_id(read('editions-110.csv'))
    require(set(e110)=={'S0378','S0882','S0883','S0884'},'110版本')
    for k,r in e110.items():
        require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'],k)
        require(r['归一SHA256']==checks[k]['归一SHA256'] and r['整理SHA256']==catalog[k]['存本SHA256'],k)
        require(int(r['基线字符'])-int(r['整理字符'])==(686 if k=='S0378' else 0),k)
        editions[k]=r
    e111=by_id(read('editions-111.csv'))
    require(set(e111)=={'S0885','S0886','S0887'},'111版本')
    for k,r in e111.items():
        require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'],k)
        require(r['归一SHA256']==checks[k]['归一SHA256'] and r['整理SHA256']==catalog[k]['存本SHA256'],k)
        require(r['基线字符']==r['整理字符'] and (r['基线SHA256']==r['整理SHA256'])==(k!='S0887'),k)
        editions[k]=r
    e112=by_id(read('editions-112.csv'))
    require(set(e112)=={'2479-02','2479-03'},'112版本')
    for k,r in e112.items():
        require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'],k)
        require(r['归一SHA256']==checks[k]['归一SHA256'] and r['整理SHA256']==(by_id(read('editions-115.csv'))[k]['基线SHA256'] if k=='2479-03' else catalog[k]['存本SHA256']),k)
        require(int(r['基线字符'])-int(r['整理字符'])==(25 if k=='2479-02' else 19),k)
        editions[k]=r
    e113=by_id(read('editions-113.csv'))
    require(set(e113)=={'2190','2214','2370'},'113版本')
    for k,r in e113.items():
        if k=='2370':
            require(editions[k]['整理SHA256']==r['整理SHA256'] and editions[k]['分件数']=='1',k)
        else:
            require(k not in editions,k)
        require(r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        require(r['整理SHA256']==catalog[k]['存本SHA256'] and r['整理字符']==catalog[k]['非空白字符'],k)
        editions[k]=r
    e127,=read('editions-127.csv')
    e114=by_id(read('editions-114.csv'))
    require(set(e114)=={'2278-02','2278-06','2278-06-02','2395-01'},'114版本')
    for k,r in e114.items():
        require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'],k)
        require(r['归一SHA256']==checks[k]['归一SHA256'] and r['整理SHA256']==(e127['基线SHA256'] if k=='2278-06-02' else catalog[k]['存本SHA256']),k)
        require(int(r['整理字符'])-int(r['基线字符'])=={'2278-06':2,'2278-06-02':1}.get(k,0),k)
        editions[k]=r
    e115=by_id(read('editions-115.csv'))
    require(set(e115)=={'2479-03','S0033'},'115版本')
    for k,r in e115.items():
        if k=='2479-03':
            require(editions[k]['整理SHA256']==r['基线SHA256'] and editions[k]['整理字符']==r['基线字符']=='10092',k)
            require(r['整理字符']=='10085' and checks[k]['正篇覆盖']=='127',k)
        else:
            require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256'],k)
            require(r['整理字符']=='186305' and checks[k]['正篇覆盖']=='28',k)
        require(r['归一SHA256']==checks[k]['归一SHA256'] and r['整理SHA256']==catalog[k]['存本SHA256'],k)
        editions[k]=r
    e117=by_id(read('editions-117.csv'))
    require(set(e117)=={'S0722'} and 'S0722' not in editions,'117版本')
    for k,r in e117.items():
        require(r['基线SHA256']==checks[k]['原存本SHA256']==r['整理SHA256']==catalog[k]['存本SHA256'],k)
        require(r['归一SHA256']==checks[k]['归一SHA256'] and r['整理字符']=='3312',k)
        editions[k]=r
    e120=by_id(read('editions-120.csv'))
    wiki120=by_id(read('wiki-rights-120.csv'))
    require(set(wiki120)=={'S0724','S0769','S0770','S0771','S0772','S0773'} and set(e120)==set(wiki120)|{'S0888'},'120来源')
    for k,r in e120.items():
        require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256']==r['整理SHA256'],'120版本'+k)
        require(r['归一SHA256']==checks[k]['归一SHA256'] and r['整理字符']==checks[k]['非空白字符'],k)
        editions[k]=r
    e122=by_id(read('editions-122.csv'))
    require(set(e122)=={'S0469','S0560'},'122版本')
    for k,r in e122.items():
        require(k not in editions and r['基线SHA256']==checks[k]['原存本SHA256']==r['整理SHA256'],k)
        require(r['归一SHA256']==checks[k]['归一SHA256'] and r['整理字符']==checks[k]['非空白字符'],k)
        editions[k]=r
    e123,=read('editions-123.csv')
    require(e123['编号']=='2159' and e123['基线SHA256']==checks['2159']['原存本SHA256'] and e123['基线字符']=='38525','123基线')
    require(e123['整理字符']=='38504' and e123['整理SHA256']=='9da8f3120faeae2922ad17ff4ea55954fb2ff1cc17d764cf457cbdf8d1286f22','123选本')
    editions['2159']=e123
    e125=by_id(read('editions-125.csv'))
    require(set(e125)=={'S0889','S0890','S0891'},'125三篇')
    for k,x in e125.items():
        require(k not in editions and x['整理SHA256']==checks[k]['原存本SHA256']==catalog[k]['存本SHA256'] and x['归一SHA256']==checks[k]['归一SHA256'],k)
        editions[k]=x
    e126,=read('editions-126.csv')
    require(e126['编号']=='S0726' and e126['基线SHA256']==editions['S0726']['整理SHA256'] and e126['基线字符']=='123075','126基线')
    require(e126['整理SHA256']=='7e3a1fe801b9701c8adcce3dafc62b5637bbb8e0f696ca289b977350f57cc308' and e126['整理字符']=='256542','126选本')
    editions['S0726']=e126
    require(e127['编号']=='2278-06-02' and e127['基线字符']==e114['2278-06-02']['整理字符']=='4025','127校前')
    require(e127['整理字符']=='4026' and e127['整理SHA256']=='949c2cadb5a507dcf5c602274945574deceb515a853ef810d86af75bdf63dd1d','127校后')
    editions['2278-06-02']=e127
    e128=by_id(read('editions-128.csv'))
    require(set(e128)=={'S0892','S0893'},'128新增')
    for k,x in e128.items():
        require(k not in editions and x['整理SHA256']==checks[k]['原存本SHA256']==catalog[k]['存本SHA256'] and x['归一SHA256']==checks[k]['归一SHA256'],k)
        editions[k]=x
    e130,=read('editions-130.csv')
    require(e130['编号']=='2278-04' and e130['整理SHA256']==catalog['2278-04']['存本SHA256']==checks['2278-04']['原存本SHA256'],'130选本')
    editions['2278-04']=e130
    for k276,r276 in by_id(read('editions-276.csv')).items():
        require(k276 not in editions and r276['基线SHA256']==checks[k276]['原存本SHA256'] and r276['基线字符']==checks[k276]['非空白字符'],'276基线')
        editions[k276]=r276
    for k273,r273 in by_id(read('editions-273.csv')).items():
        require(k273 not in editions and r273['基线SHA256']==checks[k273]['原存本SHA256'] and r273['基线字符']==checks[k273]['非空白字符'],'273基线')
        editions[k273]=r273
    for k267,r267 in by_id(read('editions-267.csv')).items():
        require(k267 not in editions and r267['基线SHA256']==checks[k267]['原存本SHA256'] and r267['基线字符']==checks[k267]['非空白字符'],'267基线')
        editions[k267]=r267
    waves260,=read('editions-260.csv')
    require(waves260['编号']=='2494' and '2494' not in editions and waves260['基线SHA256']==checks['2494']['原存本SHA256'] and waves260['基线字符']==checks['2494']['非空白字符'],'260基线')
    editions['2494']=waves260
    power258,=read('editions-258.csv')
    require(power258['编号']=='2627' and '2627' not in editions and power258['基线SHA256']==checks['2627']['原存本SHA256'] and power258['基线字符']==checks['2627']['非空白字符'],'258基线')
    editions['2627']=power258
    e297,=read('editions-297.csv')
    require(e297['编号']=='2795' and editions['2795']['整理SHA256']==e297['基线SHA256'] and e297['整理SHA256']==catalog['2795']['存本SHA256'] and e297['基线字符']=='76839' and e297['整理字符']=='76838','297版本链')
    editions['2795']=e297
    e314,=read('editions-314.csv')
    require(e314['编号']=='S0739' and editions['S0739']['整理SHA256']==e314['基线SHA256'] and e314['整理字符']=='39125' and e314['整理SHA256']==catalog['S0739']['存本SHA256'],'314选本承接')
    editions['S0739']=e314
    e316=by_id(read('editions-316.csv'))
    require(set(e316)=={'2079','2820'} and len(read('signs-316.csv'))==3,'316校句')
    for key,item in e316.items():
        require(item['基线SHA256']==by_id(read('release-033.csv'))[key]['选本SHA256'] and item['整理SHA256']==catalog[key]['存本SHA256'],'316版本承接')
        editions[key]=item
    e319,=read('editions-319.csv')
    require(e319['编号']=='2642' and editions['2642']['整理SHA256']==e319['基线SHA256'] and catalog['2642']['存本SHA256']==e319['整理SHA256'] and e319['整理字符']=='3695','319版本承接')
    editions['2642']=e319
    e320,=read('editions-320.csv')
    require(e320['编号']=='S0633' and by_id(read('editions-012.csv'))['S0633']['整理SHA256']==e320['基线SHA256'] and e320['整理字符']=='12142' and e320['整理SHA256']==catalog['S0633']['存本SHA256'],'320版本承接')
    editions['S0633']=e320
    e324,=read('editions-324.csv')
    require(e324['编号']=='S0775' and by_id(read('editions-037.csv'))['S0775']['整理SHA256']==e324['基线SHA256'] and e324['整理字符']=='2227' and e324['整理SHA256']==catalog['S0775']['存本SHA256'],'324版本承接')
    editions['S0775']=e324
    e327,=read('editions-327.csv')
    require(e327['编号']=='S0102' and e109['S0102']['整理SHA256']==e327['基线SHA256'] and e327['整理字符']=='212010' and e327['整理SHA256']==catalog['S0102']['存本SHA256'],'327版本承接')
    editions['S0102']=e327
    e338,=read('editions-338.csv')
    require(e338['编号']=='2440' and e338['基线SHA256']==by_id(read('release-additions-040.csv'))['2440']['选本SHA256'] and e338['整理SHA256']==catalog['2440']['存本SHA256'] and e338['整理字符']=='2509','338版本承接')
    editions['2440']=e338
    e430,=read('editions-430.csv')
    require(e430['编号']=='S0638' and e430['基线SHA256']==checks['S0638']['原存本SHA256'] and e430['整理字符']=='6778' and e430['整理SHA256']==catalog['S0638']['存本SHA256'],'430校读')
    editions['S0638']=e430
    e432,=read('editions-432.csv')
    require(e432['编号']=='S0635' and e432['基线SHA256']==checks['S0635']['原存本SHA256'] and e432['整理字符']=='13977' and e432['整理SHA256']==catalog['S0635']['存本SHA256'],'432校读')
    editions['S0635']=e432
    e462,=read('editions-462.csv')
    require(e462['编号']=='2311-02' and e462['基线SHA256']==checks['2311-02']['原存本SHA256'] and e462['整理SHA256']==catalog['2311-02']['存本SHA256'] and e462['整理字符']=='27061','462支线版本')
    editions['2311-02']=e462
    e463,=read('editions-463.csv')
    require(e463['编号']=='N0005-01' and e463['基线SHA256']==checks['N0005-01']['原存本SHA256'] and e463['整理SHA256']==catalog['N0005-01']['存本SHA256'] and e463['整理字符']=='2436','463讲演')
    editions['N0005-01']=e463
    e469,=read('editions-469.csv')
    require(e469['编号']=='2149-01' and e469['基线SHA256']==checks['2149-01']['原存本SHA256'] and e469['整理SHA256']==catalog['2149-01']['存本SHA256'] and e469['整理字符']=='58015','469支线版本')
    editions['2149-01']=e469
    e472,=read('editions-472.csv')
    require(e472['编号']=='2604-01' and e472['基线SHA256']==checks['2604-01']['原存本SHA256'] and e472['整理SHA256']==catalog['2604-01']['存本SHA256'] and e472['整理字符']=='87250','472支线版本')
    editions['2604-01']=e472
    e473,=read('editions-473.csv')
    require(e473['编号']=='2869-03' and e473['基线SHA256']==checks['2869-03']['原存本SHA256'] and e473['整理SHA256']==catalog['2869-03']['存本SHA256'] and e473['整理字符']=='59254','473支线版本')
    editions['2869-03']=e473
    e477,=read('editions-477.csv')
    require(e477['编号']=='2875-14' and e477['基线SHA256']==checks['2875-14']['原存本SHA256'] and e477['整理SHA256']==catalog['2875-14']['存本SHA256'] and e477['整理字符']=='7211','477支线版本')
    editions['2875-14']=e477
    e493,=read('editions-493.csv')
    require(e493['编号']=='2077-01' and e493['基线SHA256']==checks['2077-01']['原存本SHA256'] and e493['整理SHA256']==catalog['2077-01']['存本SHA256'] and e493['整理字符']=='15418','493支线版本')
    editions['2077-01']=e493
    e497,=read('editions-497.csv')
    require(e497['编号']=='S0777-04' and e497['基线SHA256']==checks['S0777-04']['原存本SHA256'] and e497['整理SHA256']==catalog['S0777-04']['存本SHA256'] and e497['整理字符']=='54954','497支线版本')
    editions['S0777-04']=e497
    e501=by_id(read('editions-501.csv'))['S0976']
    require(e501['基线SHA256']==checks['S0976']['原存本SHA256'] and e501['整理SHA256']==catalog['S0976']['存本SHA256'] and e501['基线字符']=='247' and e501['整理字符']=='246','501重字')
    editions['S0976']=e501
    e504,=read('editions-504.csv')
    require(e504['编号']=='2599' and e504['基线SHA256']==checks['2599']['原存本SHA256'] and e504['整理SHA256']==catalog['2599']['存本SHA256'] and e504['整理字符']=='40896','504分段稿')
    editions['2599']=e504
    e508,=read('editions-508.csv')
    require(e508['编号']=='N0026' and e508['基线SHA256']==checks['N0026']['原存本SHA256']==by_id(read('release-033.csv'))['N0026']['选本SHA256'] and e508['整理SHA256']==catalog['N0026']['存本SHA256'],'508校字')
    editions['N0026']=e508
    e509,=read('editions-509.csv')
    require(e509['编号']=='2247' and e509['基线SHA256']==checks['2247']['原存本SHA256']==by_id(read('release-033.csv'))['2247']['选本SHA256'] and e509['整理SHA256']==catalog['2247']['存本SHA256'],'509增补')
    editions['2247']=e509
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
        require(sum(int(x['非空白字符']) for x in seq)==(9905 if k=='S0631' else int(e55[k]['基线字符']) if k=='2298' else int(catalog[k]['非空白字符'])), k)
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
    require(set(groups)==set(by_id(read('editions-003.csv')))==set(by_id(read('sources-003.csv'))),'003来源')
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
    stories=by_id(read('stories-004.csv'))
    require(len(stories)==9 and sum(int(r['非空白字符']) for r in stories.values())==19241,'004旧藏')
    for k,x in stories.items():
        require(x['SHA256']==checks[k]['原存本SHA256'] and x['归一SHA256']==checks[k]['归一SHA256'],k)
    origins=read('origins-004.csv')
    require(len(origins)==13 and {r['编号'] for r in origins}==set(stories),'004原件')
    variants=read('variants-004.csv')
    require(len(variants)==8 and sum(int(x['长本字数'])-int(x['续校字数']) for x in variants)==267,'004异文')
    overlap=by_id(read('overlap-004.csv'))
    passages=read('passages-004.csv')
    require(len(overlap)==5 and len(passages)==42,'004区间')
    for k,x in overlap.items():
        require(x['校读SHA256']==checks[k]['原存本SHA256'] and x['正篇覆盖']==checks[k]['正篇覆盖'],k)
        require(int(x['正篇覆盖'])+int(x['未命中'])==int(checks[k]['归一长度']),k)
        seq=[row for row in passages if row['编号']==k]
        require(len(seq)==int(x['长区间数']),k)
        end=0
        for r in seq:
            start,stop=int(r['归一起']),int(r['归一止'])
            require(end<=start<stop<=int(x['归一长度']) and stop-start==int(r['未命中长度'])>=80,k)
            end=stop
    gaps=read('gaps-004.csv')
    require(len(gaps)==78 and len(set(x['发文号'] for x in gaps))==78,'缺章定位')
    for k,n,m in [('S0063',75,4),('S0401',2,1)]:
        current=[r for r in gaps if r['编号']==k and r['类型']!='初稿定位']
        require([int(x['序号']) for x in current]==list(range(1,n+1)),k)
        require(sum(int(x['字符'] or 0) for x in current)==int(checks[k]['非空白字符']),k)
        require([int(x['序号']) for x in current if x['SHA256']]==list(range(1,m+1)),k)
    require({x['发文号'] for x in gaps if x['序号']=='72'}=={'532649864','532649911'},'第72节')
    require(all(not x['字符'] and not x['SHA256'] for x in gaps if x['进度']=='未取'),'未取缺章')
    current = by_id(read('editions-005.csv'))
    seq = read('chapters-005.csv')
    expected = dict(S0672=2,S0737=3,S0738=7,S0739=12,S0601=9,S0740=38,S0359=83)
    require(set(current)==set(expected) and len(seq)==sum(expected.values()), '005分章')
    for k,n in expected.items():
        part = [x for x in seq if x['编号']==k]
        ed = current[k]
        require(ed['基线SHA256']==checks[k]['原存本SHA256'] and ed['基线字符']==checks[k]['非空白字符'], k)
        require(ed['整理SHA256']==(editions[k]['基线SHA256'] if k in ('S0737','S0359','S0601','S0738','S0739') else catalog[k]['存本SHA256']) and int(ed['分件数'])==n, k)
        require([int(x['章序']) for x in part]==list(range(1,n+1)),k)
        require(sum(int(x['非空白字符']) for x in part)==int(ed['整理字符']), k)
        require(len({x['来源'] for x in part})==n, k)
        for x in part:
            require(all(re.fullmatch('[0-9a-f]{64}',x[y]) for y in ['SHA256','原段SHA256','存本分件SHA256']), k)
    require(len(read('changes-005.csv'))==221 and len(read('annex-005.csv'))==70, '005校记')
    require(len(read('resources-005.csv'))==50 and len(read('flags-005.csv'))==165,'005疑点')
    require(Counter(x['用法'] for x in read('symbols-005.csv'))=={'计算或尺寸':6,'遮字照存':3,'作者注号':1},'005星号')
    borrowed = read('borrowed-005.csv')
    for k,total in [('S0672',1882),('S0740',10562)]:
        used = set()
        for x in read('overlap-005.csv'):
            if x['编号']!=k:
                continue
            start, stop = int(x['本稿起']),int(x['本稿止'])
            require(0<=start<stop<=int(checks[k]['归一长度']), k)
            require(stop-start==int(x['长度'])==int(x['对照止'])-int(x['对照起'])>=15,k)
            used.update(range(start,stop))
        require(len(used)==total==sum(int(x['同文字']) for x in borrowed if x['编号']==k), k)
        for row in borrowed:
            if row['编号']==k:
                require(len(used.intersection(range(int(row['归一起']),int(row['归一止']))))==int(row['同文字']), k)
    require(sum(int(x['同文字']) for x in borrowed if x['编号']=='S0740' and 32<=int(x['章序'])<=36)==10435,'改编五章')
    current = by_id(read('editions-006.csv'))
    part6 = read('chapters-006.csv')
    require(set(current)==set(by_id(read('mirrors-006.csv')))=={'S0727','S0736'}, '006来源')
    require(len(part6)==60 and len(read('annex-006.csv'))==13, '006分章')
    for k,n,total in [('S0727',8,20257),('S0736',52,83335)]:
        ed = current[k]
        seq = [x for x in part6 if x['编号']==k]
        require(ed['基线SHA256']==checks[k]['原存本SHA256'] and ed['基线字符']==checks[k]['非空白字符'], k)
        require(ed['整理SHA256']==catalog[k]['存本SHA256'] and int(ed['分件数'])==n, k)
        require([int(x['章序']) for x in seq]==list(range(1,n+1)),k)
        require(sum(int(x['非空白字符']) for x in seq)==int(ed['整理字符'])==total,k)
        require(sum(int(x['基线字符']) for x in seq)==int(ed['基线字符']), k)
        require(len({x['来源'] for x in seq})==n and all('#L' in x['来源'] for x in seq), k)
        for x in seq:
            require(all(re.fullmatch('[0-9a-f]{64}',x[y]) for y in ['原段SHA256','存本分件SHA256','SHA256']),k)
        if k=='S0727':
            require(int(seq[2]['非空白字符'])-int(seq[2]['基线字符'])==1225,k)
            require(sum(int(x['非空白字符']) for x in seq[:3])==7873,k)
        else:
            require([int(x['章序']) for x in seq if '补题' in x['说明']]==[42,45,48],k)
            floors=[int(x['目录楼号']) for x in seq]
            require(floors==sorted(set(floors)) and floors[0]==1 and floors[-1]==449,k)
            dup=read('reposts-006.csv')
            require([int(x['章序']) for x in dup]==list(range(7,14)),k)
            require(sum(int(x['去空白字符']) for x in dup)==11163,k)
            for x in dup:
                require(seq[int(x['章序'])-1]['来源']==x['选本'],k)
    leads=by_id(read('leads-006.csv'))
    require(set(leads)<=original and len(leads)==44, '006核查')
    require(len({x['官坛'] for x in leads.values()})==44 and sum(x['署名']=='乐在其中2' for x in leads.values())==42, '006帖号')
    for k,x in leads.items():
        require(x['官坛']==catalog[k]['来源'] and x['作品']==catalog[k]['作品'],k)
        require(sum(int(x[col]) for col in ['正篇','原库其他','补遗','历史底稿','旧Wiki','北朝','存本'])==int(x['全题命中文件']),k)
    current = by_id(read('editions-007.csv'))
    parts = read('chapters-007.csv')
    expected = {'S0726': (1,22,123075), 'S0729': (0,18,38694), 'S0741': (1,1,2149)}
    require(set(expected)==set(current) and len(parts)==42, '007分件')
    for k,(first,last,total) in expected.items():
        ed = current[k]
        group = [x for x in parts if x['编号']==k]
        require(ed['基线SHA256']==checks[k]['原存本SHA256'] and ed['基线字符']==checks[k]['非空白字符'],k)
        require(ed['整理SHA256']==(e126['基线SHA256'] if k=='S0726' else catalog[k]['存本SHA256']) and int(ed['分件数'])==len(group),k)
        require([int(x['章序']) for x in group]==list(range(first,last+1)),k)
        require(sum(int(x['非空白字符']) for x in group)==int(ed['整理字符'])==total,k)
        require(len(set(x['SHA256'] for x in group))==len(group),k)
        for x in group:
            require(all(re.fullmatch('[0-9a-f]{64}',x[y]) for y in ['原段SHA256','SHA256','归一SHA256']),k)
            require(int(x['起行'])<=int(x['止行']) and '#L'+x['起行'] in x['来源'],k)
        if k=='S0729':
            require(group[0]['SHA256']==ed['基线SHA256'],k)
            require([x['来源版本'] for x in group]==['档1']*11+['档2']*8,k)
            require(sum(int(x['非空白字符']) for x in group[1:])==36693,k)
        if k=='S0726':
            require(sum(int(x['非空白字符']) for x in group[14:17])==13055,k)
    gaps = read('gaps-007.csv')
    require([int(x['章序']) for x in gaps]==list(range(23,51)) and all(x['编号']=='S0726' for x in gaps),'007缺章')
    require(len(read('sources-007.csv'))==6 and len(read('annex-007.csv'))==13,'007来源')
    require(len(read('cues-007.csv'))==13, '007提示')
    ads = read('ads-007.csv')
    require(len({(x['档号'],x['行号']) for x in ads})==len(ads)==38,'007推广')
    require(sum(int(x['移出长度']) for x in ads)==1005,'007隔离')
    matches = read('overlap-007.csv')
    require(len(matches)==4 and sum(int(x['同文长度']) for x in matches)==138,'007同文')
    stop = 0
    for x in matches:
        require(x['参照卷']=='1008' and x['参照章']=='37' and x['章序']=='21','007分集')
        require(stop<=int(x['归一起'])<int(x['归一止']),'007坐标')
        stop = int(x['归一止'])
        require(stop-int(x['归一起'])==int(x['同文长度'])==int(x['对照止'])-int(x['对照起']),'007区间')
    leads=by_id(read('leads-007.csv'))
    require(set(leads)<=original and len(leads)==15,'007线索')
    for k,x in leads.items():
        require(catalog[k]['来源']==x['原帖'] and catalog[k]['作品']==x['作品'],k)
    current=by_id(read('editions-008.csv'))
    expected={'S0269':11,'S0551':3,'S0395':1,'S0178':2,'S0208':16}
    require(set(expected)==set(current),'008书目')
    parts=read('chapters-008.csv')
    edits=read('edits-008.csv')
    annex=read('annex-008.csv')
    history=read('history-008.csv')
    require((len(parts),len(annex),len(edits),len(history))==(33,12,31,40),'008件数')
    old={}
    for n in [3,5,7,13]:
        for x in read('../collection-%d-parts.csv'%n):
            if x['编号'] in expected or x['编号']=='S0198':
                old[x['编号'],x['分区']=='正文',x['顺序']]=x
    require(len(old)==len(parts+annex+history),'008来源')
    for x in parts+annex+history:
        k=x['编号']
        y=old.pop((k,x['分区']=='正文',x['顺序']))
        require(x['原件SHA256']==y['分件 SHA-256'] and x['原帖']==y['阅读地址'],k)
        require(x['原帖'].endswith('#pid'+x['发文号']),k)
        require(x['原件字符']==(y.get('非空白字符') or y.get('正文非空白字符')),k)
    for k,n in expected.items():
        e=current[k]
        require(e['基线SHA256']==checks[k]['原存本SHA256'] and e['整理SHA256']==(new28[k]['基线SHA256'] if k=='S0551' else catalog[k]['存本SHA256']),k)
        group=[q for q in parts if q['编号']==k]
        require([int(x['顺序'])for x in group]==list(range(1,n+1)),k)
        end=-1
        for x in group:
            require(int(x['存本起行'])==end+2,k)
            end=int(x['存本止行'])
            changes=[z for z in edits if z['编号']==k and z['分件']==x['顺序']]
            require(all(int(x['存本起行'])<=int(z['起行'])<=int(z['止行'])<=end and z['发文号']==x['发文号'] for z in changes),k)
            require(sum(int(z['整理字符'])-int(z['原字符']) for z in changes)==int(x['整理字符'])-int(x['原件字符']),k)
        require(sum(int(x['原件字符']) for x in group)==int(e['基线字符']),k)
        require(sum(int(x['整理字符']) for x in group)==int(e['整理字符']),k)
    pids=[int(x['发文号']) for x in history if x['分区']=='正文']
    require(len(set(pids))==36 and sorted(pids)==pids and pids[-1]==532614948,'金陵梦章序')
    replies=read('audio-008.csv')
    require([int(x['在前章数']) for x in replies]==[20,23,36],'金陵梦排除')
    notes={x['原始说明']:x['依据'] for x in read('../collection-7-audio.csv') if x['编号']=='S0198'}
    for x in replies:
        n=int(x['在前章数'])
        require(sum(p<int(x['回复号']) for p in pids)==n and str(pids[n-1])==x['前章发文号'],'金陵梦时间')
        require(x['后章发文号']==(str(pids[n]) if n<36 else ''),'金陵梦后章')
        require(notes[x['证据']]==x['第七辑核查说明'],'金陵梦证据')
    for x in read('overlap-008.csv'):
        require(int(x['归一止'])-int(x['归一起'])==int(x['同文长度'])==int(x['对照止'])-int(x['对照起'])>=15,'008同文')
    for k in ['W0347','W0366']:
        require(catalog[k]['分类']=='G' and sum(int(x['分件字符']) for x in read('materials-008.csv') if x['编号']==k)==int(checks[k]['非空白字符']),k)
    current=by_id(read('editions-009.csv'))
    expected={'S0553':21,'S0402':8,'S0477':12,'S0477-A':1,'S0100':8,'S0747':3,'2785':22}
    parts=read('chapters-009.csv')
    annex=read('annex-009.csv')
    require(set(current)==set(expected) and (len(parts),len(annex))==(75,26),'009篇目')
    old={}
    for n in [5,9,13]:
        for x in read('../collection-%d-parts.csv'%n):
            if x['编号'] in expected:
                old[x['编号'],x['分区'],x['顺序']]=x
    for k,n in expected.items():
        e=current[k]
        group=[q for q in parts if q['编号']==k]
        require([int(q['顺序']) for q in group]==list(range(1,n+1)),k)
        require(e['基线SHA256']==checks[k]['原存本SHA256'] and e['整理SHA256']==(e42[k]['基线SHA256'] if k in ['S0100'] else catalog[k]['存本SHA256']),k)
        require(sum(int(q['整理字符']) for q in group)==int(e['整理字符']),k)
        if k in ('2785','S0747'):
            require(catalog[k]['分类']=='D',k)
            continue
        for q in group+[x for x in annex if x['编号']==k]:
            section='正文' if '存本SHA256' in q else '附录'
            r=old.pop((k,section,q['顺序']))
            require(r['分件 SHA-256']==(q.get('存本SHA256') or q['SHA256']) and q['来源']==r['阅读地址'],k)
            require(q['来源'].endswith('#pid'+(q.get('发文号或定位') or q['定位'])),k)
    require(not old,'009未对齐分件')
    edits=read('edits-009.csv')
    require(len({(x['编号'],x['存本行']) for x in edits})==len(edits)==28,'009校订行号')
    for x in edits:
        q=next(u for u in parts if (x['编号'],x['分件'])==(u['编号'],u['顺序']))
        require(int(q['起行'])<=int(x['存本行'])<=int(q['止行']) and x['来源']==q['来源'],x['编号'])
    order=read('reading-009.csv')
    require([int(x['目录次序']) for x in order]==list(range(1,24)),'作者次序')
    require([int(x['目录行']) for x in order]==list(range(11,56,2)),'首楼行号')
    require([x['目录次序'] for x in order if x['分区']=='附录']==['8','9'],'番外次序')
    for x in order:
        seq=annex if x['分区']=='附录' else parts
        q=next(y for y in seq if y['编号']=='S0553' and y['顺序']==x['分件'])
        require(x['SHA256']==(q.get('整理SHA256') or q['SHA256']) and x['发文号'].endswith(x['链接残号']),'目录序指纹')
        require(q['来源'].endswith('#pid'+x['发文号']),'原帖发文号')
    require(sum(int(x['非空白字符']) for x in order)==42848,'荒岛含番外')
    require(len(read('pictures-009.csv'))==25 and len(read('posts-009.csv'))==19,'009图位与发文')
    witnesses=read('witnesses-009.csv')
    require([x['非空白字符'] for x in witnesses]==['6353']*3+['6333'],'明哲保身')
    require(len({x['整理SHA256'] for x in witnesses[:3]})==1 and witnesses[-1]['整理SHA256']!=witnesses[0]['整理SHA256'],'明哲保身异本')
    for x in read('overlap-009.csv'):
        require(int(x['归一止'])-int(x['归一起'])==int(x['同文长度'])==int(x['对照止'])-int(x['对照起'])>=15,'009同文')
    require(len(read('leads-009.csv'))==6,'009线索')
    restored=by_id(read('candidates-010.csv'))
    require(set(restored)==set(overlap)|set('S0355 2688 2887 2299 2097 2836 2142 2075 2622 2777'.split()),'010全篇范围')
    for k,x in restored.items():
        require(x['因正篇跳过字符']=='0' and x['制作范围']=='全篇候选',k)
        require(x['全篇SHA256']==checks[k]['原存本SHA256'] and x['归一长度']==checks[k]['归一长度'],k)
        require(x['非空白字符']==checks[k]['非空白字符'] and x['来源']==catalog[k]['来源'],k)
        if k not in editions:
            require(catalog[k]['存本SHA256']==x['全篇SHA256'],k)
    require(sum(int(restored[k]['非空白字符']) for k in overlap)==112348,'004全篇')
    require(checks['2777']['正篇覆盖']==restored['2777']['归一长度']=='884','完整同文仍为完整候选')
    for row in read('excluded.csv'):
        require(not re.search(r'正篇同文|因转正|已制正篇|正篇重合|与正篇相同',row['已核范围']),'不得因正篇同文排除')
    for row in read('versions.csv'):
        require(row['处理'] not in ('排除正篇同文，保留差异','与正篇重合，单列留档'),row['编号'])
    current=by_id(read('editions-010.csv'))
    expected={'S0050':33,'S0011':8,'S0003':53,'S0405':43,'S0425':9,'S0428':1}
    parts=read('chapters-010.csv')
    annex=read('annex-010.csv')
    require(set(current)==set(expected) and (len(parts),len(annex))==(147,41),'010篇目')
    old={}
    for file in ['continued']+['collection-'+str(n) for n in (4,5,7,11)]:
        for x in read('../'+file+'-parts.csv'):
            if x['编号'] in expected:
                old[x['编号'],x['分区'],x['顺序']]=x
    for k,n in expected.items():
        e=current[k]
        group=[q for q in parts if q['编号']==k]
        require([int(q['顺序']) for q in group]==list(range(1,n+1)),k)
        require(e['基线SHA256']==checks[k]['原存本SHA256'] and e['归一SHA256']==checks[k]['归一SHA256'],k)
        require(e['整理SHA256']==(new28[k]['基线SHA256'] if k=='S0003' else (e43[k]['基线SHA256'] if k in ['S0405'] else catalog[k]['存本SHA256'])) and sum(int(q['整理字符']) for q in group)==int(e['整理字符']),k)
        for q in group+[x for x in annex if x['编号']==k]:
            r=old.pop((k,q['分区'],q['顺序']))
            require((r.get('分件 SHA-256') or r['整理后 SHA256'])==q['存本SHA256'] and q['发文号']==r['发文号'],k)
            require(q['来源']==(r.get('阅读地址') or r.get('首楼地址') or r['原帖位置']) and q['同章续楼']==r.get('同章正文地址',''),k)
    require(not old,'010未对齐分件')
    edits=read('edits-010.csv')
    require(len({(x['编号'],x['存本行']) for x in edits})==len(edits)==77,'010校订行号')
    for x in edits:
        q=next(u for u in parts if (x['编号'],x['分件'])==(u['编号'],u['顺序']))
        require(int(q['起行'])<=int(x['存本行'])<=int(q['止行']) and x['来源']==q['来源'],x['编号'])
    gal=read('gallery-010.csv')
    require(len(gal)==61 and [x['发文号'] for x in gal if not x['馆地址']]==['532658134、532658135'],'跨楼定位')
    require(sum(1 for x in gal if x['旧馆标数'] and x['旧馆标数']==x['原帖去题字符'])==52,'旧馆标数')
    for x in read('overlap-010.csv'):
        require(int(x['归一止'])-int(x['归一起'])==int(x['同文长度'])==int(x['对照止'])-int(x['对照起'])>=15,'010同文')
    require(len(read('blackgold-010.csv'))==43 and len(read('leads-010.csv'))==26,'010对读及线索')
    e11=by_id(read('editions-011.csv'))
    expected={'S0102':28,'2295':32,'2887':1,'2097':1,'2599':11,'2811':1,'2206':1,'2153':20}
    ch11=read('chapters-011.csv')
    annex11=read('annex-011.csv')
    require(set(e11)==set(expected) and (len(ch11),len(annex11))==(95,10),'011篇目')
    loc={}
    for k,n in expected.items():
        e=e11[k]
        require(e['基线SHA256']==checks[k]['原存本SHA256'] and e['整理SHA256']==(e56[k]['基线SHA256'] if k=='2295' else e109[k]['基线SHA256'] if k=='S0102' else 'bbb792073cb1891994137dc621ffa5385f31394eea8a3200553aaab198c7a59e' if k=='2599' else catalog[k]['存本SHA256']),k)
        seq=[x for x in ch11 if x['编号']==k]
        require([int(x['顺序']) for x in seq]==list(range(1,n+1)),k)
        require(sum(int(x['整理字符'])for x in seq)==int(e['整理字符']),k)
        i=1
        for q in seq:
            require(int(q['起行'])==i and int(q['止行'])>=i,k)
            i=int(q['止行'])+2
            loc[k,q['顺序']]=q
    for k,name in [('S0102','collection-6-parts'),('2295','continued-parts')]:
        src=[r for r in read('../'+name+'.csv')if r['编号']==k]
        for r in src:
            seq=ch11 if r['分区']=='正文' else annex11
            q=next(x for x in seq if x['编号']==k and x['顺序']==r['顺序'])
            require((q.get('原分件SHA256') or q['SHA256'])==(r.get('分件 SHA-256') or r['整理后 SHA256']),k)
            require((q.get('发文号或分区') or q['定位'])==r['发文号'],k)
            require(q['来源']==(r.get('阅读地址') or r['原帖位置']),k)
    edits11=read('edits-011.csv')
    require(len({(r['编号'],r['存本行']) for r in edits11})==len(edits11)==116,'011校订')
    flags=read('flags-011.csv')
    require(sum(x['问题']=='双星'for x in flags)==15,'011遮字')
    restored=read('restored-011.csv')
    require(len(restored)==31 and sum(int(x['补回字符']) for x in restored)==2312,'011补回叙事')
    require({x['分件']for x in restored}=={'19','29','30'} and len(set(x['旧Wiki行'] for x in restored))==31,'011旧页位置')
    for x in edits11+flags+restored:
        q=loc[x['编号'],x['分件']]
        i=int(x.get('基线行') or x.get('存本行') or x['插入前基线行'])
        require(int(q['起行'])<=i<=int(q['止行']),x['编号'])
    comp=read('library-011.csv')
    require(len(comp)==32 and [x['顺序']for x in comp if not x['旧页']]==['31','32'],'011旧目录')
    require(all(x['发文号']==loc['2295',x['顺序']]['发文号或分区']for x in comp),'011官坛')
    require(len(read('pictures-011.csv'))==25 and len(read('witnesses-011.csv'))==9,'011图位与对读')
    require(len(read('posts-011.csv'))==20 and sum(int(x['较旧页多字']) for x in read('gaps-011.csv'))==2139,'011北朝')
    for x in read('overlap-011.csv'):
        require(int(x['归一止'])-int(x['归一起'])==int(x['同文长度'])==int(x['对照止'])-int(x['对照起'])>=15,'011同文')
    scope=by_id(read('screen-011.csv'))
    leads11=by_id(read('leads-011.csv'))
    require(len(scope)==361 and len(leads11)==31 and len(set(scope)&set(leads11))==28,'011核查范围')
    for k,x in scope.items():
        require(x['作品']==catalog[k]['作品'] and x['来源']==catalog[k]['来源'],k)
        require((x['处理']=='见专项记录')==(k in leads11),k)
        require(int(x['题名与署名同现数'])<=min(int(x['全题文件数']),int(x['署名字符串文件数'])),k)
    ap=read('audio-011.csv')
    require(len(ap)==5 and len({x['已制链接'] for x in ap})==5,'011历史分集')
    require(all(x['目标帖']==catalog[x['编号']]['来源'] and x['原帖结论']=='已制范围待核' for x in ap),'011原帖范围')
    e12=by_id(read('editions-012.csv'))
    expected={'S0585': 8, 'S0633': 5, 'S0456': 8, 'S0089': 24, 'S0012': 13, 'S0010': 14, '2455': 21, '2851': 1, '2031': 1}
    ch12=read('chapters-012.csv')
    annex12=read('annex-012.csv')
    require(set(e12)==set(expected) and (len(ch12),len(annex12))==(95,9),'012篇目')
    loc={}
    for k,n in expected.items():
        e=e12[k]
        require(e['基线SHA256']==checks[k]['原存本SHA256'] and e['整理SHA256']==(e320['基线SHA256'] if k=='S0633' else catalog[k]['存本SHA256']),k)
        seq=[x for x in ch12 if x['编号']==k]
        require([int(x['顺序']) for x in seq]==list(range(1,n+1)),k)
        require(sum(int(x['整理字符'])for x in seq)==int(e['整理字符']),k)
        i=1
        for q in seq:
            require(int(q['起行'])==i and int(q['止行'])>=i,k)
            i=int(q['止行'])+2
            loc[k,q['顺序']]=q

    for k,name in [('S0585','collection-5-parts'),('S0633','collection-3-parts'),('S0456','collection-5-parts'),('S0456','collection-6-parts'),('S0089','collection-6-parts'),('S0010','forum-chapters'),('S0012','forum-chapters')]:
        for x in read('../'+name+'.csv'):
            if x['编号']!=k:continue
            q=loc[k,x['顺序']] if x['分区']=='正文' else next(z for z in annex12 if z['编号']==k and z['顺序']==x['顺序'])
            require((q.get('原分件SHA256')or q['SHA256'])==(x.get('分件 SHA-256')or x['校读分件 SHA-256']),k)
            require(q['来源']==x['阅读地址'],k)
            pid=x.get('发文号')or x.get('章节或发文号')or x.get('章节号或发文号')or x['阅读地址'].split('#pid')[-1]
            require((q.get('发文号或分区')or q['定位'])==pid,k)
    for x in read('../collection-final-parts.csv'):
        if x['编号']=='S0585':
            r=loc['S0585',x['次序']]
            require(r['发文号或分区']==x['发文号']and r['原分件SHA256']==x['分件 SHA-256'],'终校')
    for x in read('edits-012.csv')+read('flags-012.csv'):
        r=loc[x['编号'],x['分件']]
        require(int(r['起行'])<=int(x['存本行'])<=int(r['止行'])and r['来源']==x['来源'],'012行号')
    for k,r in e12.items():
        require(r['归一SHA256']==checks[k]['归一SHA256'],k)
    require(len(read('flags-012.csv'))==7 and len(read('edits-012.csv'))==130,'012校记')
    hunter=read('hunter-012.csv')
    require(len(hunter)==len(set(x['章址']for x in hunter))==21,'第一季')
    for x in hunter:
        require(x['题名']==loc['2455',x['顺序']]['题名'],'文物猎人')
    require(len(read('pictures-012.csv'))==11 and len(read('witnesses-012.csv'))==5,'012来源')
    require(len(read('variants-012.csv'))==23 and len(read('leads-012.csv'))==43,'012异文和线索')
    for x in read('overlap-012.csv'):
        require(int(x['归一止'])-int(x['归一起'])==int(x['同文长度'])==int(x['对照止'])-int(x['对照起'])>=15,'012同文')
    e13=by_id(read('editions-013.csv'))
    expected={'S0049': 41, 'S0289': 30, 'S0638': 5, 'S0114': 7, 'S0400': 4, '2331': 3, '2130': 1, '2417': 1, '2625': 1, '2565': 6, 'S0761': 1}
    ch13=read('chapters-013.csv')
    annex13=read('annex-013.csv')
    require(set(e13)==set(expected) and (len(ch13),len(annex13))==(100,15),'013篇目')
    loc={}
    for k,n in expected.items():
        e=e13[k]
        require(e['基线SHA256']==checks[k]['原存本SHA256'] and e['整理SHA256']==(by_id(read('editions-430.csv'))[k]['基线SHA256'] if k=='S0638' else (e65[k]['基线SHA256'] if k in ('2565','2625') else catalog[k]['存本SHA256'])),k)
        seq=[x for x in ch13 if x['编号']==k]
        require([int(x['顺序']) for x in seq]==list(range(1,n+1)),k)
        require(sum(int(x['整理字符'])for x in seq)==int(e['整理字符']),k)
        i=1
        for q in seq:
            require(int(q['起行'])==i and int(q['止行'])>=i,k)
            i=int(q['止行'])+2
            loc[k,q['顺序']]=q


    for x in read('edits-013.csv')+read('flags-013.csv'):
        r=loc[x['编号'],x['分件']]
        require(int(r['起行'])<=int(x['存本行'])<=int(r['止行'])and r['来源']==x['来源'],'013行号')
    require(len(read('flags-013.csv'))==7 and len(read('edits-013.csv'))==70,'013校记')
    toc=read('toc-013.csv')
    require(len(toc)==87 and len({(r['编号'],r['顺序']) for r in toc})==87,'013目录')
    for x in toc:
        r=loc[x['编号'],x['顺序']]
        require(x['发文号']==r['发文号或分区'] and r['来源']==x['来源'],'013原帖')
    require(len(read('leads-013.csv'))==38 and len(read('locations-013.csv'))==256,'013线索')
    for x in read('overlap-013.csv'):
        require(int(x['归一止'])-int(x['归一起'])==int(x['同文长度'])==int(x['对照止'])-int(x['对照起'])>=15,'013同文')
    quotes=by_id(read('quotes-013.csv'))
    marks=read('punctuation-013.csv')
    require(set(quotes)==set('2497 2228 2079 2157 2287 2448'.split()) and len(marks)==55,'013引号')
    for k,r in quotes.items():
        require(r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        require(r['整理SHA256']==(e49[k]['基线SHA256'] if k=='2497' else e51[k]['基线SHA256'] if k=='2157' else e316[k]['基线SHA256'] if k=='2079' else catalog[k]['存本SHA256']) and r['基线字符']==checks[k]['非空白字符'],k)
    for x in marks:
        require(x['编号'] in quotes and x['来源']==catalog[x['编号']]['来源'],x['编号'])
    reviewed=by_id(read('project-013.csv'))
    require(len(reviewed)==512 and Counter(x['核查']for x in reviewed.values())['首轮复核']==133,'项目初筛')
    opened={k for k,r in reviewed.items() if r['核查']in ('首轮复核','新增通过')}
    require(len(opened)==148 and set(overlap)<=opened,'013开工')
    production=by_id(read('../../production/list.csv'))
    for k,x in catalog.items():
        require(k in production,k)
        if x['分类']=='A':
            p=production[k]
            require(p['可开始制作']=='是' and p['底稿范围']==x['选用范围'],k)
            require(len(p['版本指纹']) in (12,64) and x['存本SHA256'].startswith(p['版本指纹']),k)
    seqs=read('ready-parts-013.csv')
    require(len(seqs)==362 and {r['编号']for r in seqs}==opened,'013开工分件')
    for k in opened:
        seq=[r for r in seqs if r['编号']==k]
        require(sum(int(r['非空白字符'])for r in seq)==int(reviewed[k]['非空白字符']),k)
        require(reviewed[k]['存本SHA256']==(e48[k]['基线SHA256'] if k in ('2132','2868') else e49[k]['基线SHA256'] if k in ('2489','2175','2601','2497') else e50[k]['基线SHA256'] if k in ('2658','2754') else e51[k]['基线SHA256'] if k in ('2157','2717','2406','2469','2452') else e52[k]['基线SHA256'] if k=='2606' else (e54[k]['基线SHA256'] if k in ['2884'] else e316[k]['基线SHA256'] if k=='2079' else catalog[k]['存本SHA256'])),k)
        start=1
        for n,x in enumerate(seq,1):
            require(int(x['顺序'])==n and int(x['起行'])==start<=int(x['止行']),k)
            start=int(x['止行'])+1
    for x in seqs+read('ready-annex-013.csv'):
        require(x['编号']in opened and re.fullmatch('[a-f0-9]{64}',x['SHA256'])and x['来源'].startswith('https://'),x['编号'])
    for k,n in [('2148',95),('2211',42),('2814',51),('2844',48)]:
        require(any(r['编号']==k and f'{n}/{n}集已齐'in r['已核范围']for r in read('excluded.csv')),k)
    batch=by_id(read('review-014.csv'))
    parts14=read('chapters-014.csv')
    aux14=read('annex-014.csv')
    require((len(batch),len(parts14),len(aux14))==(81,189,58),'014篇目')
    require(sum(r['分类']=='A' for r in batch.values())==68,'014开工')
    source_tables={}
    for k,x in batch.items():
        sub=[q for q in parts14 if q['编号']==k]
        more=[q for q in aux14 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==(new24[k]['基线SHA256'] if k=='2390' else editions[k]['基线SHA256'] if k in ('2493','2802','2474') else (e42[k]['基线SHA256'] if k in ['S0179'] else e49[k]['基线SHA256'] if k=='2069' else e53[k]['基线SHA256'] if k in ['2633', '2767', 'S0373'] else (e60[k]['基线SHA256'] if k=='S0152' else catalog[k]['存本SHA256']))) and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
                name=q['依据表']
                if name:
                    require(re.fullmatch(r'[a-z0-9-]+\.csv',name),name)
                    if name not in source_tables:
                        source_tables[name]=read('../'+name)
                    sig=q.get('原分件SHA256')or q['SHA256']
                    require(any(y['编号']==k and sig in y.values() and q['来源']in y.values() for y in source_tables[name]),k)
    e14=by_id(read('editions-014.csv'))
    require(set(e14)==set('2553 2309 2763 2215 2442'.split()),'014引号')
    for k,r in e14.items():
        require(r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        require(r['整理SHA256']==batch[k]['存本SHA256'] and r['分件数']==batch[k]['分件数'],k)
    edits=read('edits-014.csv')
    require(len(edits)==13 and set(x['编号']for x in edits)==set(e14),'014校记')
    for x in edits:
        require(any(t['编号']==x['编号'] and int(t['起行'])<=int(x['原行'])<=int(t['止行'])for t in parts14),'014行号')
    reviewed14=by_id(read('project-014.csv'))
    require(len(reviewed14)==23 and set(reviewed14)=={k for k,x in batch.items() if x['音频原标记']=='待核'},'014项目范围')
    intervals={k:set()for k in reviewed14}
    longest=Counter()
    for x in read('overlap-014.csv'):
        a,b,n=map(int,(x['归一起'],x['归一止'],x['同文长度']))
        k=x['编号']
        require(b-a==n==int(x['对照止'])-int(x['对照起'])>=15 and 0<=a<b<=int(reviewed14[k]['归一字']),k)
        intervals[k].update(range(a,b))
        longest[k]=max(longest[k],n)
    for k,x in reviewed14.items():
        require(len(intervals[k])==int(x['命中并集'])and longest[k]==int(x['最长连续']),k)
    for x in read('episodes-014.csv'):
        require(x['编号']in reviewed14 and x['BV']in x['回执链接'] and x['回执链接'].endswith('p='+x['分P']),x['编号'])
    require(len(read('leads-014.csv'))==25,'014线索')
    require({x['编号']for x in read('variants-014.csv')}=={'2841','2881'} and len(read('witnesses-014.csv'))==7,'014异本')
    batch=by_id(read('review-015.csv'))
    parts15=read('chapters-015.csv')
    aux15=read('annex-015.csv')
    require((len(batch),len(parts15),len(aux15))==(40,137,44),'015篇目')
    require(sum(r['分类']=='A' for r in batch.values())==29,'015开工')
    source_tables={}
    for k,x in batch.items():
        sub=[q for q in parts15 if q['编号']==k]
        more=[q for q in aux15 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==(new27[k]['基线SHA256'] if k=='S0474' else (e43[k]['基线SHA256'] if k in ['2419'] else e79[k]['基线SHA256'] if k=='S0600' else e110[k]['基线SHA256'] if k=='S0378' else catalog[k]['存本SHA256'])) and x['署名']==('茶溪老妖' if k=='2491' else catalog[k]['署名']),k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
                name=q['依据表']
                if name:
                    require(re.fullmatch(r'[a-z0-9-]+\.csv',name),name)
                    if name not in source_tables:
                        source_tables[name]=read('../'+name)
                    sig=q.get('原分件SHA256')or q['SHA256']
                    require(any(y['编号']==k and sig in y.values() and q['来源']in y.values() for y in source_tables[name]),k)
    e15=by_id(read('editions-015.csv'))
    require(set(e15)==set('S0474 2693 2274 2766 2760 2444'.split()),'015选本')
    for k,r in e15.items():
        require(r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        require(r['整理SHA256']==batch[k]['存本SHA256'] and r['分件数']==batch[k]['分件数'],k)
    edits=read('edits-015.csv')
    require(len(edits)==9 and set(x['编号']for x in edits)=={'2693','S0474'},'015校记')
    for x in edits:
        require(any(t['编号']==x['编号'] and int(t['起行'])<=int(x['原行'])<=int(t['止行'])for t in parts15),'015行号')

    divs=read('divisions-015.csv')
    require(len(divs)==11 and {r['编号']for r in divs}==set('2274 2766 2760 2444'.split()),'015分离附录')
    end={}
    for x in divs:
        k=x['编号']
        require(end.get(k,0)<int(x['起行'])<=int(x['止行']),k)
        end[k]=int(x['止行'])
        require(any(t['编号']==k and t['顺序']==x['附录序']and t['SHA256']==x['SHA256']and t['非空白字符']==x['非空白字符'] for t in aux15),k)
    for k in end:
        require(sum(int(x['非空白字符'])for x in divs if x['编号']==k)+int(e15[k]['整理字符'])==int(e15[k]['基线字符']),k)
    require(set(by_id(read('project-015.csv')))==set(batch),'015本项目复核')
    require(set(by_id(read('status-015.csv')))=={k for k in batch if k.isdigit()},'015完结')
    require(len(read('masks-015.csv'))==12 and len(read('leads-015.csv'))==32,'015疑字与线索')
    for r in read('masks-015.csv'):
        require(any(t['编号']==r['编号'] and t['来源']==r['入口'] and int(t['起行'])<=int(r['原行'])<=int(t['止行']) for t in parts15),r['编号'])
    witnesses=read('witnesses-015.csv')
    require(len(witnesses)==25,'015异本')
    for x in witnesses:
        k=x['编号']
        require(x['基线归一字']==checks[k]['归一长度'] and int(x['连续命中并集'])<=int(x['基线归一字']),k)
        require(re.fullmatch('[a-f0-9]{64}',x['SHA256'])and x['依据'].startswith('https://'),k)
    batch=by_id(read('review-016.csv'))
    parts16=read('chapters-016.csv')
    aux16=read('annex-016.csv')
    require((len(batch),len(parts16),len(aux16))==(33,184,54),'016篇目')
    require(sum(r['分类']=='A' for r in batch.values())==14,'016开工')
    source_tables={}
    for k,x in batch.items():
        sub=[q for q in parts16 if q['编号']==k]
        more=[q for q in aux16 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==(e45[k]['基线SHA256'] if k in ['2246'] else (e55[k]['基线SHA256'] if k=='S0654' else e79[k]['基线SHA256'] if k in ('S0416','S0443') else by_id(read('editions-432.csv'))[k]['基线SHA256'] if k=='S0635' else e338['基线SHA256'] if k=='2440' else catalog[k]['存本SHA256'])) and x['署名']==('挣扎的一生 / 举个栗子' if k=='2440' else ('伊格德拉修' if k=='2246' else catalog[k]['署名'])),k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
                name=q['依据表']
                if name:
                    require(re.fullmatch(r'[a-z0-9-]+\.csv',name),name)
                    if name not in source_tables:
                        source_tables[name]=read('../'+name)
                    sig=q.get('原分件SHA256')or q['SHA256']
                    require(any(y['编号']==k and sig in y.values() and q['来源']in y.values() for y in source_tables[name]),k)
    e16=by_id(read('editions-016.csv'))
    require(set(e16)==set('2111 2740 2347 2552 2162 2911 2262 2213 2435 2440 2684 2789'.split()),'016选本')
    for k,r in e16.items():
        require(r['基线SHA256']==checks[k]['原存本SHA256'] and r['归一SHA256']==checks[k]['归一SHA256'],k)
        require(r['整理SHA256']==batch[k]['存本SHA256'] and r['分件数']==batch[k]['分件数'],k)
    edits=read('edits-016.csv')
    require(len(edits)==32 and set(x['编号']for x in edits)=={'2740','2111','2213','2684','2789'},'016校记')
    for x in edits:
        require(x['来源'].startswith('https://') and int(x['原行'])>0,'016行号')

    divs=read('divisions-016.csv')
    require(len(divs)==30 and {r['编号']for r in divs}==set(e16)-{'2740','2684'},'016分离附录')
    end={}
    for x in divs:
        k=x['编号']
        require(end.get(k,0)<int(x['起行'])<=int(x['止行']),k)
        end[k]=int(x['止行'])
        require(any(t['编号']==k and t['顺序']==x['附录序']and t['SHA256']==x['SHA256']and t['非空白字符']==x['非空白字符'] for t in aux16),k)
    for k in end:
        require(sum(int(x['非空白字符'])for x in divs if x['编号']==k)+int(e16[k]['整理字符'])==int(e16[k]['基线字符'])+int(k in ('2213','2789')),k)
    require(set(by_id(read('project-016.csv')))==set(batch),'016本项目复核')
    require(set(by_id(read('status-016.csv')))=={k for k in batch if k.isdigit()},'016完结')
    require(len(read('masks-016.csv'))==71 and len(read('leads-016.csv'))==54,'016疑字与线索')
    for r in read('masks-016.csv'):
        if r["编号"].isdigit():
            require(r["入口"].startswith("https://") and "#L" in r["入口"],r["编号"])
            continue
        require(any(t['编号']==r['编号'] and t['来源']==r['入口'] and int(t['起行'])<=int(r['原行'])<=int(t['止行']) for t in parts16),r['编号'])
    require(len(read('witnesses-016.csv'))==22 and len(read('overlap-016.csv'))==28,'016对照')
    for q in read('witnesses-016.csv'):
        require(q['编号']in batch and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['依据'].startswith('https://'),q['编号'])
    a=b=0
    for q in read('variants-016.csv'):
        require(q['编号']=='2439' and int(q['贴吧起'])==a and int(q['改题起'])==b,'016改题定位')
        a,b=int(q['贴吧止']),int(q['改题止'])
    require((a,b)==(12445,11752),'016异本长度')
    require([int(q['分件名'].split('.')[0])for q in parts16 if q['编号']=='2213']==list(range(1,60)),'016初号班节号')
    require({int(x['原行']) for x in edits if x['编号']=='2213'}=={4087,4763,4883,5945},'016拟校位置')
    batch=by_id(read('review-017.csv'))
    parts17=read('chapters-017.csv')
    aux17=read('annex-017.csv')
    require((len(batch),len(parts17),len(aux17))==(32,104,42),'017篇目')
    require(sum(r['分类']=='A' for r in batch.values())==23,'017开工')
    for k,x in batch.items():
        sub=[q for q in parts17 if q['编号']==k]
        more=[q for q in aux17 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==(new28[k]['基线SHA256'] if k=='S0551' else (e42[k]['基线SHA256'] if k in ['S0100'] else (e45[k]['基线SHA256'] if k in ['2066'] else (e55[k]['基线SHA256'] if k=='2913' else catalog[k]['存本SHA256'])))) and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e17=by_id(read('editions-017.csv'))
    require(set(e17)==set('2777 2371 2682 2894 2537 2413 2564 2613'.split()),'017选本')
    for k,x in e17.items():
        require(x['基线SHA256']==checks[k]['原存本SHA256'] and x['归一SHA256']==checks[k]['归一SHA256'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(len(read('edits-017.csv'))==16 and len(read('divisions-017.csv'))==8,'017校记')
    require(len(read('leads-017.csv'))==60 and set(by_id(read('project-017.csv')))==set(batch),'017核对')
    for k in ('2564','2613'):
        moved=0
        for row in read('divisions-017.csv'):
            if row['编号']!=k:continue
            item,=[x for x in aux17 if x['编号']==k and x['顺序']==row['附录序']]
            require(item['SHA256']==row['SHA256'],k)
            moved+=int(item['非空白字符'])
        require(moved==int(e17[k]['基线字符'])-int(e17[k]['整理字符']),k)
    require(len(read('witnesses-017.csv'))==12 and len(read('status-017.csv'))==15,'017来源')
    seq=read('sequence-017.csv')
    require([int(r['原序'])for r in seq]==list(range(1,8))+[2,3]+list(range(8,22)),'017番外位置')
    require([r['顺序']for r in seq if r['分区']=='附录']==['8','9'],'017番外')
    for r in seq:
        require(r['编号']=='S0553' and r['合读本SHA256'].startswith('b391cb06d3ef'),'017合读')
    require([x['来源'].split('#pid')[-1]for x in parts17 if x['编号']=='S0425'][-3:]==['532430598','532431353','532431367'],'黑池舞会发文')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==147461,'017开工字数')
    require(any(x['编号']=='2075' and x['对照']=='L2092' and x['最长连续']=='559'for x in read('overlap-017.csv')),'汇编重复')
    batch=by_id(read('review-018.csv'))
    parts18=read('chapters-018.csv')
    aux18=read('annex-018.csv')
    require((len(batch),len(parts18),len(aux18))==(26,288,70),'018篇目')
    require(sum(r['分类']=='A' for r in batch.values())==13,'018开工')
    for k,x in batch.items():
        sub=[q for q in parts18 if q['编号']==k]
        more=[q for q in aux18 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==(editions[k]['基线SHA256'] if k in ('S0451','2642') else (e42[k]['基线SHA256'] if k in ['S0259', 'S0282', 'S0322'] else (e46[k]['基线SHA256'] if k in ['2182'] else (e54[k]['基线SHA256'] if k in ['S0238'] else e58[k]['基线SHA256'] if k=='S0124' else e82[k]['基线SHA256'] if k=='S0768' else catalog[k]['存本SHA256'])))) and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e18=by_id(read('editions-018.csv'))
    require(len(e18)==13 and len(read('edits-018.csv'))==20,'018校记')
    for k,x in e18.items():
        require(x['基线SHA256']==checks[k]['原存本SHA256'] and x['归一SHA256']==checks[k]['归一SHA256'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-018.csv')))==set(batch),'018制作核查')
    require(len(read('leads-018.csv'))==84 and len(read('witnesses-018.csv'))==14,'018调查')
    discoveries=by_id(read('discovery-018.csv'))
    require(set(discoveries)=={f'S{i:04}'for i in range(769,774)},'新线索')
    for k,x in discoveries.items():
        require(x['作品']==catalog[k]['作品'] and x['署名']==catalog[k]['署名'],k)
        require('707639.md#L'in x['半年表'] and '753128.md#L'in x['年度票表'],k)
    origins=read('origins-018.csv')
    require(len(origins)==314,'018原件')
    prior={}
    for r in origins:
        name=r['原表']
        if name not in prior:
            require(re.fullmatch(r'[a-z0-9-]+\.csv',name),name)
            prior[name]=read('../'+name)
        require(any(x['编号']==r['编号']and r['原分件SHA256']in x.values() and r['来源']in x.values()for x in prior[name]),r['编号'])
    sub=[q for q in parts18 if q['编号']=='S0029']
    require(len(sub)==53 and [q['顺序']for q in sub if '接上楼'in q['分件名']]==['6','41','46'],'跨楼续接')
    require(sub[3]['分件名']!=sub[4]['分件名'] and all(q['分件名'].startswith('四、')for q in sub[3:5]),'保留两个第四节')
    require(sum(int(x['归一字符'])for x in read('segments-018.csv')if x['编号']=='2181')==12235,'终章五帖')
    require(sum(int(x['非空白字符'])for x in read('divisions-018.csv'))==304,'白山纵队停更说明')
    require(read('bonus-018.csv')[0]['主稿SHA256']==batch['S0484']['存本SHA256'],'番外')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==428202,'018开工字数')
    batch=by_id(read('review-019.csv'))
    parts19=read('chapters-019.csv')
    aux19=read('annex-019.csv')
    require((len(batch),len(parts19),len(aux19))==(16,164,37),'019篇目')
    require(sum(r['分类']=='A' for r in batch.values())==7,'019开工')
    for k,x in batch.items():
        sub=[q for q in parts19 if q['编号']==k]
        more=[q for q in aux19 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==(by_id(read('editions-036.csv'))[k]['基线SHA256'] if k=='S0380' else e41[k]['基线SHA256'] if k=='S0254' else e37[k]['基线SHA256'] if k=='S0775' else editions[k]['基线SHA256'] if k=='S0153' else (e42[k]['基线SHA256'] if k in ['S0209'] else (e43[k]['基线SHA256'] if k in ['S0043', 'S0228'] else catalog[k]['存本SHA256']))) and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e19=by_id(read('editions-019.csv'))
    require(len(e19)==5 and len(read('edits-019.csv'))==441,'019校记')
    for k,x in e19.items():
        require(x['基线SHA256']==checks[k]['原存本SHA256'] and x['归一SHA256']==checks[k]['归一SHA256'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-019.csv')))==set(batch),'019制作核查')
    origins=read('origins-019.csv')
    require(len(origins)==184,'019原件')
    prior={}
    for r in origins:
        name=r['原表']
        if name not in prior:
            require(re.fullmatch(r'[a-z0-9-]+\.csv',name),name)
            prior[name]=read('../'+name)
        require(any(x['编号']==r['编号']and r['原分件SHA256']in x.values() and r['来源']in x.values()for x in prior[name]),r['编号'])
    require(len(read('witnesses-019.csv'))==8 and len(read('sources-019.csv'))==5,'019来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==159675,'019开工字数')
    seq=[x for x in parts19 if x['编号']=='S0222']
    require(len(seq)==31 and seq[0]['非空白字符']=='121' and seq[-1]['来源'].endswith('pid532553486'),'警示及末段')
    require(any(x['编号']=='S0222' and x['来源'].endswith('pid532571789')for x in aux19),'作者盘点')
    move,=read('divisions-019.csv')
    require(move['原行']=='157' and move['编号']=='S0379' and move['非空白字符']=='135','药盒重段')
    require(any(x['编号']=='S0379' and move['SHA256']==x['SHA256']for x in aux19),'重段存档')
    require({x['编号']for x in read('segments-019.csv')}=={'F19','F20'},'分署附编')
    batch=by_id(read('review-020.csv'))
    parts20=read('chapters-020.csv')
    aux20=read('annex-020.csv')
    require((len(batch),len(parts20),len(aux20))==(27,233,39),'020篇目')
    require(sum(r['分类']=='A' for r in batch.values())==19,'020开工')
    for k,x in batch.items():
        sub=[q for q in parts20 if q['编号']==k]
        more=[q for q in aux20 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==(new24[k]['基线SHA256'] if k=='2038' else (e44[k]['基线SHA256'] if k in ['2733'] else e48[k]['基线SHA256'] if k=='2393' else e52[k]['基线SHA256'] if k=='2317' else e53[k]['基线SHA256'] if k in ['2227'] else e509['基线SHA256'] if k=='2247' else catalog[k]['存本SHA256'])) and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e20=by_id(read('editions-020.csv'))
    require(len(e20)==15 and len(read('edits-020.csv'))==68,'020校记')
    for k,x in e20.items():
        require(x['基线SHA256']==checks[k]['原存本SHA256'] and x['归一SHA256']==checks[k]['归一SHA256'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-020.csv')))==set(batch),'020制作核查')
    require(len(read('witnesses-020.csv'))==57 and len(read('sources-020.csv'))==3,'020来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==422762,'020开工字数')
    scenes=read('scenes-020.csv')
    require(len(scenes)==530 and scenes[-1]['原场号']=='13-26','剧本末场')
    require(Counter(x['原场号'] for x in scenes)['12-19']==2 and sum(x['原场号']=='2-32'for x in scenes)==2,'同号异场')
    for ep, chapter in enumerate([x for x in parts20 if x['编号']=='S0777'],1):
        group=[s for s in scenes if int(s['集'])==ep]
        end=int(chapter['起行'])
        for i,x in enumerate(group,1):
            require(int(x['集内顺序'])==i and end<int(x['起行'])<=int(x['止行'])<=int(chapter['止行']),'场次边界')
            end=int(x['止行'])
    addition,=read('insert-020.csv')
    scene,=[x for x in scenes if x['原场号']=='8-15']
    require(addition['新增字符']=='123' and scene['起行']==addition['插入前基线行号'] and '737303.md#L13082' in scene['来源'],'补8-15')
    require(Counter(x['对照']for x in read('repeats-020.csv'))=={'全文相同':18,'后段截断':1},'苏杭镇江重段')
    require(sum(int(x['间隔字数'])for x in read('noise-020.csv'))==25,'千军万马旧页')
    require(sum(int(x['归一字符'])for x in read('segments-020.csv') if x['编号']=='2506')==4976,'分署续写')
    old_pending=by_id(read('queue-020.csv'))
    require(len(old_pending)==495 and Counter(x['020批末']for x in old_pending.values())=={'是':37,'待核':458},'指定快照待核')
    require({k for k,x in old_pending.items()if x['019批末']!=x['020批末']}=={k for k,x in batch.items()if x['分类']=='A'},'本批新增开工')
    handoff=by_id(read('handoff-020.csv'))
    receipts=read('receipts-020.csv')
    require(len(handoff)==13 and len(receipts)==33,'成品复查')
    require(Counter(x['编号'] for x in receipts)=={k:int(x['回执数'])for k,x in handoff.items()},'分集覆盖')
    for k,x in handoff.items():
        require((e53[k]['基线SHA256'] if k in ('S0373','2633','2767') else catalog[k]['存本SHA256']).startswith(x['选本指纹']),k)
    batch=by_id(read('review-021.csv'))
    parts21=read('chapters-021.csv')
    aux21=read('annex-021.csv')
    require((len(batch),len(parts21),len(aux21))==(27,278,54),'021篇目')
    require(sum(r['分类']=='A' for r in batch.values())==17,'021开工')
    for k,x in batch.items():
        sub=[q for q in parts21 if q['编号']==k]
        more=[q for q in aux21 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==(editions[k]['基线SHA256'] if k=='S0240-1' else (e42[k]['基线SHA256'] if k in ['S0224'] else (e43[k]['基线SHA256'] if k in ['S0175', 'S0121-3', 'S0198', 'S0215'] else (e54[k]['基线SHA256'] if k in ['2385'] else catalog[k]['存本SHA256'])))) and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e21=by_id(read('editions-021.csv'))
    require(len(e21)==18 and len(read('edits-021.csv'))==149,'021校记')
    for k,x in e21.items():
        require(x['基线SHA256']==checks[k]['原存本SHA256'] and x['归一SHA256']==checks[k]['归一SHA256'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-021.csv')))==set(batch),'021制作核查')
    require(len(read('witnesses-021.csv'))==14,'021来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==227753,'021开工字数')

    origins=read('origins-021.csv')
    require(len(origins)==260,'021官坛分件')
    indexed={}
    for file in ['forum-chapters']+['collection-%s-parts'%i for i in (3,5,6,8,10,12)]:
        for x in read('../'+file+'.csv'):
            indexed[x['编号'],x['分区'],x['顺序']]=x
    for x in origins:
        r=indexed[x['原编号'],x['原分区'],x['原顺序']]
        require(x['原件SHA256']==(r.get('分件 SHA-256')or r['校读分件 SHA-256']),x['编号'])
        require(x['来源']==r['阅读地址'] and x['来源'].endswith(x['发文号']),x['编号'])
    require(sum(x['原编号']=='S0198'and x['本批分区']=='正文' for x in origins)==36,'金陵梦章序')
    require(batch['S0175-01']['存本SHA256']==indexed['S0175','附录','3']['分件 SHA-256'],'番外独立编目')
    require(Counter(x['分类'] for x in batch.values())=={'A':17,'B':8,'C':1,'D':1},'021类目')
    queue=by_id(read('queue-021.csv'))
    require(len(queue)==464 and Counter(x['021批末'] for x in queue.values())=={'是':16,'否':5,'待核':443},'021队列')
    require(sum(x['指定快照待核']=='是' and x['021批末']=='待核' for x in queue.values())==437,'021指定版本')
    external=read('external-021.csv')
    require(len(external)==11 and len(set(x['编号']for x in external))==8,'021外部备注')
    for k in ['S0121-1','S0121-2','S0121-4','S0240-5']:
        require(k in pending and catalog[k]['来源'] in (base/'leads.md').read_text(),k)
    batch=by_id(read('review-022.csv'))
    parts22=read('chapters-022.csv')
    aux22=read('annex-022.csv')
    require((len(batch),len(parts22),len(aux22))==(23,64,22),'022篇目')
    require(sum(r['分类']=='A' for r in batch.values())==18,'022开工')
    for k,x in batch.items():
        sub=[q for q in parts22 if q['编号']==k]
        more=[q for q in aux22 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==(e44[k]['基线SHA256'] if k in ['2573'] else catalog[k]['存本SHA256']) and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e22=by_id(read('editions-022.csv'))
    require(len(e22)==13 and len(read('edits-022.csv'))==59,'022校记')
    for k,x in e22.items():
        if k=='S0240-1':
            require(x['基线SHA256']==e21[k]['整理SHA256'] and x['基线字符']==e21[k]['整理字符'], k)
        else:
            require(x['基线SHA256']==checks[k]['原存本SHA256'] and x['归一SHA256']==checks[k]['归一SHA256'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-022.csv')))==set(batch),'022制作核查')
    require(len(read('witnesses-022.csv'))==32,'022来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==67974,'022开工字数')

    origins=read('origins-022.csv')
    require(len(origins)==4,'022官坛分件')
    indexed={}
    for file in ['collection-10-parts']:
        for x in read('../'+file+'.csv'):
            indexed[x['编号'],x['分区'],x['顺序']]=x
    for x in origins:
        r=indexed[x['原编号'],x['原分区'],x['原顺序']]
        require(x['原件SHA256']==(r.get('分件 SHA-256')or r['校读分件 SHA-256']),x['编号'])
        require(x['来源']==r['阅读地址'] and x['来源'].endswith(x['发文号']),x['编号'])

    require(Counter(x['分类']for x in batch.values())=={'A':18,'B':2,'C':1,'H':2},'022类目')
    require('S0782' in pending and catalog['S0782']['来源'] in (base/'leads.md').read_text(),'022预告')
    queue=by_id(read('queue-022.csv'))
    require(len(queue)==443 and Counter(x['022批末'] for x in queue.values())=={'是':16,'否':4,'待核':423},'022队列')
    require(sum(x['指定快照待核']=='是' and x['022批末']=='待核' for x in queue.values())==417,'022指定版本')
    require(set(queue)=={x['编号'] for x in read('queue-021.csv') if x['021批末']=='待核'},'022承接')
    require(all(queue[k]['022批末']==r['可开始制作'] for k,r in batch.items() if k in queue),'022待核判定')
    batch=by_id(read('review-023.csv'))
    parts23=read('chapters-023.csv')
    aux23=read('annex-023.csv')
    require((len(batch),len(parts23),len(aux23))==(25,172,51),'023篇目')
    require(sum(r['分类']=='A' for r in batch.values())==18,'023开工')
    for k,x in batch.items():
        sub=[q for q in parts23 if q['编号']==k]
        more=[q for q in aux23 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==(new24[k]['基线SHA256'] if k=='S0783' else (e44[k]['基线SHA256'] if k in ['2516'] else (e54[k]['基线SHA256'] if k in ['2594'] else (e55[k]['基线SHA256'] if k=='2229' else e508['基线SHA256'] if k=='N0026' else catalog[k]['存本SHA256'])))) and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e23=by_id(read('editions-023.csv'))
    require(len(e23)==20 and len(read('edits-023.csv'))==134,'023校记')
    for k,x in e23.items():
        require(x['基线SHA256']==checks[k]['原存本SHA256'] and x['归一SHA256']==checks[k]['归一SHA256'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-023.csv')))==set(batch),'023制作核查')
    require(len(read('witnesses-023.csv'))==50,'023来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==78464,'023开工字数')


    columns=read('columns-023.csv')
    require(len(columns)==34 and len(set(x['原刊'] for x in columns))==34,'023专栏目录')
    for x,y in zip(columns,[r for r in parts23 if r['编号']=='S0783'],strict=True):
        require(x['顺序']==y['顺序'] and x['SHA256']==y['SHA256'] and x['旧页']==y['来源'],'023专栏分件')
    require(Counter(x['分类']for x in batch.values())=={'A':18,'B':4,'D':2,'H':1},'023类目')
    queue=by_id(read('queue-023.csv'))
    require(len(queue)==423 and Counter(x['023批末'] for x in queue.values())=={'是':15,'否':3,'待核':405},'023队列')
    require(sum(x['指定快照待核']=='是' and x['023批末']=='待核' for x in queue.values())==399,'023指定版本')
    require(set(queue)=={x['编号'] for x in read('queue-022.csv') if x['022批末']=='待核'},'023承接')
    require(all(queue[k]['023批末']==r['可开始制作'] for k,r in batch.items() if k in queue),'023待核判定')
    require(set(batch)-set(queue)=={'F11','S0783','S0784','S0785'},'023新号及附编')
    batch=by_id(read('review-024.csv'))
    parts24=read('chapters-024.csv')
    aux24=read('annex-024.csv')
    require((len(batch),len(parts24),len(aux24))==(49,111,44),'024篇目')
    require(sum(r['分类']=='A' for r in batch.values())==38,'024开工')
    for k,x in batch.items():
        sub=[q for q in parts24 if q['编号']==k]
        more=[q for q in aux24 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==(editions[k]['基线SHA256'] if k in ('N0041',) else (e57[k]['基线SHA256'] if k=='S0783' else (e91[k]['基线SHA256'] if k=='N0013' else catalog[k]['存本SHA256']))) and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e24=by_id(read('editions-024.csv'))
    require(len(e24)==21 and len(read('edits-024.csv'))==281,'024校记')
    for k,x in e24.items():
        if k=='S0783':
            require(x['基线SHA256']==e23[k]['整理SHA256'] and x['基线字符']==e23[k]['整理字符'],k)
        else:
            require(x['基线SHA256']==checks[k]['原存本SHA256'] and x['归一SHA256']==checks[k]['归一SHA256'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-024.csv')))==set(batch),'024制作核查')
    require(len(read('witnesses-024.csv'))==64,'024来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==84724,'024开工字数')



    require(Counter(x['分类']for x in batch.values())=={'A':38,'B':7,'D':1,'H':3},'024类目')
    queue=by_id(read('queue-024.csv'))
    require(len(queue)==406 and Counter(x['024批末'] for x in queue.values())=={'是':38,'否':4,'待核':364},'024队列')
    require(sum(x['指定快照待核']=='是' and x['024批末']=='待核' for x in queue.values())==357,'024指定版本')
    require(set(queue)=={x['编号'] for x in read('queue-023.csv') if x['023批末']=='待核'}|{'S0783'},'024承接')
    require(all(queue[k]['024批末']==r['可开始制作'] for k,r in batch.items()),'024待核判定')
    episodes=read('episodes-024.csv')
    require(len(episodes)==58 and {int(x['分集'])for x in episodes if x['篇序']=='5' and x['分集命中并集']=='0'}==set(range(1,52)),'2038增量')
    require({(x['篇序'],x['全卷命中并集'])for x in episodes}==set(zip('12345',['1135','1025','1017','1190','0'])),'2038选篇')
    require(len(read('segments-024.csv'))==36 and len(read('variants-024.csv'))==7,'024笑话异文')
    require([x['分件名'] for x in parts24 if x['编号']=='S0783']==[x['原题']for x in columns],'024专栏顺序')
    batch=by_id(read('review-025.csv'))
    press042 = by_id(read('release-042.csv'))
    require(set(press042) == {'S0786','S0787','S0788','S0789'}, '042报刊补署')
    for k, item in press042.items():
        require(item['原署名'] == batch[k]['署名'] and item['现署名'] == catalog[k]['署名'], k)
        require(item['选本SHA256'] == batch[k]['存本SHA256'] == catalog[k]['存本SHA256'], k)
        require(item['作品'] == catalog[k]['作品'] and 'gwg5201314' in item['现署名'], k)
    parts25=read('chapters-025.csv')
    aux25=read('annex-025.csv')
    require((len(batch),len(parts25),len(aux25))==(36,163,39),'025篇目')
    require(sum(r['分类']=='A' for r in batch.values())==26,'025开工')
    for k,x in batch.items():
        sub=[q for q in parts25 if q['编号']==k]
        more=[q for q in aux25 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==(e41[k]['基线SHA256'] if k=='S0763' else (e46[k]['基线SHA256'] if k in ['2390-01'] else e53[k]['基线SHA256'] if k in ['2719'] else (e55[k]['基线SHA256'] if k=='2882' else catalog[k]['存本SHA256']))) and x['署名']==(press042[k]['原署名'] if k in press042 else catalog[k]['署名']),k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e25=by_id(read('editions-025.csv'))
    require(len(e25)==26 and len(read('edits-025.csv'))==100,'025校记')
    for k,x in e25.items():
        require(x['基线SHA256']==checks[k]['原存本SHA256'] and x['归一SHA256']==checks[k]['归一SHA256'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-025.csv')))==set(batch),'025制作核查')
    require(len(read('witnesses-025.csv'))==120,'025来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==145156,'025开工字数')




    require(Counter(x['分类']for x in batch.values())=={'A':26,'B':5,'D':1,'H':4},'025类目')
    queue=by_id(read('queue-025.csv'))
    require(len(queue)==364 and Counter(x['025批末'] for x in queue.values())=={'是':21,'否':5,'待核':338},'025队列')
    require(sum(x['指定快照待核']=='是' and x['025批末']=='待核' for x in queue.values())==331,'025指定版本')
    require(set(queue)=={x['编号'] for x in read('queue-024.csv') if x['024批末']=='待核'},'025承接')
    require(all(queue[k]['025批末']==r['可开始制作'] for k,r in batch.items() if k in queue),'025待核判定')
    require(set(batch)-set(queue)=={'2390-01','S0786','S0787','S0788','S0789','S0790'},'025新号')
    for tag in ('023','024','025'):
        require({x['编号'] for x in read('witnesses-'+tag+'.csv')}<=set(by_id(read('review-'+tag+'.csv'))),tag+'对照稿归属')
    require([x['编号']for x in read('witnesses-024.csv')if x['版本']=='北朝793178-104']==['N0023'],'024借用声明归属')
    require(len([x for x in parts25 if x['编号']=='2136'])==37,'025鬼故事')
    index=by_id(read('press-025.csv'))
    require(len(index)==6 and len(set(x['旧帖号'] for x in index.values()))==6,'025新闻块')
    for k,r in index.items():
        require(r['存本SHA256']==batch[k]['存本SHA256'] and r['固定来源']==batch[k]['来源'],k)
    letters=read('letters-025.csv')
    original_letters=[x for x in read('../collection-3-parts.csv') if x['编号']=='S0718' and x['分区']=='正文']
    require(len(letters)==6 and len([x for x in parts25 if x['编号']=='S0718'])==20,'025书信')
    for i,(x,y) in enumerate(zip(letters,original_letters,strict=True),1):
        require(x['发文号']==y['章节或发文号'] and x['基线SHA256']==y['分件 SHA-256'] and x['处理']==('核准' if i<=3 else '单存待核'),'025书信原件')
    lvs=read('lvs-025.csv')
    require(len(lvs)==10 and sum(int(x['归一命中']) for x in lvs)==4618 and sum({x['源节']:int(x['源节命中并集']) for x in lvs}.values())==4600,'旅顺插篇')
    cites=read('cited-025.csv')
    require([(x['选本行'],x['项目卷'],x['分集'],x['连续归一字'])for x in cites]==[('279','2148','17','23'),('281','2148','17','15'),('487','2151','27','83')],'025书信注释')
    batch=by_id(read('review-026.csv'))
    parts26=read('chapters-026.csv')
    aux26=read('annex-026.csv')
    require((len(batch),len(parts26),len(aux26))==(40,81,41),'026篇目')
    require(sum(r['分类']=='A' for r in batch.values())==33,'026开工')
    for k,x in batch.items():
        sub=[q for q in parts26 if q['编号']==k]
        more=[q for q in aux26 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==(editions[k]['基线SHA256'] if k=='2158' else e53[k]['基线SHA256'] if k in ['2257'] else (e54[k]['基线SHA256'] if k in ['2394', '2936', '2825'] else (e55[k]['基线SHA256'] if k=='2115' else e316[k]['基线SHA256'] if k=='2820' else catalog[k]['存本SHA256']))) and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e26=by_id(read('editions-026.csv'))
    require(len(e26)==21 and len(read('edits-026.csv'))==157,'026校记')
    for k,x in e26.items():
        require(x['基线SHA256']==checks[k]['原存本SHA256'] and x['归一SHA256']==checks[k]['归一SHA256'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-026.csv')))==set(batch),'026制作核查')
    require(len(read('witnesses-026.csv'))==98,'026来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==144694,'026开工字数')




    require(Counter(x['分类']for x in batch.values())=={'A':33,'B':5,'D':2},'026类目')
    queue=by_id(read('queue-026.csv'))
    require(len(queue)==339 and Counter(x['026批末'] for x in queue.values())=={'是':31,'否':2,'待核':306},'026队列')
    require(sum(x['指定快照待核']=='是' and x['026批末']=='待核' for x in queue.values())==298,'026指定版本')

    require(set(queue)=={x['编号'] for x in read('queue-025.csv') if x['025批末']=='待核'}|{'2390-01'},'026承接')
    require(all(queue[k]['026批末']==r['可开始制作'] for k,r in batch.items() if k in queue),'026待核判定')
    require(set(batch)-set(queue)=={'S0791','S0792'},'026新号')
    located=by_id(read('pending-026.csv'))
    require(len(located)==6 and {k for k,x in queue.items() if x['本批处理']=='核源定位'}==set(located),'026另核')
    for k,x in located.items():
        require(queue[k]['版本指纹']==x['既有存本SHA256'][:12] and queue[k]['026批末']=='待核',k)
    press=read('press-026.csv')
    require([(x['编号'],x['起行'])for x in press]==[('S0791','1198'),('S0791','1218'),('S0792','2265'),('S0792','2077')],'026报刊')
    require(press[1]['发文号']=='532253039','026跟帖')
    refs={(r['编号'],r['版本']):r['SHA256']for r in read('witnesses-026.csv')}
    require({k for k,v in refs}==set(batch),'026对照稿')
    for r in press:
        require(refs[r['编号'],'启明社'+r['起行']]==r['原块SHA256'],r['编号'])
    comp=read('parallel-026.csv')
    require(len(comp)==11 and all(int(x['归一长度'])==int(x['命中并集'])+int(x['未命中'])for x in comp),'026对照')
    require(sum(int(x['未命中'])for x in comp[:5])==1426 and [int(x['命中并集']) for x in comp[5:]]==[130,72,518,2858,363,37],'026各版')
    batch=by_id(read('review-027.csv'))
    parts27=read('chapters-027.csv')
    aux27=read('annex-027.csv')
    require((len(batch),len(parts27),len(aux27))==(47,132,43),'027篇目')
    require(sum(r['分类']=='A' for r in batch.values())==36,'027开工')
    for k,x in batch.items():
        sub=[q for q in parts27 if q['编号']==k]
        more=[q for q in aux27 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==(new28[k]['基线SHA256'] if k=='2795' else (e55[k]['基线SHA256'] if k=='2912' else (e89[k]['基线SHA256'] if k=='2053' else catalog[k]['存本SHA256']))) and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e27=by_id(read('editions-027.csv'))
    require(len(e27)==18 and len(read('edits-027.csv'))==123,'027校记')
    for k,x in e27.items():
        if k=='S0474':
            require(x['基线SHA256']==e15[k]['整理SHA256'],k)
        else:
            require(x['基线SHA256']==checks[k]['原存本SHA256'] and x['归一SHA256']==checks[k]['归一SHA256'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-027.csv')))==set(batch),'027制作核查')
    require(len(read('witnesses-027.csv'))==69,'027来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==193854,'027开工字数')





    require(Counter(x['分类']for x in batch.values())=={'A':36,'B':7,'D':2,'F':1,'G':1},'027类目')
    queue=by_id(read('queue-027.csv'))
    require(len(queue)==306 and Counter(x['027批末'] for x in queue.values())=={'是':36,'否':4,'待核':266},'027队列')
    require(sum(x['指定快照待核']=='是' and x['027批末']=='待核' for x in queue.values())==258,'027指定版本')
    require(set(queue)=={x['编号'] for x in read('queue-026.csv') if x['026批末']=='待核'},'027承接')
    require(all(queue[k]['027批末']==r['可开始制作'] for k,r in batch.items()),'027待核判定')
    located=by_id(read('pending-027.csv'))
    require(len(located)==14 and {k for k,x in queue.items() if x['本批处理']=='核源定位'}==set(located),'027另核')
    for k,x in located.items():
        require(queue[k]['版本指纹']==x['既有存本SHA256'][:12] and queue[k]['027批末']=='待核',k)
    refs={(r['编号'],r['版本']):r['SHA256']for r in read('witnesses-027.csv')}
    require({k for k,v in refs}==set(batch),'027对照稿')
    comp=read('parallel-027.csv')
    require(len(comp)==6 and [int(x['最长连续']) for x in comp[:5]]==[637,4399,4547,0,0],'027版本核对')
    require([x['原行']for x in read('edits-027.csv')if x['编号']=='2901' and '刘䶮'in x['依据']]==['71','83'],'027人名')
    require(len([x for x in parts27 if x['编号']=='S0474'])==16 and any(x['编号']=='2047' and 'S0474' in x['已核范围']for x in read('excluded.csv')),'027稿中稿')
    require(len(read('tieba-027.csv'))==4,'027转引')
    batch=by_id(read('review-028.csv'))
    parts28=read('chapters-028.csv')
    aux28=read('annex-028.csv')
    require((len(batch),len(parts28),len(aux28))==(22,175,42),'028篇目')
    require(sum(r['分类']=='A' for r in batch.values())==13,'028开工')
    for k,x in batch.items():
        sub=[q for q in parts28 if q['编号']==k]
        more=[q for q in aux28 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==(editions[k]['基线SHA256'] if k in ('S0551',) else (e54[k]['基线SHA256'] if k in ['S0003'] else rev86[2]['028段SHA256'] if k=='2795' else (e91[k]['基线SHA256'] if k=='2619' else catalog[k]['存本SHA256']))) and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e28=by_id(read('editions-028.csv'))
    require(len(e28)==9 and len(read('edits-028.csv'))==162,'028校记')
    for k,x in e28.items():
        if k in ('S0003','S0551','2795'):
            source={'S0003':'010','S0551':'008','2795':'027'}[k]
            require(x['基线SHA256']==by_id(read('editions-'+source+'.csv'))[k]['整理SHA256'],k)
        else:
            require(x['基线SHA256']==checks[k]['原存本SHA256'] and x['归一SHA256']==checks[k]['归一SHA256'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-028.csv')))==set(batch),'028制作核查')
    require(len(read('witnesses-028.csv'))==51,'028来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==396879,'028开工字数')






    require(Counter(x['分类']for x in batch.values())=={'A':13,'B':4,'C':1,'D':3,'H':1},'028类目')
    queue=by_id(read('queue-028.csv'))
    require(len(queue)==266 and Counter(x['028批末'] for x in queue.values())=={'是':13,'否':5,'待核':248},'028队列')
    require(sum(x['指定快照待核']=='是' and x['028批末']=='待核' for x in queue.values())==240,'028指定版本')
    require(set(queue)=={x['编号'] for x in read('queue-027.csv') if x['027批末']=='待核'},'028承接')
    require(all(queue[k]['028批末']==r['可开始制作'] and queue[k]['版本指纹']==r['存本SHA256'][:12] for k,r in batch.items()),'028待核判定')
    located=by_id(read('pending-028.csv'))
    require(len(located)==6 and {k for k,x in queue.items() if x['本批处理']=='核源定位'}==set(located),'028另核')
    for k,x in located.items():
        require(queue[k]['版本指纹']==x['既有存本SHA256'][:12] and queue[k]['028批末']=='待核',k)
    refs={(r['编号'],r['版本']):r['SHA256']for r in read('witnesses-028.csv')}
    require(len(refs)==51 and {k for k,v in refs}==set(batch),'028对照稿')
    comp=read('parallel-028.csv')
    require(len(comp)==23 and [int(x['最长连续']) for x in comp if x['编号']=='2137']==[3339,2973],'028两次更新')
    require(len(read('extras-028.csv'))==11 and len([x for x in aux28 if x['编号']=='S0003' and x['分件名'].startswith('番外')])==10,'028十件番外')
    require(len([x for x in read('edits-028.csv') if x['编号']=='2795'])==104,'028话语边界')
    require(sum(int(x['选本命中并集']) for x in comp if x['编号']=='S0174')==7207,'028含后记')
    batch=by_id(read('review-029.csv'))
    parts29=read('chapters-029.csv')
    aux29=read('annex-029.csv')
    require((len(batch),len(parts29),len(aux29))==(15,188,24),'029篇目')
    require(sum(r['分类']=='A' for r in batch.values())==8,'029开工')
    for k,x in batch.items():
        sub=[q for q in parts29 if q['编号']==k]
        more=[q for q in aux29 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==(e68[k]['基线SHA256'] if k=='2379' else catalog[k]['存本SHA256']) and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e29=by_id(read('editions-029.csv'))
    require(len(e29)==14 and len(read('edits-029.csv'))==63,'029校记')
    for k,x in e29.items():
        require(x['基线SHA256']==checks[k]['原存本SHA256'] and x['归一SHA256']==checks[k]['归一SHA256'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-029.csv')))==set(batch),'029制作核查')
    require(len(read('witnesses-029.csv'))==32,'029来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==216411,'029开工字数')






    require(Counter(x['分类']for x in batch.values())=={'A':8,'B':3,'D':4},'029类目')
    queue=by_id(read('queue-029.csv'))
    require(len(queue)==248 and Counter(x['029批末'] for x in queue.values())=={'是':8,'否':4,'待核':236},'029队列')
    require(sum(x['指定快照待核']=='是' and x['029批末']=='待核' for x in queue.values())==228,'029指定版本')
    require(set(queue)=={x['编号'] for x in read('queue-028.csv') if x['028批末']=='待核'},'029承接')
    require(all(queue[k]['029批末']==r['可开始制作'] and queue[k]['版本指纹']==r['存本SHA256'][:12] for k,r in batch.items()),'029待核判定')
    located=by_id(read('pending-029.csv'))
    require(len(located)==4 and {k for k,x in queue.items() if x['本批处理']=='核源定位'}==set(located),'029另核')
    for k,x in located.items():
        require(queue[k]['版本指纹']==x['既有存本SHA256'][:12] and queue[k]['029批末']=='待核',k)
    refs={(r['编号'],r['版本']):r['SHA256']for r in read('witnesses-029.csv')}
    require(len(refs)==32 and {k for k,v in refs}==set(batch),'029对照稿')
    comp=read('parallel-029.csv')
    require(len(comp)==21 and all(x['选本归一字']==x['选本命中并集'] for x in comp if x['编号']=='2032' and x['对照']=='前次移注选本'),'029移注')
    require(batch['S0419']['存本SHA256']==by_id(read('editions-021.csv'))['S0419']['整理SHA256'],'029脚注')
    require([int(batch[k]['分件数']) for k in ('2173','2224','2124','2194')]==[45,20,9,4],'029扩收')
    batch=by_id(read('review-030.csv'))
    parts30=read('chapters-030.csv')
    aux30=read('annex-030.csv')
    require((len(batch),len(parts30),len(aux30))==(17,90,30),'030篇目')
    require(sum(r['分类']=='A' for r in batch.values())==8,'030开工')
    for k,x in batch.items():
        sub=[q for q in parts30 if q['编号']==k]
        more=[q for q in aux30 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e30=by_id(read('editions-030.csv'))
    require(len(e30)==8 and len(read('edits-030.csv'))==89,'030校记')
    for k,x in e30.items():
        require(x['基线SHA256']==checks[k]['原存本SHA256'] and x['归一SHA256']==checks[k]['归一SHA256'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-030.csv')))==set(batch),'030制作核查')
    require(len(read('witnesses-030.csv'))==59,'030来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==83413,'030开工字数')
    require(Counter(x['分类']for x in batch.values())=={'A':8,'F':1,'D':8},'030类目')
    queue=by_id(read('queue-030.csv'))
    require(len(queue)==236 and Counter(x['030批末'] for x in queue.values())=={'是':8,'否':9,'待核':219},'030队列')
    require(sum(x['指定快照待核']=='是' and x['030批末']=='待核' for x in queue.values())==211,'030指定版本')
    require(set(queue)=={x['编号'] for x in read('queue-029.csv') if x['029批末']=='待核'},'030承接')
    require(all(queue[k]['030批末']==r['可开始制作'] and queue[k]['版本指纹']==r['存本SHA256'][:12] for k,r in batch.items()),'030待核判定')
    located=by_id(read('pending-030.csv'))
    require(len(located)==5 and {k for k,x in queue.items() if x['本批处理']=='核源定位'}==set(located),'030另核')
    for k,x in located.items():
        require(queue[k]['版本指纹']==x['既有存本SHA256'][:12] and queue[k]['030批末']=='待核',k)
    refs={(r['编号'],r['版本']):r['SHA256']for r in read('witnesses-030.csv')}
    require(len(refs)==59 and {k for k,v in refs}==set(batch),'030对照稿')
    comp=read('parallel-030.csv')
    require(len(comp)==45 and any(x['编号']=='2461' and x['对照']=='S0209官坛长本' and x['选本命中并集']=='8722' for x in comp),'030同作')
    require(any(x['编号']=='2461' and 'S0209' in x['已核范围'] for x in read('excluded.csv')),'030旧选段')
    require([int(batch[k]['分件数']) for k in ('2095','2342','2870')]==[11,10,4],'030扩收')
    pairs=read('boundaries-030.csv')
    require(Counter(x['编号'] for x in pairs)=={'2463':13,'2715':2},'030作者发文')
    require(len([x for x in aux30 if x['编号']=='2463' and '续稿第' in x['分件名']])==8,'030后续')
    selected30={(x['编号'],x['顺序']):x['SHA256'] for x in parts30 if x['编号'] in ('2463','2715')}
    require(selected30=={(x['编号'],x['顺序']):x['分章SHA256'] for x in pairs},'030分章')
    for x in pairs:
        k=x['编号']
        require(x['分章归一字']==x['分章命中并集'] and (k,x['北朝SHA256']) in {(i,d) for (i,_),d in refs.items()},k)
    batch=by_id(read('review-031.csv'))
    parts31=read('chapters-031.csv')
    aux31=read('annex-031.csv')
    require((len(batch),len(parts31),len(aux31))==(18,60,12),'031篇目')
    require(sum(r['分类']=='A' for r in batch.values())==9,'031开工')
    for k,x in batch.items():
        sub=[q for q in parts31 if q['编号']==k]
        more=[q for q in aux31 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==(e84[k]['基线SHA256'] if k=='2557' else catalog[k]['存本SHA256']) and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e31=by_id(read('editions-031.csv'))
    require(len(e31)==11 and len(read('edits-031.csv'))==48,'031校记')
    for k,x in e31.items():
        require(x['基线SHA256']==checks[k]['原存本SHA256'] and x['归一SHA256']==checks[k]['归一SHA256'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-031.csv')))==set(batch),'031制作核查')
    require(len(read('witnesses-031.csv'))==43,'031来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==73195,'031开工字数')
    require(Counter(x['分类']for x in batch.values())=={'A':9,'B':5,'D':3,'H':1},'031类目')
    queue=by_id(read('queue-031.csv'))
    require(len(queue)==219 and Counter(x['031批末'] for x in queue.values())=={'是':9,'否':4,'待核':206},'031队列')
    require(sum(x['指定快照待核']=='是' and x['031批末']=='待核' for x in queue.values())==198,'031指定版本')
    require(set(queue)=={x['编号'] for x in read('queue-030.csv') if x['030批末']=='待核'},'031承接')
    require(all(queue[k]['031批末']==r['可开始制作'] and queue[k]['版本指纹']==r['存本SHA256'][:12] for k,r in batch.items() if k in queue),'031待核判定')
    located=by_id(read('pending-031.csv'))
    require(set(located)=={'2090','2294','2308','2037'} and {k for k,x in queue.items() if x['本批处理']=='核源定位'}==set(located),'031另核')
    for k,x in located.items():
        require(queue[k]['版本指纹']==x['既有存本SHA256'][:12] and queue[k]['031批末']=='待核',k)
    refs={(r['编号'],r['版本']):r['SHA256']for r in read('witnesses-031.csv')}
    require(len(refs)==43 and {k for k,v in refs}==set(batch),'031对照稿')
    comp=read('parallel-031.csv')
    require(len(comp)==26,'031版本对照')
    added31={'2308-01','2308-02','2308-03','2308-04'}
    require(set(batch)-set(queue)==added31 and all(batch[k]['分类']=='B' for k in added31),'031支线')
    require(any(x['编号']=='S0104' and '2223' in x['已核范围'] for x in read('excluded.csv')),'031别名')
    pairs=read('boundaries-031.csv')
    require(Counter(x['编号'] for x in pairs)=={'2223':5,'2908':5},'031分章对照')
    selected31={(x['编号'],x['顺序']):x['SHA256'] for x in parts31 if x['编号'] in ('2223','2908')}
    require(selected31=={(x['编号'],x['顺序']):x['分章SHA256'] for x in pairs},'031分章')
    for x in pairs:
        k=x['编号']
        require((k,x['对照SHA256']) in {(i,d) for (i,_),d in refs.items()},k)
    seq31=read('sequence-031.csv')
    require(len(seq31)==5 and [sum(int(x['非空白字符'])for x in group) for group in (seq31[:3],seq31[3:])]==[6373,6209],'031长短本')
    sc31=read('sc-031.csv')
    require(Counter(x['版本']for x in sc31)=={'支线汇编':31,'剪辑整理版':8} and {x['管理编号']for x in sc31}==added31|{'2037','2308'},'031编次')
    batch=by_id(read('review-032.csv'))
    parts32=read('chapters-032.csv')
    aux32=read('annex-032.csv')
    require((len(batch),len(parts32),len(aux32))==(11,23,10),'032篇目')
    require(sum(r['分类']=='A' for r in batch.values())==8,'032开工')
    for k,x in batch.items():
        sub=[q for q in parts32 if q['编号']==k]
        more=[q for q in aux32 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==(e84[k]['基线SHA256'] if k=='2512' else catalog[k]['存本SHA256']) and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e32=by_id(read('editions-032.csv'))
    require(len(e32)==6 and len(read('edits-032.csv'))==45,'032校记')
    for k,x in e32.items():
        require(x['基线SHA256']==checks[k]['原存本SHA256'] and x['归一SHA256']==checks[k]['归一SHA256'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-032.csv')))==set(batch),'032制作核查')
    require(len(read('witnesses-032.csv'))==32,'032来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==41013,'032开工字数')
    require(Counter(x['分类']for x in batch.values())=={'A':8,'B':3},'032类目')
    queue=by_id(read('queue-032.csv'))
    require(len(queue)==210 and Counter(x['032批末'] for x in queue.values())=={'是':8,'待核':202},'032队列')
    require(sum(x['指定快照待核']=='是' and x['032批末']=='待核' for x in queue.values())==190,'032指定版本')
    require(all(queue[k]['032批末']==r['可开始制作'] and queue[k]['版本指纹']==r['存本SHA256'][:12] for k,r in batch.items() if k in queue),'032待核判定')
    located=by_id(read('pending-032.csv'))
    require(set(located)=={'2044','2067','2226','2300','2395','2804'} and {k for k,x in queue.items() if x['本批处理']=='核源定位'}==set(located),'032另核')
    for k,x in located.items():
        require(queue[k]['版本指纹']==x['既有存本SHA256'][:12] and queue[k]['032批末']=='待核',k)
    refs={(r['编号'],r['版本']):r['SHA256']for r in read('witnesses-032.csv')}
    require(len(refs)==32 and {k for k,v in refs}==set(batch),'032对照稿')
    comp=read('parallel-032.csv')
    require(len(comp)==32 and set(batch)<=set(queue),'032版本对照')
    require(set(queue)=={x['编号']for x in read('queue-031.csv') if x['031批末']=='待核'}|{'2308-01','2308-02','2308-03','2308-04'},'032四支线')
    links=read('positions-032.csv')
    require(len(links)==13 and all(re.fullmatch('[0-9a-f]{64}',x['行段SHA256']) and '#L' in x['位置'] for x in links),'032定位')
    pairs=read('boundaries-032.csv')
    require(Counter(x['编号']for x in pairs)=={'2721':2,'2056':1,'2343':4,'2512':2},'032分段')
    for x in pairs:
        require((x['编号'],x['对照SHA256']) in {(i,d) for (i,_),d in refs.items()},x['编号'])
    joins=read('joins-032.csv')
    require([int(x['衔接归一字']) for x in joins]==[247,90,3,0] and sum(int(x['合计归一字'])for x in joins)==5415,'032跨楼')
    require([x['选段SHA256']for x in joins]==[x['选段SHA256']for x in pairs if x['编号']=='2343'],'032选段')
    for x in joins:
        require(int(x['合计归一字'])==int(x['归一字'])+int(x['衔接归一字']),'032跨楼字数')
        if x['衔接位置']:require(('2343',x['衔接SHA256']) in {(i,d) for (i,_),d in refs.items()},'032衔接')
    batch=by_id(read('review-033.csv'))
    parts33=read('chapters-033.csv')
    aux33=read('annex-033.csv')
    require((len(batch),len(parts33),len(aux33))==(14,56,18),'033篇目')
    require(sum(r['分类']=='A' for r in batch.values())==6,'033开工')
    for k,x in batch.items():
        sub=[q for q in parts33 if q['编号']==k]
        more=[q for q in aux33 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==(editions[k]['基线SHA256'] if k in ('F14', 'F15') else catalog[k]['存本SHA256']) and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e33=by_id(read('editions-033.csv'))
    require(len(e33)==5 and len(read('edits-033.csv'))==85,'033校记')
    for k,x in e33.items():
        require(x['基线SHA256']==checks[k]['原存本SHA256'] and x['归一SHA256']==checks[k]['归一SHA256'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-033.csv')))==set(batch),'033制作核查')
    require(len(read('witnesses-033.csv'))==38,'033来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==98281,'033开工字数')
    require(Counter(x['分类']for x in batch.values())=={'A':6,'B':3,'G':2,'D':3},'033类目')
    queue=by_id(read('queue-033.csv'))
    require(set(queue)=={x['编号'] for x in read('queue-032.csv') if x['032批末']=='待核'},'033期初')
    require(len(queue)==202 and Counter(x['033批末']for x in queue.values())=={'是':3,'待核':199},'033变更')
    require(sum(x['指定快照待核']=='是' and x['033批末']=='待核' for x in queue.values())==187,'033指定版本')
    require(set(queue)&set(batch)=={'2637','2875','2869'},'033旧待核')
    require(all(queue[k]['033批末']==r['可开始制作'] and queue[k]['版本指纹']==r['存本SHA256'][:12] for k,r in batch.items() if k in queue),'033待核判定')
    located=by_id(read('pending-033.csv'))
    require(set(located)=={'2643','2666'} and all(x['既有存本SHA256'][:12]==queue[k]['版本指纹'] and queue[k]['033批末']=='待核'for k,x in located.items()),'033另核')
    w33={(x['编号'],x['版本']):x['SHA256']for x in read('witnesses-033.csv')}
    lim33=read('limits-033.csv')
    require(len(lim33)==28 and {(x['编号'],x['章序'],x['起行'],x['章节SHA256'])for x in lim33}=={(x['编号'],x['顺序'],x['起行'],x['SHA256']) for x in parts33 if x['编号']in queue},'033章节')
    loc33=read('locations-033.csv')
    require(len(loc33)==49 and all(re.fullmatch('[a-f0-9]{64}',x['行文SHA256'])for x in loc33),'033选行')
    posts33=read('posts-033.csv')
    require(len(posts33)==14 and all(x['发文SHA256']in w33.values()for x in posts33),'033发文')
    par33=read('parallel-033.csv')
    require({(x['编号'],x['对照']):x['对照SHA256']for x in par33}==w33,'033异本')
    require(any(x['编号']=='S0793' and x['对照'].startswith('北朝') and x['最长连续']=='638'for x in par33),'首班车')
    released33=by_id(read('release-033.csv'))
    source33=base/'text'/'2390'
    book33=released33['2390']
    require({k for k,r in released33.items() if r['公开范围']=='正文及分章'}=={'2390'},'033全文范围')
    require(book33['证据位置'].endswith('33847.md#L1564-L1572'),'2390授权依据')
    require('http://bbs.northdy.com/thread-33847-1-1.html' in (source33/'README.md').read_text(),'2390原帖')
    pieces33=sorted((source33/'chapters').glob('*.txt'))
    expected33=[x for x in read('chapters-024.csv') if x['编号']=='2390']
    require(len(pieces33)==len(expected33)==7,'2390分章数量')
    for i,(path,row) in enumerate(zip(pieces33,expected33),1):
        require(path.name==f'{i:03}.txt' and hashlib.sha256(path.read_bytes()).hexdigest()==row['SHA256'],'2390分章')
    manuscript33=(source33/'manuscript.txt').read_bytes()
    require(manuscript33==b''.join(p.read_bytes()for p in pieces33),'2390重组')
    require(hashlib.sha256(manuscript33).hexdigest()==book33['选本SHA256']=='ee3f2f1785162c96c9187b3a1bc324318be9b4e90ba3fd4e6a4cddf5a73965e6','2390整本')
    require(len(''.join(manuscript33.decode().split()))==4213,'2390字数')
    batch=by_id(read('review-034.csv'))
    parts34=read('chapters-034.csv')
    aux34=read('annex-034.csv')
    require((len(batch),len(parts34),len(aux34))==(17,47,15),'034篇目')
    require(sum(r['分类']=='A' for r in batch.values())==10,'034开工')
    for k,x in batch.items():
        sub=[q for q in parts34 if q['编号']==k]
        more=[q for q in aux34 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==(e55[k]['基线SHA256'] if k=='2578' else catalog[k]['存本SHA256']) and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e34=by_id(read('editions-034.csv'))
    require(len(e34)==7 and len(read('edits-034.csv'))==62,'034校记')
    for k,x in e34.items():
        require(x['基线SHA256']==checks[k]['原存本SHA256'] and x['归一SHA256']==checks[k]['归一SHA256'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-034.csv')))==set(batch),'034制作核查')
    require(len(read('witnesses-034.csv'))==34,'034来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==27514,'034开工字数')
    require(Counter(x['分类']for x in batch.values())=={'A':10,'H':1,'G':3,'D':3},'034类目')
    queue=by_id(read('queue-034.csv'))
    require(set(queue)=={x['编号'] for x in read('queue-033.csv') if x['033批末']=='待核'}|{x['编号']for x in read('review-033.csv')if x['可开始制作']=='待核'},'034期初')
    require(len(queue)==202 and Counter(x['034批末']for x in queue.values())=={'是':6,'否':2,'待核':194},'034变更')
    require(sum(x['指定快照待核']=='是' and x['034批末']=='待核' for x in queue.values())==179,'034指定版本')
    require(len(set(queue)&set(batch))==8,'034旧待核')
    require(all(queue[k]['034批末']==r['可开始制作'] and queue[k]['版本指纹']==r['存本SHA256'][:12] for k,r in batch.items() if k in queue),'034待核判定')
    located=by_id(read('pending-034.csv'))
    require(set(located)=={'2034','2660','2904'} and all(x['既有存本SHA256'][:12]==queue[k]['版本指纹'] and queue[k]['034批末']=='待核'for k,x in located.items()),'034另核')
    w34={(x['编号'],x['版本']):x['SHA256']for x in read('witnesses-034.csv')}
    lim34=read('limits-034.csv')
    require(len(lim34)==14 and {(x['编号'],x['章序'],x['起行'],x['章节SHA256'])for x in lim34}=={(x['编号'],x['顺序'],x['起行'],x['SHA256']) for x in parts34 if x['编号']in queue},'034章节')
    loc34=read('locations-034.csv')
    require(len(loc34)==64 and all(re.fullmatch('[a-f0-9]{64}',x['行文SHA256'])for x in loc34),'034选行')
    names34=read('byline-034.csv')
    require(len(names34)==16 and [x['章节SHA256']for x in names34]==[x['SHA256'] for x in parts34 if x['编号']=='S0796'],'034分署')
    par34=read('parallel-034.csv')
    require({(x['编号'],x['对照']):x['对照SHA256']for x in par34}==w34,'034异本')
    scope34=read('continuity-034.csv')
    require(len(scope34)==20 and sum(int(x['非空白字符'])for x in scope34)==42689,'034新安惊变')
    prev=0
    for j,r in enumerate(scope34,1):
        require(r['编号']=='S0377' and int(r['顺序'])==j and int(r['起行'])==prev+1 and r['归一字']==r['命中并集'] and re.fullmatch('[a-f0-9]{64}',r['SHA256']),'034核界')
        prev=int(r['止行'])
    rel34=by_id(read('release-034.csv'))
    require(set(rel34)=={'2245','2249','2451','2506','2706','2827'} and all(x['选本SHA256']==released33[k]['选本SHA256'] for k,x in rel34.items()),'034转载')
    rnew34=by_id(read('release-additions-034.csv'))
    require(set(rnew34)=={k for k,r in batch.items() if r['分类']=='A'} and all(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目'for k,x in rnew34.items()),'034新增转载范围')
    batch=by_id(read('review-035.csv'))
    parts35=read('chapters-035.csv')
    aux35=read('annex-035.csv')
    require((len(batch),len(parts35),len(aux35))==(21,54,31),'035篇目')
    require(sum(r['分类']=='A' for r in batch.values())==8,'035开工')
    for k,x in batch.items():
        sub=[q for q in parts35 if q['编号']==k]
        more=[q for q in aux35 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==(editions[k]['基线SHA256'] if k in ('N0054','S0196') else catalog[k]['存本SHA256']) and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e35=by_id(read('editions-035.csv'))
    require(len(e35)==7 and len(read('edits-035.csv'))==32,'035校记')
    for k,x in e35.items():
        require(x['基线SHA256']==checks[k]['原存本SHA256'] and x['归一SHA256']==checks[k]['归一SHA256'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-035.csv')))==set(batch),'035制作核查')
    require(len(read('witnesses-035.csv'))==71,'035来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==48035,'035开工字数')

    require(Counter(x['分类']for x in batch.values())=={'A':8,'B':2,'D':11},'035分类')
    queue=by_id(read('queue-035.csv'))
    require(set(queue)=={x['编号'] for x in read('queue-034.csv') if x['034批末']=='待核'},'035期初')
    require(len(queue)==194 and Counter(x['035批末']for x in queue.values())=={'是':7,'否':1,'待核':186},'035变更')
    require(sum(x['指定快照待核']=='是' and x['035批末']=='待核' for x in queue.values())==171,'035快照')
    require(len(set(queue)&set(batch))==9,'035待核')
    require(all(queue[k]['035批末']==x['可开始制作'] and queue[k]['版本指纹']==x['存本SHA256'][:12]for k,x in batch.items()if k in queue),'035结论')
    old_only=by_id(read('source-only-035.csv'))
    require(len(old_only)==9 and set(old_only)&set(batch)=={'S0716'},'035来源复核')
    origin=next(x for x in read('ready-annex-013.csv') if x['编号']=='2041')
    require(batch['S0716']['存本SHA256']==origin['SHA256'],'补写归属')
    cmp35=read('parallel-035.csv')
    require({(r['编号'],r['对照']):r['对照SHA256']for r in cmp35}=={(r['编号'],r['版本']):r['SHA256']for r in read('witnesses-035.csv')},'035异本')
    engine=read('engines-035.csv')
    require(len(engine)==9 and [r['分件SHA256']for r in engine]==[x['SHA256']for x in parts35+aux35 if x['编号']=='2191'],'初版与重制')
    require(all(r['最长连续']==r['存本归一字'] for r in engine[1:5]),'重制章界')
    proof35=read('release-035.csv')
    require(len(proof35)==10 and len({r['编号'] for r in proof35})==8,'035证据')
    released35=by_id(read('release-additions-035.csv'))
    require(set(released35)=={k for k,r in batch.items()if r['分类']=='A'} and all(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目'for k,x in released35.items()),'035书目')
    batch=by_id(read('review-036.csv'))
    parts36=read('chapters-036.csv')
    aux36=read('annex-036.csv')
    require((len(batch),len(parts36),len(aux36))==(23,100,35),'036篇目')
    require(sum(r['分类']=='A' for r in batch.values())==9,'036开工')
    for k,x in batch.items():
        sub=[q for q in parts36 if q['编号']==k]
        more=[q for q in aux36 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==(e41[k]['基线SHA256'] if k=='S0380' else catalog[k]['存本SHA256']) and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e36=by_id(read('editions-036.csv'))
    require(len(e36)==14 and len(read('edits-036.csv'))==142,'036校记')
    for k,x in e36.items():
        if k=='S0196':
            require(x['基线SHA256']==e35[k]['整理SHA256'] and x['归一SHA256']==e35[k]['归一SHA256'],k)
        else:
            require(x['基线SHA256']==checks[k]['原存本SHA256'] and x['归一SHA256']==checks[k]['归一SHA256'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-036.csv')))==set(batch),'036制作核查')
    require(len(read('witnesses-036.csv'))==81,'036来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==72039,'036开工字数')


    require(Counter(x['分类']for x in batch.values())=={'A':9,'B':4,'C':1,'D':4,'G':2,'H':3},'036分类')
    queue=by_id(read('queue-036.csv'))
    require(set(queue)=={x['编号']for x in read('queue-035.csv')if x['035批末']=='待核'}|{'N0054'},'036期初')
    require(len(queue)==187 and Counter(x['036批末']for x in queue.values())=={'是':8,'待核':179},'036变更')
    require(sum(x['指定快照待核']=='是' and x['036批末']=='待核' for x in queue.values())==163,'036快照')
    require(len(set(queue)&set(batch))==11,'036待核')
    require(all(queue[k]['036批末']==x['可开始制作'] and queue[k]['版本指纹']==x['存本SHA256'][:12] for k,x in batch.items()if k in queue),'036核准')
    require([int(x['原行'])for x in read('edits-036.csv') if x['编号']=='S0196']==[11,111,129],'036人名')
    require(set(by_id(read('pending-036.csv')))=={'2378','2205','S0699'},'036余项')
    require({(r['编号'],r['对照']):r['对照SHA256']for r in read('parallel-036.csv')}=={(r['编号'],r['版本']):r['SHA256']for r in read('witnesses-036.csv')},'036异本')
    titles=read('titles-036.csv')
    require([int(x['次序'])for x in titles]==list(range(11)) and len({x['主题号'] for x in titles})==11,'036题号')
    novel=read('linyi-036.csv')
    require([x['分章SHA256']for x in novel]==[x['SHA256']for x in parts36 if x['编号']=='2844-R'][:30],'036林邑旧事')
    require([x['章号']for x in novel if x['选本去题归一字']!=x['命中并集']]==['8'] and novel[7]['选本去题归一字']=='3310','036第八章')
    require(len([x for x in parts36 if x['编号']=='2844-R'])==38,'036重开版')
    speech=read('address-036.csv')
    require(len(speech)==12 and speech[-1]['单发止']=='4665' and speech[-1]['电报止']=='4652','036讲话')
    require(len(by_id(read('release-036.csv')))==6,'036许可')
    released36=by_id(read('release-additions-036.csv'))
    require(set(released36)=={k for k,r in batch.items()if r['分类']=='A'} and all(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目'for k,x in released36.items()),'036书目')
    batch=by_id(read('review-037.csv'))
    parts37=read('chapters-037.csv')
    aux37=read('annex-037.csv')
    require((len(batch),len(parts37),len(aux37))==(25,48,28),'037篇目')
    require(sum(r['分类']=='A' for r in batch.values())==12,'037开工')
    for k,x in batch.items():
        sub=[q for q in parts37 if q['编号']==k]
        more=[q for q in aux37 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==(e324['基线SHA256'] if k=='S0775' else catalog[k]['存本SHA256']) and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e37=by_id(read('editions-037.csv'))
    require(len(e37)==9 and len(read('edits-037.csv'))==7,'037校记')
    for k,x in e37.items():
        if k in ('N0041','S0551','F15'):
            previous={'N0041':e24,'S0551':e28,'F15':e33}[k][k]
            require(x['基线SHA256']==previous['整理SHA256'] and x['基线字符']==previous['整理字符'],k)
        else:
            require(x['基线SHA256']==checks[k]['原存本SHA256'] and x['归一SHA256']==checks[k]['归一SHA256'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-037.csv')))==set(batch),'037制作核查')
    require(len(read('witnesses-037.csv'))==66,'037来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==29058,'037开工字数')
    require(Counter(x['分类']for x in batch.values())=={'A':12,'B':1,'D':6,'H':1,'F':1,'G':4},'037分类')
    queue=by_id(read('queue-037.csv'))
    require(set(queue)=={x['编号']for x in read('queue-036.csv')if x['036批末']=='待核'}|{'N0057'},'037期初')
    require(len(queue)==180 and Counter(x['037批末']for x in queue.values())=={'是':9,'否':1,'待核':170},'037变更')
    require(sum(x['指定快照待核']=='是' and x['037批末']=='待核' for x in queue.values())==155,'037快照')
    require(len(set(queue)&set(batch))==11,'037待核')
    require(all(queue[k]['037批末']==x['可开始制作'] and queue[k]['版本指纹']==x['存本SHA256'][:12] for k,x in batch.items()if k in queue),'037核准')
    require({(r['编号'],r['对照']):r['对照SHA256']for r in read('parallel-037.csv')}=={(r['编号'],r['版本']):r['SHA256']for r in read('witnesses-037.csv')},'037异本')
    branch=read('branch-037.csv')
    require([int(r['次序'])for r in branch]==list(range(1,10)),'037发文顺序')
    require([r['SHA256']for r in branch]==[x['SHA256']for x in aux37 if x['编号']=='2297'][1:],'037分支')
    require([r['起行']for r in branch if r['北朝命中并集']=='0']==['678','918','1058'] and sum(int(r['非空白字符'])for r in branch[6:])==4958,'037三更')
    require(any(r['编号']=='2503' and 'S0442' in r['已核范围'] for r in read('excluded.csv')),'037旧版')
    require([x['选本分件SHA256']for x in read('release-037.csv')]==[x['SHA256']for x in read('chapters-025.csv')if x['编号']=='2136'] and len(read('release-037.csv'))==37,'037署名')
    released37=by_id(read('release-additions-037.csv'))
    require(set(released37)=={k for k,r in batch.items()if r['分类']=='A'} and all(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目'for k,x in released37.items()),'037书目')
    batch=by_id(read('review-038.csv'))
    parts38=read('chapters-038.csv')
    aux38=read('annex-038.csv')
    require((len(batch),len(parts38),len(aux38))==(22,82,28),'038篇目')
    require(sum(r['分类']=='A' for r in batch.values())==9,'038开工')
    for k,x in batch.items():
        sub=[q for q in parts38 if q['编号']==k]
        more=[q for q in aux38 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==(e60[k]['基线SHA256'] if k=='S0152' else catalog[k]['存本SHA256']) and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e38=by_id(read('editions-038.csv'))
    require(len(e38)==2 and len(read('edits-038.csv'))==2,'038校记')
    for k,x in e38.items():
        previous=(e26 if k=='2158' else e18)[k]
        require(x['基线SHA256']==previous['整理SHA256'] and x['基线字符']==previous['整理字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-038.csv')))==set(batch),'038制作核查')
    require(len(read('witnesses-038.csv'))==57,'038来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A' and x['编号'] not in {'2108','2491','2591','2879'})==33233,'038开工字数')
    require(Counter(x['分类']for x in batch.values())=={'A':9,'B':3,'D':4,'H':6},'038分类')
    queue=by_id(read('queue-038.csv'))
    require(set(queue)=={x['编号']for x in read('queue-037.csv')if x['037批末']=='待核'},'038期初')
    require(len(queue)==170 and Counter(x['038批末']for x in queue.values())=={'是':5,'否':10,'待核':155},'038变更')
    require(sum(x['指定快照待核']=='是' and x['038批末']=='待核' for x in queue.values())==140,'038快照')
    require(len(set(queue)&set(batch))==18 and sum(x['本批处理']=='本批实核'for x in queue.values())==20,'038待核')
    require(all(queue[k]['038批末']==x['可开始制作'] and queue[k]['版本指纹']==x['存本SHA256'][:12] for k,x in batch.items()if k in queue),'038核准')
    for k in ('S0094','S0730'):
        require(queue[k]['038批末']=='否' and not queue[k]['版本指纹'] and catalog[k]['云端存档']=='仅线索',k)
    require({(r['编号'],r['对照']):r['对照SHA256']for r in read('parallel-038.csv')}=={(r['编号'],r['版本']):r['SHA256']for r in read('witnesses-038.csv')},'038异本')
    releases=read('release-038.csv')
    signed={'2108','2491','2591','2879'}
    require({x['编号']for x in releases}==signed and len(releases)==15,'038署名')
    for k in signed:
        require(released33[k]['选本SHA256']==batch[k]['存本SHA256'],k)
        require([x['分段SHA256']for x in releases if x['编号']==k]==[x['SHA256']for x in parts38 if x['编号']==k],k)
        require(all(x['该段署名'] in batch[k]['署名'] for x in releases if x['编号']==k),k)
    released38=by_id(read('release-additions-038.csv'))
    require(set(released38)=={k for k,r in batch.items()if r['分类']=='A'}-signed and all(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目'for k,x in released38.items()),'038书目')
    batch=by_id(read('review-039.csv'))
    parts39=read('chapters-039.csv')
    aux39=read('annex-039.csv')
    require((len(batch),len(parts39),len(aux39))==(9,61,15),'039篇目')
    require(sum(r['分类']=='A' for r in batch.values())==3,'039开工')
    for k,x in batch.items():
        sub=[q for q in parts39 if q['编号']==k]
        more=[q for q in aux39 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e39=by_id(read('editions-039.csv'))
    require(len(e39)==3 and len(read('edits-039.csv'))==36,'039校记')
    for k,x in e39.items():
        require(x['基线SHA256']==checks[k]['原存本SHA256'] and x['归一SHA256']==checks[k]['归一SHA256'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-039.csv')))==set(batch)|set(by_id(read('hold-039.csv'))),'039制作核查')
    require(len(read('witnesses-039.csv'))==13,'039来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==68332,'039开工字数')
    require(Counter(x['分类']for x in batch.values())=={'A':3,'D':3,'G':2,'F':1},'039分类')
    queue=by_id(read('queue-039.csv'))
    require(set(queue)=={x['编号']for x in read('queue-038.csv')if x['038批末']=='待核'},'039期初')
    require(len(queue)==155 and Counter(x['039批末']for x in queue.values())=={'是':3,'否':3,'待核':149},'039变更')
    require(sum(x['指定快照待核']=='是' and x['039批末']=='待核' for x in queue.values())==134,'039快照')
    held=by_id(read('hold-039.csv'))
    segments=read('ranges-039.csv')
    require(len(held)==13 and len(segments)==97 and {x['编号']for x in segments}==set(held),'039定位')
    for k,x in held.items():
        require(x['存本SHA256']==checks[k]['原存本SHA256'],k)
        selected=[r for r in segments if r['编号']==k and r['版本']=='02']
        require(sum(int(r['非空白字符'])for r in selected)==int(x['非空白字符']),k)
    for key in {(x['编号'],x['版本'])for x in segments}:
        seq=[x for x in segments if (x['编号'],x['版本'])==key]
        start=1
        for i,r in enumerate(seq,1):
            require(int(r['顺序'])==i and int(r['起行'])==start<=int(r['止行']) and re.fullmatch('[a-f0-9]{64}',r['SHA256']),key)
            start=int(r['止行'])+1
        if key[0]=='2666'and key[1] in ('02','09'):
            require(len(seq)==(22 if key[1]=='02'else 20),key)
    require(all(queue[k]['039批末']==x['可开始制作'] and queue[k]['版本指纹']==x['存本SHA256'][:12] for k,x in (batch|held).items()if k in queue),'039核准')
    unresolved=by_id(read('positions-039.csv'))
    require(len(unresolved)==11 and all(queue[k]['底稿依据']==r['未决依据'] and queue[k]['版本指纹']==r['版本指纹'] for k,r in unresolved.items()),'039待核依据')
    require({(r['编号'],r['对照']):r['对照SHA256']for r in read('parallel-039.csv')}=={(r['编号'],r['版本']):r['SHA256']for r in read('witnesses-039.csv')},'039异本')
    require(any(x['编号']=='2602' and '2553' in x['已核范围'] for x in read('excluded.csv')),'039合编')
    releases=read('release-039.csv')
    require({x['编号']for x in releases}=={'2646','2852','2767'} and len(releases)==7,'039许可')
    released39=by_id(read('release-additions-039.csv'))
    require(set(released39)=={k for k,r in batch.items()if r['分类']=='A'} and all(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目'for k,x in released39.items()),'039书目')
    batch=by_id(read('review-040.csv'))
    parts40=read('chapters-040.csv')
    aux40=read('annex-040.csv')
    require((len(batch),len(parts40),len(aux40))==(21,109,39),'040篇目')
    require(sum(r['分类']=='A' for r in batch.values())==6,'040开工')
    for k,x in batch.items():
        sub=[q for q in parts40 if q['编号']==k]
        more=[q for q in aux40 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==(e338['基线SHA256'] if k=='2440' else catalog[k]['存本SHA256']) and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e40=by_id(read('editions-040.csv'))
    require(len(e40)==2 and len(read('edits-040.csv'))==123,'040校记')
    for k,x in e40.items():
        require(x['基线SHA256']==checks[k]['原存本SHA256'] and x['归一SHA256']==checks[k]['归一SHA256'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-040.csv')))==set(batch)|set(by_id(read('hold-040.csv'))),'040制作核查')
    require(len(read('witnesses-040.csv'))==83,'040来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==45222,'040开工字数')
    require(Counter(x['分类']for x in batch.values())=={'A':6,'D':10,'B':2,'G':1,'F':1,'H':1},'040分类')
    queue=by_id(read('queue-040.csv'))
    require(set(queue)=={x['编号']for x in read('queue-039.csv')if x['039批末']=='待核'},'040期初')
    require(len(queue)==149 and Counter(x['040批末']for x in queue.values())=={'是':4,'否':5,'待核':140},'040变更')
    require(sum(x['指定快照待核']=='是' and x['040批末']=='待核' for x in queue.values())==125,'040快照')
    held=by_id(read('hold-040.csv'))
    segments=read('ranges-040.csv')
    require(set(held)=={'S0002','2100'} and len(segments)==17 and {x['编号']for x in segments}==set(held),'040定位')
    for k,x in held.items():
        require(x['存本SHA256']==checks[k]['原存本SHA256'],k)
        seq=[r for r in segments if r['编号']==k]
        require(sum(int(r['非空白字符'])for r in seq)==int(x['非空白字符']),k)
        for i,r in enumerate(seq,1):
            require(int(r['顺序'])==i and int(r['起行'])<=int(r['止行']) and re.fullmatch('[a-f0-9]{64}',r['SHA256']),k)
    require(all(queue[k]['040批末']==x['可开始制作'] and queue[k]['版本指纹']==x['存本SHA256'][:12] for k,x in (batch|held).items()if k in queue),'040核准')
    unresolved=by_id(read('positions-040.csv'))
    require(len(unresolved)==13 and all(queue[k]['底稿依据']==r['未决依据'] and queue[k]['版本指纹']==r['版本指纹'] for k,r in unresolved.items()),'040待核依据')
    require({(r['编号'],r['对照']):r['对照SHA256']for r in read('parallel-040.csv')}=={(r['编号'],r['版本']):r['SHA256']for r in read('witnesses-040.csv')},'040异本')
    require(all(any(x['编号']==k and x['分类']=='F' for x in read('excluded.csv'))for k in held.keys()|{'2841'} if k!='2100'),'040合编')
    releases=read('release-040.csv')
    require(len(releases)==16 and {x['编号']for x in releases}=={'2078','2100','2343','2137','2592','S0734','2875'},'040许可')
    released40=by_id(read('release-additions-040.csv'))
    require(set(released40)=={k for k,r in batch.items()if r['分类']=='A'} and all(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目'for k,x in released40.items()),'040书目')
    selected=read('selection-040.csv')
    require(len(selected)==16 and sum(int(r['校引行数'])for r in selected)==117,'040选本')
    subset=[r for r in selected if r['选本起行']]
    require([int(r['原序'])for r in subset]==[1,3,4,6,8,9,10,11,12,13,14,15],'040选序')
    require([(r['出处'],r['选本起行'])for r in subset]==[(r['来源'],r['起行'])for r in parts40 if r['编号']=='S0098'],'040选本出处')
    for r in selected:
        require(any(x['编号']=='S0098' and x['发文号']==r['固定发文号'] and r['原分件SHA256'] in x.values() for x in read('../collection-9-parts.csv')),'040分件原号')
    collection=read('collection-040.csv')
    require(len(collection)==11 and len({x['子号']for x in collection})==11,'040子号')
    require([x['分件SHA256']for x in collection]==[r['SHA256']for r in segments if r['编号']=='S0002'],'040分件')
    require(sum(x['分件SHA256']==x['子号SHA256']for x in collection)==9,'040同稿')
    ep=read('episodes-040.csv')
    pairs=read('intersections-040.csv')
    require(len(ep)==34 and sum(int(x['已制同文并集字'])for x in ep if x['编号']=='S0261')==9932,'040分集')
    require(len({(x['异号'],x['分P'])for x in pairs if x['分P']})==11,'040项目同人交集')
    require(all(batch[x['原号']]['存本SHA256']==x['存本SHA256'] for x in read('adaptations-040.csv')),'040改编')
    batch=by_id(read('review-041.csv'))
    parts41=read('chapters-041.csv')
    aux41=read('annex-041.csv')
    require((len(batch),len(parts41),len(aux41))==(12,36,25),'041篇目')
    require(sum(r['分类']=='A' for r in batch.values())==7,'041开工')
    for k,x in batch.items():
        sub=[q for q in parts41 if q['编号']==k]
        more=[q for q in aux41 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==(e54[k]['基线SHA256'] if k in ['S0254'] else catalog[k]['存本SHA256']) and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e41=by_id(read('editions-041.csv'))
    require(len(e41)==5 and len(read('edits-041.csv'))==82,'041校记')
    for k,x in e41.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-041.csv')))==set(batch)|set(by_id(read('hold-041.csv'))),'041制作核查')
    require(len(read('witnesses-041.csv'))==35,'041来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==104304,'041开工字数')
    queue=by_id(read('queue-041.csv'))
    require(set(queue)=={x['编号']for x in read('queue-040.csv')if x['040批末']=='待核'},'041期初')
    require(len(queue)==140 and Counter(x['041批末']for x in queue.values())=={'是':7,'否':6,'待核':127},'041待核')
    require(sum(x['指定快照待核']=='是' and x['041批末']=='待核' for x in queue.values())==117,'041快照')
    require(Counter(x['分类']for x in batch.values())=={'A':7,'D':4,'B':1},'041分类')
    for k,x in batch.items():
        if k in queue:
            require(queue[k]['版本指纹']==x['存本SHA256'][:12] and queue[k]['041批末']==x['可开始制作'],k)
    protos=by_id(read('origins-041.csv'))
    require(set(protos)=={'2037','2308','2308-01','2308-02','2308-03','2308-04'},'041原型')
    for k,x in protos.items():
        require(queue[k]['分类']=='G' and queue[k]['041批末']=='否' and queue[k]['底稿依据']==x['依据'] and queue[k]['版本指纹']==x['存本SHA256'][:12],k)
    held=by_id(read('hold-041.csv'))
    ranges=read('ranges-041.csv')
    require(set(held)=={'2735','2329'} and len(ranges)==8,'041存本定位')
    for k,x in held.items():
        seq=[r for r in ranges if r['编号']==k]
        require(len(seq)==4 and sum(int(r['非空白字符'])for r in seq)==int(x['非空白字符']),k)
        require(x['存本SHA256']==checks[k]['原存本SHA256'],k)
    require(len(read('history-041.csv'))==14 and len(read('positions-041.csv'))==7,'041存稿')
    require({(r['编号'],r['对照']):r['对照SHA256']for r in read('parallel-041.csv')}=={(r['编号'],r['版本']):r['SHA256']for r in read('witnesses-041.csv')},'041异本')
    release=by_id(read('release-additions-041.csv'))
    require(len(read('release-041.csv'))==11 and set(release)=={k for k,x in batch.items() if x['分类']=='A'},'041公开范围')
    require(all(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目'for k,x in release.items()),'041公开目录')
    batch=by_id(read('review-042.csv'))
    parts42=read('chapters-042.csv')
    aux42=read('annex-042.csv')
    require((len(batch),len(parts42),len(aux42))==(14,182,44),'042篇目')
    require(sum(r['分类']=='A' for r in batch.values())==11,'042开工')
    for k,x in batch.items():
        sub=[q for q in parts42 if q['编号']==k]
        more=[q for q in aux42 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e42=by_id(read('editions-042.csv'))
    require(len(e42)==9 and len(read('edits-042.csv'))==89,'042校记')
    for k,x in e42.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-042.csv')))==set(batch),'042制作核查')
    require(len(read('witnesses-042.csv'))==23,'042来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==268149,'042开工字数')
    queue=by_id(read('queue-042.csv'))
    require(set(queue)=={x['编号']for x in read('queue-041.csv')if x['041批末']=='待核'},'042期初')
    require(len(queue)==127 and Counter(x['042批末']for x in queue.values())=={'是':11,'待核':116},'042待核')
    require(sum(x['指定快照待核']=='是' and x['042批末']=='待核' for x in queue.values())==108,'042快照')
    require(Counter(x['分类']for x in batch.values())=={'A':11,'D':1,'B':1,'G':1},'042分类')
    for k,x in batch.items():
        if k in queue:
            require(queue[k]['版本指纹']==x['存本SHA256'][:12] and queue[k]['042批末']==x['可开始制作'],k)
    for k,x in by_id(read('positions-042.csv')).items():
        require(queue[k]['版本指纹']==x['版本指纹'] and queue[k]['底稿依据']==x['未决依据'] and queue[k]['042批末']=='待核',k)
    imgs=read('images-042.csv')
    require([int(q['附图顺序']) for q in imgs]==list(range(1,13)) and len({q['SHA256']for q in imgs})==12,'042图说')
    require({(r['项目卷'],r['原序'])for r in read('comparison-042.csv')}=={('2014','110'),('2014','136')}|{('2020',str(i))for i in range(1,6)},'042旧卷')
    release=by_id(read('release-additions-042.csv'))
    require(set(release)=={k for k,x in batch.items() if x['分类']=='A'},'042公开范围')
    require(all(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目'for k,x in release.items()),'042公开目录')
    batch=by_id(read('review-043.csv'))
    parts43=read('chapters-043.csv')
    aux43=read('annex-043.csv')
    require((len(batch),len(parts43),len(aux43))==(16,187,46),'043篇目')
    require(sum(r['分类']=='A' for r in batch.values())==10,'043开工')
    for k,x in batch.items():
        sub=[q for q in parts43 if q['编号']==k]
        more=[q for q in aux43 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e43=by_id(read('editions-043.csv'))
    require(len(e43)==11 and len(read('edits-043.csv'))==50,'043校记')
    for k,x in e43.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-043.csv')))==set(batch),'043制作核查')
    require(len(read('witnesses-043.csv'))==21,'043来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==470002,'043开工字数')
    queue=by_id(read('queue-043.csv'))
    require(set(queue)=={x['编号']for x in read('queue-042.csv')if x['042批末']=='待核'},'043期初')
    require(len(queue)==116 and Counter(x['043批末']for x in queue.values())=={'是':9,'待核':107},'043待核')
    require(sum(x['指定快照待核']=='是' and x['043批末']=='待核' for x in queue.values())==100,'043快照')
    require(Counter(x['分类']for x in batch.values())=={'A':10,'D':3,'B':2,'G':1},'043分类')
    for k,x in batch.items():
        if k in queue:
            require(queue[k]['版本指纹']==x['存本SHA256'][:12] and queue[k]['043批末']==x['可开始制作'],k)
    for k,x in by_id(read('positions-043.csv')).items():
        require(queue[k]['版本指纹']==x['版本指纹'] and queue[k]['底稿依据']==x['未决依据'] and queue[k]['043批末']=='待核',k)
    north=read('north-043.csv')
    require(Counter(r['编号']for r in north)=={'N0003':2,'N0010':2,'N0037':3,'N0074':1,'N0075':1},'043北朝')
    require(all(r['来源'].startswith('https://github.com/lzjluzijie/beichao/blob/') and re.fullmatch('[a-f0-9]{64}',r['原帖行段SHA256']) for r in north),'043北朝校验值')
    anchors=read('anchors-043.csv')
    require(len(anchors)==215 and len({x['编号']for x in anchors})==123,'043定位')
    require(len({(x['编号'],x['类别'],x['顺序'])for x in anchors})==213,'043逐件匹配')
    release=by_id(read('release-additions-043.csv'))
    require(set(release)=={k for k,x in batch.items() if x['分类']=='A'},'043公开范围')
    require(all(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目'for k,x in release.items()),'043公开目录')
    batch=by_id(read('review-044.csv'))
    parts44=read('chapters-044.csv')
    aux44=read('annex-044.csv')
    require((len(batch),len(parts44),len(aux44))==(9,50,43),'044篇目')
    require(sum(r['分类']=='A' for r in batch.values())==9,'044开工')
    for k,x in batch.items():
        sub=[q for q in parts44 if q['编号']==k]
        more=[q for q in aux44 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e44=by_id(read('editions-044.csv'))
    require(len(e44)==4 and len(read('edits-044.csv'))==12,'044校记')
    for k,x in e44.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-044.csv')))==set(batch),'044制作核查')
    require(len(read('witnesses-044.csv'))==14,'044来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==99785,'044开工字数')
    queue=by_id(read('queue-044.csv'))
    require(set(queue)=={x['编号']for x in read('queue-043.csv')if x['043批末']=='待核'},'044期初')
    require(len(queue)==107 and Counter(x['044批末']for x in queue.values())=={'是':7,'待核':100},'044待核')
    require(sum(x['指定快照待核']=='是' and x['044批末']=='待核' for x in queue.values())==93,'044快照')
    for k,x in batch.items():
        if k in queue:
            require(queue[k]['版本指纹']==x['存本SHA256'][:12] and queue[k]['044批末']==x['可开始制作'],k)
    for k,x in by_id(read('positions-044.csv')).items():
        require(queue[k]['版本指纹']==x['版本指纹'] and queue[k]['底稿依据']==x['未决依据'] and queue[k]['044批末']=='待核',k)
    north=read('north-044.csv')
    require(Counter(r['编号']for r in north)=={'S0668':6,'N0076':1},'044北朝')
    require(all(r['来源'].startswith('https://github.com/lzjluzijie/beichao/blob/') and re.fullmatch('[a-f0-9]{64}',r['原帖行段SHA256']) for r in north),'044北朝校验值')
    anchors=read('anchors-044.csv')
    require(len(anchors)==210 and len({x['编号']for x in anchors})==37,'044定位')
    require(len({(x['编号'],x['类别'],x['顺序'])for x in anchors})==48,'044逐件匹配')
    release=by_id(read('release-additions-044.csv'))
    require(set(release)==set(batch),'044公开范围')
    require(all(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目'for k,x in release.items()),'044公开目录')
    batch=by_id(read('review-045.csv'))
    parts45=read('chapters-045.csv')
    aux45=read('annex-045.csv')
    require((len(batch),len(parts45),len(aux45))==(9,17,9),'045篇目')
    require(sum(r['分类']=='A' for r in batch.values())==6,'045开工')
    for k,x in batch.items():
        sub=[q for q in parts45 if q['编号']==k]
        more=[q for q in aux45 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==('伊格德拉修' if k=='2246' else catalog[k]['署名']),k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e45=by_id(read('editions-045.csv'))
    require(len(e45)==5 and len(read('edits-045.csv'))==3,'045校记')
    for k,x in e45.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-045.csv')))==set(batch),'045制作核查')
    require(len(read('witnesses-045.csv'))==15,'045来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==10289,'045开工字数')
    queue=by_id(read('queue-045.csv'))
    require(set(queue)=={x['编号']for x in read('queue-044.csv')if x['044批末']=='待核'},'045期初')
    require(len(queue)==100 and Counter(x['045批末']for x in queue.values())=={'是':2,'待核':98},'045待核')
    require(sum(x['指定快照待核']=='是' and x['045批末']=='待核' for x in queue.values())==91,'045快照')
    for k,x in batch.items():
        if k in queue:
            require(queue[k]['版本指纹']==x['存本SHA256'][:12] and queue[k]['045批末']==x['可开始制作'],k)
    for k,x in by_id(read('positions-045.csv')).items():
        require(queue[k]['版本指纹']==x['版本指纹'] and queue[k]['底稿依据']==x['未决依据'] and queue[k]['045批末']=='待核',k)
    press=read('press-045.csv')
    require(Counter(r['编号']for r in press)=={'F17':2,'S0799':2,'S0800':5},'045新闻对照')
    for x in press:
        require(all(re.fullmatch('[a-f0-9]{64}',x[f])for f in ('归一SHA256','来源行段SHA256')),x['编号'])
        require(x['来源'].startswith('https://github.com/lzjluzijie/lgqm/blob/'),x['编号'])
        require(all(y['归一SHA256']==x['归一SHA256'] for y in press if y['编号']==x['编号'] and y['校前起行']==x['校前起行']),x['编号'])
    require(len(read('scope-045.csv'))==7 and len(read('release-045.csv'))==14,'045选本及来源')
    require(Counter(x['分类']for x in batch.values())=={'A':6,'D':1,'G':2},'045分类')
    release=by_id(read('release-additions-045.csv'))
    require(set(release)=={k for k,r in batch.items() if r['分类']=='A'},'045公开范围')
    require(all(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目'for k,x in release.items()),'045公开目录')
    batch=by_id(read('review-046.csv'))
    parts46=read('chapters-046.csv')
    aux46=read('annex-046.csv')
    require((len(batch),len(parts46),len(aux46))==(6,37,13),'046篇目')
    require(sum(r['分类']=='A' for r in batch.values())==6,'046开工')
    for k,x in batch.items():
        sub=[q for q in parts46 if q['编号']==k]
        more=[q for q in aux46 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e46=by_id(read('editions-046.csv'))
    require(len(e46)==3 and len(read('edits-046.csv'))==9,'046校记')
    for k,x in e46.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-046.csv')))==set(batch),'046制作核查')
    require(len(read('witnesses-046.csv'))==32,'046来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==28911,'046开工字数')
    queue=by_id(read('queue-046.csv'))
    require(set(queue)=={x['编号']for x in read('queue-045.csv')if x['045批末']=='待核'},'046期初')
    require(len(queue)==98 and Counter(x['046批末']for x in queue.values())=={'是':4,'待核':94},'046待核')
    require(sum(x['指定快照待核']=='是' and x['046批末']=='待核' for x in queue.values())==90,'046快照')
    for k,x in batch.items():
        if k in queue:
            require(queue[k]['版本指纹']==x['存本SHA256'][:12] and queue[k]['046批末']==x['可开始制作'],k)
    for k,x in by_id(read('positions-046.csv')).items():
        require(queue[k]['版本指纹']==x['版本指纹'] and queue[k]['底稿依据']==x['未决依据'] and queue[k]['046批末']=='待核',k)

    require(set(batch)=={'2182','N0054','N0057','2390-01','S0801','S0802'},'046选本')
    require({k for k,r in queue.items() if r['046批末']=='是'}==set(batch)-{'S0801','S0802'},'046转入')
    require(len(read('scope-046.csv'))==8 and len(read('handoff-046.csv'))==19,'046范围')
    matches=read('collation-046.csv')
    refs={(x['编号'],x['版本']):x['SHA256']for x in read('witnesses-046.csv')}
    require(len(matches)==16 and len(refs)==32,'046逐段')
    for x in matches:
        require(refs[x['编号'],x['版本']]==x['对照SHA256'] and re.fullmatch('[a-f0-9]{64}',x['归一SHA256']),x['编号'])
    variants=read('variant-046.csv')
    require(len(variants)==42 and sum(int(x['同文位置并集'])for x in variants if x['参考编号'] in ('2233','2014-P3'))==0,'046成品及选本')
    require(sum(int(x['同文位置并集'])for x in variants if x['参考编号'].startswith('2233附录'))==3224,'046异本')
    require(read('image-046.csv')[0]['SHA256']=='52bc32242ae4fe525ec1cd9561f3a9734710dc579488a25c645810a21bc9d386','046图证')
    release=by_id(read('release-additions-046.csv'))
    require(set(release)==set(batch),'046公开范围')
    require(all(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目'for k,x in release.items()),'046公开目录')

    batch=by_id(read('review-047.csv'))
    parts47=read('chapters-047.csv')
    aux47=read('annex-047.csv')
    require((len(batch),len(parts47),len(aux47))==(11,128,78),'047篇目')
    require(sum(r['分类']=='A' for r in batch.values())==3,'047开工')
    for k,x in batch.items():
        sub=[q for q in parts47 if q['编号']==k]
        more=[q for q in aux47 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e47=by_id(read('editions-047.csv'))
    require(len(e47)==4 and len(read('edits-047.csv'))==91,'047校记')
    for k,x in e47.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-047.csv')))==set(batch),'047制作核查')
    require(len(read('witnesses-047.csv'))==44,'047来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==327735,'047开工字数')
    queue=by_id(read('queue-047.csv'))
    require(set(queue)=={x['编号']for x in read('queue-046.csv')if x['046批末']=='待核'},'047期初')
    require(len(queue)==94 and Counter(x['047批末']for x in queue.values())=={'是':2,'待核':92},'047待核')
    require(sum(x['指定快照待核']=='是' and x['047批末']=='待核' for x in queue.values())==88,'047快照')
    for k,x in batch.items():
        if k in queue:
            require(queue[k]['版本指纹']==x['存本SHA256'][:12] and queue[k]['047批末']==x['可开始制作'],k)
    for k,x in by_id(read('positions-047.csv')).items():
        require(queue[k]['版本指纹']==x['版本指纹'] and queue[k]['底稿依据']==x['未决依据'] and queue[k]['047批末']=='待核',k)


    require(set(batch)==set('S0359 2481 2059 2062 2065 2464 2526 2581 2931 S0676 S0803'.split()),'047篇目')
    require({k for k,r in queue.items() if r['047批末']=='是'}=={'2481','S0359'},'047转入')
    require(Counter(x['分类']for x in batch.values())=={'A':3,'D':7,'G':1},'047分类')
    require(len(read('scope-047.csv'))==9 and len(read('release-047.csv'))==19,'047范围')
    matches=read('collation-047.csv')
    refs={(x['编号'],x['版本']):x['SHA256']for x in read('witnesses-047.csv')}
    require(len(matches)==37 and len(refs)==44,'047逐段')
    for x in matches:
        require(refs[x['编号'],x['版本']]==x['对照SHA256'] and re.fullmatch('[a-f0-9]{64}',x['归一SHA256']),x['编号'])
    resources=read('resources-047.csv')
    require(Counter(x['分区'] for x in resources)=={'正文':5,'附录':45},'047图文')
    remap=read('remap-047.csv')
    old5=[r for r in read('chapters-005.csv') if r['编号']=='S0359']
    new5=[r for r in parts47 if r['编号']=='S0359']
    require(len(remap)==len(old5)==len(new5)==83,'047神灯')
    for q,r,y in zip(remap,old5,new5):
        require(q['原分件SHA256']==r['原段SHA256'] and q['005分件SHA256']==r['SHA256'] and q['005整理起']==y['起行'],q['章序'])
        require(q['发文']==r['来源']==y['来源'],q['章序'])
    require(len(read('optics-047.csv'))==len(read('optics-parts-047.csv'))==20,'047星星')
    for q,y in zip(read('optics-parts-047.csv'),[r for r in parts47 if r['编号']=='2481']):
        require(q['文字SHA256']==y['SHA256'] and q['029起行']==y['起行'],q['章序'])
    release=by_id(read('release-additions-047.csv'))
    require(set(release)=={k for k,x in batch.items() if x['分类']=='A'},'047公开范围')
    require(all(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目'for k,x in release.items()),'047公开目录')
    batch=by_id(read('review-048.csv'))
    parts48=read('chapters-048.csv')
    aux48=read('annex-048.csv')
    require((len(batch),len(parts48),len(aux48))==(23,57,13),'048篇目')
    require(sum(r['分类']=='A' for r in batch.values())==4,'048开工')
    for k,x in batch.items():
        sub=[q for q in parts48 if q['编号']==k]
        more=[q for q in aux48 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e48=by_id(read('editions-048.csv'))
    require(len(e48)==4 and len(read('edits-048.csv'))==70,'048校记')
    for k,x in e48.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-048.csv')))==set(batch),'048制作核查')
    require(len(read('witnesses-048.csv'))==72,'048来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==33316,'048开工字数')

    queue=by_id(read('queue-048.csv'))
    require(set(queue)=={x['编号']for x in read('queue-047.csv')if x['047批末']=='待核'},'048期初')
    require(len(queue)==92 and Counter(x['048批末']for x in queue.values())=={'是':2,'待核':90},'048待核')
    require(sum(x['指定快照待核']=='是' and x['048批末']=='待核' for x in queue.values())==86,'048快照')
    require({k for k,x in queue.items()if x['048批末']=='是'}=={'S0071','2393'},'048转入')
    for k,x in by_id(read('positions-048.csv')).items():
        require(queue[k]['底稿依据']==x['未决依据'] and queue[k]['版本指纹']==x['版本指纹'] and queue[k]['048批末']=='待核',k)
    require(Counter(x['分类']for x in batch.values())=={'A':4,'D':18,'G':1},'048分类')
    require(batch['2868']['分类']=='G' and batch['2132']['非空白字符']=='1952','048评论')
    require(len(read('scope-048.csv'))==10 and len(read('release-048.csv'))==14,'048范围')
    require(len(read('wind-048.csv'))==21 and len(read('zhang-048.csv'))==9,'048位置')
    require(len(read('segments-048.csv'))==24,'048英雄记')
    matches=read('collation-048.csv')
    refs={(x['编号'],x['版本']):x['SHA256']for x in read('witnesses-048.csv')}
    require(len(matches)==17 and len(refs)==72,'048逐段')
    for x in matches:
        require(refs[x['编号'],x['版本']]==x['对照SHA256'] and x['归一SHA256']==checks[x['编号']]['归一SHA256'],x['编号'])
    vol=read('volume-048.csv')
    chapters=[x for x in parts48 if x['编号']=='2481-02']
    require(len(vol)==len(chapters)==24 and batch['2481-02']['分类']=='D','048卷二')
    for x,y in zip(vol,chapters):
        require(x['章序']==y['顺序'] and x['原题']==y['分件名'] and x['旧页']==y['来源'],x['章序'])
        if x['章序']!='11':
            require(refs['2481-02','北朝696897-'+x['原帖起']]==x['原帖段SHA256'],x['章序'])
    released=by_id(read('release-additions-048.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'048公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目' and x['分章复验数']==batch[k]['分件数'],k)
    batch=by_id(read('review-049.csv'))
    parts49=read('chapters-049.csv')
    aux49=read('annex-049.csv')
    require((len(batch),len(parts49),len(aux49))==(12,41,12),'049篇目')
    require(sum(r['分类']=='A' for r in batch.values())==9,'049开工')
    for k,x in batch.items():
        sub=[q for q in parts49 if q['编号']==k]
        more=[q for q in aux49 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e49=by_id(read('editions-049.csv'))
    require(len(e49)==7 and len(read('edits-049.csv'))==4,'049校记')
    for k,x in e49.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-049.csv')))==set(batch),'049制作核查')
    require(len(read('witnesses-049.csv'))==32,'049来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==92740,'049开工字数')


    queue=by_id(read('queue-049.csv'))
    require(set(queue)=={x['编号']for x in read('queue-048.csv')if x['048批末']=='待核'},'049期初')
    require(len(queue)==90 and Counter(x['049批末']for x in queue.values())=={'是':2,'待核':88},'049待核')
    require(sum(x['指定快照待核']=='是' and x['049批末']=='待核' for x in queue.values())==84,'049快照')
    require({k for k,x in queue.items()if x['049批末']=='是'}=={'2069','2198'},'049转入')
    for k,x in by_id(read('positions-049.csv')).items():
        require(queue[k]['底稿依据']==x['未决依据'] and queue[k]['版本指纹']==x['版本指纹'] and queue[k]['049批末']=='待核',k)
    require(Counter(x['分类']for x in batch.values())=={'A':9,'D':1,'H':1,'G':1},'049分类')
    require(len(read('boundaries-049.csv'))==14 and len(read('release-049.csv'))==9,'049分段')
    require(len(read('feng-049.csv'))==2 and len(read('feng-parts-049.csv'))==44,'049遮字')
    require([(q['顺序'],q['分件名']) for q in parts49 if q['编号']=='2497'][21]==('22','分类机'),'049章题')
    matches=read('collation-049.csv')
    require(len(matches)==3 and {x['归一SHA256'] for x in matches}=={checks['N0079']['归一SHA256']},'049三转帖')
    released=by_id(read('release-additions-049.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'049公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目' and x['分章复验数']==batch[k]['分件数'],k)
    batch=by_id(read('review-050.csv'))
    parts50=read('chapters-050.csv')
    aux50=read('annex-050.csv')
    require((len(batch),len(parts50),len(aux50))==(18,159,28),'050篇目')
    require(sum(r['分类']=='A' for r in batch.values())==18,'050开工')
    for k,x in batch.items():
        sub=[q for q in parts50 if q['编号']==k]
        more=[q for q in aux50 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e50=by_id(read('editions-050.csv'))
    require(len(e50)==6 and len(read('edits-050.csv'))==9,'050校记')
    for k,x in e50.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-050.csv')))==set(batch),'050制作核查')
    require(len(read('witnesses-050.csv'))==53,'050来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==65510,'050开工字数')


    queue=by_id(read('queue-050.csv'))
    require(set(queue)=={x['编号']for x in read('queue-049.csv')if x['049批末']=='待核'},'050期初')
    require(len(queue)==88 and Counter(x['050批末']for x in queue.values())=={'是':4,'待核':84},'050待核')
    require(sum(x['指定快照待核']=='是' and x['050批末']=='待核' for x in queue.values())==80,'050快照')
    require({k for k,x in queue.items()if x['050批末']=='是'}=={'2111','S0066','S0715','2450'},'050转入')
    for k,x in by_id(read('positions-050.csv')).items():
        require(queue[k]['底稿依据']==x['未决依据'] and queue[k]['版本指纹']==x['版本指纹'] and queue[k]['050批末']=='待核',k)

    require(len(read('boundaries-050.csv'))==30 and len(read('release-050.csv'))==9,'050分段')
    require(len(read('notes-050.csv'))==10 and len(read('pending-lines-050.csv'))==141,'050题注及段落')
    require(len(read('collation-050.csv'))==3,'050听证')
    src=read('ranges-050.csv')
    require(Counter(x['编号']for x in src)=={'S0804':2,'S0805':9,'S0806':15,'S0807':15,'S0808':84},'050新收')
    loc={(x['编号'],x['起行']):x for x in parts50}
    for x in src:
        r=loc[x['编号'],x['存稿起行']]
        require(r['来源']==x['来源'] and r['分件名']==x['分件名'],x['编号'])
    require([x['字符位置'] for x in read('pending-positions-050.csv') if x['编号']=='2450' and x['存本行']=='21']==['15–59','60–101','102–137'],'引声位置')
    released=by_id(read('release-additions-050.csv'))
    require(set(released)==set(batch),'050公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目' and x['分章复验数']==batch[k]['分件数'],k)
    batch=by_id(read('review-051.csv'))
    parts51=read('chapters-051.csv')
    aux51=read('annex-051.csv')
    require((len(batch),len(parts51),len(aux51))==(18,67,18),'051篇目')
    require(sum(r['分类']=='A' for r in batch.values())==14,'051开工')
    for k,x in batch.items():
        sub=[q for q in parts51 if q['编号']==k]
        more=[q for q in aux51 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e51=by_id(read('editions-051.csv'))
    require(len(e51)==10 and len(read('edits-051.csv'))==14,'051校记')
    for k,x in e51.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-051.csv')))==set(batch),'051制作核查')
    require(len(read('witnesses-051.csv'))==73,'051来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==46558,'051开工字数')


    queue=by_id(read('queue-051.csv'))
    require(set(queue)=={x['编号']for x in read('queue-050.csv')if x['050批末']=='待核'},'051期初')
    require(len(queue)==84 and Counter(x['051批末']for x in queue.values())=={'是':3,'待核':81},'051待核')
    require(sum(x['指定快照待核']=='是' and x['051批末']=='待核' for x in queue.values())==77,'051快照')
    require({k for k,x in queue.items()if x['051批末']=='是'}=={'2300','2034','2090'},'051转入')
    for k,x in by_id(read('positions-051.csv')).items():
        require(queue[k]['底稿依据']==x['未决依据'] and queue[k]['版本指纹']==x['版本指纹'] and queue[k]['051批末']=='待核',k)


    require(len(read('boundaries-051.csv'))==49 and len(read('release-051.csv'))==7,'051分段')
    require(len(read('notes-051.csv'))==2 and len(read('pending-positions-051.csv'))==139,'051题注及段落')
    require(len(read('collation-051.csv'))==78 and len(read('pending-S0783-parts-051.csv'))==34,'051北朝与笑话')
    require(Counter(x['分类']for x in batch.values())=={'A':14,'D':1,'G':3},'051分类')
    require(Counter(x['编号']for x in read('names-051.csv'))=={k:11 for k in batch},'051项目核查')
    src=read('ranges-051.csv')
    require(Counter(x['编号']for x in src)=={'S0809':1,'S0810':1,'S0811':1,'S0812':2,'S0813':1,'S0814':6,'S0815':3},'051新收')
    loc={(x['编号'],x['起行']):x for x in parts51}
    for x in src:
        r=loc[x['编号'],x['存稿起行']]
        require(r['来源']==x['来源'] and r['分件名']==x['分件名'],x['编号'])
    for x in read('pending-scope-051.csv'):
        require(x['SHA256']==batch[x['编号']]['存本SHA256'],'051长本')
    released=by_id(read('release-additions-051.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'051公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目' and x['分章复验数']==batch[k]['分件数'],k)
    batch=by_id(read('review-052.csv'))
    parts52=read('chapters-052.csv')
    aux52=read('annex-052.csv')
    require((len(batch),len(parts52),len(aux52))==(20,36,25),'052篇目')
    require(sum(r['分类']=='A' for r in batch.values())==19,'052开工')
    for k,x in batch.items():
        sub=[q for q in parts52 if q['编号']==k]
        more=[q for q in aux52 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e52=by_id(read('editions-052.csv'))
    require(len(e52)==6 and len(read('edits-052.csv'))==10,'052校记')
    for k,x in e52.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-052.csv')))==set(batch),'052制作核查')
    require(len(read('witnesses-052.csv'))==40,'052来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==66022,'052开工字数')


    queue=by_id(read('queue-052.csv'))
    require(set(queue)=={x['编号']for x in read('queue-051.csv')if x['051批末']=='待核'},'052期初')
    require(len(queue)==81 and Counter(x['052批末']for x in queue.values())=={'是':2,'待核':79},'052待核')
    require(sum(x['指定快照待核']=='是' and x['052批末']=='待核' for x in queue.values())==75,'052快照')
    require({k for k,x in queue.items()if x['052批末']=='是'}=={'2105','2317'},'052转入')
    for k,x in by_id(read('positions-052.csv')).items():
        require(queue[k]['底稿依据']==x['未决依据'] and queue[k]['版本指纹']==x['版本指纹'] and queue[k]['052批末']=='待核',k)



    require(len(read('release-052.csv'))==10 and len(read('notes-052.csv'))==8,'052附记')
    require(len(read('pending-positions-052.csv'))==382 and len(read('collation-052.csv'))==8,'052逐段')
    require(Counter(x['分类']for x in batch.values())=={'A':19,'G':1},'052分类')
    require(Counter(x['编号']for x in read('names-052.csv'))=={k:11 for k in set(batch)|{'S0816'}},'052项目核查')
    require(all(x['项目号'] in production for x in read('related-052.csv')) and len(read('related-052.csv'))==14,'052关联')
    require(catalog['S0816']['来源'] in (base/'leads.md').read_text() and read('review-144.csv')[1]['编号']=='S0816' and 'S0816' not in pending,'052前作已取')
    loc={(x['编号'],x['起行']):x for x in parts52}
    for x in read('pending-scope-052.csv'):
        require(x['选本指纹']==batch[x['编号']]['存本SHA256'],'052正文')
    for x in read('pending-parts-052.csv'):
        r=loc[x['编号'],x['选本起行']]
        require(r['SHA256']==x['分件SHA256'] and r['止行']==x['选本止行'],x['编号'])
    for x in read('release-052.csv'):
        k=x['编号']
        require(x['批前选本SHA256']==(e52[k]['基线SHA256'] if k=='2606' else batch[k]['存本SHA256']),k)
    released=by_id(read('release-additions-052.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'052公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目' and x['分章复验数']==batch[k]['分件数'] and x['附录复验数']==batch[k]['附录数'],k)
    batch=by_id(read('review-053.csv'))
    parts53=read('chapters-053.csv')
    aux53=read('annex-053.csv')
    require((len(batch),len(parts53),len(aux53))==(13,109,30),'053篇目')
    require(sum(r['分类']=='A' for r in batch.values())==8,'053开工')
    for k,x in batch.items():
        sub=[q for q in parts53 if q['编号']==k]
        more=[q for q in aux53 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e53=by_id(read('editions-053.csv'))
    require(len(e53)==12 and len(read('edits-053.csv'))==29,'053校记')
    for k,x in e53.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-053.csv')))==set(batch),'053制作核查')
    require(len(read('witnesses-053.csv'))==33,'053来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==163777,'053开工字数')


    queue=by_id(read('queue-053.csv'))
    require(set(queue)=={x['编号']for x in read('queue-052.csv')if x['052批末']=='待核'},'053期初')
    require(len(queue)==79 and Counter(x['053批末']for x in queue.values())=={'是':2,'待核':77},'053待核')
    require(sum(x['指定快照待核']=='是' and x['053批末']=='待核' for x in queue.values())==73,'053快照')
    require({k for k,x in queue.items()if x['053批末']=='是'}=={'2067','2660'},'053转入')

    require(Counter(x['分类']for x in batch.values())=={'A':8,'C':1,'D':4},'053分类')
    require(Counter(x['编号']for x in read('names-053.csv'))=={k:11 for k in batch},'053项目核查')
    require(read('pending-scope-053.csv')[0]['选本SHA256']==batch['2067']['存本SHA256'],'053整稿')
    require(len(read('pending-positions-053.csv'))==38 and len(read('pending-positions2660-053.csv'))==48,'053存稿行')
    require([x['分件SHA256']for x in read('pending-parts2660-053.csv')]==[x['SHA256']for x in parts53 if x['编号']=='2660'],'053四件')
    inherited={'2227':'020','2633':'014','2767':'014','2719':'025','S0373':'014','2257':'026'}
    supplements=[x for x in read('boundaries-053.csv')if x['类别']=='补篇']
    require(len(supplements)==13 and sum(int(x['非空白字符'])for x in supplements)==14846,'053补篇')
    for k,tag in inherited.items():
        earlier=[x for x in read('chapters-'+tag+'.csv')if x['编号']==k]
        newer=[x for x in parts53 if x['编号']==k]
        require([x['SHA256']for x in earlier]==[x['SHA256']for x in newer[:len(earlier)]],k)
        extra=newer[len(earlier):]
        if k=='2257':
            require(len(extra)==2 and sum(int(x['非空白字符'])for x in extra)==3916,k)
        else:
            require([x['SHA256']for x in extra]==[x['行段SHA256']for x in supplements if x['编号']==k],k)
    released=by_id(read('release-additions-053.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'053公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目' and x['分章复验数']==batch[k]['分件数'] and x['附录复验数']==batch[k]['附录数'],k)
    batch=by_id(read('review-054.csv'))
    parts54=read('chapters-054.csv')
    aux54=read('annex-054.csv')
    require((len(batch),len(parts54),len(aux54))==(13,166,58),'054篇目')
    require(sum(r['分类']=='A' for r in batch.values())==10,'054开工')
    for k,x in batch.items():
        sub=[q for q in parts54 if q['编号']==k]
        more=[q for q in aux54 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e54=by_id(read('editions-054.csv'))
    require(len(e54)==11 and len(read('edits-054.csv'))==9,'054校记')
    for k,x in e54.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-054.csv')))==set(batch),'054制作核查')
    require(len(read('witnesses-054.csv'))==25,'054来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==414659,'054开工字数')


    queue=by_id(read('queue-054.csv'))
    require(set(queue)=={x['编号']for x in read('queue-053.csv')if x['053批末']=='待核'},'054期初')
    require(len(queue)==77 and Counter(x['054批末']for x in queue.values())=={'是':2,'待核':75},'054待核')
    require(sum(x['指定快照待核']=='是' and x['054批末']=='待核' for x in queue.values())==71,'054快照')
    require({k for k,x in queue.items()if x['054批末']=='是'}=={'2878','2594'},'054转入')

    require(Counter(x['分类']for x in batch.values())=={'A':10,'H':1,'D':2},'054分类')
    require(Counter(x['编号']for x in read('names-054.csv'))=={k:11 for k in batch},'054项目核查')

    require(len(read('pending-positions2878-054.csv'))==29 and len(read('pending-positions-054.csv'))==254,'054逐段')
    for x in read('positions-054.csv'):
        require(queue[x['编号']]['底稿依据']==x['未决依据'] and queue[x['编号']]['054批末']=='待核',x['编号'])
    inherited={'2394':'026','S0003':'028','S0238':'018','S0254':'041','2884':'013','2936':'026','2825':'026','2385':'021'}
    supplements=[x for x in read('boundaries-054.csv')if x['类别']in ('补文','另篇','番外')]
    require(len(supplements)==18 and sum(int(x['非空白字符'])for x in supplements)==52542,'054附篇')
    for k,tag in inherited.items():
        earlier=[x for x in read('ready-parts-013.csv'if tag=='013'else 'chapters-'+tag+'.csv')if x['编号']==k]
        newer=[x for x in parts54 if x['编号']==k]
        require([x['SHA256']for x in earlier]+[x['整理SHA256']for x in supplements if x['编号']==k]==[x['SHA256']for x in newer],k)
    stories=[x['SHA256']for x in read('chapters-023.csv')if x['编号']=='2594']
    require(len(stories)==28 and stories[:26]+stories[27:]==[x['SHA256']for x in parts54 if x['编号']=='2594'],'054独立题')
    require(stories[26]==[x['SHA256']for x in aux54 if x['编号']=='2594'][-1],'054第29题单存')
    require(batch['S0825']['分类']=='H' and batch['S0825']['非空白字符']=='1577' and batch['S0825']['分件数']=='15','054三版')
    released=by_id(read('release-additions-054.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'054公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目' and x['分章复验数']==batch[k]['分件数'] and x['附录复验数']==batch[k]['附录数'],k)
    batch=by_id(read('review-055.csv'))
    parts55=read('chapters-055.csv')
    aux55=read('annex-055.csv')
    require((len(batch),len(parts55),len(aux55))==(11,68,42),'055篇目')
    require(sum(r['分类']=='A' for r in batch.values())==10,'055开工')
    for k,x in batch.items():
        sub=[q for q in parts55 if q['编号']==k]
        more=[q for q in aux55 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e55=by_id(read('editions-055.csv'))
    require(len(e55)==11 and len(read('edits-055.csv'))==19,'055校记')
    for k,x in e55.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-055.csv')))==set(batch),'055制作核查')
    require(len(read('witnesses-055.csv'))==19,'055来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==77705,'055开工字数')


    queue=by_id(read('queue-055.csv'))
    require(set(queue)=={x['编号']for x in read('queue-054.csv')if x['054批末']=='待核'},'055期初')
    require(len(queue)==75 and Counter(x['055批末']for x in queue.values())=={'是':1,'待核':74},'055待核')
    require(sum(x['指定快照待核']=='是' and x['055批末']=='待核' for x in queue.values())==70,'055快照')
    require({k for k,x in queue.items()if x['055批末']=='是'}=={'S0654'},'055转入')

    require(Counter(x['分类']for x in batch.values())=={'A':10,'B':1},'055分类')
    require(Counter(x['编号']for x in read('names-055.csv'))=={k:11 for k in batch},'055项目核查')


    require(len(read('scope-positions-055.csv'))==435 and len(read('pending-checked-055.csv'))==288,'055逐段')
    for x in read('positions-055.csv'):
        require(queue[x['编号']]['底稿依据']==x['未决依据'] and queue[x['编号']]['055批末']=='待核',x['编号'])
    inherited={'2115':'026','2912':'027','2913':'017','2229':'023','2882':'025','2578':'034'}
    supplements=read('boundaries-055.csv')
    require(len(supplements)==12 and sum(int(x['非空白字符'])for x in supplements)==2844,'055附篇')
    for k,tag in inherited.items():
        earlier=[x['SHA256']for x in read('chapters-'+tag+'.csv')if x['编号']==k]
        bonus=[x['整理SHA256']for x in supplements if x['编号']==k]
        newer=[x for x in parts55 if x['编号']==k]
        require((bonus+earlier if k in ('2912','2913')else earlier+bonus)==[x['SHA256']for x in newer],k)
        for x in supplements:
            if x['编号']==k:
                require(any(x['分件署名'] in y['分件名'] and x['整理SHA256']==y['SHA256']for y in newer),k)
    stories=[x['SHA256']for x in read('chapters-016.csv')if x['编号']=='S0654']
    require(len(stories)==3 and stories[:2]==[x['SHA256']for x in parts55 if x['编号']=='S0654'],'055独立题')
    require(stories[-1]==[x['SHA256']for x in aux55 if x['编号']=='S0654'][-1],'055第三则单存')
    for x in read('scope-parts-055.csv'):
        y=[p for p in parts55 if p['编号']==x['编号']][int(x['序'])-1]
        require(x['非空白字']==y['非空白字符'] and x['选本起']==y['起行'],x['编号'])
    require(len(read('scope-parts-055.csv'))==28,'055分卷')
    released=by_id(read('release-additions-055.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'055公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目' and x['分章复验数']==batch[k]['分件数'] and x['附录复验数']==batch[k]['附录数'],k)
    batch=by_id(read('review-056.csv'))
    parts56=read('chapters-056.csv')
    aux56=read('annex-056.csv')
    require((len(batch),len(parts56),len(aux56))==(4,16,10),'056篇目')
    require(sum(r['分类']=='A' for r in batch.values())==3,'056开工')
    for k,x in batch.items():
        sub=[q for q in parts56 if q['编号']==k]
        more=[q for q in aux56 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e56=by_id(read('editions-056.csv'))
    require(len(e56)==3 and len(read('edits-056.csv'))==5,'056校记')
    for k,x in e56.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-056.csv')))==set(batch),'056制作核查')
    require(len(read('witnesses-056.csv'))==32,'056来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==26188,'056开工字数')


    queue=by_id(read('queue-056.csv'))
    require(set(queue)=={x['编号']for x in read('queue-055.csv')if x['055批末']=='待核'},'056期初')
    require(len(queue)==74 and Counter(x['056批末']for x in queue.values())=={'是':3,'待核':71},'056待核')
    require(sum(x['指定快照待核']=='是' and x['056批末']=='待核' for x in queue.values())==67,'056快照')
    require({k for k,x in queue.items()if x['056批末']=='是'}=={'2295','2434','2579'},'056转入')

    require(Counter(x['分类']for x in batch.values())=={'A':3,'D':1},'056分类')
    require(Counter(x['编号']for x in read('names-056.csv'))=={k:11 for k in batch},'056项目核查')



    require(len(read('pending-lines-056.csv'))==347 and len(read('pending-changes-056.csv'))==5,'056逐行')
    parts_pending56=read('pending-parts-056.csv')
    require(len(parts_pending56)==14 and Counter(x['编号'] for x in parts_pending56)=={'2295':2,'2434':6,'2579':6},'056叙事分件')
    for x in parts_pending56:
        k=x['编号']
        lo,hi=map(int,x['选稿行'].split('–'))
        q,=[r for r in parts56 if r['编号']==k and int(r['起行'])==lo]
        require(int(q['止行']) in (hi,hi+1) and x['选稿SHA256']==batch[k]['存本SHA256'] and x['字数']==q['非空白字符'],k)
        if k=='2434':require(q['分件名']==x['分件']+' · '+x['署名'],k)
        if k=='2295':
            require(any(t['编号']==k and t['SHA256']==x['分件SHA256'] and t['来源']==q['来源']for t in annex11),k)
    north56=read('north-056.csv')
    require(len(north56)==11 and len({x['原分层稿起止'] for x in north56})==11 and all(x['编号']=='2434' and '/16956.md#L' in x['出处'] for x in north56),'056北朝题录')
    ns=read('pending-notes-056.csv')
    require(sum(int(x['条数'])for x in ns)==50 and [x['注释SHA256'] for x in ns]==[x['SHA256']for x in aux56 if x['编号']=='2579'][1:],'056案注')
    require(Counter(x['编号']for x in read('remaining-056.csv'))=={'2295':1,'2434':3,'2579':4,'2558':1},'056未选范围')
    require(batch['2558']['分类']=='D' and batch['2558']['存本SHA256']==checks['2558']['原存本SHA256'],'056连载')
    released=by_id(read('release-additions-056.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'056公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目' and x['分章复验数']==batch[k]['分件数'] and x['附录复验数']==batch[k]['附录数'],k)
    batch=by_id(read('review-057.csv'))
    parts57=read('chapters-057.csv')
    aux57=read('annex-057.csv')
    require((len(batch),len(parts57),len(aux57))==(4,22,13),'057篇目')
    require(sum(r['分类']=='A' for r in batch.values())==3,'057开工')
    for k,x in batch.items():
        sub=[q for q in parts57 if q['编号']==k]
        more=[q for q in aux57 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==(e57[k]['整理SHA256'] if k=='S0783' else catalog[k]['存本SHA256']) and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e57=by_id(read('editions-057.csv'))
    require(len(e57)==2 and len(read('edits-057.csv'))==2,'057校记')
    for k,x in e57.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-057.csv')))==set(batch),'057制作核查')
    require(len(read('witnesses-057.csv'))==21,'057来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==26388,'057开工字数')


    queue=by_id(read('queue-057.csv'))
    require(set(queue)=={x['编号']for x in read('queue-056.csv')if x['056批末']=='待核'},'057期初')
    require(len(queue)==71 and Counter(x['057批末']for x in queue.values())=={'是':1,'待核':70},'057待核')
    require(sum(x['指定快照待核']=='是' and x['057批末']=='待核' for x in queue.values())==67,'057快照')
    require({k for k,x in queue.items()if x['057批末']=='是'}=={'S0783'},'057转入')

    require(Counter(x['分类']for x in batch.values())=={'A':3,'G':1},'057分类')
    require(Counter(x['编号']for x in read('names-057.csv'))=={k:11 for k in batch},'057项目核查')




    periods=read('pending-parts-057.csv')
    sel57=[q for q in parts57 if q['编号']=='S0783']
    early57=[x for x in read('chapters-024.csv') if x['编号']=='S0783'][20:]
    require(len(periods)==len(sel57)==len(early57)==14,'057十四期')
    for i,(r,p,q) in enumerate(zip(periods,sel57,early57),20):
        require(int(r['期'])==i and r['分件SHA256']==p['SHA256']==q['SHA256'],i)
        require(p['分件名']==r['分件']+' · '+r['署名'] and r['旧页定位']==p['来源'],i)
        require(int(p['起行'])==int(q['起行'])-2030 and int(p['止行'])==int(q['止行'])-2030,i)
    jokes=read('pending-items-057.csv')
    require(len(jokes)==len({r['逐则SHA256']for r in jokes})==244,'057逐则')
    require(Counter(x['期']for x in jokes)=={r['期']:int(r['编号则数'])+int(r['另附']) for r in periods},'057则数')
    require(len(read('pending-lines-057.csv'))==1018 and len(read('remaining-057.csv'))==5,'057逐行')
    for x in read('positions-057.csv'):
        require(queue[x['编号']]['底稿依据']==x['未决依据'] and queue[x['编号']]['057批末']=='待核',x['编号'])
    pic57,=read('image-057.csv')
    original57,=[q for q in read('annex-018.csv')if q['编号']=='S0768' and q['顺序']=='3']
    require(pic57['原件指纹']==original57['SHA256'] and pic57['字节']=='416400','057配图')
    require(len(read('release-057.csv'))==39 and len(read('external-057.csv'))==36 and sum(int(r['字数']) for r in read('parallel-n0082.csv'))==262,'057旁证')
    released=by_id(read('release-additions-057.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'057公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目' and x['分章复验数']==batch[k]['分件数'] and x['附录复验数']==batch[k]['附录数'],k)
    batch=by_id(read('review-058.csv'))
    parts58=read('chapters-058.csv')
    aux58=read('annex-058.csv')
    require((len(batch),len(parts58),len(aux58))==(5,44,8),'058篇目')
    require(sum(r['分类']=='A' for r in batch.values())==3,'058开工')
    for k,x in batch.items():
        sub=[q for q in parts58 if q['编号']==k]
        more=[q for q in aux58 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==(e66[k]['基线SHA256'] if k=='N0085' else catalog[k]['存本SHA256']) and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e58=by_id(read('editions-058.csv'))
    require(len(e58)==3 and len(read('edits-058.csv'))==16,'058校记')
    for k,x in e58.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-058.csv')))==set(batch),'058制作核查')
    require(len(read('witnesses-058.csv'))==31,'058来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==58431,'058开工字数')


    queue=by_id(read('queue-058.csv'))
    require(set(queue)=={x['编号']for x in read('queue-057.csv')if x['057批末']=='待核'},'058期初')
    require(len(queue)==70 and Counter(x['058批末']for x in queue.values())=={'是':1,'待核':69},'058待核')
    require(sum(x['指定快照待核']=='是' and x['058批末']=='待核' for x in queue.values())==66,'058快照')
    require({k for k,x in queue.items()if x['058批末']=='是'}=={'S0124'},'058转入')

    require(Counter(x['分类']for x in batch.values())=={'A':3,'B':2},'058分类')
    require(Counter(x['编号']for x in read('names-058.csv'))=={k:11 for k in batch},'058项目核查')





    require({k for k,x in batch.items()if x['可开始制作']=='待核'}=={'N0083','N0085'},'058新增待校')
    early=read('early-parts-058.csv')
    more58=[x for x in parts58 if x['编号']=='S0783']
    require(len(early)==20 and len(more58)==34,'058分期')
    for q,r in zip(early,more58):
        require(int(q['选起'])==int(r['起行']) and int(q['选止'])+1==int(r['止行']) and q['选本字数']==r['非空白字符'],q['期'])
    require([x['SHA256']for x in more58[20:]]==[x['SHA256']for x in sel57],'058承接十四期')
    require(Counter(x['判断'] for x in read('early-items-058.csv'))=={'选':200,'异文择一':32,'整则归一相同':2,'待核':1},'058逐则')
    require(len(read('early-editions-058.csv'))==34 and len(read('early-lines-058.csv'))==1004,'058异文')
    require([x['SHA256']for x in aux58]==[x['SHA256']for x in read('early-annex-058.csv')],'058附录')
    require([x['楼层']for x in read('forum-parts-058.csv')]==['1','2','6','20','21','27','35'],'058原楼')
    require(len(read('forum-lines-058.csv'))==152 and len(read('forum-changes-058.csv'))==14,'058七件')
    require(len(read('release-058.csv'))==21 and len(read('remaining-058.csv'))==4,'058凭据')
    for x in read('positions-058.csv'):
        require(queue[x['编号']]['底稿依据']==x['未决依据'] and queue[x['编号']]['058批末']=='待核',x['编号'])
    released=by_id(read('release-additions-058.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'058公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目' and x['分章复验数']==batch[k]['分件数'] and x['附录复验数']==batch[k]['附录数'],k)
    batch=by_id(read('review-059.csv'))
    parts59=read('chapters-059.csv')
    aux59=read('annex-059.csv')
    require((len(batch),len(parts59),len(aux59))==(5,14,5),'059篇目')
    require(sum(r['分类']=='A' for r in batch.values())==3,'059开工')
    for k,x in batch.items():
        sub=[q for q in parts59 if q['编号']==k]
        more=[q for q in aux59 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e59=by_id(read('editions-059.csv'))
    require(len(e59)==2 and len(read('edits-059.csv'))==8,'059校记')
    for k,x in e59.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-059.csv')))==set(batch),'059制作核查')
    require(len(read('witnesses-059.csv'))==39,'059来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==2040,'059开工字数')


    queue=by_id(read('queue-059.csv'))
    require(set(queue)=={x['编号']for x in read('queue-058.csv')if x['058批末']=='待核'}|{'N0083','N0085'},'059期初')
    require(len(queue)==71 and Counter(x['059批末']for x in queue.values())=={'是':2,'待核':69},'059待核')
    require(sum(x['指定快照待核']=='是' and x['059批末']=='待核' for x in queue.values())==65,'059快照')
    require({k for k,x in queue.items()if x['059批末']=='是'}=={'2638','N0083'},'059转入')

    require(Counter(x['分类']for x in batch.values())=={'A':3,'B':1,'D':1},'059分类')
    require(Counter(x['编号']for x in read('names-059.csv'))=={k:11 for k in batch},'059项目核查')






    require(set(batch)=={'2638','2649','N0083','N0086','S0261-02'},'059原号')
    require(batch['S0261-02']['可开始制作']=='待核' and batch['2649']['分类']=='D','059新号')
    for k,tag in [('2638','041'),('N0083','058')]:
        require(batch[k]['存本SHA256']==by_id(read('review-'+tag+'.csv'))[k]['存本SHA256'],k)
        require([x['SHA256']for x in parts59 if x['编号']==k]==[x['SHA256']for x in read('chapters-'+tag+'.csv') if x['编号']==k],k)
    times=read('timeline-059.csv')
    require([r['起']for r in times]==['10','56','104','120','186','216','98','34'],'059发帖顺序')
    require(len(read('versions-2649.csv'))==8 and len(read('forum-locations-059.csv'))==110,'059原稿')
    require(len(read('forum-compare-059.csv'))==7 and len(read('forum-passages-059.csv'))==252 and len(read('forum-scenes-059.csv'))==8,'059同文')
    require(len(read('lu-sources-059.csv'))==7 and len(read('lu-style-059.csv'))==11,'059同署')
    require(len(read('release-059.csv'))==25 and len(read('ledger-059.csv'))==46,'059授权')
    for x in read('positions-059.csv'):
        require(queue[x['编号']]['底稿依据']==x['未决依据'] and queue[x['编号']]['059批末']=='待核',x['编号'])
    released=by_id(read('release-additions-059.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'059公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目' and x['分章复验数']==batch[k]['分件数'] and x['附录复验数']==batch[k]['附录数'],k)
    batch=by_id(read('review-060.csv'))
    parts60=read('chapters-060.csv')
    aux60=read('annex-060.csv')
    require((len(batch),len(parts60),len(aux60))==(6,6,2),'060篇目')
    require(sum(r['分类']=='A' for r in batch.values())==5,'060开工')
    for k,x in batch.items():
        sub=[q for q in parts60 if q['编号']==k]
        more=[q for q in aux60 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e60=by_id(read('editions-060.csv'))
    require(len(e60)==3 and len(read('edits-060.csv'))==18,'060校记')
    for k,x in e60.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-060.csv')))==set(batch),'060制作核查')
    require(len(read('witnesses-060.csv'))==13,'060来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==13862,'060开工字数')


    queue=by_id(read('queue-060.csv'))
    require(set(queue)=={x['编号']for x in read('queue-059.csv')if x['059批末']=='待核'}|{'S0261-02'},'060期初')
    require(len(queue)==70 and Counter(x['060批末']for x in queue.values())=={'是':2,'待核':68},'060待核')
    require(sum(x['指定快照待核']=='是' and x['060批末']=='待核' for x in queue.values())==64,'060快照')
    require({k for k,x in queue.items()if x['060批末']=='是'}=={'S0152','S0261-02'},'060转入')

    require(Counter(x['分类']for x in batch.values())=={'A':5,'B':1},'060分类')
    require(Counter(x['编号']for x in read('names-060.csv'))=={k:11 for k in batch},'060项目核查')







    require(set(batch)=={'S0261-02','S0152','N0087','N0088','N0089','N0090'},'060原号')
    require(batch['N0087']['可开始制作']=='待核','060待核新号')
    require(batch['S0261-02']['存本SHA256']==by_id(read('review-059.csv'))['S0261-02']['存本SHA256'],'060番外')
    require(aux60==[x for x in read('annex-059.csv') if x['编号']=='S0261-02'],'060番外附录')
    require(len(read('forum-positions-060.csv'))==24 and len(read('release-060.csv'))==26,'060来源复验')
    require(len(read('witnesses-2178-060.csv'))==6 and len(read('parts-2178-060.csv'))==95,'060原序')
    require([x['原行']for x in read('edits-060.csv') if x['编号']=='S0152']==['35','47','53'],'060问答')
    for x in read('positions-060.csv'):
        require(queue[x['编号']]['底稿依据']==x['未决依据'] and queue[x['编号']]['060批末']=='待核',x['编号'])
    released=by_id(read('release-additions-060.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'060公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目' and x['分章复验数']==batch[k]['分件数'] and x['附录复验数']==batch[k]['附录数'],k)
    batch=by_id(read('review-061.csv'))
    parts61=read('chapters-061.csv')
    aux61=read('annex-061.csv')
    require((len(batch),len(parts61),len(aux61))==(6,15,6),'061篇目')
    require(sum(r['分类']=='A' for r in batch.values())==4,'061开工')
    for k,x in batch.items():
        sub=[q for q in parts61 if q['编号']==k]
        more=[q for q in aux61 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==(e62[k]['基线SHA256'] if k=='N0093' else catalog[k]['存本SHA256']) and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e61=by_id(read('editions-061.csv'))
    require(len(e61)==2 and len(read('edits-061.csv'))==6,'061校记')
    for k,x in e61.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-061.csv')))==set(batch),'061制作核查')
    require(len(read('witnesses-061.csv'))==35,'061来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==4998,'061开工字数')


    queue=by_id(read('queue-061.csv'))
    require(set(queue)=={x['编号']for x in read('queue-060.csv')if x['060批末']=='待核'}|{'N0087'},'061期初')
    require(len(queue)==69 and Counter(x['061批末']for x in queue.values())=={'是':2,'待核':67},'061待核')
    require(sum(x['指定快照待核']=='是' and x['061批末']=='待核' for x in queue.values())==63,'061快照')
    require({k for k,x in queue.items()if x['061批末']=='是'}=={'N0087','S0758'},'061转入')

    require(Counter(x['分类']for x in batch.values())=={'A':4,'B':1,'D':1},'061分类')
    require(Counter(x['编号']for x in read('names-061.csv'))=={k:11 for k in batch},'061项目核查')








    require(set(batch)=={'S0758','N0087','N0091','N0092','N0093','2184'},'061原号')
    require(batch['N0093']['可开始制作']=='待核' and batch['2184']['分类']=='D','061未核准')
    require(batch['N0087']['存本SHA256']==by_id(read('review-060.csv'))['N0087']['存本SHA256'],'061夜访')
    require(batch['S0758']['存本SHA256']==by_id(read('stories-004.csv'))['S0758']['SHA256'],'061春节')
    for file,size in [('night-positions',22),('night-other',19),('night-versions',3),('release',35),('series-2184',9),('old-lines',33),('north-lines',12),('versions-2599',6),('citations',5),('festival',11)]:
        require(len(read(file+'-061.csv'))==size,file)
    require([x['原行'] for x in read('edits-061.csv') if x['编号']=='2184']==['55','57','59','71','103'],'061引号')
    for x in read('positions-061.csv'):
        require(queue[x['编号']]['底稿依据']==x['未决依据'] and queue[x['编号']]['061批末']=='待核',x['编号'])
    released=by_id(read('release-additions-061.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'061公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目' and x['分章复验数']==batch[k]['分件数'] and x['附录复验数']==batch[k]['附录数'],k)
    batch=by_id(read('review-062.csv'))
    parts62=read('chapters-062.csv')
    aux62=read('annex-062.csv')
    require((len(batch),len(parts62),len(aux62))==(2,13,3),'062篇目')
    require(sum(r['分类']=='A' for r in batch.values())==2,'062开工')
    for k,x in batch.items():
        sub=[q for q in parts62 if q['编号']==k]
        more=[q for q in aux62 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e62=by_id(read('editions-062.csv'))
    require(len(e62)==2 and len(read('edits-062.csv'))==3,'062校记')
    for k,x in e62.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-062.csv')))==set(batch),'062制作核查')
    require(len(read('witnesses-062.csv'))==11,'062来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==24744,'062开工字数')


    queue=by_id(read('queue-062.csv'))
    require(set(queue)=={x['编号']for x in read('queue-061.csv')if x['061批末']=='待核'}|{'N0093'},'062期初')
    require(len(queue)==68 and Counter(x['062批末']for x in queue.values())=={'是':1,'待核':67},'062待核')
    require(sum(x['指定快照待核']=='是' and x['062批末']=='待核' for x in queue.values())==63,'062快照')
    require({k for k,x in queue.items()if x['062批末']=='是'}=={'N0093'},'062转入')

    require(Counter(x['分类']for x in batch.values())=={'A':2},'062分类')
    require(Counter(x['编号']for x in read('names-062.csv'))=={k:11 for k in batch},'062项目核查')









    require(set(batch)=={'2542','N0093'},'062原号')
    for file,size in [('lines-93-062',15),('gaps-062',3),('release-062',26),('collation-2542',207)]:
        require(len(read(file+'.csv'))==size,file)
    require([x['原行'] for x in read('edits-062.csv')]==['71','161','1'],'062引号')
    require(set(by_id(read('positions-062.csv')))==set(by_id(read('gaps-062.csv')))=={'S0215','S0228','S0432'},'062三篇')
    for x in read('positions-062.csv'):
        require(queue[x['编号']]['底稿依据']==x['未决依据'] and queue[x['编号']]['062批末']=='待核',x['编号'])
    released=by_id(read('release-additions-062.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'062公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目' and x['分章复验数']==batch[k]['分件数'] and x['附录复验数']==batch[k]['附录数'],k)
    batch=by_id(read('review-063.csv'))
    parts63=read('chapters-063.csv')
    aux63=read('annex-063.csv')
    require((len(batch),len(parts63),len(aux63))==(3,21,3),'063篇目')
    require(sum(r['分类']=='A' for r in batch.values())==3,'063开工')
    for k,x in batch.items():
        sub=[q for q in parts63 if q['编号']==k]
        more=[q for q in aux63 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e63=by_id(read('editions-063.csv'))
    require(len(e63)==2 and len(read('edits-063.csv'))==2,'063校记')
    for k,x in e63.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-063.csv')))==set(batch),'063制作核查')
    require(len(read('witnesses-063.csv'))==16,'063来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==46508,'063开工字数')


    queue=by_id(read('queue-063.csv'))
    require(set(queue)=={x['编号']for x in read('queue-062.csv')if x['062批末']=='待核'},'063期初')
    require(len(queue)==67 and Counter(x['063批末']for x in queue.values())=={'是':1,'待核':66},'063待核')
    require(sum(x['指定快照待核']=='是' and x['063批末']=='待核' for x in queue.values())==62,'063快照')
    require({k for k,x in queue.items()if x['063批末']=='是'}=={'2226'},'063转入')

    require(Counter(x['分类']for x in batch.values())=={'A':3},'063分类')
    require(Counter(x['编号']for x in read('names-063.csv'))=={k:11 for k in batch},'063项目核查')
    require(set(batch)=={'2226','2785-01','2785-02'},'063编号')
    for name,n in [('lines-2226',6),('unresolved',25),('release',25),('pictures-2785',8),('aliases-2226',11),('project-2226',1)]:
        require(len(read(name+'-063.csv'))==n,name)
    require([x['原行'] for x in read('edits-063.csv')]==['239','309'],'063校订位置')
    remaining=by_id(read('positions-063.csv'))
    require(set(remaining)=={x['编号'] for x in read('unresolved-063.csv')} and len(remaining)==6,'063六篇')
    for k,x in remaining.items():
        require(queue[k]['底稿依据']==x['未决依据'] and queue[k]['063批末']=='待核',k)
    vol=read('volume-063.csv')
    continuation=read('serial-2226-063.csv')
    require([int(x['题号']) for x in vol]==list(range(1,58)),'063卷目')
    require([x['第一部选本起'] for x in vol[:14]]==[x['起行']for x in parts63 if x['编号']=='2226'],'063首部')
    require(sum(int(x['非空白字符'])for x in continuation)==135406 and len(continuation)==43,'063续稿')
    for x,y in zip(vol[14:],continuation):
        require(all(x[key]==y[key] for key in ['编号','题号','题名','总集起','总集止']) and x['总集分题行段SHA256含末换行']==y['SHA256'],y['题号'])
    require(by_id(read('hold-039.csv'))['2226']['存本SHA256']==e63['2226']['基线SHA256'],'063首部原件')
    released=by_id(read('release-additions-063.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'063公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目' and x['分章复验数']==batch[k]['分件数'] and x['附录复验数']==batch[k]['附录数'],k)
    batch=by_id(read('review-064.csv'))
    parts64=read('chapters-064.csv')
    aux64=read('annex-064.csv')
    require((len(batch),len(parts64),len(aux64))==(3,11,6),'064篇目')
    require(sum(r['分类']=='A' for r in batch.values())==3,'064开工')
    for k,x in batch.items():
        sub=[q for q in parts64 if q['编号']==k]
        more=[q for q in aux64 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e64=by_id(read('editions-064.csv'))
    require(len(e64)==1 and int(e64['2178-81']['基线字符'])-int(e64['2178-81']['整理字符'])==34,'064校记')
    for k,x in e64.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-064.csv')))==set(batch),'064制作核查')
    require(len(read('witnesses-064.csv'))==16,'064来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==31071,'064开工字数')


    queue=by_id(read('queue-064.csv'))
    require(set(queue)=={x['编号']for x in read('queue-063.csv')if x['063批末']=='待核'},'064期初')
    require(len(queue)==66 and all(x['064批末']=='待核' for x in queue.values()),'064待核')
    require(sum(x['指定快照待核']=='是' for x in queue.values())==62,'064快照')
    require(Counter(x['编号']for x in read('names-064.csv'))=={k:11 for k in batch},'064项目核查')
    require(set(batch)=={'S0035','2178-81','2178-95'},'064编号')
    for name,n in [('lines-2178',17),('parts-2178',5),('release',11),('aliases-2178',22),('project-2178',2),('matches',33),('sources',20)]:
        require(len(read(name+'-064.csv'))==n,name)
    remaining=by_id(read('positions-064.csv'))
    require(set(remaining)=={x['编号'] for x in read('sources-064.csv')}|{'2178'} and len(remaining)==5,'064五篇')
    for k,x in remaining.items():
        require(queue[k]['底稿依据']==x['未决依据'] and queue[k]['版本指纹']==x['版本指纹'],k)
    parent={x['原序位']:x for x in read('chapters-003.csv') if x['编号']=='2178'}
    for x in read('parts-2178-064.csv'):
        require(parent[x['原序']]['SHA256']==x['003分件SHA256'],x['原序'])
        require(x['题内署名']==batch[x['编号']]['署名'],x['原序'])
    require(batch['S0035']['存本SHA256']==checks['S0035']['原存本SHA256'],'064首卷')
    released=by_id(read('release-additions-064.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'064公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目' and x['分章复验数']==batch[k]['分件数'] and x['附录复验数']==batch[k]['附录数'],k)
    batch=by_id(read('review-065.csv'))
    parts65=read('chapters-065.csv')
    aux65=read('annex-065.csv')
    require((len(batch),len(parts65),len(aux65))==(8,26,6),'065篇目')
    require(sum(r['分类']=='A' for r in batch.values())==5,'065开工')
    for k,x in batch.items():
        sub=[q for q in parts65 if q['编号']==k]
        more=[q for q in aux65 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==(prior69 if k=='2257-02' else catalog[k]['存本SHA256']) and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e65=by_id(read('editions-065.csv'))
    require(len(e65)==7 and len(read('edits-065.csv'))==11,'065校记')
    for k,x in e65.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-065.csv')))==set(batch),'065制作核查')
    require(len(read('witnesses-065.csv'))==26,'065来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==24854,'065开工字数')


    queue=by_id(read('queue-065.csv'))
    require(set(queue)=={x['编号']for x in read('queue-064.csv')if x['064批末']=='待核'},'065期初')
    require(Counter(x['065批末'] for x in queue.values())=={'待核':64,'是':2},'065期初待核去向')
    require(sum(x['指定快照待核']=='是' and x['065批末']=='待核' for x in queue.values())==60,'065快照')
    require(Counter(x['编号']for x in read('names-065.csv'))=={k:11 for k in batch},'065项目核查')
    require(set(batch)==set(e65)|{'2764'} and batch['2764']['存本SHA256']==by_id(read('review-015.csv'))['2764']['存本SHA256'],'065编号')
    require({k for k,x in queue.items()if x['065批末']=='是'}=={'2565','2764'},'065复核')
    require(batch['2257-02']['可开始制作']=='待核' and batch['2625']['分类']=='H','065暂缓')
    for name,n in [('li-lines',288),('pending-lines',138),('pending-evidence',46),('pending-variants',5),('pending-projectvariant',2),('pending-source2764',3),('pending-allow2764',27),('pending-checks',3),('release',31)]:
        require(len(read(name+'-065.csv'))==n,name)
    require(len(read('attribution-N0094.csv'))==8,'回帖')
    released=by_id(read('release-additions-065.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'065公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目' and x['分章复验数']==batch[k]['分件数'] and x['附录复验数']==batch[k]['附录数'],k)
    batch=by_id(read('review-066.csv'))
    parts66=read('chapters-066.csv')
    aux66=read('annex-066.csv')
    require((len(batch),len(parts66),len(aux66))==(3,6,3),'066篇目')
    require(sum(r['分类']=='A' for r in batch.values())==2,'066开工')
    for k,x in batch.items():
        sub=[q for q in parts66 if q['编号']==k]
        more=[q for q in aux66 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e66=by_id(read('editions-066.csv'))
    require(len(e66)==2 and len(read('edits-066.csv'))==3,'066校记')
    for k,x in e66.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-066.csv')))==set(batch),'066制作核查')
    require(len(read('witnesses-066.csv'))==15,'066来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==987,'066开工字数')


    queue=by_id(read('queue-066.csv'))
    require(set(queue)=={x['编号']for x in read('queue-065.csv')if x['065批末']=='待核'}|{'2257-02'},'066期初')
    require(Counter(x['066批末'] for x in queue.values())=={'待核':64,'是':1},'066待核')
    require(sum(x['指定快照待核']=='是' and x['066批末']=='待核' for x in queue.values())==60,'066快照')
    require(Counter(x['编号']for x in read('names-066.csv'))=={k:11 for k in batch},'066项目核查')
    require(set(batch)=={'2775','N0085','N0095'} and queue['N0085']['066批末']=='是','066编号')
    require(batch['2775']['存本SHA256']==checks['2775']['原存本SHA256'],'日记')
    for name,n in [('diary',23),('pending-positions',6),('pending-review',27),('pending-names',178),('pending-overlap',80),('structure',17),('release',26)]:
        require(len(read(name+'-066.csv'))==n,name)
    summary=by_id(read('pending-summary-066.csv'))
    require(set(summary)==set(queue)==set(by_id(read('pending-keys-066.csv'))),'066待核范围')
    names=read('pending-aliases-066.csv')
    require(len(names)==715 and len({(r['编号'],r['项目存档'])for r in names})==715,'066排重')
    require(Counter(r['编号']for r in names)=={k:11 for k in queue},'066排重逐号')
    for k,x in summary.items():
        require(x['原指纹'][:12]==queue[k]['版本指纹'] if k!='N0085' else x['原指纹']==e66[k]['基线SHA256'],k)
        hits=[r for r in read('pending-overlap-066.csv')if r['编号']==k]
        require(len(hits)==int(x['异号命中']) and max([int(r['命中字数含交集去重'])for r in hits]+[0])==int(x['单件命中最多字']),k)
    for x in read('pending-review-066.csv'):
        k=x['编号']
        require(x['存本SHA256']==summary[k]['原指纹'] and x['历史实存件数']=='3523' and x['项目表数']=='11',k)
    require({x['编号']for x in read('pending-review-066.csv')if '待核'in x['制作核查建议']}=={'S0261'},'066已制范围')
    released=by_id(read('release-additions-066.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'066公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目' and x['分章复验数']==batch[k]['分件数'] and x['附录复验数']==batch[k]['附录数'],k)
    batch=by_id(read('review-067.csv'))
    parts67=read('chapters-067.csv')
    aux67=read('annex-067.csv')
    require((len(batch),len(parts67),len(aux67))==(3,4,1),'067篇目')
    require(sum(r['分类']=='A' for r in batch.values())==3,'067开工')
    for k,x in batch.items():
        sub=[q for q in parts67 if q['编号']==k]
        more=[q for q in aux67 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e67=by_id(read('editions-067.csv'))
    require(len(e67)==2 and len(read('edits-067.csv'))==4,'067校记')
    for k,x in e67.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-067.csv')))==set(batch),'067制作核查')
    require(len(read('witnesses-067.csv'))==14,'067来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==4011,'067开工字数')


    queue=by_id(read('queue-067.csv'))
    require(set(queue)=={x['编号']for x in read('queue-066.csv')if x['066批末']=='待核'},'067期初')
    require(len(queue)==64 and all(x['067批末']=='待核' for x in queue.values()),'067待核')
    require(sum(x['指定快照待核']=='是' for x in queue.values())==60,'067快照')
    require(Counter(x['编号']for x in read('names-067.csv'))=={k:11 for k in batch},'067项目核查')
    require(set(batch)=={'2153-01','N0096','N0097'},'067编号')
    require(batch['2153-01']['存本SHA256']==checks['2153-01']['原存本SHA256'],'番外')
    old=[r for r in read('chapters-011.csv') if r['编号']=='2153' and r['顺序'] in ('18','20')]
    sub=[r for r in parts67 if r['编号']=='2153-01']
    require([x['题名']for x in old]==[x['分件名']for x in sub] and [x['整理字符']for x in old]==[x['非空白字符']for x in sub],'番外题序')
    for name,n in [('side',20),('spy',151),('era',7),('twosources',15),('interview',12),('missing-keys',10),('missing-names',57),('missing-overlap',9),('release',40)]:
        require(len(read(name+'-067.csv'))==n,name)
    summary=by_id(read('missing-summary-067.csv'))
    require(set(summary)==set(by_id(read('missing-keys-067.csv'))),'067缺章范围')
    require(len({(x['编号'],x['项目存档'])for x in read('missing-aliases-067.csv')})==110,'067逐表')
    require(Counter(x['编号']for x in read('missing-aliases-067.csv'))=={k:11 for k in summary},'067逐号')
    for k,x in summary.items():
        hits=[r for r in read('missing-overlap-067.csv')if r['编号']==k]
        require(len(hits)==int(x['异号命中']) and max([int(r['命中字数含交集去重'])for r in hits]+[0])==int(x['单件命中最多字']),k)
    spy=read('spy-067.csv')
    require([x['旧行SHA256']for x in spy if x['旧题号']=='28'][1:]==[x['旧行SHA256']for x in spy if x['旧题号']=='29'][1:],'谍影重重')
    require(len({(x['北朝帖'],x['北朝原行'])for x in read('twosources-067.csv')})==13,'纪年旁证')
    require(max(int(x['连续字数'])for x in read('interview-067.csv'))==22,'两篇戏仿')
    released=by_id(read('release-additions-067.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'067公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目' and x['分章复验数']==batch[k]['分件数'] and x['附录复验数']==batch[k]['附录数'],k)
    batch=by_id(read('review-068.csv'))
    parts68=read('chapters-068.csv')
    aux68=read('annex-068.csv')
    require((len(batch),len(parts68),len(aux68))==(5,18,2),'068篇目')
    require(sum(r['分类']=='A' for r in batch.values())==5,'068开工')
    for k,x in batch.items():
        sub=[q for q in parts68 if q['编号']==k]
        more=[q for q in aux68 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e68=by_id(read('editions-068.csv'))
    require(len(e68)==3 and len(read('edits-068.csv'))==2,'068校记')
    for k,x in e68.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-068.csv')))==set(batch),'068制作核查')
    require(len(read('witnesses-068.csv'))==24,'068来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==90155,'068开工字数')


    queue=by_id(read('queue-068.csv'))
    require(set(queue)=={x['编号']for x in read('queue-067.csv')if x['067批末']=='待核'},'068期初')
    require(len(queue)==64 and {k for k,x in queue.items() if x['068批末']!='待核'}=={'2379','N0017'},'068待核')
    require(sum(x['指定快照待核']=='是' and x['068批末']=='待核' for x in queue.values())==58,'068快照')
    require(Counter(x['编号']for x in read('names-068.csv'))=={k:11 for k in batch},'068项目核查')
    require(set(batch)=={'2122-01','2122-02','2122-04','N0017','2379'},'068编号')
    for k in ('2379','N0017'):
        require(queue[k]['068批末']=='是' and queue[k]['版本指纹']==batch[k]['存本SHA256'][:12],k)
    for name,n in [('release',42),('paragraphs',704),('document',20),('reply',12),('context',14),('pauses',23),('images',2),('ending',23),('three',42)]:
        require(len(read(name+'-068.csv'))==n,name)
    for name,n in [('paragraphs',704),('reply',12),('three',42)]:
        require([int(x['存本行'])for x in read(name+'-068.csv')]==list(range(1,n*2,2)),name)
    require([x['SHA256'] for x in parts68 if x['编号']=='N0017']==[batch['N0017']['存本SHA256']],'068单篇')
    old=[x['SHA256'] for x in read('chapters-029.csv') if x['编号']=='2379']
    now=[x['SHA256'] for x in parts68 if x['编号']=='2379']
    require([i for i,(x,y) in enumerate(zip(old,now),1) if x!=y]==[6],'068广府校字')
    require({x['编号'] for x in read('images-068.csv')}=={'2122-02','2776'},'068原图')
    released=by_id(read('release-additions-068.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'068公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目' and x['分章复验数']==batch[k]['分件数'] and x['附录复验数']==batch[k]['附录数'],k)
    batch=by_id(read('review-069.csv'))
    parts69=read('chapters-069.csv')
    aux69=read('annex-069.csv')
    require((len(batch),len(parts69),len(aux69))==(3,16,3),'069篇目')
    require(sum(r['分类']=='A' for r in batch.values())==2,'069开工')
    for k,x in batch.items():
        sub=[q for q in parts69 if q['编号']==k]
        more=[q for q in aux69 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==(e92[k]['基线SHA256'] if k=='2275' else catalog[k]['存本SHA256']) and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e69=by_id(read('editions-069.csv'))
    require(len(e69)==3 and len(read('edits-069.csv'))==11,'069校记')
    for k,x in e69.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-069.csv')))==set(batch),'069制作核查')
    require(len(read('witnesses-069.csv'))==20,'069来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==4548,'069开工字数')


    queue=by_id(read('queue-069.csv'))
    require(set(queue)=={x['编号']for x in read('queue-068.csv')if x['068批末']=='待核'}|{'2275'},'069承接')
    require(len(queue)==63 and {k for k,x in queue.items() if x['069批末']!='待核'}=={'2257-02'},'069待核')
    require(sum(x['指定快照待核']=='是' and x['069批末']=='待核' for x in queue.values())==58,'069快照')
    require(Counter(x['编号']for x in read('names-069.csv'))=={k:11 for k in batch},'069项目核查')
    require(set(batch)==set(e69) and batch['2275']['分类']=='B','069编号')
    for k in ('2257-02','2275'):
        require(queue[k]['069批末']==batch[k]['可开始制作'] and queue[k]['版本指纹']==batch[k]['存本SHA256'][:12],k)
    for name,n in [('release',27),('consul',24),('play',51),('trial',6),('court',136),('hearing',25),('report',17),('legacy',3)]:
        require(len(read(name+'-069.csv'))==n,name)
    pp=read('play-069.csv')
    require([(int(x['选本行']),int(x['北朝行']),int(x['镜像行']))for x in pp]==[(j,j+75,j+71)for j in range(1,102,2)],'069台词')
    edge=41
    for i,x in enumerate(read('consul-069.csv')):
        require(int(x['北朝起字'])==edge+1 and int(x['现行'])==2*i+1 and int(x['旧行'])==2*i+3,'069领事分段')
        edge=int(x['北朝止字'])
    require(edge==3340 and [int(x['存本起行'])for x in read('trial-069.csv')]==[1,45,85,121,215,265],'069段界')
    released=by_id(read('release-additions-069.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'069公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目' and x['分章复验数']==batch[k]['分件数'] and x['附录复验数']==batch[k]['附录数'],k)
    posts=read('posts-069.csv')
    require([x['原PID']for x in posts]==['10129607', '10129610', '10129641', '11392410', '11392480', '11516735', '11520979', '11543425', '594701', '9258889', '11342350'],'069原发')
    loc=read('positions-069.csv')
    require(len(loc)==17 and all(re.fullmatch('[a-f0-9]{64}',x['SHA256']) for x in loc),'069原字段')
    require(len({x['编号']for x in loc if x['编号'] in queue and queue[x['编号']]['本批处理']=='核原发字段'})==9,'069核原帖')
    batch=by_id(read('review-070.csv'))
    parts70=read('chapters-070.csv')
    aux70=read('annex-070.csv')
    require((len(batch),len(parts70),len(aux70))==(2,15,10),'070篇目')
    require(sum(r['分类']=='A' for r in batch.values())==2,'070开工')
    for k,x in batch.items():
        sub=[q for q in parts70 if q['编号']==k]
        more=[q for q in aux70 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e70=by_id(read('editions-070.csv'))
    require(len(e70)==2 and len(read('edits-070.csv'))==7,'070校记')
    for k,x in e70.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-070.csv')))==set(batch),'070制作核查')
    require(len(read('witnesses-070.csv'))==18,'070来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==28000,'070开工字数')


    queue=by_id(read('queue-070.csv'))
    require(set(queue)=={x['编号']for x in read('queue-069.csv')if x['069批末']=='待核'},'070承接')
    require(len(queue)==62 and all(x['070批末']=='待核'for x in queue.values()),'070待核')
    require(sum(x['指定快照待核']=='是' for x in queue.values())==58,'070快照')
    require(Counter(x['编号']for x in read('names-070.csv'))=={k:11 for k in batch},'070项目核查')
    require(set(batch)==set(e70),'070编号')
    require(len(read('release-070.csv'))==45,'070对照')
    shadow=read('empty-070.csv')
    require(len({x['帖号'] for x in shadow})==14 and all(x['发言数']=='0'for x in shadow),'070空帖')
    require([(x['编号'],x['顺序'],x['选起'])for x in read('ranges-070.csv')]==[(x['编号'],x['顺序'],x['起行'])for x in parts70],'070段界')
    released=by_id(read('release-additions-070.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'070公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目' and x['分章复验数']==batch[k]['分件数'] and x['附录复验数']==batch[k]['附录数'],k)
    sites=read('sites-070.csv')
    require(len(sites)==264 and len({x['编号']for x in sites})==50,'070疑点')
    require(sum(int(x['短匹配计数'])for x in sites)==206 and sum(int(x['短匹配计数'])==0 for x in sites)==234,'070短匹配')
    require(all(x['存本SHA256'][:12]==queue[x['编号']]['版本指纹'] for x in sites),'070待核指纹')
    require([int(x['北朝行'])for x in read('voyage-070.csv')][:8]==[1514,1898,1940,1954,1958,2116,2122,2148] and len(read('voyage-070.csv'))==9,'070船次')
    require(len(read('figcheck-070.csv'))==2,'070回图')
    batch=by_id(read('review-071.csv'))
    parts71=read('chapters-071.csv')
    aux71=read('annex-071.csv')
    require((len(batch),len(parts71),len(aux71))==(3,7,4),'071篇目')
    require(sum(r['分类']=='A' for r in batch.values())==2,'071开工')
    for k,x in batch.items():
        sub=[q for q in parts71 if q['编号']==k]
        more=[q for q in aux71 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e71=by_id(read('editions-071.csv'))
    require(len(e71)==3 and len(read('edits-071.csv'))==0,'071校记')
    for k,x in e71.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-071.csv')))==set(batch),'071制作核查')
    require(len(read('witnesses-071.csv'))==14,'071来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==2068,'071开工字数')


    queue=by_id(read('queue-071.csv'))
    require(set(queue)=={x['编号']for x in read('queue-070.csv')if x['070批末']=='待核'},'071承接')
    require(len(queue)==62 and all(x['071批末']=='待核'for x in queue.values()),'071待核')
    require(sum(x['指定快照待核']=='是' for x in queue.values())==58,'071快照')
    require(Counter(x['编号']for x in read('names-071.csv'))=={k:11 for k in batch},'071项目核查')
    require(set(batch)==set(e71),'071编号')
    require(len(read('release-071.csv'))==20,'071对照')
    require(batch['2570']['分类']=='D' and batch['2570']['非空白字符']=='904','071连载')
    require('S0826' not in pending and catalog['S0826']['来源'] in (base/'leads.md').read_text(),'071新线索')
    require(len(read('discovery-071.csv'))==5 and len(read('alias-071.csv'))==11,'071核题')
    require(len(read('forms-071.csv'))==25 and len(read('byline-071.csv'))==4,'071分件核对')
    require([(x['编号'],x['顺序'],x['选起'])for x in read('ranges-071.csv')]==[(x['编号'],x['顺序'],x['起行'])for x in parts71],'071段界')
    released=by_id(read('release-additions-071.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'071公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目' and x['分章复验数']==batch[k]['分件数'] and x['附录复验数']==batch[k]['附录数'],k)
    batch=by_id(read('review-072.csv'))
    parts72=read('chapters-072.csv')
    aux72=read('annex-072.csv')
    require((len(batch),len(parts72),len(aux72))==(2,6,0),'072篇目')
    require(sum(r['分类']=='A' for r in batch.values())==1,'072开工')
    for k,x in batch.items():
        sub=[q for q in parts72 if q['编号']==k]
        more=[q for q in aux72 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e72=by_id(read('editions-072.csv'))
    require(len(e72)==2 and len(read('edits-072.csv'))==0,'072校记')
    for k,x in e72.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-072.csv')))==set(batch),'072制作核查')
    require(len(read('witnesses-072.csv'))==17,'072来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==1306,'072开工字数')


    queue=by_id(read('queue-072.csv'))
    require(set(queue)=={x['编号']for x in read('queue-071.csv')if x['071批末']=='待核'}|{'2916'},'072承接')
    require(len(queue)==63 and all(x['072批末']=='待核'for x in queue.values()),'072待核')
    require(sum(x['指定快照待核']=='是' for x in queue.values())==58,'072快照')
    require(Counter(x['编号']for x in read('names-072.csv'))=={k:11 for k in batch},'072项目核查')
    require(set(batch)==set(e72),'072编号')
    require(len(read('release-072.csv'))==21,'072对照')
    require(batch['2916']['分类']=='B' and batch['2916']['非空白字符']=='1206','072补段')
    require(queue['2916']['版本指纹']==batch['2916']['存本SHA256'][:12],'072指纹')
    require(len(read('children-072.csv'))==14 and len(read('tables-072.csv'))==18,'072待核定位')
    require(len(read('blocks-072.csv'))==17,'072引文框')
    require([(x['编号'],x['顺序'],x['选起'])for x in read('ranges-072.csv')]==[(x['编号'],x['顺序'],x['起行'])for x in parts72],'072段界')
    released=by_id(read('release-additions-072.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'072公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目' and x['分章复验数']==batch[k]['分件数'] and x['附录复验数']==batch[k]['附录数'],k)
    batch=by_id(read('review-073.csv'))
    parts73=read('chapters-073.csv')
    aux73=read('annex-073.csv')
    require((len(batch),len(parts73),len(aux73))==(5,16,6),'073篇目')
    require(sum(r['分类']=='A' for r in batch.values())==3,'073开工')
    for k,x in batch.items():
        sub=[q for q in parts73 if q['编号']==k]
        more=[q for q in aux73 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e73=by_id(read('editions-073.csv'))
    require(len(e73)==5 and len(read('edits-073.csv'))==26,'073校记')
    for k,x in e73.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-073.csv')))==set(batch),'073制作核查')
    require(len(read('witnesses-073.csv'))==32,'073来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==6536,'073开工字数')


    queue=by_id(read('queue-073.csv'))
    require(set(queue)=={x['编号']for x in read('queue-072.csv')if x['072批末']=='待核'},'073承接')
    require(len(queue)==63 and all(x['073批末']=='待核'for x in queue.values()),'073待核')
    require(sum(x['指定快照待核']=='是' for x in queue.values())==58,'073快照')
    require(Counter(x['编号']for x in read('names-073.csv'))=={k:11 for k in batch},'073项目核查')
    require(set(batch)==set(e73),'073编号')
    require(len(read('release-073.csv'))==34,'073对照')
    require(len(read('air-073.csv'))==3 and len(read('air-lines-073.csv'))==65,'073天军')
    require(len(read('discovery-073.csv'))==5 and catalog['S0828']['分类']=='A','073题录')
    require(len(read('alias-073.csv'))==11 and catalog['S0828']['存本SHA256'],'073线索核查')
    require(len(read('rights-073.csv'))==11 and len(read('parts-073.csv'))==16,'073同署及借文')
    released=by_id(read('release-additions-073.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'073公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目' and x['分章复验数']==batch[k]['分件数'] and x['附录复验数']==batch[k]['附录数'],k)
    batch=by_id(read('review-074.csv'))
    parts74=read('chapters-074.csv')
    aux74=read('annex-074.csv')
    require((len(batch),len(parts74),len(aux74))==(4,10,4),'074篇目')
    require(sum(r['分类']=='A' for r in batch.values())==1,'074开工')
    for k,x in batch.items():
        sub=[q for q in parts74 if q['编号']==k]
        more=[q for q in aux74 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e74=by_id(read('editions-074.csv'))
    require(len(e74)==4 and len(read('edits-074.csv'))==1,'074校记')
    for k,x in e74.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-074.csv')))==set(batch),'074制作核查')
    require(len(read('witnesses-074.csv'))==27,'074来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==1650,'074开工字数')


    queue=by_id(read('queue-074.csv'))
    require(set(queue)=={x['编号']for x in read('queue-073.csv')if x['073批末']=='待核'},'074承接')
    require(len(queue)==63 and all(x['074批末']=='待核'for x in queue.values()),'074待核')
    require(sum(x['指定快照待核']=='是' for x in queue.values())==58,'074快照')
    require(Counter(x['编号']for x in read('names-074.csv'))=={k:11 for k in batch},'074项目核查')
    require(set(batch)==set(e74),'074编号')
    require(len(read('release-074.csv'))==46,'074对照')
    mem=read('memorial-074.csv')
    require(len(mem)==8 and len(read('memorial-lines-074.csv'))==94,'074奏折')
    require(len({x['归一SHA256']for x in mem[1:4]})==1 and mem[1]['归一字']=='1071','074二则')
    require(mem[0]['与2434第四件最长连续']=='60' and mem[0]['归一字']=='1357','074三司本')
    require(all(len(read(f+'-074.csv'))==7 for f in ('syntax','tails','edition')),'074原位复核')
    probes=read('windows-074.csv')
    require(len(probes)==209 and len({x['编号']for x in probes})==47,'074星号定位')
    require(all(x['选本SHA256'].startswith(queue[x['编号']]['版本指纹']) for x in probes),'074待核指纹')
    require({x['编号']for x in probes if x['间隔非空次数']!='0'}=={'2178'},'074候查')
    released=by_id(read('release-additions-074.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'074公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目' and x['分章复验数']==batch[k]['分件数'] and x['附录复验数']==batch[k]['附录数'],k)
    batch=by_id(read('review-075.csv'))
    parts75=read('chapters-075.csv')
    aux75=read('annex-075.csv')
    require((len(batch),len(parts75),len(aux75))==(3,24,2),'075篇目')
    require(sum(r['分类']=='A' for r in batch.values())==3,'075开工')
    for k,x in batch.items():
        sub=[q for q in parts75 if q['编号']==k]
        more=[q for q in aux75 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e75=by_id(read('editions-075.csv'))
    require(len(e75)==3 and len(read('edits-075.csv'))==9,'075校记')
    for k,x in e75.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-075.csv')))==set(batch),'075制作核查')
    require(len(read('witnesses-075.csv'))==20,'075来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==5787,'075开工字数')


    queue=by_id(read('queue-075.csv'))
    require(set(queue)=={x['编号']for x in read('queue-074.csv')if x['074批末']=='待核'},'075承接')
    require(len(queue)==63 and all(x['075批末']=='待核'for x in queue.values()),'075待核')
    require(sum(x['指定快照待核']=='是' for x in queue.values())==58,'075快照')
    require(Counter(x['编号']for x in read('names-075.csv'))=={k:11 for k in batch},'075项目核查')
    require(set(batch)==set(e75),'075编号')
    require(len(read('release-075.csv'))==17,'075对照')
    market=read('market-075.csv')
    require(len(market)==22 and len(read('market-lines-075.csv'))==54,'075市场')
    require([(r['顺序'],r['来源'])for r in market]==[(r['顺序'],r['来源'])for r in parts75 if r['编号']=='S0830'],'075市场分件')
    require(len(read('market-witnesses-075.csv'))==10 and max(int(x['与S0597最长连续'])for x in market)==12,'075对照通讯')
    readers=read('readers-075.csv')
    require(len(readers)==7 and sum(int(x['连续字数'])for x in readers)==467 and len({x['回帖PID']for x in readers})==4,'075同文')
    require(len(read('note-keys-075.csv'))==19 and len(read('cards-075.csv'))==5,'075注号')
    require(len(read('discovery-075.csv'))==3 and catalog['S0831']['分类']=='D' and catalog['S0831']['存本SHA256'],'075新线索')
    require(len(read('alias-075.csv'))==11,'075题录项目核查')
    released=by_id(read('release-additions-075.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'075公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目' and x['分章复验数']==batch[k]['分件数'] and x['附录复验数']==batch[k]['附录数'],k)
    batch=by_id(read('review-076.csv'))
    parts76=read('chapters-076.csv')
    aux76=read('annex-076.csv')
    require((len(batch),len(parts76),len(aux76))==(2,5,8),'076篇目')
    require(sum(r['分类']=='A' for r in batch.values())==2,'076开工')
    for k,x in batch.items():
        sub=[q for q in parts76 if q['编号']==k]
        more=[q for q in aux76 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e76=by_id(read('editions-076.csv'))
    require(len(e76)==2 and len(read('edits-076.csv'))==20,'076校记')
    for k,x in e76.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-076.csv')))==set(batch),'076制作核查')
    require(len(read('witnesses-076.csv'))==18,'076来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==2271,'076开工字数')


    queue=by_id(read('queue-076.csv'))
    require(set(queue)=={x['编号']for x in read('queue-075.csv')if x['075批末']=='待核'},'076承接')
    require(len(queue)==63 and all(x['076批末']=='待核'for x in queue.values()),'076待核')
    require(sum(x['指定快照待核']=='是' for x in queue.values())==58,'076快照')
    require(Counter(x['编号']for x in read('names-076.csv'))=={k:11 for k in batch},'076项目核查')
    require(set(batch)==set(e76),'076编号')
    require(len(read('release-076.csv'))==28,'076对照')
    mem=read('memorial-076.csv')
    require([int(x['去分行字符数']) for x in mem]==[239,236,52,457],'076四稿')
    require(len(read('canon-076.csv'))==9,'076正篇核字')
    require(len(read('transitions-076.csv'))==31 and len(read('scenes-076.csv'))==6 and len(read('forum-076.csv'))==18,'076待核定位')
    released=by_id(read('release-additions-076.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'076公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目' and x['分章复验数']==batch[k]['分件数'] and x['附录复验数']==batch[k]['附录数'],k)
    batch=by_id(read('review-077.csv'))
    parts77=read('chapters-077.csv')
    aux77=read('annex-077.csv')
    require((len(batch),len(parts77),len(aux77))==(2,13,4),'077篇目')
    require(sum(r['分类']=='A' for r in batch.values())==2,'077开工')
    for k,x in batch.items():
        sub=[q for q in parts77 if q['编号']==k]
        more=[q for q in aux77 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e77=by_id(read('editions-077.csv'))
    require(len(e77)==2 and len(read('edits-077.csv'))==26,'077校记')
    for k,x in e77.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-077.csv')))==set(batch),'077制作核查')
    require(len(read('witnesses-077.csv'))==18,'077来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==49764,'077开工字数')


    queue=by_id(read('queue-077.csv'))
    require(set(queue)=={x['编号']for x in read('queue-076.csv')if x['076批末']=='待核'},'077承接')
    require(len(queue)==63 and all(x['077批末']=='待核'for x in queue.values()),'077待核')
    require(sum(x['指定快照待核']=='是' for x in queue.values())==58,'077快照')
    require(Counter(x['编号']for x in read('names-077.csv'))=={k:11 for k in batch},'077项目核查')
    require(set(batch)==set(e77),'077编号')
    require(len(read('release-077.csv'))==59,'077对照')
    med=read('medical-077.csv')
    require(len(med)==19 and Counter(x['编号']for x in med)=={'S0418-01':8,'S0418':6,'S0418-14':5},'077临高医事')
    require(int(med[0]['旧稿起'])==1 and int(med[-1]['旧稿止'])==2553 and all(int(x['旧稿止'])+1==int(y['旧稿起'])for x,y in zip(med,med[1:])),'077行序')
    require([x['选本分章SHA256']for x in med]==[q['SHA256']for q in parts77[:8]+[q for q in read('chapters-025.csv')if q['编号']=='S0418']+parts77[8:]],'077原序')
    require(len(read('relay-077.csv'))==19 and len(read('f19-tables-077.csv'))==44 and len(read('figures-077.csv'))==5,'077核查')
    released=by_id(read('release-additions-077.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'077公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目' and x['分章复验数']==batch[k]['分件数'] and x['附录复验数']==batch[k]['附录数'],k)
    batch=by_id(read('review-078.csv'))
    parts78=read('chapters-078.csv')
    aux78=read('annex-078.csv')
    require((len(batch),len(parts78),len(aux78))==(4,12,6),'078篇目')
    require(sum(r['分类']=='A' for r in batch.values())==2,'078开工')
    for k,x in batch.items():
        sub=[q for q in parts78 if q['编号']==k]
        more=[q for q in aux78 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e78=by_id(read('editions-078.csv'))
    require(len(e78)==4 and len(read('edits-078.csv'))==28,'078校记')
    for k,x in e78.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-078.csv')))==set(batch),'078制作核查')
    require(len(read('witnesses-078.csv'))==21,'078来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==10708,'078开工字数')


    queue=by_id(read('queue-078.csv'))
    require(set(queue)=={x['编号']for x in read('queue-077.csv')if x['077批末']=='待核'},'078承接')
    require(len(queue)==63 and all(x['078批末']=='待核'for x in queue.values()),'078待核')
    require(sum(x['指定快照待核']=='是' for x in queue.values())==58,'078快照')
    require(Counter(x['编号']for x in read('names-078.csv'))=={k:11 for k in batch},'078项目核查')
    require(set(batch)==set(e78),'078编号')
    require({k:r['分类'] for k,r in batch.items()}=={'N0004-55':'A','S0639':'B','S0834':'A','S0835':'G'},'078分级')
    arc=read('jiangnan-078.csv')
    require([int(x['章次'])for x in arc]==list(range(55,60)),'078章序')
    require([int(x['发文头'])for x in arc]==[5278,5340,5378,5522,5554],'078楼序')
    require([(int(x['旧稿起'])-4862,int(x['旧稿止'])-4862)for x in arc]==[(int(x['起行']),int(x['止行']))for x in parts78 if x['编号']=='N0004-55'],'078章界')
    require([int(x['字位']) for x in read('forum-changes-078.csv')]==[86,90,158,163,225,230],'078第三回')
    require([int(x['原序']) for x in read('forum-index-078.csv')]==list(range(1,42)),'078目录')
    require(len(read('forum-endings-078.csv'))==17 and len(read('search-078.csv'))==8,'078查源')
    released=by_id(read('release-additions-078.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'078公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目' and x['分章复验数']==batch[k]['分件数'] and x['附录复验数']==batch[k]['附录数'],k)
    batch=by_id(read('review-079.csv'))
    parts79=read('chapters-079.csv')
    aux79=read('annex-079.csv')
    require((len(batch),len(parts79),len(aux79))==(7,85,37),'079篇目')
    require(sum(r['分类']=='A' for r in batch.values())==1,'079开工')
    for k,x in batch.items():
        sub=[q for q in parts79 if q['编号']==k]
        more=[q for q in aux79 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==(e80[k]['基线SHA256'] if k=='2460-25' else catalog[k]['存本SHA256']) and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e79=by_id(read('editions-079.csv'))
    require(len(e79)==7 and len(read('edits-079.csv'))==258,'079校记')
    for k,x in e79.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-079.csv')))==set(batch),'079制作核查')
    require(len(read('witnesses-079.csv'))==26,'079来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==1381,'079开工字数')


    queue=by_id(read('queue-079.csv'))
    require(set(queue)=={x['编号']for x in read('queue-078.csv')if x['078批末']=='待核'}|{'2460-25'},'079承接')
    require(len(queue)==64 and all(x['079批末']=='待核'for x in queue.values()),'079待核')
    require(sum(x['指定快照待核']=='是' for x in queue.values())==58,'079快照')
    require(Counter(x['编号']for x in read('names-079.csv'))=={k:11 for k in batch},'079项目核查')
    require(set(batch)==set(e79),'079编号')
    require(all(r['分类']=={'2634':'A','2405':'D'}.get(k,'B') for k,r in batch.items()),'079分级')
    arc=read('negotiations-079.csv')
    require([(int(x['旧页序']),int(x['北朝序'])) for x in arc]==[(i,i+1) for i in range(24,30)],'079章序')
    require([int(x['支线归一字数'])-int(x['旧页归一字数']) for x in arc]==[0,603,0,0,0,0],'079补段')
    require([len(read('punct-'+t+'-079.csv')) for t in ['books','parts','changes']]==[4,72,93],'079引号')
    for k,r in by_id(read('punct-books-079.csv')).items():
        require(r['原稿SHA256']==e79[k]['基线SHA256'] and r['校点SHA256']==e79[k]['整理SHA256'],k)
    released=by_id(read('release-additions-079.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'079公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目' and x['分章复验数']==batch[k]['分件数'] and x['附录复验数']==batch[k]['附录数'],k)
    batch=by_id(read('review-080.csv'))
    parts80=read('chapters-080.csv')
    aux80=read('annex-080.csv')
    require((len(batch),len(parts80),len(aux80))==(4,46,28),'080篇目')
    require(sum(r['分类']=='A' for r in batch.values())==1,'080开工')
    for k,x in batch.items():
        sub=[q for q in parts80 if q['编号']==k]
        more=[q for q in aux80 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==(e81[k]['基线SHA256'] if k=='S0358' else catalog[k]['存本SHA256']) and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e80=by_id(read('editions-080.csv'))
    require(len(e80)==4 and len(read('edits-080.csv'))==19,'080校记')
    for k,x in e80.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-080.csv')))==set(batch),'080制作核查')
    require(len(read('witnesses-080.csv'))==16,'080来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==1287,'080开工字数')


    queue=by_id(read('queue-080.csv'))
    require(set(queue)=={x['编号']for x in read('queue-079.csv')if x['079批末']=='待核'},'080承接')
    require(len(queue)==64 and all(x['080批末']=='待核'for x in queue.values()),'080待核')
    require(sum(x['指定快照待核']=='是' for x in queue.values())==58,'080快照')
    require(Counter(x['编号']for x in read('names-080.csv'))=={k:11 for k in batch},'080项目核查')
    require(set(batch)==set(e80),'080编号')
    require({k:r['分类']for k,r in batch.items()}=={'S0836':'A','2890':'D','2460-25':'B','S0358':'B'},'080分级')
    require([int(x['整理行']) for x in read('edition-080.csv')]==[155,405,527,555],'080两版')
    require([int(x['存稿行']) for x in read('changes-080.csv')]==[729,765,767,767,769,769,1021,1021],'080校点')
    require([x['SHA256'] for x in aux80 if x['编号']=='2460-25']==[x['SHA256']for x in read('annex-079.csv')if x['编号']=='2460-25'],'080附录')
    require(len(read('search-080.csv'))==9,'080检索')
    released=by_id(read('release-additions-080.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'080公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目' and x['分章复验数']==batch[k]['分件数'] and x['附录复验数']==batch[k]['附录数'],k)
    batch=by_id(read('review-081.csv'))
    parts81=read('chapters-081.csv')
    aux81=read('annex-081.csv')
    require((len(batch),len(parts81),len(aux81))==(6,46,20),'081篇目')
    require(sum(r['分类']=='A' for r in batch.values())==1,'081开工')
    for k,x in batch.items():
        sub=[q for q in parts81 if q['编号']==k]
        more=[q for q in aux81 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e81=by_id(read('editions-081.csv'))
    require(len(e81)==6 and len(read('edits-081.csv'))==103,'081校记')
    for k,x in e81.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-081.csv')))==set(batch),'081制作核查')
    require(len(read('witnesses-081.csv'))==12,'081来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==509,'081开工字数')


    queue=by_id(read('queue-081.csv'))
    require(set(queue)=={x['编号']for x in read('queue-080.csv')if x['080批末']=='待核'},'081承接')
    require(len(queue)==64 and all(x['081批末']=='待核'for x in queue.values()),'081待核')
    require(sum(x['指定快照待核']=='是' for x in queue.values())==58,'081快照')
    require(Counter(x['编号']for x in read('names-081.csv'))=={k:11 for k in batch},'081项目核查')
    require(set(batch)==set(e81),'081编号')
    require({k:r['分类']for k,r in batch.items()}=={'S0837':'A','S0838':'D','S0839':'G','S0840':'G','S0841':'G','S0358':'B'},'081分级')
    require([len(read(n+'-081.csv')) for n in ['parts','changes','spans','holds','replies','materials','search']]==[34,116,26,3,20,31,12],'081校订和出处')
    require([x['SHA256']for x in parts81 if x['编号']=='S0358']==[x['校后分件SHA256']for x in read('parts-081.csv')],'081分件')
    require([x['SHA256']for x in read('chapters-080.csv') if x['编号']=='S0358']==[x['080分件SHA256']for x in read('parts-081.csv')],'081分件基线')
    require(len({r['080整理行'] for r in read('changes-081.csv')})==57 and sum(len(r['续段重复开引行'].split('、'))for r in read('spans-081.csv') if r['续段重复开引行'])==43,'081引号')
    released=by_id(read('release-additions-081.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'081公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目' and x['分章复验数']==batch[k]['分件数'] and x['附录复验数']==batch[k]['附录数'],k)
    batch=by_id(read('review-082.csv'))
    parts82=read('chapters-082.csv')
    aux82=read('annex-082.csv')
    require((len(batch),len(parts82),len(aux82))==(3,27,9),'082篇目')
    require(sum(r['分类']=='A' for r in batch.values())==1,'082开工')
    for k,x in batch.items():
        sub=[q for q in parts82 if q['编号']==k]
        more=[q for q in aux82 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e82=by_id(read('editions-082.csv'))
    require(len(e82)==3 and len(read('edits-082.csv'))==154,'082校记')
    for k,x in e82.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-082.csv')))==set(batch),'082制作核查')
    require(len(read('witnesses-082.csv'))==5,'082来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==1361,'082开工字数')


    queue=by_id(read('queue-082.csv'))
    require(set(queue)=={x['编号']for x in read('queue-081.csv')if x['081批末']=='待核'},'082承接')
    require(len(queue)==64 and all(x['082批末']=='待核'for x in queue.values()),'082待核')
    require(sum(x['指定快照待核']=='是' for x in queue.values())==58,'082快照')
    require(Counter(x['编号']for x in read('names-082.csv'))=={k:11 for k in batch},'082项目核查')
    require(set(batch)==set(e82),'082编号')

    require({k:r['分类'] for k,r in batch.items()}=={'2460-30':'D','S0796':'A','S0768':'B'},'082分级')
    require([len(read(n+'-082.csv')) for n in ['sequence','marks','held','search','branches','early','2904','agui','agui-gap','s0768']]==[10,136,4,10,10,11,81,95,3,12],'082证据')
    require([(x['旧页题名'],x['整理首'],x['整理末']) for x in read('sequence-082.csv')]==[(x['分件名'],x['起行'],x['止行'])for x in parts82 if x['编号']=='2460-30'],'082分题')
    require([x for x in parts82 if x['编号']=='S0796']==[x for x in parts34 if x['编号']=='S0796'],'082原十六则')
    require([x for x in aux82 if x['编号']=='S0796']==[x for x in aux34 if x['编号']=='S0796'],'082原附评')
    require([x for x in aux82 if x['编号']=='S0768']==[x for x in aux18 if x['编号']=='S0768'],'082原注')
    require([int(x['分段后行'])for x in read('s0768-082.csv')if x['分段后行']]==list(range(1,22,2)),'082原段界')
    require({x['编号'] for x in queue.values() if x['本批处理']!='沿用旧记录'}=={x['编号']for x in read('early-082.csv')}|{'2846','2625'},'082实核待核项')
    released=by_id(read('release-additions-082.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'082公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目' and x['分章复验数']==batch[k]['分件数'] and x['附录复验数']==batch[k]['附录数'],k)
    batch=by_id(read('review-083.csv'))
    parts83=read('chapters-083.csv')
    aux83=read('annex-083.csv')
    require((len(batch),len(parts83),len(aux83))==(11,37,29),'083篇目')
    require(sum(r['分类']=='A' for r in batch.values())==1,'083开工')
    for k,x in batch.items():
        sub=[q for q in parts83 if q['编号']==k]
        more=[q for q in aux83 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e83=by_id(read('editions-083.csv'))
    require(len(e83)==11 and len(read('edits-083.csv'))==27,'083校记')
    for k,x in e83.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-083.csv')))==set(batch),'083制作核查')
    require(len(read('witnesses-083.csv'))==24,'083来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==680,'083开工字数')


    queue=by_id(read('queue-083.csv'))
    require(set(queue)=={x['编号']for x in read('queue-082.csv')if x['082批末']=='待核'},'083承接')
    require(len(queue)==64 and all(x['083批末']=='待核'for x in queue.values()),'083待核')
    require(sum(x['指定快照待核']=='是' for x in queue.values())==58,'083快照')
    require(Counter(x['编号']for x in read('names-083.csv'))=={k:11 for k in batch},'083项目核查')
    require(set(batch)==set(e83),'083编号')


    require({k:r['分类'] for k,r in batch.items()}=={'2369':'A','2507':'C','2511':'G','S0842':'G','S0843':'G',**dict.fromkeys('2208 2283 2325 2576 2756 2783'.split(),'D')},'083分级')
    require([len(read(n+'-083.csv')) for n in ['sequence','history','witness','search','joins','inventory','table','corrections','suez-edits','suez-english','suez-mask','suez-sources','stairs']]==[38,9,30,10,6,51,4,37,23,3,6,17,28],'083证据')
    for x in read('history-083.csv'):
        require(x['续校SHA256']==e83[x['编号']]['基线SHA256'],x['编号'])
    for k in ['2325','2756']:
        require([(x['原题'],x['续校起'],x['续校止']) for x in read('sequence-083.csv') if x['编号']==k and x['选本']=='主稿']==[(x['分件名'],x['起行'],x['止行'])for x in parts83 if x['编号']==k],k)
    require({x['编号'] for x in queue.values() if x['本批处理']!='沿用旧记录'}=={'S0215','S0228','S0224','2294'},'083实核待核项')
    require(catalog['S0844']['来源'].endswith('/3831879838') and catalog['S0844']['署名']=='三俗皇帝','083题录')
    released=by_id(read('release-additions-083.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'083公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目' and x['分章复验数']==batch[k]['分件数'] and x['附录复验数']==batch[k]['附录数'],k)
    batch=by_id(read('review-084.csv'))
    parts84=read('chapters-084.csv')
    aux84=read('annex-084.csv')
    require((len(batch),len(parts84),len(aux84))==(2,41,5),'084篇目')
    require(sum(r['分类']=='A' for r in batch.values())==0,'084开工')
    for k,x in batch.items():
        sub=[q for q in parts84 if q['编号']==k]
        more=[q for q in aux84 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1

    require({k:x['分类']for k,x in batch.items()}=={'2557':'C','2512':'D'},'084分级')
    require(sum(int(x['非空白字符'])for x in batch.values())==128298,'084字数')
    queue=by_id(read('queue-084.csv'))
    require(set(queue)=={x['编号']for x in read('queue-083.csv')if x['083批末']=='待核'},'084承接')
    require(len(queue)==64 and {k for k,r in queue.items()if r['084批末']!='待核'}==set(batch),'084去向')
    require(sum(r['指定快照待核']=='是'and r['084批末']=='待核' for r in queue.values())==56,'084快照')
    history=by_id(read('expansion-084.csv'))
    for k,x in batch.items():
        require(k in e84 and queue[k]['084批末']==x['可开始制作']=='否',k)
        require(queue[k]['版本指纹']==x['存本SHA256'][:12] and history[k]['全卷选本SHA256']==x['存本SHA256'],k)
        require(history[k]['原选段SHA256']==e84[k]['基线SHA256'] and history[k]['原字数']==e84[k]['基线字符'],k)
        require(e84[k]['整理字符']==x['非空白字符'],k)
        key='li' if k=='2512' else 'hai'
        require([r['含分隔SHA256'] for r in read(key+'-chapters-084.csv')]==[r['SHA256'] for r in parts84 if r['编号']==k],k)
        require(len(read(key+'-project-084.csv'))==11 and [x['对照卷']for x in read(key+'-matches-084.csv')]==[k],k)
    require([len(read(n+'-084.csv'))for n in ['hai-case','hai-marks','hai-leads','li-origins','li-evidence','li-images','search','witnesses']]==[39,27,9,77,16,4,5,6],'084证据')
    require(len(read('scope-084.csv'))==207 and len(read('points-084.csv'))==23,'084分篇证据')
    require({k for k,x in queue.items()if x['本批处理']=='逐行复核'}=={'2435','2395'},'084另核')
    require([(x['原稿行'],x['Wiki行'])for x in read('scope-084.csv')if x['编号']=='2435' and x['选本行']=='51']==[('113','152')],'084校正行位')
    batch=by_id(read('review-085.csv'))
    parts85=read('chapters-085.csv')
    aux85=read('annex-085.csv')
    require((len(batch),len(parts85),len(aux85))==(14,24,17),'085篇目')
    require(sum(r['分类']=='A' for r in batch.values())==1,'085开工')
    for k,x in batch.items():
        sub=[q for q in parts85 if q['编号']==k]
        more=[q for q in aux85 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e85=by_id(read('editions-085.csv'))
    require(len(e85)==14 and len(read('edits-085.csv'))==9,'085校记')
    for k,x in e85.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-085.csv')))==set(batch),'085制作核查')
    require(len(read('witnesses-085.csv'))==39,'085来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==3749,'085开工字数')


    queue=by_id(read('queue-085.csv'))
    require(set(queue)=={x['编号']for x in read('queue-084.csv')if x['084批末']=='待核'},'085承接')
    require(len(queue)==62 and all(x['085批末']=='待核'for x in queue.values()),'085待核')
    require(sum(x['指定快照待核']=='是' for x in queue.values())==56,'085快照')
    require(Counter(x['编号']for x in read('names-085.csv'))=={k:11 for k in batch},'085项目核查')
    require(set(batch)==set(e85),'085编号')



    require({k:r['分类'] for k,r in batch.items()}=={'2288':'A',**dict.fromkeys('S0845 S0846 S0847'.split(),'G'),**dict.fromkeys('2355 2539 2199 2428 2505 2538 2902 2166 2645 2380'.split(),'D')},'085分级')
    require([len(read(n+'-085.csv')) for n in ['history','ranges','stories','search','crossref','repeat','segments','notes','retained','variants2318','headings2575']]==[11,36,9,10,19,9,18,8,10,111,13],'085证据')
    for x in read('history-085.csv'):
        require(x['续校SHA256']==e85[x['编号']]['基线SHA256'],x['编号'])
    require({x['编号'] for x in queue.values() if x['本批处理']!='沿用旧记录'}=={'S0261','S0358','S0443','S0633','2318','2575'},'085实核待核项')
    orig85=[r for r in read('../collection-12-parts.csv') if r['编号']=='S0261' and r['分区']=='正文']
    seg85=read('segments-085.csv')
    require([(x['旧分件SHA256'],x['原PID'])for x in seg85]==[(x['分件 SHA-256'],x['发文号或旧稿定位'])for x in orig85],'S0261分件')
    require([x['件次'] for x in seg85 if x['旧分件SHA256']!=x['校后分件SHA256']]==['7'] and seg85[-1]['校后末行']=='2675','S0261重段')
    require(queue['S0261']['版本指纹']==rev85['选本SHA256'][:12],'重段选本')
    old85=[r for r in read('chapters-012.csv')if r['编号']=='S0633']
    old85[-1]['题名']='第四节 火器少女小圆'
    require(read('titles-085.csv')==old85,'S0633题签')
    released=by_id(read('release-additions-085.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'085公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目' and x['分章复验数']==batch[k]['分件数'] and x['附录复验数']==batch[k]['附录数'],k)
    batch=by_id(read('review-086.csv'))
    parts86=read('chapters-086.csv')
    aux86=read('annex-086.csv')
    require((len(batch),len(parts86),len(aux86))==(7,27,7),'086篇目')
    require(sum(r['分类']=='A' for r in batch.values())==3,'086开工')
    for k,x in batch.items():
        sub=[q for q in parts86 if q['编号']==k]
        more=[q for q in aux86 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e86=by_id(read('editions-086.csv'))
    require(len(e86)==7 and len(read('edits-086.csv'))==19,'086校记')
    for k,x in e86.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-086.csv')))==set(batch),'086制作核查')
    require(len(read('witnesses-086.csv'))==36,'086来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==2347,'086开工字数')


    queue=by_id(read('queue-086.csv'))
    require(set(queue)=={x['编号']for x in read('queue-085.csv')if x['085批末']=='待核'},'086承接')
    require(len(queue)==62 and Counter(x['086批末']for x in queue.values())=={'待核':59,'否':3},'086待核')
    require(sum(x['指定快照待核']=='是' for x in queue.values())==56,'086快照')
    require(Counter(x['编号']for x in read('names-086.csv'))=={k:11 for k in batch},'086项目核查')
    require(set(batch)==set(e86),'086编号')




    require({k:r['分类'] for k,r in batch.items()}=={**dict.fromkeys('S0848 S0849 S0850'.split(),'A'),**dict.fromkeys('2545 2554 2620 2628'.split(),'D')},'086分级')
    require([len(read(n+'-086.csv')) for n in ['history','ranges','replies','search','parallel-fengchuan','segments2795','points2795','retain2665','oldgit','counts','endpoints']]==[4,29,9,10,12,6,13,3,6,29,28],'086证据')
    for x in read('history-086.csv'):
        require(x['续校SHA256']==e86[x['编号']]['基线SHA256'],x['编号'])
    require({x['编号'] for x in queue.values() if x['本批处理']!='沿用旧记录'}==set('S0102 2795 2159 2665 S0600 S0601 S0738 2846 S0215 2218 S0228 S0432'.split()),'086实核待核项')
    seq86=read('segments2795-086.csv')
    require([x['028分件SHA256'] for x in seq86]==[x['SHA256'] for x in parts28 if x['编号']=='2795'],'旧六章')
    require([x['顺序'] for x in seq86 if x['028分件SHA256']!=x['校后分件SHA256']]==['4'] and sum(int(x['非空白字符']) for x in seq86)==76878,'校后六章')
    require(queue['2795']['版本指纹']==rev86[2]['拼合后文本SHA256'][:12],'2795校本')
    gaps86=by_id(read('omissions-086.csv'))
    require(set(gaps86)=={k for k,x in queue.items() if x['086批末']=='否'}=={'S0215','S0228','S0432'},'086待补')
    for k,x in gaps86.items():
        z=by_id(read('gaps-062.csv'))[k]
        require(x['未存行']==z['原楼未存行'] and x['发文号']==z['同文PID'] and x['分件SHA256']==z['分件SHA256'],k)
        require(queue[k]['分类']=='C' and queue[k]['版本指纹']==x['存本SHA256'][:12],k)
        fn,num=x['说明'].split('#L')
        require(hashlib.sha256((base/fn).read_text(encoding='utf-8-sig').splitlines()[int(num)-1].encode()).hexdigest()==x['说明行SHA256'],k)
    require(sum(int(x['新核不同Git对象']) for x in read('counts-086.csv'))==3776,'086旧档')
    released=by_id(read('release-additions-086.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'086公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目' and x['分章复验数']==batch[k]['分件数'] and x['附录复验数']==batch[k]['附录数'],k)
    batch=by_id(read('review-087.csv'))
    parts87=read('chapters-087.csv')
    aux87=read('annex-087.csv')
    require((len(batch),len(parts87),len(aux87))==(12,32,12),'087篇目')
    require(sum(r['分类']=='A' for r in batch.values())==3,'087开工')
    for k,x in batch.items():
        sub=[q for q in parts87 if q['编号']==k]
        more=[q for q in aux87 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e87=by_id(read('editions-087.csv'))
    require(len(e87)==12 and len(read('edits-087.csv'))==30,'087校记')
    for k,x in e87.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-087.csv')))==set(batch),'087制作核查')
    require(len(read('witnesses-087.csv'))==44,'087来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==892,'087开工字数')


    queue=by_id(read('queue-087.csv'))
    require(set(queue)=={x['编号']for x in read('queue-086.csv')if x['086批末']=='待核'},'087承接')
    require(len(queue)==59 and all(x['087批末']=='待核'for x in queue.values()),'087待核')
    require(sum(x['指定快照待核']=='是' for x in queue.values())==53,'087快照')
    require(Counter(x['编号']for x in read('names-087.csv'))=={k:11 for k in batch},'087项目核查')
    require(set(batch)==set(e87),'087编号')





    require({k:r['分类'] for k,r in batch.items()}=={**dict.fromkeys('S0851 S0852 S0853'.split(),'A'),**dict.fromkeys('2284 2321 2629 2720 2838 2500 2253 2636'.split(),'D'),'S0854':'G'},'087分级')
    require([len(read(n+'-087.csv')) for n in ['history','ranges','replies','search','plan','rights','rights-names','lushun','flanks358','witness358','method','trail358']]==[8,39,4,16,12,57,23,21,16,3,7,14],'087证据')
    for x in read('history-087.csv'):
        require(x['续校SHA256']==e87[x['编号']]['基线SHA256'],x['编号'])
    require({x['编号'] for x in queue.values() if x['本批处理']!='沿用旧记录'}=={'S0358','S0224','S0261'},'087实核待核项')
    require(Counter(x['编号'] for x in read('boundary-087.csv'))=={'S0358':4,'S0224':6,'S0261':8},'087略段')
    require(sum(x['官坛补收行SHA256']==x['北朝同行SHA256'] for x in read('flanks358-087.csv'))==12,'087同场')
    require([x['现题'] for x in read('plan-087.csv') if x['现题']]==[x['分件名']for x in parts87 if x['编号']=='2500'],'087五题')
    for x in read('replies-087.csv'):
        k=x['编号']
        require(x['原文SHA256']==e87[k]['基线SHA256'] and x['归一SHA256']==e87[k]['归一SHA256'] and x['署名']==batch[k]['署名'],k)
    require(len({x['编号'] for x in read('rights-087.csv')})==13,'087复查转载')
    require(sum(x['编号']=='2253' and x['归一命中并集']=='1083' and x['处理']=='正篇同文全留' for x in read('overlap-087.csv'))==1,'087同文')
    released=by_id(read('release-additions-087.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'087公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目' and x['分章复验数']==batch[k]['分件数'] and x['附录复验数']==batch[k]['附录数'],k)
    batch=by_id(read('review-088.csv'))
    parts88=read('chapters-088.csv')
    aux88=read('annex-088.csv')
    require((len(batch),len(parts88),len(aux88))==(10,50,20),'088篇目')
    require(sum(r['分类']=='A' for r in batch.values())==0,'088开工')
    for k,x in batch.items():
        sub=[q for q in parts88 if q['编号']==k]
        more=[q for q in aux88 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e88=by_id(read('editions-088.csv'))
    require(len(e88)==10 and len(read('edits-088.csv'))==19,'088校记')
    for k,x in e88.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-088.csv')))==set(batch),'088制作核查')
    require(len(read('witnesses-088.csv'))==80,'088来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==0,'088开工字数')


    queue=by_id(read('queue-088.csv'))
    require(set(queue)=={x['编号']for x in read('queue-087.csv')if x['087批末']=='待核'},'088承接')
    require(len(queue)==59 and all(x['088批末']=='待核'for x in queue.values()),'088待核')
    require(sum(x['指定快照待核']=='是' for x in queue.values())==53,'088快照')
    require(Counter(x['编号']for x in read('names-088.csv'))=={k:11 for k in batch},'088项目核查')
    require(set(batch)==set(e88),'088编号')






    require({k:r['分类'] for k,r in batch.items()}=={**dict.fromkeys('2712 2823 2805 2332 2490 2544 2885 S0683-01'.split(),'D'),'2804':'B','2324':'B'},'088分级')
    require([len(read(n+'-088.csv'))for n in ('history','ranges','search','rights','aliases','notices','pending-images2804','pending-parts2804','pending-passages2804','pending-sources2632','pending-receipts','pending-blocknotes')]==[7,60,24,12,16,31,27,2,14,12,44,18],'088证据')
    require({x['编号'] for x in queue.values() if x['本批处理']!='沿用旧记录'}==set('2804 2324 2795 2632 2144 2625 2654'.split()),'088实核待核项')
    for x in read('history-088.csv'):
        require(x['续校SHA256']==e88[x['编号']]['基线SHA256'],x['编号'])
    blood=read('blood-088.csv')
    require([int(r['次序'])for r in blood]==list(range(1,19)) and blood[-1]['原帖止']=='2778','088北朝十八段')
    require(blood[12]['归一字符']=='1439' and blood[12]['归一SHA256']==checks['S0683']['归一SHA256'],'088选段')
    require(len({(r['编号'],r['版本'])for r in read('witnesses-088.csv')})==80,'088对照件名')
    require(sum(x['编号']=='2332' and x['归一命中并集']=='5084' and x['处理']=='正篇同文全留' for x in read('overlap-088.csv'))==1,'088同文')
    require([r['来源'].split('#')[0] for r in parts88 if r['编号']=='2804']==[r['来源'].split('#')[0]for r in read('pending-parts2804-088.csv')],'088两季出处')
    require(len({x['编号'] for x in read('search-088.csv')if x['编号']in original})==14,'088旧线索')
    batch=by_id(read('review-089.csv'))
    parts89=read('chapters-089.csv')
    aux89=read('annex-089.csv')
    require((len(batch),len(parts89),len(aux89))==(3,13,4),'089篇目')
    require(sum(r['分类']=='A' for r in batch.values())==2,'089开工')
    for k,x in batch.items():
        sub=[q for q in parts89 if q['编号']==k]
        more=[q for q in aux89 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e89=by_id(read('editions-089.csv'))
    require(len(e89)==3 and len(read('edits-089.csv'))==20,'089校记')
    for k,x in e89.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-089.csv')))==set(batch),'089制作核查')
    require(len(read('witnesses-089.csv'))==16,'089来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==8903,'089开工字数')


    queue=by_id(read('queue-089.csv'))
    require(set(queue)=={x['编号']for x in read('queue-088.csv')if x['088批末']=='待核'},'089承接')
    require(len(queue)==59 and Counter(x['089批末']for x in queue.values())=={'待核':58,'是':1} and queue['2053']['089批末']=='是','089待核')
    require(sum(x['指定快照待核']=='是' for x in queue.values())==53,'089快照')
    require(Counter(x['编号']for x in read('names-089.csv'))=={k:11 for k in batch},'089项目核查')
    require(set(batch)==set(e89),'089编号')
    require({k:r['分类'] for k,r in batch.items()}=={'2053':'A','2579-07':'A','S0537-01':'D'},'089分级')
    require([len(read(n+'-089.csv'))for n in ('ranges','search','coverage','filo','canon2053','names2053','nav2053','selection2053','tables2053','overlap2053')]==[13,27,28,20,17,20,3,23,11,9],'089证据')
    require(len({x['编号'] for x in read('search-089.csv')if x['编号']in original})==17,'089旧线索')
    cites=read('cites-089.csv')
    require([int(r['原号'])for r in cites]==list(range(1,10))+list(range(9,15))+[16,16],'089引注')
    require([r['北朝751693行']for r in cites if r['原号'] in ('9','16')]==['2594','2598','2728','2748'],'089注号定位')
    released=by_id(read('release-additions-089.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'089公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目' and x['分章复验数']==batch[k]['分件数'] and x['附录复验数']==batch[k]['附录数'],k)
    batch=by_id(read('review-090.csv'))
    parts90=read('chapters-090.csv')
    aux90=read('annex-090.csv')
    require((len(batch),len(parts90),len(aux90))==(6,19,5),'090篇目')
    require(sum(r['分类']=='A' for r in batch.values())==1,'090开工')
    for k,x in batch.items():
        sub=[q for q in parts90 if q['编号']==k]
        more=[q for q in aux90 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e90=by_id(read('editions-090.csv'))
    require(len(e90)==6 and len(read('edits-090.csv'))==40,'090校记')
    for k,x in e90.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-090.csv')))==set(batch),'090制作核查')
    require(len(read('witnesses-090.csv'))==25,'090来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==5219,'090开工字数')


    queue=by_id(read('queue-090.csv'))
    require(set(queue)=={x['编号']for x in read('queue-089.csv')if x['089批末']=='待核'},'090承接')
    require(len(queue)==58 and all(x['090批末']=='待核' for x in queue.values()),'090待核')
    require(sum(x['指定快照待核']=='是' for x in queue.values())==52,'090快照')
    require({k for k,x in queue.items() if x['本批处理']!='沿用旧记录'}=={'2218','2370','S0416'},'090三项')
    require(Counter(x['编号']for x in read('names-090.csv'))=={k:11 for k in batch},'090项目核查')
    require(set(batch)==set(e90) and all(x['分类']==('A' if k=='2579-02' else 'D') for k,x in batch.items()),'090分级')
    require([len(read(n+'-090.csv'))for n in ('ranges','search','mapping','cases','history','pending-forms0416','pending-index0416','pending-texts','pending-variants','pending-project','pending-alias','pending-similar')]==[23,30,118,52,3,48,15,41,13,33,4,4],'090证据')
    require(len({x['编号'] for x in read('search-090.csv')if x['编号']in original})==25,'090旧线索')
    cites=read('cites-090.csv')
    require([int(r['原号'])for r in cites]==list(range(1,14))+[4]+list(range(14,30)),'090引注')
    require([(r['旧页行'],r['比对注号'])for r in cites if r['原号']=='4']==[('223','4'),('264','13')],'090两引')
    require([(r['对照分集'],r['最长同文'])for r in read('year-090.csv')]==[('48','78'),('49','23')],'090年款')
    released=by_id(read('release-additions-090.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'090公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目' and x['分章复验数']==batch[k]['分件数'] and x['附录复验数']==batch[k]['附录数'],k)
    batch=by_id(read('review-091.csv'))
    parts91=read('chapters-091.csv')
    aux91=read('annex-091.csv')
    require((len(batch),len(parts91),len(aux91))==(9,40,22),'091篇目')
    require(sum(r['分类']=='A' for r in batch.values())==1,'091开工')
    for k,x in batch.items():
        sub=[q for q in parts91 if q['编号']==k]
        more=[q for q in aux91 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e91=by_id(read('editions-091.csv'))
    require(len(e91)==9 and len(read('edits-091.csv'))==14,'091校记')
    for k,x in e91.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-091.csv')))==set(batch),'091制作核查')
    require(len(read('witnesses-091.csv'))==50,'091来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==2357,'091开工字数')


    queue=by_id(read('queue-091.csv'))
    require(set(queue)=={x['编号']for x in read('queue-090.csv')if x['090批末']=='待核'},'091承接')
    require(len(queue)==58 and Counter(x['091批末']for x in queue.values())=={'待核':57,'是':1} and queue['N0013']['091批末']=='是','091待核')
    require(sum(x['指定快照待核']=='是' for x in queue.values())==52,'091快照')
    require({k for k,x in queue.items() if x['本批处理']!='沿用旧记录'}=={'2275','2916','S0775','N0013'},'091四项')
    require(Counter(x['编号']for x in read('names-091.csv'))=={k:11 for k in batch},'091项目核查')
    require(set(batch)==set(e91) and all(x['分类']=={'N0013':'A','2619':'C'}.get(k,'D')for k,x in batch.items()),'091分级')
    require([len(read(n+'-091.csv'))for n in ('ranges','search','mapping','history','riders','echo','era-counts','era-compare','era-locations','alternatives0775','boundaries97','context97','phrases2275','variants97')]==[57,39,94,7,31,45,8,9,8,7,65,10,24,5],'091证据')
    require(len({x['编号'] for x in read('search-091.csv')if x['编号']in original})==25,'091旧线索')
    aligned=read('alignment-091.csv')
    require(len(aligned)==15 and len({(r['北朝帖'],r['北朝行'],r['去转义后起字'])for r in aligned})==14 and all(min(int(x['前同文']),int(x['后同文']))>=5 for x in aligned),'091对读')
    require(sum(x['编号']=='2254' and x['归一命中并集']=='212' and x['处理']=='正篇同文全留'for x in read('overlap-091.csv'))==1,'091同文')
    for r in read('history-091.csv'):
        require(r['续校SHA256']==e91[r['编号']]['基线SHA256'],r['编号'])
    released=by_id(read('release-additions-091.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'091公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目' and x['分章复验数']==batch[k]['分件数'] and x['附录复验数']==batch[k]['附录数'],k)
    batch=by_id(read('review-092.csv'))
    parts92=read('chapters-092.csv')
    aux92=read('annex-092.csv')
    require((len(batch),len(parts92),len(aux92))==(9,48,22),'092篇目')
    require(sum(r['分类']=='A' for r in batch.values())==1,'092开工')
    for k,x in batch.items():
        sub=[q for q in parts92 if q['编号']==k]
        more=[q for q in aux92 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e92=by_id(read('editions-092.csv'))
    require(len(e92)==9 and len(read('edits-092.csv'))==10,'092校记')
    for k,x in e92.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-092.csv')))==set(batch),'092制作核查')
    require(len(read('witnesses-092.csv'))==59,'092来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==2709,'092开工字数')


    queue=by_id(read('queue-092.csv'))
    require(set(queue)=={x['编号']for x in read('queue-091.csv')if x['091批末']=='待核'},'092承接')
    require(len(queue)==57 and Counter(x['092批末']for x in queue.values())=={'待核':56,'是':1} and queue['2275']['092批末']=='是','092待核')
    require(sum(x['指定快照待核']=='是'for x in queue.values())==51,'092快照')
    require({k for k,x in queue.items()if x['本批处理']!='沿用旧记录'}=={'2275','2640','2776','S0567'},'092待核四项')
    require(Counter(x['编号']for x in read('names-092.csv'))=={k:11 for k in batch},'092项目核查')
    require(set(batch)==set(e92) and all(x['分类']==('A'if k=='2275'else 'D')for k,x in batch.items()),'092分级')
    require([len(read(n+'-092.csv'))for n in ('ranges','search','mapping','history','scope','gaps')]==[59,26,126,8,20,32],'092证据')
    require(len({x['编号'] for x in read('search-092.csv')if x['编号']in original})==26,'092旧线索')
    require(sum(int(x['非空白字符'])for x in batch.values())==134687,'092字数')
    for r in read('history-092.csv'):
        require(r['续校SHA256']==e92[r['编号']]['基线SHA256'],r['编号'])
    released=by_id(read('release-additions-092.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'092公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目' and x['分章复验数']==batch[k]['分件数'] and x['附录复验数']==batch[k]['附录数'],k)
    batch=by_id(read('review-093.csv'))
    parts93=read('chapters-093.csv')
    aux93=read('annex-093.csv')
    require((len(batch),len(parts93),len(aux93))==(15,20,8),'093篇目')
    require(sum(r['分类']=='A' for r in batch.values())==3,'093开工')
    for k,x in batch.items():
        sub=[q for q in parts93 if q['编号']==k]
        more=[q for q in aux93 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e93=by_id(read('editions-093.csv'))
    require(len(e93)==15 and len(read('edits-093.csv'))==45,'093校记')
    for k,x in e93.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-093.csv')))==set(batch),'093制作核查')
    require(len(read('witnesses-093.csv'))==47,'093来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==3842,'093开工字数')


    queue=by_id(read('queue-093.csv'))
    require(set(queue)=={x['编号']for x in read('queue-092.csv')if x['092批末']=='待核'},'093承接')
    require(len(queue)==56 and all(x['093批末']=='待核' for x in queue.values()),'093待核')
    require(sum(x['指定快照待核']=='是'for x in queue.values())==51,'093快照')
    require({k for k,x in queue.items()if x['本批处理']!='沿用旧记录'}=={'S0261','S0224','2599','2818','2889','2460-25'},'093待核六项')
    require(Counter(x['编号']for x in read('names-093.csv'))=={k:11 for k in batch},'093项目核查')
    require(set(batch)==set(e93) and all(x['分类']=={'2112':'A','2143':'A','2465':'A','2540':'H','2282':'C'}.get(k,'D')for k,x in batch.items()),'093分级')
    require([len(read(n+'-093.csv'))for n in ('ranges','search','mapping','history','origin','names-origin','rights','rights-names','related','paths')]==[27,42,50,15,10,11,8,42,3,45],'093证据')
    require(len({x['编号'] for x in read('search-093.csv')if x['编号']in original})==25,'093旧线索')
    require(sum(int(x['非空白字符'])for x in batch.values())==12356,'093字数')
    require(catalog['2862']['存本SHA256']==checks['2862']['原存本SHA256']=='8edff7c09799c3d94411549b929affb1606abc15be0c65f24cae5d469593311e','风起逍遥现存指纹')
    require(sum(int(x['非空正文段'])for x in read('origin-093.csv'))==342,'风起逍遥分段')
    require({r['编号']:int(r['归一命中并集'])for r in read('overlap-093.csv')}=={'2143':146,'2282':450,'2410':380},'093同文')
    for r in read('history-093.csv'):
        require(r['续校SHA256']==e93[r['编号']]['基线SHA256'],r['编号'])
    released=by_id(read('release-additions-093.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'093公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目' and x['分章复验数']==batch[k]['分件数'] and x['附录复验数']==batch[k]['附录数'],k)
    batch=by_id(read('review-094.csv'))
    parts94=read('chapters-094.csv')
    aux94=read('annex-094.csv')
    require((len(batch),len(parts94),len(aux94))==(13,38,4),'094篇目')
    require(sum(r['分类']=='A' for r in batch.values())==5,'094开工')
    for k,x in batch.items():
        sub=[q for q in parts94 if q['编号']==k]
        more=[q for q in aux94 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e94=by_id(read('editions-094.csv'))
    require(len(e94)==12 and len(read('edits-094.csv'))==8,'094校记')
    for k,x in e94.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-094.csv')))==set(batch),'094制作核查')
    require(len(read('witnesses-094.csv'))==51,'094来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==34173,'094开工字数')


    queue=by_id(read('queue-094.csv'))
    require(set(queue)=={x['编号']for x in read('queue-093.csv')if x['093批末']=='待核'},'094承接')
    require(len(queue)==56 and Counter(x['094批末'] for x in queue.values())=={'待核':55,'是':1} and queue['2144']['094批末']=='是','094待核')
    require(sum(x['指定快照待核']=='是'for x in queue.values())==51,'094快照')
    require({k for k,x in queue.items()if x['本批处理']!='沿用旧记录'}=={'S0102','S0633','S0775','2144'},'094逐号')
    require(Counter(x['编号']for x in read('names-094.csv'))=={k:11 for k in batch},'094项目核查')
    require(set(batch)==set(e94)|{'2144'} and all(x['分类']==('A' if k in {'2144','2488','2700','2787','2678'} else 'D')for k,x in batch.items()),'094分级')
    require([len(read(n+'-094.csv'))for n in ('ranges','search','mapping','history','rights','rights-names','scope')]==[42,41,39,12,15,49,24],'094证据')
    require(len({x['编号'] for x in read('search-094.csv')if x['编号']in original})==29,'094旧线索')
    require(sum(int(x['非空白字符'])for x in batch.values())==66766,'094字数')
    require([x for x in parts94 if x['编号']=='2144']==[x for x in read('chapters-025.csv')if x['编号']=='2144'],'2144原四件')
    for r in read('history-094.csv'):
        require(r['续校SHA256']==e94[r['编号']]['基线SHA256'],r['编号'])
    released=by_id(read('release-additions-094.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'094公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目' and x['分章复验数']==batch[k]['分件数'] and x['附录复验数']==batch[k]['附录数'],k)
    batch=by_id(read('review-095.csv'))
    parts95=read('chapters-095.csv')
    aux95=read('annex-095.csv')
    require((len(batch),len(parts95),len(aux95))==(16,50,20),'095篇目')
    require(sum(r['分类']=='A' for r in batch.values())==7,'095开工')
    for k,x in batch.items():
        sub=[q for q in parts95 if q['编号']==k]
        more=[q for q in aux95 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e95=by_id(read('editions-095.csv'))
    require(len(e95)==15 and len(read('edits-095.csv'))==28,'095校记')
    for k,x in e95.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-095.csv')))==set(batch),'095制作核查')
    require(len(read('witnesses-095.csv'))==62,'095来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==60884,'095开工字数')


    queue=by_id(read('queue-095.csv'))
    require(set(queue)=={x['编号']for x in read('queue-094.csv')if x['094批末']=='待核'},'095承接')
    require(len(queue)==55 and Counter(x['095批末'] for x in queue.values())=={'待核':53,'是':2},'095待核')
    require(sum(x['指定快照待核']=='是'for x in queue.values())==50,'095快照')
    require({k for k,x in queue.items()if x['本批处理']!='沿用旧记录'}=={'2904','2205','2159','2370'},'095逐号')
    require({k for k,x in queue.items()if x['095批末']=='是'}=={'2205','2904'},'095转入')
    require(Counter(x['编号']for x in read('names-095.csv'))=={k:11 for k in batch},'095项目核查')
    require(set(batch)==set(e95)|{'2904'} and all(x['分类']==('A' if k in {'2050','2134','2207','2289','2596','2904','2205'} else 'H' if k in {'2168','2546','2588'} else 'D')for k,x in batch.items()),'095分级')
    require([len(read(n+'-095.csv'))for n in ('ranges','search','mapping','history','rights','rights-names','scope')]==[74,43,161,14,19,60,29],'095证据')
    require(len({x['编号'] for x in read('search-095.csv')if x['编号']in original})==21,'095旧线索')
    require(sum(int(x['非空白字符'])for x in batch.values())==173529,'095字数')
    require(batch['2904']['存本SHA256']==checks['2904']['原存本SHA256'] and batch['2205']['存本SHA256']=='941810fcb3fee3a6e114bc732d0c72e473472811a5d79a6642abf5cffa742aff','095两篇')
    loc=by_id(read('locations-095.csv'))
    require(set(loc)=={'2192','2177','2235','2487'} and loc['2192']['分类']=='C','095位置核查')
    for k,x in loc.items():
        require(x['原存本SHA256']==catalog[k]['存本SHA256']==checks[k]['原存本SHA256'],k)
        seq=[r for r in read('spans-095.csv') if r['编号']==k]
        require(sum(int(r['非空白字符'])for r in seq)==int(x['非空白字符']),k)
        start=1
        for j,q in enumerate(seq,1):
            require(int(q['起行'])==start and j==int(q['序号']) and re.fullmatch('[a-f0-9]{64}',q['SHA256']),k)
            start=int(q['止行'])+1
        require(start==int(x['原存行数'])+1,k)
    require(Counter(x['编号']for x in read('pointer-names-095.csv'))=={k:11 for k in loc},'095位置核查项目')
    for r in read('history-095.csv'):
        require(r['续校SHA256']==e95[r['编号']]['基线SHA256'],r['编号'])
    released=by_id(read('release-additions-095.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'095公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目' and x['分章复验数']==batch[k]['分件数'] and x['附录复验数']==batch[k]['附录数'],k)
    batch=by_id(read('review-096.csv'))
    parts96=read('chapters-096.csv')
    aux96=read('annex-096.csv')
    require((len(batch),len(parts96),len(aux96))==(16,35,7),'096篇目')
    require(sum(r['分类']=='A' for r in batch.values())==4,'096开工')
    for k,x in batch.items():
        sub=[q for q in parts96 if q['编号']==k]
        more=[q for q in aux96 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e96=by_id(read('editions-096.csv'))
    require(len(e96)==16 and len(read('edits-096.csv'))==37,'096校记')
    for k,x in e96.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-096.csv')))==set(batch),'096制作核查')
    require(len(read('witnesses-096.csv'))==17,'096来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==12693,'096开工字数')


    queue=by_id(read('queue-096.csv'))
    require(set(queue)=={x['编号']for x in read('queue-095.csv')if x['095批末']=='待核'},'096承接')
    require(len(queue)==53 and Counter(x['096批末'] for x in queue.values())=={'待核':53},'096待核')
    require(sum(x['指定快照待核']=='是'for x in queue.values())==48,'096快照')
    require({k for k,x in queue.items()if x['本批处理']!='沿用旧记录'}=={'S0600','S0635'},'096逐号')
    require(Counter(x['编号']for x in read('names-096.csv'))=={k:11 for k in batch},'096项目核查')
    require(set(batch)==set(e96) and all(x['分类']==('A' if k in {'2376','2443','2698','2731'} else 'H' if k in {'2301','2853'} else 'D')for k,x in batch.items()),'096分级')
    require([len(read(n+'-096.csv'))for n in ('ranges','search','mapping','history','rights','rights-names','scope')]==[43,41,129,16,16,63,36],'096证据')
    require(len({x['编号'] for x in read('search-096.csv')if x['编号']in original})==25,'096旧线索')
    require(sum(int(x['非空白字符'])for x in batch.values())==72698,'096字数')
    for r in read('history-096.csv'):
        require(r['续校SHA256']==e96[r['编号']]['基线SHA256'],r['编号'])
    released=by_id(read('release-additions-096.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'096公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目' and x['分章复验数']==batch[k]['分件数'] and x['附录复验数']==batch[k]['附录数'],k)
    earlier97=by_id(read('scope-097.csv'))
    extra97=by_id(read('release-additions-097.csv'))
    require(len(set(earlier97)|set(extra97))==44,'097仅公开书目')
    count97=sum(int(x['正文分件'])for x in earlier97.values())+sum(int(x['分章复验数'])for x in extra97.values())
    chars97=sum(int(x['非空白字符'])for x in earlier97.values())+sum(int(x['非空白字符'])for x in read('review-097.csv')if x['编号']in extra97)
    require((count97,chars97)==(119,212306) and f'共{count97}件、{chars97:,}字' in (base/'review-097.md').read_text(),'097书目分件与字符')
    batch=by_id(read('review-097.csv'))
    parts97=read('chapters-097.csv')
    aux97=read('annex-097.csv')
    require((len(batch),len(parts97),len(aux97))==(18,32,10),'097篇目')
    require(sum(r['分类']=='A' for r in batch.values())==4,'097开工')
    for k,x in batch.items():
        sub=[q for q in parts97 if q['编号']==k]
        more=[q for q in aux97 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e97=by_id(read('editions-097.csv'))
    require(len(e97)==18 and len(read('edits-097.csv'))==33,'097校记')
    for k,x in e97.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-097.csv')))==set(batch),'097制作核查')
    require(len(read('witnesses-097.csv'))==20,'097来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==8848,'097开工字数')


    queue=by_id(read('queue-097.csv'))
    require(set(queue)=={x['编号']for x in read('queue-096.csv')if x['096批末']=='待核'},'097承接')
    require(len(queue)==53 and Counter(x['097批末'] for x in queue.values())=={'待核':53},'097待核')
    require(sum(x['指定快照待核']=='是'for x in queue.values())==48,'097快照')
    require({k for k,x in queue.items()if x['本批处理']!='沿用旧记录'}=={'2381'},'097逐号')
    require(Counter(x['编号']for x in read('names-097.csv'))=={k:11 for k in batch},'097项目核查')
    require(set(batch)==set(e97) and all(x['分类']==('A' if k in {'2769','2128','2164','2281'} else 'H' if k in {'2251','2615'} else 'C' if k=='2669' else 'D')for k,x in batch.items()),'097分级')
    require([len(read(n+'-097.csv'))for n in ('ranges','search','mapping','history','rights','rights-names','scope')]==[42,35,71,18,19,68,40],'097证据')
    require(len({x['编号'] for x in read('search-097.csv')if x['编号']in original})==7,'097旧线索')
    require(sum(int(x['非空白字符'])for x in batch.values())==41274,'097字数')
    loc=by_id(read('locations-097.csv'))
    require(set(loc)=={'2133','2860'} and all(x['分类']=='D'for x in loc.values()),'097位置核查')
    for k,x in loc.items():
        require(x['原存本SHA256']==catalog[k]['存本SHA256']==checks[k]['原存本SHA256'],k)
        seq=[r for r in read('spans-097.csv') if r['编号']==k]
        require(sum(int(r['非空白字符'])for r in seq)==int(x['非空白字符']),k)
        start=1
        for j,q in enumerate(seq,1):
            require(int(q['起行'])==start and j==int(q['序号']) and re.fullmatch('[a-f0-9]{64}',q['SHA256']),k)
            start=int(q['止行'])+1
        require(start==int(x['原存行数'])+1,k)
    require(Counter(x['编号']for x in read('pointer-names-097.csv'))=={k:11 for k in loc},'097位置核查项目')
    require(Counter(x['编号'] for x in read('lineage-097.csv'))=={'2133':4,'2860':10},'097北朝发文')
    require(len({r['旧页SHA256']for r in read('rights-097.csv')if r['编号']=='2778'})==2,'097两篇原页')
    for r in read('history-097.csv'):
        require(r['续校SHA256']==e97[r['编号']]['基线SHA256'],r['编号'])
    released=by_id(read('release-additions-097.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'097公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目' and x['分章复验数']==batch[k]['分件数'] and x['附录复验数']==batch[k]['附录数'],k)
    batch=by_id(read('review-098.csv'))
    parts98=read('chapters-098.csv')
    aux98=read('annex-098.csv')
    require((len(batch),len(parts98),len(aux98))==(15,33,13),'098篇目')
    require(sum(r['分类']=='A' for r in batch.values())==3,'098开工')
    for k,x in batch.items():
        sub=[q for q in parts98 if q['编号']==k]
        more=[q for q in aux98 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e98=by_id(read('editions-098.csv'))
    require(len(e98)==15 and len(read('edits-098.csv'))==26,'098校记')
    for k,x in e98.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-098.csv')))==set(batch),'098制作核查')
    require(len(read('witnesses-098.csv'))==15,'098来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==13915,'098开工字数')


    queue=by_id(read('queue-098.csv'))
    require(set(queue)=={x['编号']for x in read('queue-097.csv')if x['097批末']=='待核'},'098承接')
    require(len(queue)==53 and Counter(x['098批末'] for x in queue.values())=={'待核':52,'是':1},'098待核')
    require(sum(x['指定快照待核']=='是'for x in queue.values())==48,'098快照')
    require({k for k,x in queue.items()if x['本批处理']!='沿用旧记录'}=={'F19'} and queue['F19']['098批末']=='是','098逐号')
    require(Counter(x['编号']for x in read('names-098.csv'))=={k:11 for k in batch},'098项目核查')
    require(set(batch)==set(e98) and all(x['分类']==('A' if k in {'2070','2087','2242'} else 'D')for k,x in batch.items()),'098分级')
    require([len(read(n+'-098.csv'))for n in ('ranges','search','mapping','history','rights','rights-names','scope','branches')]==[46,19,102,15,16,71,44,21],'098证据')
    require(catalog['S0855']['来源'].endswith('/4996599430') and catalog['S0855']['署名']=='猫仔很忙SS','098题录')
    require(sum(int(x['非空白字符'])for x in batch.values())==55855,'098字数')
    loc=by_id(read('locations-098.csv'))
    require(set(loc)=={'2845'} and all(x['分类']=='D'for x in loc.values()),'098位置核查')
    for k,x in loc.items():
        require(x['原存本SHA256']==catalog[k]['存本SHA256']==checks[k]['原存本SHA256'],k)
        seq=[r for r in read('spans-098.csv') if r['编号']==k]
        require(sum(int(r['非空白字符'])for r in seq)==int(x['非空白字符']),k)
        start=1
        for j,q in enumerate(seq,1):
            require(int(q['起行'])==start and j==int(q['序号']) and re.fullmatch('[a-f0-9]{64}',q['SHA256']),k)
            start=int(q['止行'])+1
        require(start==int(x['原存行数'])+1,k)
    require(Counter(x['编号']for x in read('pointer-names-098.csv'))=={k:11 for k in loc},'098位置核查项目')
    for r in read('history-098.csv'):
        require(r['续校SHA256']==e98[r['编号']]['基线SHA256'],r['编号'])
    released=by_id(read('release-additions-098.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'}|{'F19'},'098公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==catalog[k]['存本SHA256'] and x['公开范围']=='仅公开书目',k)
        if k=='F19':
            require(x['核稿批次']=='019' and x['分章复验数']=='5' and x['附录复验数']=='0' and catalog[k]['分类']=='A',k)
        else:
            require(x['分章复验数']==batch[k]['分件数'] and x['附录复验数']==batch[k]['附录数'],k)
    earlier98=by_id(read('scope-098.csv'))
    require(len(set(earlier98)|set(released))==48,'098仅公开书目')
    count98=sum(int(x['正文分件'])for x in earlier98.values())+sum(int(x['分章复验数'])for x in released.values())
    chars98=sum(int(x['非空白字符'])for x in earlier98.values())+sum(int(catalog[k]['非空白字符'])for k in released)
    require((count98,chars98)==(130,226594) and f'共{count98}件、{chars98:,}字' in (base/'review-098.md').read_text(),'098书目分件与字符')
    batch=by_id(read('review-099.csv'))
    require(set(batch)=={'S0856'} and catalog['S0856']['分类']=='A','099选本')
    entry=batch['S0856']
    ch,=read('chapters-099.csv')
    ax,=read('annex-099.csv')
    rec,=read('release-additions-099.csv')
    require(entry['存本SHA256']==catalog['S0856']['存本SHA256']==rec['选本SHA256']==ch['SHA256']==checks['S0856']['原存本SHA256']=='b42c5d2d382c59d99718d2f04410a99c74b3aceb7f5695d334ba04a906bb4e19','099指纹')
    require(ch['非空白字符']==entry['非空白字符']=='447' and ax['编号']==ch['编号']==rec['编号']=='S0856' and rec['公开范围']=='仅公开书目','099范围')
    require(len(read('candidates-099.csv'))==4 and len(read('search-099.csv'))==8,'099来源')
    require(Counter(x['编号']for x in read('names-099.csv'))==dict.fromkeys('S0856 S0857 S0858 S0859'.split(),12),'099项目对照')
    queue=by_id(read('queue-099.csv'))
    require(set(queue)=={r['编号']for r in read('queue-098.csv')if r['098批末']=='待核'} and len(queue)==52,'099承接')
    trial=by_id(read('variants-099.csv'))
    require(len(trial)==15 and sum(int(x['重字组数'])for x in trial.values())==19,'099重字')
    require({k for k,r in queue.items()if r['本批处理']=='核对重字与来源'}==set(trial),'099复核')
    for k,x in trial.items():
        require(x['选本SHA256'][:12]==queue[k]['版本指纹'] and x['试校SHA256']!=x['选本SHA256'],k)
    batch=by_id(read('review-100.csv'))
    parts100=read('chapters-100.csv')
    aux100=read('annex-100.csv')
    require((len(batch),len(parts100),len(aux100))==(22,51,10),'100篇目')
    require(sum(r['分类']=='A' for r in batch.values())==5,'100开工')
    for k,x in batch.items():
        sub=[q for q in parts100 if q['编号']==k]
        more=[q for q in aux100 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e100=by_id(read('editions-100.csv'))
    require(len(e100)==22 and len(read('edits-100.csv'))==48,'100校记')
    for k,x in e100.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-100.csv')))==set(batch),'100制作核查')
    require(len(read('witnesses-100.csv'))==40,'100来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==14701,'100开工字数')


    queue=by_id(read('queue-100.csv'))
    require(set(queue)=={x['编号']for x in read('queue-099.csv')if x['099批末']=='待核'},'100承接')
    require(len(queue)==52 and all(r['100批末']=='待核' for r in queue.values()),'100待核')
    require(sum(x['指定快照待核']=='是'for x in queue.values())==48,'100快照')
    require({k for k,x in queue.items()if x['本批处理']!='沿用旧记录'}=={'2916','S0738','S0443','2267'},'100逐号')
    require(Counter(x['编号']for x in read('names-100.csv'))=={k:11 for k in batch},'100项目核查')
    require(set(batch)==set(e100) and Counter(x['分类']for x in batch.values())=={'A':5,'H':1,'D':16},'100分级')
    require([len(read(n+'-100.csv'))for n in ('ranges','search','mapping','history','rights','rights-names','scope')]==[62,28,174,21,21,80,49],'100证据')
    require(catalog['S0860']['分类']=='G' and len(read('planning-100.csv'))==5,'100资料')
    require(sum(int(x['非空白字符'])for x in batch.values())==88673,'100字数')
    require(batch['2916-05']['存本SHA256']==next(x['SHA256']for x in read('chapters-072.csv')if x['编号']=='2916' and x['顺序']=='5'),'100另复')
    loc=by_id(read('locations-100.csv'))
    require(set(loc)=={'2703'} and all(x['分类']=='D'for x in loc.values()),'100位置核查')
    for k,x in loc.items():
        require(x['原存本SHA256']==catalog[k]['存本SHA256']==checks[k]['原存本SHA256'],k)
        seq=[r for r in read('spans-100.csv') if r['编号']==k]
        require(sum(int(r['非空白字符'])for r in seq)==int(x['非空白字符']),k)
        start=1
        for j,q in enumerate(seq,1):
            require(int(q['起行'])==start and j==int(q['序号']) and re.fullmatch('[a-f0-9]{64}',q['SHA256']),k)
            start=int(q['止行'])+1
        require(start==int(x['原存行数'])+1,k)
    require(Counter(x['编号']for x in read('pointer-names-100.csv'))=={k:11 for k in loc},'100位置核查项目')
    for r in read('history-100.csv'):
        require(r['续校SHA256']==e100[r['编号']]['基线SHA256'],r['编号'])
    released=by_id(read('release-additions-100.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'100公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==catalog[k]['存本SHA256'] and x['公开范围']=='仅公开书目',k)
        require(x['分章复验数']==batch[k]['分件数'] and x['附录复验数']==batch[k]['附录数'],k)
    earlier100=by_id(read('scope-100.csv'))
    require(len(set(earlier100)|set(released))==54,'100仅公开书目')
    count100=sum(int(x['正文分件'])for x in earlier100.values())+sum(int(x['分章复验数'])for x in released.values())
    chars100=sum(int(x['非空白字符'])for x in earlier100.values())+sum(int(catalog[k]['非空白字符'])for k in released)
    require((count100,chars100)==(139,241742),'100书目分件与字符')
    batch=by_id(read('review-101.csv'))
    parts101=read('chapters-101.csv')
    aux101=read('annex-101.csv')
    require((len(batch),len(parts101),len(aux101))==(10,33,10),'101篇目')
    require(sum(r['分类']=='A' for r in batch.values())==3,'101开工')
    for k,x in batch.items():
        sub=[q for q in parts101 if q['编号']==k]
        more=[q for q in aux101 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e101=by_id(read('editions-101.csv'))
    require(len(e101)==10 and len(read('edits-101.csv'))==13,'101校记')
    for k,x in e101.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-101.csv')))==set(batch),'101制作核查')
    require(len(read('witnesses-101.csv'))==25,'101来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==2219,'101开工字数')


    queue=by_id(read('queue-101.csv'))
    require(set(queue)=={x['编号']for x in read('queue-100.csv')if x['100批末']=='待核'},'101承接')
    require(len(queue)==52 and all(r['101批末']=='待核' for r in queue.values()),'101待核')
    require(sum(x['指定快照待核']=='是'for x in queue.values())==48,'101快照')
    require({k for k,x in queue.items()if x['本批处理']!='沿用旧记录'}=={'S0768'},'101逐号')
    require(Counter(x['编号']for x in read('names-101.csv'))=={k:11 for k in batch},'101项目核查')
    require(set(batch)==set(e101) and Counter(x['分类']for x in batch.values())=={'A':3,'H':1,'D':6},'101分级')
    require([len(read(n+'-101.csv'))for n in ('ranges','search','mapping','history','rights','rights-names','scope')]==[43,34,57,7,10,11,54],'101证据')
    require(len(read('parallel-101.csv'))==8 and len(read('images-101.csv'))==4,'101资料')
    require(sum(int(x['非空白字符'])for x in batch.values())==32908,'101字数')
    require(set(k for k,x in batch.items() if x['分类']=='A')=={'2703-02','S0861','S0862'},'101选本')
    for r in read('parallel-101.csv'):
        require(r['编号']=='2703-02' and re.fullmatch('[a-f0-9]{64}',r['正篇行SHA256']),r['旧页行'])
    imgs=read('images-101.csv')
    require([r['备份行']for r in imgs]==['20','26','42','60'],'101图位')
    for r,i in zip(imgs,['2','5','7','9']):
        q,=[a for a in parts101 if a['编号']=='S0862' and a['顺序']==i]
        require(r['原图']==q['来源'] and r['图文字符']==q['非空白字符'],'101图文位置')
    for r in read('history-101.csv'):
        require(r['续校SHA256']==e101[r['编号']]['基线SHA256'],r['编号'])
    released=by_id(read('release-additions-101.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'101公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==catalog[k]['存本SHA256'] and x['公开范围']=='仅公开书目',k)
        require(x['分章复验数']==batch[k]['分件数'] and x['附录复验数']==batch[k]['附录数'],k)
    earlier101=by_id(read('scope-101.csv'))
    require(len(set(earlier101)|set(released))==57,'101仅公开书目')
    count101=sum(int(x['正文分件'])for x in earlier101.values())+sum(int(x['分章复验数'])for x in released.values())
    chars101=sum(int(x['非空白字符'])for x in earlier101.values())+sum(int(catalog[k]['非空白字符'])for k in released)
    require((count101,chars101)==(151,243961),'101书目分件与字符')
    batch=by_id(read('review-102.csv'))
    parts102=read('chapters-102.csv')
    aux102=read('annex-102.csv')
    require((len(batch),len(parts102),len(aux102))==(13,57,9),'102篇目')
    require(sum(r['分类']=='A' for r in batch.values())==5,'102开工')
    for k,x in batch.items():
        sub=[q for q in parts102 if q['编号']==k]
        more=[q for q in aux102 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e102=by_id(read('editions-102.csv'))
    require(len(e102)==13 and len(read('edits-102.csv'))==43,'102校记')
    for k,x in e102.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-102.csv')))==set(batch),'102制作核查')
    require(len(read('witnesses-102.csv'))==36,'102来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==20279,'102开工字数')


    queue=by_id(read('queue-102.csv'))
    require(set(queue)=={x['编号']for x in read('queue-101.csv')if x['101批末']=='待核'}|{'S0863'},'102承接')
    require(len(queue)==53 and all(r['102批末']=='待核' for r in queue.values()),'102待核')
    require(sum(x['指定快照待核']=='是'for x in queue.values())==48,'102快照')
    require({k for k,x in queue.items()if x['本批处理']!='沿用旧记录'}=={'2178','S0863'},'102逐号')
    require(Counter(x['编号']for x in read('names-102.csv'))=={k:11 for k in batch},'102项目核查')
    require(set(batch)==set(e102) and Counter(x['分类']for x in batch.values())=={'A':5,'B':1,'G':1,'D':6},'102分级')
    require([len(read(n+'-102.csv'))for n in ('ranges','search','mapping','history','rights','rights-names','scope')]==[66,42,61,8,13,11,57],'102证据')
    require(len(read('segments-102.csv'))==11 and len(read('images-102.csv'))==65,'102资料')
    require(sum(int(x['非空白字符'])for x in batch.values())==48380,'102字数')
    require(set(k for k,x in batch.items() if x['分类']=='A')=={'2178-07','2178-64','2064','2736','S0864'},'102选本')
    require(sum(x['分类']=='情节图'for x in read('images-102.csv'))==9,'102情节图')
    for r in read('images-102.csv'):
        require(re.fullmatch('[a-f0-9]{64}',r['原图SHA256']) and int(r['字节'])>0,r['文件名'])
    for r in read('history-102.csv'):
        require(r['续校SHA256']==e102[r['编号']]['基线SHA256'],r['编号'])
    released=by_id(read('release-additions-102.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'102公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==catalog[k]['存本SHA256'] and x['公开范围']=='仅公开书目',k)
        require(x['分章复验数']==batch[k]['分件数'] and x['附录复验数']==batch[k]['附录数'],k)
    earlier102=by_id(read('scope-102.csv'))
    require(len(set(earlier102)|set(released))==62,'102仅公开书目')
    count102=sum(int(x['正文分件'])for x in earlier102.values())+sum(int(x['分章复验数'])for x in released.values())
    chars102=sum(int(x['非空白字符'])for x in earlier102.values())+sum(int(catalog[k]['非空白字符'])for k in released)
    require((count102,chars102)==(180,264240),'102书目分件与字符')
    batch=by_id(read('review-103.csv'))
    parts103=read('chapters-103.csv')
    aux103=read('annex-103.csv')
    require((len(batch),len(parts103),len(aux103))==(16,33,7),'103篇目')
    require(sum(r['分类']=='A' for r in batch.values())==9,'103开工')
    for k,x in batch.items():
        sub=[q for q in parts103 if q['编号']==k]
        more=[q for q in aux103 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e103=by_id(read('editions-103.csv'))
    require(len(e103)==16 and len(read('edits-103.csv'))==14,'103校记')
    for k,x in e103.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-103.csv')))==set(batch),'103制作核查')
    require(len(read('witnesses-103.csv'))==29,'103来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==6233,'103开工字数')


    queue=by_id(read('queue-103.csv'))
    require(set(queue)=={x['编号']for x in read('queue-102.csv')if x['102批末']=='待核'},'103承接')
    require(len(queue)==53 and all(r['103批末']=='待核' for r in queue.values()),'103待核')
    require(sum(x['指定快照待核']=='是'for x in queue.values())==48,'103快照')
    require({k for k,x in queue.items()if x['本批处理']!='沿用旧记录'}=={'2178','S0863'},'103逐号')
    require(Counter(x['编号']for x in read('names-103.csv'))=={k:11 for k in batch},'103项目核查')
    require(set(batch)==set(e103) and Counter(x['分类']for x in batch.values())=={'A':9,'D':7},'103分级')
    require([len(read(n+'-103.csv'))for n in ('ranges','search','mapping','history','rescreen','rights-names','scope')]==[40,24,50,8,124,15,62],'103证据')
    require(len(read('folio-103.csv'))==95 and len(read('folio-parts-103.csv'))==25 and len(read('shuijing-103.csv'))==29,'103资料')
    require(sum(int(x['非空白字符'])for x in batch.values())==26871,'103字数')
    require(set(k for k,x in batch.items() if x['分类']=='A')=={'2178-45','2178-90','2340','S0863-02','S0866','S0867','S0868','S0869','S0870'},'103选本')
    for r in read('history-103.csv'):
        require(r['续校SHA256']==e103[r['编号']]['基线SHA256'],r['编号'])
    released=by_id(read('release-additions-103.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'103公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==catalog[k]['存本SHA256'] and x['公开范围']=='仅公开书目',k)
        require(x['分章复验数']==batch[k]['分件数'] and x['附录复验数']==batch[k]['附录数'],k)
    earlier103=by_id(read('scope-103.csv'))
    require(len(set(earlier103)|set(released))==71,'103仅公开书目')
    count103=sum(int(x['正文分件'])for x in earlier103.values())+sum(int(x['分章复验数'])for x in released.values())
    chars103=sum(int(x['非空白字符'])for x in earlier103.values())+sum(int(catalog[k]['非空白字符'])for k in released)
    require((count103,chars103)==(194,270473),'103书目分件与字符')
    batch=by_id(read('review-104.csv'))
    parts104=read('chapters-104.csv')
    aux104=read('annex-104.csv')
    require((len(batch),len(parts104),len(aux104))==(10,36,8),'104篇目')
    require(sum(r['分类']=='A' for r in batch.values())==6,'104开工')
    for k,x in batch.items():
        sub=[q for q in parts104 if q['编号']==k]
        more=[q for q in aux104 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e104=by_id(read('editions-104.csv'))
    require(len(e104)==10 and len(read('edits-104.csv'))==26,'104校记')
    for k,x in e104.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-104.csv')))==set(batch),'104制作核查')
    require(len(read('witnesses-104.csv'))==40,'104来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==3176,'104开工字数')


    queue=by_id(read('queue-104.csv'))
    require(set(queue)=={x['编号']for x in read('queue-103.csv')if x['103批末']=='待核'}|{'S0877'},'104承接')
    require(len(queue)==54 and all(r['104批末']=='待核' for r in queue.values()),'104待核')
    require(sum(x['指定快照待核']=='是'for x in queue.values())==48,'104快照')
    require({k for k,x in queue.items()if x['本批处理']!='沿用旧记录'}=={'2178','2599','S0877'},'104逐号')
    require(Counter(x['编号']for x in read('names-104.csv'))=={k:11 for k in batch},'104项目核查')
    require(set(batch)==set(e104) and Counter(x['分类']for x in batch.values())=={'A':6,'D':1,'G':2,'B':1},'104分级')
    require([len(read(n+'-104.csv'))for n in ('ranges','search','mapping','history','replies','rights-names','scope','dates','seventeen')]==[40,24,13,1,13,10,71,18,16],'104证据')
    require(len(read('north-104.csv'))==52 and sum(bool(x['选前行'])for x in read('north-104.csv'))==50,'104作者帖')
    require(sum(int(x['非空白字符'])for x in batch.values())==18192,'104字数')
    require(set(k for k,x in batch.items() if x['分类']=='A')=={'2178-02','S0871','S0872','S0873','S0876','S0878'},'104选本')
    prior104={r['原题号'] for r in read('folio-parts-103.csv')if r['编号']=='待选' and r['类别']=='正文'}
    segments104=read('segments-104.csv')
    require(len(segments104)==21 and len(prior104)==17 and prior104=={r['原题号'] for r in segments104 if r['类别']=='正文'},'104十七题')
    for r in segments104:
        group=parts104 if r['类别']=='正文' else aux104
        x,=[t for t in group if t['编号']=='2178-02' and t['顺序']==r['顺序']]
        require(x['非空白字符']==r['校读非空白字符'] and x['分件名']==r['分件名'],r['原题号'])
    for r in read('history-104.csv'):
        require(r['续校SHA256']==e104[r['编号']]['基线SHA256'],r['编号'])
    released=by_id(read('release-additions-104.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'104公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==catalog[k]['存本SHA256'] and x['公开范围']=='仅公开书目',k)
        require(x['分章复验数']==batch[k]['分件数'] and x['附录复验数']==batch[k]['附录数'],k)
    earlier104=by_id(read('scope-104.csv'))
    require(len(set(earlier104)|set(released))==77,'104仅公开书目')
    count104=sum(int(x['正文分件'])for x in earlier104.values())+sum(int(x['分章复验数'])for x in released.values())
    chars104=sum(int(x['非空白字符'])for x in earlier104.values())+sum(int(catalog[k]['非空白字符'])for k in released)
    require((count104,chars104)==(216,273649),'104书目分件与字符')
    batch=by_id(read('review-105.csv'))
    parts105=read('chapters-105.csv')
    aux105=read('annex-105.csv')
    require((len(batch),len(parts105),len(aux105))==(5,13,3),'105篇目')
    require(sum(r['分类']=='A' for r in batch.values())==1,'105开工')
    for k,x in batch.items():
        sub=[q for q in parts105 if q['编号']==k]
        more=[q for q in aux105 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==(e109[k]['基线SHA256'] if k=='S0880' else catalog[k]['存本SHA256']) and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e105=by_id(read('editions-105.csv'))
    require(len(e105)==5 and len(read('edits-105.csv'))==1,'105校记')
    for k,x in e105.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-105.csv')))==set(batch),'105制作核查')
    require(len(read('witnesses-105.csv'))==14,'105来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==86,'105开工字数')


    queue=by_id(read('queue-105.csv'))
    require(set(queue)=={x['编号']for x in read('queue-104.csv')if x['104批末']=='待核'}|{'S0880'},'105承接')
    require(len(queue)==55 and all(r['105批末']=='待核' for r in queue.values()),'105待核')
    require(sum(x['指定快照待核']=='是'for x in queue.values())==48,'105快照')
    positions=read('crossfiles-105.csv')
    affected=Counter(x['编号'] for x in positions)
    require(len(positions)==241 and len(affected)==50 and sum(int(x['间隔归一不同次数']) for x in positions)==1,'105跨编号查异')
    require({k for k,x in queue.items() if x['本批处理']!='沿用旧记录'}==set(affected)|{'S0880'},'105逐号')
    require(all('105跨编号对照'+str(n)+'处' in queue[k]['底稿依据'] for k,n in affected.items()),'105逐号说明')
    require(Counter(x['编号']for x in read('names-105.csv'))=={k:11 for k in batch},'105项目核查')
    require(set(batch)==set(e105) and Counter(x['分类']for x in batch.values())=={'A':1,'D':2,'C':1,'B':1},'105分级')
    require([len(read(n+'-105.csv'))for n in ('ranges','search','mapping','history','rights','scope','spacing')]==[16,24,28,3,6,77,142],'105证据')
    require(sum(int(x['非空白字符'])for x in batch.values())==11530,'105字数')
    require(set(k for k,x in batch.items() if x['分类']=='A')=={'S0879'},'105选本')
    for r in read('history-105.csv'):
        require(r['续校SHA256']==e105[r['编号']]['基线SHA256'],r['编号'])
    released=by_id(read('release-additions-105.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'105公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==catalog[k]['存本SHA256'] and x['公开范围']=='仅公开书目',k)
        require(x['分章复验数']==batch[k]['分件数'] and x['附录复验数']==batch[k]['附录数'],k)
    earlier105=by_id(read('scope-105.csv'))
    require(len(set(earlier105)|set(released))==78,'105仅公开书目')
    count105=sum(int(x['正文分件'])for x in earlier105.values())+sum(int(x['分章复验数'])for x in released.values())
    chars105=sum(int(x['非空白字符'])for x in earlier105.values())+sum(int(catalog[k]['非空白字符'])for k in released)
    require((count105,chars105)==(217,273735),'105书目分件与字符')
    batch=by_id(read('review-106.csv'))
    parts106=read('chapters-106.csv')
    aux106=read('annex-106.csv')
    require((len(batch),len(parts106),len(aux106))==(9,19,6),'106篇目')
    require(sum(r['分类']=='A' for r in batch.values())==2,'106开工')
    for k,x in batch.items():
        sub=[q for q in parts106 if q['编号']==k]
        more=[q for q in aux106 if q['编号']==k]
        require(len(sub)==int(x['分件数']) and len(more)==int(x['附录数']),k)
        require(sum(int(q['非空白字符'])for q in sub)==int(x['非空白字符']),k)
        require(x['存本SHA256']==catalog[k]['存本SHA256'] and x['署名']==catalog[k]['署名'],k)
        start=1
        for group in (sub,more):
            for i,q in enumerate(group,1):
                require(int(q['顺序'])==i and re.fullmatch('[a-f0-9]{64}',q['SHA256']) and q['来源'].startswith('https://'),k)
                if group is sub:
                    require(int(q['起行'])==start<=int(q['止行']),k)
                    start=int(q['止行'])+1
    e106=by_id(read('editions-106.csv'))
    require(len(e106)==9 and len(read('edits-106.csv'))==1,'106校记')
    for k,x in e106.items():
        require(x['整理字符']==batch[k]['非空白字符'],k)
        require(x['整理SHA256']==batch[k]['存本SHA256'],k)
    require(set(by_id(read('project-106.csv')))==set(batch),'106制作核查')
    require(len(read('witnesses-106.csv'))==23,'106来源')
    require(sum(int(x['非空白字符'])for x in batch.values()if x['分类']=='A')==1584,'106开工字数')


    queue=by_id(read('queue-106.csv'))
    require(set(queue)=={x['编号']for x in read('queue-105.csv')if x['105批末']=='待核'},'106承接')
    require(len(queue)==55 and all(r['106批末']=='待核' for r in queue.values()),'106待核')
    require(sum(x['指定快照待核']=='是'for x in queue.values())==48,'106快照')
    require({k for k,x in queue.items() if x['本批处理']!='沿用旧记录'}=={'2381','2267','S0877'},'106逐号')
    require(Counter(x['编号']for x in read('names-106.csv'))=={k:11 for k in batch},'106项目核查')
    require(set(batch)==set(e106) and Counter(x['分类']for x in batch.values())=={'A':2,'D':5,'G':1,'H':1},'106分级')
    require([len(read(n+'-106.csv'))for n in ('ranges','search','mapping','history','origins','scope','signs')]==[25,27,45,4,5,78,30],'106证据')
    require(sum(int(x['非空白字符'])for x in batch.values())==24135,'106字数')
    require(set(k for k,x in batch.items() if x['分类']=='A')=={'S0594-02','2622-02'},'106选本')
    for r in read('origins-106.csv'):
        origin,=[t for t in read('annex-'+r['原批']+'.csv') if t['编号']==r['原号'] and t['顺序']==r['附录序号']]
        require(r['整件SHA256']==origin['SHA256'] and r['分取SHA256']==e106[r['编号']]['基线SHA256'],r['编号'])
    require(catalog['2622']['存本SHA256'].startswith('e440e9f23026') and catalog['S0594']['分类']=='H','106母稿')
    for r in read('history-106.csv'):
        require(r['续校SHA256']==e106[r['编号']]['基线SHA256'],r['编号'])
    released=by_id(read('release-additions-106.csv'))
    require(set(released)=={k for k,x in batch.items()if x['分类']=='A'},'106公开范围')
    for k,x in released.items():
        require(x['选本SHA256']==catalog[k]['存本SHA256'] and x['公开范围']=='仅公开书目',k)
        require(x['分章复验数']==batch[k]['分件数'] and x['附录复验数']==batch[k]['附录数'],k)
    earlier106=by_id(read('scope-106.csv'))
    require(len(set(earlier106)|set(released))==80,'106仅公开书目')
    count106=sum(int(x['正文分件'])for x in earlier106.values())+sum(int(x['分章复验数'])for x in released.values())
    chars106=sum(int(x['非空白字符'])for x in earlier106.values())+sum(int(catalog[k]['非空白字符'])for k in released)
    require((count106,chars106)==(219,275319),'106书目分件与字符')
    batch=by_id(read('review-107.csv'))
    require(set(batch)==set(e107)=={'2318'},'107选本')
    r=batch['2318']
    require(r['存本SHA256']==e107['2318']['整理SHA256'] and r['非空白字符']=='40807' and r['分类']=='B','107整理')
    seq=read('guihua-107.csv')
    require(len(seq)==20 and {x['编号'] for x in seq}=={'2318'},'107分件')
    for kind,n,chars in [('正文',10,40807),('附录',7,573)]:
        ss=[x for x in seq if x['类别']==kind]
        require([int(x['次序']) for x in ss]==list(range(1,n+1)) and sum(int(x['非空白字符'])for x in ss)==chars,kind)
        require(len(set(x['分件SHA256']for x in ss))==n and all(re.fullmatch('[a-f0-9]{64}',x['分件SHA256'])for x in ss),kind)
    require([x['旧页首行']for x in seq if x['类别']=='引唱位置'and not x['分件SHA256']]==['1426','1428','1430'],'107断点')
    ed=read('guihua-punctuation-107.csv')
    require(len(ed)==20 and len({x['107稿行']for x in ed})==12 and sum(not x['原符']for x in ed)==3,'107复校')
    queue=by_id(read('queue-107.csv'))
    require(set(queue)==set(by_id(read('queue-106.csv'))) and len(queue)==55 and all(x['107批末']=='待核'for x in queue.values()),'107承接')
    require({k for k,x in queue.items()if x['本批处理']!='沿用旧记录'}=={'2318'} and queue['2318']['版本指纹']==r['存本SHA256'][:12],'107待核')
    require(len(by_id(read('search-107.csv')))==18 and len(read('names-107.csv'))==12,'107题名与项目')
    scope=by_id(read('scope-107.csv'))
    require(set(scope)==set(earlier106)|set(released) and all(x['选本SHA256']==catalog[k]['存本SHA256'] for k,x in scope.items()),'107转载')
    require(sum(int(x['正文分件']) for x in scope.values())==219 and sum(int(x['非空白字符'])for x in scope.values())==275319,'107仅书目')
    batch=by_id(read('review-108.csv'))
    require(set(batch)=={'2795','S0644','S0768','2460-25'},'108复核')
    queue=by_id(read('queue-108.csv'))
    require(set(queue)==set(by_id(read('queue-107.csv'))) and len(queue)==55 and all(x['108批末']=='待核'for x in queue.values()),'108承接')
    require({k for k,x in queue.items()if x['本批处理']!='沿用旧记录'}==set(batch),'108逐项')
    for k,r in batch.items():
        require(r['分类']=='B' and r['可开始制作']=='待核' and r['存本SHA256'][:12]==queue[k]['版本指纹'],k)
    require(batch['2795']['存本SHA256']==e108['2795']['整理SHA256'],'108指纹')
    ch108=read('chapters-108.csv')
    ax108=read('annex-108.csv')
    require(len(ch108)==6 and len(ax108)==2 and all(r['编号']=='2795' for r in ch108+ax108),'108分件')
    require([r['顺序'] for r in ch108]==list('123456') and sum(int(r['非空白字符']) for r in ch108)==76839,'108全稿')
    require(sum(int(r['非空白字符'])for r in ax108)==41,'108原注')
    for i,(r,x) in enumerate(zip(ch108,seq86)):
        require((r['起行'],r['止行'])==(x['校后起行'],x['校后止行']) and (r['SHA256']==x['校后分件SHA256'])==(i>=3),'108章序')
    require([x['086行']for x in read('shenyang-108.csv')]==['119','303','399','413','421'],'108校订')
    require(len(by_id(read('search-108.csv')))==18 and Counter(x['编号']for x in read('names-108.csv'))=={k:12 for k in batch},'108检索')
    batch=by_id(read('review-109.csv'))
    queue=by_id(read('queue-109.csv'))
    require(set(batch)==set(e109)|{'S0289'} and set(queue)==set(by_id(read('queue-108.csv'))),'109承接')
    require(Counter(x['109批末'] for x in queue.values())=={'待核':54,'是':1} and queue['S0880']['109批末']=='是','109待核')
    require({k for k,x in queue.items()if x['本批处理']!='沿用旧记录'}==set(batch)-{'S0881'},'109逐项')
    rel109=by_id(read('release-additions-109.csv'))
    require(set(rel109)=={'S0880','S0881'}=={k for k,x in batch.items()if x['分类']=='A'},'109开工')
    require(sum(int(x['非空白字符'])for k,x in batch.items()if k in rel109)==797,'109开工字符')
    for k,x in rel109.items():
        require(x['选本SHA256']==batch[k]['存本SHA256'] and x['公开范围']=='仅公开书目',k)
    ch=read('chapters-109.csv')
    ax=read('annex-109.csv')
    require(len(ch)==30 and len(ax)==3 and set(rel109).isdisjoint(scope),'109分章与转载')
    for k,r in e109.items():
        a=[x for x in ch if x['编号']==k]
        require(len(a)==int(r['分件数'])==int(batch[k]['分件数']) and r['整理SHA256']==batch[k]['存本SHA256'],k)
        require(sum(int(x['非空白字符'])for x in a)==int(r['整理字符'])==int(batch[k]['非空白字符']),k)
        require(len([x for x in ax if x['编号']==k])==int(batch[k]['附录数']),k)
        line=1
        for i,x in enumerate(a,1):
            require(int(x['顺序'])==i and int(x['起行'])==line<=int(x['止行']),k)
            line=int(x['止行'])+2
    require([x['校读']for x in read('s0880-109.csv')]==['恶鬼','霸王'],'109引诗')
    require(Counter(x['处置']for x in read('chongzhen-109.csv'))=={'题文分段':7,'沿用独立行':57,'保持叙事，不列小题':8},'109小题')
    require([len(read(t+'-109.csv'))for t in ['names','lighter','witnesses','overlap','confession']]==[48,2,5,3,22],'109证据')
    batch=by_id(read('review-110.csv'))
    q110=by_id(read('queue-110.csv'))
    require(set(batch)==set(e110)|{'2178'} and set(q110)=={k for k,x in queue.items() if x['109批末']=='待核'}|{'S0883'},'110承接')
    require(len(q110)==55 and all(x['110批末']=='待核' for x in q110.values()),'110待核')
    require({k for k,x in q110.items()if x['本批处理']!='沿用旧记录'}=={'2178','S0378','S0883'},'110逐项')
    rel110=by_id(read('release-additions-110.csv'))
    require(set(rel110)=={'S0882','S0884'}=={k for k,x in batch.items()if x['分类']=='A'},'110开工')
    require(sum(int(x['非空白字符'])for k,x in batch.items()if k in rel110)==808,'110开工字符')
    scope110=by_id(read('scope-110.csv'))
    require(set(scope110)==set(by_id(read('scope-107.csv')))|set(rel109)|set(rel110),'110转载范围')
    for k,x in rel110.items():
        require(x['选本SHA256']==batch[k]['存本SHA256']==scope110[k]['选本SHA256'] and x['公开范围']=='仅公开书目',k)
    ch=read('chapters-110.csv')
    ax=read('annex-110.csv')
    require(len(ch)==9 and len(ax)==10 and sum(int(x['非空白字符'])for x in ax[3:])==686,'110分章')
    for k,r in e110.items():
        a=[x for x in ch if x['编号']==k]
        require(len(a)==int(r['分件数'])==int(batch[k]['分件数']) and r['整理SHA256']==batch[k]['存本SHA256'],k)
        require(sum(int(x['非空白字符'])for x in a)==int(r['整理字符'])==int(batch[k]['非空白字符']),k)
        require(len([x for x in ax if x['编号']==k])==int(batch[k]['附录数']),k)
        line=1
        for i,x in enumerate(a,1):
            require(int(x['顺序'])==i and int(x['起行'])==line<=int(x['止行']),k)
            line=int(x['止行'])+1
    require([len(read(t+'-110.csv'))for t in ['names','search','witnesses','overlap','variants-2178','xiqiao']]==[60,18,9,3,6,19],'110证据')
    batch=by_id(read('review-111.csv'))
    q111=by_id(read('queue-111.csv'))
    require(set(batch)==set(e111)|{'2178'} and set(q111)==set(q110),'111承接')
    require(len(q111)==55 and all(x['111批末']=='待核' for x in q111.values()),'111待核')
    require({k for k,x in q111.items()if x['本批处理']!='沿用旧记录'}=={'2178'},'111逐项')
    rel111=by_id(read('release-additions-111.csv'))
    require(set(rel111)==set(e111)=={k for k,x in batch.items()if x['分类']=='A'},'111开工')
    require(sum(int(x['非空白字符'])for k,x in batch.items()if k in rel111)==696,'111开工字符')
    scope111=by_id(read('scope-111.csv'))
    require(set(scope111)==set(scope110)|set(rel111),'111转载范围')
    for k,x in rel111.items():
        require(x['选本SHA256']==batch[k]['存本SHA256']==scope111[k]['选本SHA256'] and x['公开范围']=='仅公开书目',k)
    ch=by_id(read('chapters-111.csv'))
    ax=read('annex-111.csv')
    require(set(ch)==set(e111) and [int(x['非空白字符'])for x in ax]==[157,159,172],'111分章')
    for k,r in e111.items():
        require(r['分件数']==batch[k]['分件数']=='1' and r['整理SHA256']==ch[k]['SHA256']==batch[k]['存本SHA256'],k)
        require(ch[k]['非空白字符']==r['整理字符']==batch[k]['非空白字符'] and ch[k]['起行']=='1',k)
        require(len([x for x in ax if x['编号']==k])==int(batch[k]['附录数']),k)
    require([len(read(t+'-111.csv'))for t in ['names','search','witnesses','overlap','cards']]==[48,37,6,10,4],'111证据')
    require([x['003行']for x in read('cards-111.csv')]==['535','583','611','633'],'111试校位置')
    batch=by_id(read('review-112.csv'))
    q112=by_id(read('queue-112.csv'))
    require(set(batch)==set(e112)|{'2178'} and set(q112)==set(q111)|{'2479-03'},'112承接')
    require(len(q112)==56 and all(x['112批末']=='待核' for x in q112.values()),'112待核')
    require({k for k,x in q112.items()if x['本批处理']!='沿用旧记录'}=={'2178','2479-03'},'112逐项')
    rel112=by_id(read('release-additions-112.csv'))
    require(set(rel112)=={'2479-02'}=={k for k,x in batch.items()if x['分类']=='A'},'112开工')
    require([batch[k]['非空白字符']for k in ('2479-02','2479-03')]==['3156','10092'],'112字符')
    scope112=by_id(read('scope-112.csv'))
    require(set(scope112)==set(scope111)|set(rel112),'112转载范围')
    for k,x in rel112.items():
        require(x['选本SHA256']==batch[k]['存本SHA256']==scope112[k]['选本SHA256'] and x['公开范围']=='仅公开书目',k)
    ch=read('chapters-112.csv')
    ax=read('annex-112.csv')
    posts=read('nanyang-112.csv')
    require(len(ch)==len(posts)==len({x['发文号'] for x in posts})==11 and len(ax)==1,'112分件')
    for k,r in e112.items():
        parts112=[x for x in ch if x['编号']==k]
        links=[x for x in posts if x['编号']==k]
        require(len(links)==len(parts112)==int(r['分件数'])==int(batch[k]['分件数']) and r['整理SHA256']==batch[k]['存本SHA256'],k)
        require(sum(int(x['非空白字符'])for x in parts112)==int(r['整理字符'])==int(batch[k]['非空白字符']),k)
        require(len([x for x in ax if x['编号']==k])==int(batch[k]['附录数']),k)
        line=1
        for i,(x,y) in enumerate(zip(parts112,links),1):
            require(int(x['顺序'])==i and int(x['起行'])==line<=int(x['止行']),k)
            require(x['SHA256']==y['分章SHA256'] and x['来源']==y['旧页'],k)
            line=int(x['止行'])+1
    require([len(read(t+'-112.csv'))for t in ['names','edits','witnesses','overlap','panels']]==[36,14,14,7,2],'112证据')
    require([x['003行']for x in read('panels-112.csv')]==['427','465'],'112试校位置')
    require(checks['2479-03']['正篇覆盖']=='127' and checks['2479-03']['归一长度']=='9014','112同文保留')
    batch=by_id(read('review-113.csv'))
    q113=by_id(read('queue-113.csv'))
    require(set(batch)==set(e113) and set(q113)==set(q112),'113承接')
    require(len(q113)==56 and all(x['113批末']=='待核' for x in q113.values()),'113待核')
    require({k for k,x in q113.items()if x['本批处理']!='沿用旧记录'}=={'2370'},'113逐项')
    require({k:x['分类']for k,x in batch.items()}=={'2370':'B','2190':'D','2214':'D'},'113分类')
    ch=read('chapters-113.csv')
    ax=read('annex-113.csv')
    school=read('school-113.csv')
    require(len(ch)==25 and len(ax)==6 and len(school)==len({x['PID']for x in school})==8,'113分件')
    require([x['原楼'] for x in school]==list('12345678') and sum(int(x['段数'])for x in school[1:])==62,'113复核楼号')
    require([x['分件SHA256']for x in school]==[x['SHA256']for x in ax+ch if x['编号']=='2370'],'113发文指纹')
    for k,r in e113.items():
        parts113=[x for x in ch if x['编号']==k]
        require(len(parts113)==int(r['分件数'])==int(batch[k]['分件数']) and r['整理SHA256']==batch[k]['存本SHA256'],k)
        require(sum(int(x['非空白字符'])for x in parts113)==int(r['整理字符'])==int(batch[k]['非空白字符']),k)
        require(len([x for x in ax if x['编号']==k])==int(batch[k]['附录数']),k)
        line=1
        for i,x in enumerate(parts113,1):
            require(int(x['顺序'])==i and int(x['起行'])==line<=int(x['止行']),k)
            line=int(x['止行'])+1
    require([len(read(t+'-113.csv'))for t in ['names','edits','witnesses','overlap','origins','school-links','snapshots']]==[36,14,4,13,18,21,20],'113证据')
    require([int(e113[k]['整理字符'])for k in ('2190','2214','2370')]==[25884,34889,3932],'113选本')
    batch=by_id(read('review-114.csv'))
    q114=by_id(read('queue-114.csv'))
    require(set(batch)==set(e114)|{'S0883','2665','2395'} and set(q114)==set(q113)|{'2278-06-02'},'114承接')
    require(len(q114)==57 and all(x['114批末']=='待核' for x in q114.values()),'114待核')
    require({k for k,x in q114.items()if x['本批处理']!='沿用旧记录'}=={'S0883','2665','2395','2278-06-02'},'114逐项')
    rel114=by_id(read('release-additions-114.csv'))
    require(set(rel114)=={'2278-02','2278-06','2395-01'}=={k for k,x in batch.items()if x['分类']=='A'},'114开工')
    require(sum(int(batch[k]['非空白字符']) for k in rel114)==9797,'114字符')
    scope114=by_id(read('scope-114.csv'))
    require(set(scope114)==set(scope112)|set(rel114),'114转载范围')
    for k,x in rel114.items():
        require(x['选本SHA256']==batch[k]['存本SHA256']==scope114[k]['选本SHA256'] and x['公开范围']=='仅公开书目',k)
    ch=read('chapters-114.csv')
    ax=read('annex-114.csv')
    require(len(ch)==5 and len(ax)==2,'114分件')
    for k,r in e114.items():
        parts114=[x for x in ch if x['编号']==k]
        require(len(parts114)==int(r['分件数'])==int(batch[k]['分件数']) and r['整理SHA256']==batch[k]['存本SHA256'],k)
        require(sum(int(x['非空白字符'])for x in parts114)==int(r['整理字符'])==int(batch[k]['非空白字符']),k)
        require(len([x for x in ax if x['编号']==k])==int(batch[k]['附录数']),k)
        line=1
        for i,x in enumerate(parts114,1):
            require(int(x['顺序'])==i and int(x['起行'])==line<=int(x['止行']),k)
            line=int(x['止行'])+1
    require([len(read(t+'-114.csv'))for t in ['names','edits','witnesses','overlap','mines','northup','markers','zhang']]==[84,14,4,9,19,8,9,5],'114证据')
    require(checks['2278-02']['正篇覆盖']=='171','114同文保留')
    batch=by_id(read('review-115.csv'))
    q115=by_id(read('queue-115.csv'))
    require(set(batch)==set(e115) and set(q115)==set(q114)-{'2479-03'},'115承接')
    require(len(q115)==56 and all(x['115批末']=='待核' for x in q115.values()),'115待核')
    rel115=by_id(read('release-additions-115.csv'))
    require(set(rel115)=={'2479-03'} and batch['2479-03']['分类']=='A' and batch['S0033']['分类']=='D','115分类')
    scope115=by_id(read('scope-115.csv'))
    require(set(scope115)==set(scope114)|set(rel115),'115转载范围')
    for k,x in rel115.items():
        require(x['选本SHA256']==batch[k]['存本SHA256']==scope115[k]['选本SHA256'] and x['公开范围']=='仅公开书目',k)
    ch=read('chapters-115.csv')
    ax=read('annex-115.csv')
    require(len(ch)==64 and len(ax)==3,'115分件')
    for k,r in e115.items():
        parts115=[x for x in ch if x['编号']==k]
        require(len(parts115)==int(r['分件数'])==int(batch[k]['分件数']) and r['整理SHA256']==batch[k]['存本SHA256'],k)
        require(sum(int(x['非空白字符'])for x in parts115)==int(r['整理字符'])==int(batch[k]['非空白字符']),k)
        require(len([x for x in ax if x['编号']==k])==int(batch[k]['附录数']),k)
        line=1
        for i,x in enumerate(parts115,1):
            require(int(x['顺序'])==i and int(x['起行'])==line<=int(x['止行']),k)
            line=int(x['止行'])+1
    require(ch[:6]==[x for x in read('chapters-112.csv') if x['编号']=='2479-03'][:6] and ch[6]['非空白字符']=='1337','南洋七件')
    lu=read('lushun-chapters-115.csv')
    require([x['逐件SHA256']for x in lu[:57]]==[x['SHA256'] for x in ch[7:]],'线上版')
    require([int(x['章号'])for x in lu[57:]]==list(range(45,65)) and sum(int(x['有效字符'])for x in lu[57:])==54229,'重构版')
    require([len(read(t+'-115.csv'))for t in ['names','changes','markers','overlap','spacing','lushun-files','lushun-positions','lushun-overlap']]==[24,863,3,10,9,90,59,31],'115证据')
    batch=by_id(read('review-116.csv'))
    q116=by_id(read('queue-116.csv'))
    require(set(batch)=={'S0261'} and set(q116)==set(q115),'116承接')
    require(len(q116)==56 and all(x['116批末']=='待核' for x in q116.values()),'116待核')
    require({k for k,r in q116.items()if r['本批处理']!='沿用旧记录'}=={'S0261'},'116复查')
    require(batch['S0261']['存本SHA256']==rev85['选本SHA256'] and batch['S0261']['分类']=='B','母稿未动')
    m116=read('memoirs-text-116.csv')
    require([r['非空白字符'] for r in m116]==['12006','12004','12007'] and m116[0]['归一SHA256']==m116[1]['归一SHA256'],'原稿与标点稿')
    require(m116[0]['SHA256']==orig85[2]['分件 SHA-256'],'原第三件')
    seg116=read('memoirs-parts-116.csv')
    require([int(r['原件起行']) for r in seg116]==[1,19,123,151,279] and seg116[-1]['原件止行']=='357','五段')
    require(sum(int(x['非空白字符'])for x in seg116)==12004,'标点稿分段')
    require([len(read(t+'-116.csv'))for t in ['memoirs','memoirs-annex','memoirs-project','memoirs-witnesses','pointers']]==[47,2,14,16,12],'116证据')
    m153,=[x for x in read('memoirs-116.csv') if x['第3件行']=='153']
    require(m153['原行SHA256']==m153['排印校读SHA256']==m153['试校SHA256'],'153保留原字')
    batch=by_id(read('review-117.csv'))
    rel117=by_id(read('release-additions-117.csv'))
    require(set(batch)==set(rel117)==set(e117) and batch['S0722']['分类']=='A','117核准')
    scope117=by_id(read('scope-117.csv'))
    require(set(scope117)==set(scope115)|set(rel117),'117转载范围')
    for k,x in rel117.items():
        require(x['选本SHA256']==batch[k]['存本SHA256']==scope117[k]['选本SHA256'] and x['公开范围']=='仅公开书目',k)
    ch=read('chapters-117.csv')
    require(len(ch)==1 and not read('annex-117.csv') and ch[0]['SHA256']==batch['S0722']['存本SHA256'],'117一件')
    require(ch[0]['非空白字符']=='3312' and ch[0]['止行']=='93' and len(read('names-117.csv'))==12,'117字数')
    para=read('fenghuang-paragraphs-117.csv')
    require([int(r['原帖段序']) for r in para]==[i for i in range(1,49)if i not in (8,46)] and [int(r['整理行']) for r in para]==list(range(3,94,2)),'117段序')
    require([r['原帖段序']for r in para if r['原段SHA256']!=r['转存段SHA256']]==['48'],'117末署')
    q118=by_id(read('queue-118.csv'))
    gallery=read('gallery-118.csv')
    require(set(q118)==set(q116) and all(r['118批末']=='待核' for r in q118.values()),'118待核')
    require({k for k,x in q118.items() if x['本批处理']!='沿用旧记录'}=={r['编号'] for r in gallery}==
            {'2159','2178','2218','2435','2625','2654','2804'},'118查图')
    require(len(gallery)==61 and len({r['文件名SHA256'] for r in gallery})==55 and all(re.fullmatch('[a-f0-9]{64}',r['文件名SHA256']) for r in gallery),'118图位')
    require(all(x['版本指纹']==q116[k]['版本指纹'] and x['底稿范围']==q116[k]['底稿范围'] for k,x in q118.items()),'118保留选本')
    ledger=by_id(read('ledger-119.csv'))
    require(Counter(x['项目音频'] for x in ledger.values())=={'是':249,'部分':7},'119音频范围')
    require(all(x['选本SHA256']==catalog[k]['存本SHA256'] and x['核对日']=='2027-01-01' for k,x in ledger.items()),'119选本')
    scope119=by_id(read('scope-119.csv'))
    require(set(scope119)==set(scope117) and {k for k,x in scope119.items() if x!=scope117[k]}=={'S0856'},'119转载范围')
    require(scope119['S0856']['署名']==catalog['S0856']['署名']=='汪涵（东莞义士转帖）' and scope119['S0856']['依据分类']=='原答明确禁止转载','119署名')
    require(len(read('search-119.csv'))==9,'119查档')
    batch=by_id(read('review-120.csv'))
    require(set(batch)==set(e120) and Counter(r['分类']for r in batch.values())=={'A':1,'B':1,'D':5},'120分类')
    require(batch['S0724']['分类']=='B' and batch['S0888']['分类']=='A','120核准')
    ch=read('chapters-120.csv')
    ax=read('annex-120.csv')
    require(len(ch)==28 and len(ax)==4 and sum(int(x['非空白字符'])for x in ch)==52180,'120分件')
    require(len(read('positions-120.csv'))==30 and len(read('names-120.csv'))==84,'120位置')
    for k,x in batch.items():
        pieces=[z for z in ch if z['编号']==k]
        require(len(pieces)==int(x['分件数']) and len([z for z in ax if z['编号']==k])==int(x['附录数']),k)
        require(sum(int(z['非空白字符']) for z in pieces)==int(x['非空白字符']) and x['存本SHA256']==e120[k]['整理SHA256'],k)
        require([int(z['顺序']) for z in pieces]==list(range(1,len(pieces)+1)),k)
    q120=by_id(read('queue-120.csv'))
    require(set(q120)==set(q118)|{'S0724'} and all(x['120批末']=='待核' for x in q120.values()),'120队列')
    require(set(by_id(read('scope-120.csv')))==set(scope119)|{'S0888'} and set(by_id(read('release-additions-120.csv')))=={'S0888'},'120转载')
    q121=by_id(read('queue-121.csv'))
    touched={k for k,x in q121.items()if x['本批处理']!='沿用旧记录'}
    require(set(q121)==set(q120) and len(touched)==24 and all(r['121批末']=='待核'for r in q121.values()),'121待核')
    require(touched=={x['编号']for x in read('wayback-121.csv')+read('snapshot-121.csv')},'121覆盖')
    require(all(x['版本指纹']==q120[k]['版本指纹'] and x['底稿范围']==q120[k]['底稿范围'] for k,x in q121.items()),'121保留选本')
    require(sum('HTTP 404' in x['结论'] for x in read('snapshot-121.csv'))==4,'121缺图')
    batch=by_id(read('review-122.csv'))
    require(set(batch)==set(e122) and all(x['分类']=='D' and x['可开始制作']=='否'for x in batch.values()),'122连载')
    ch=read('chapters-122.csv')
    ax=read('annex-122.csv')
    require(Counter(x['编号']for x in ch)=={'S0469':10,'S0560':22} and len(ax)==22 and sum(int(x['非空白字符'])for x in ch)==51060,'122分件')
    require(len(read('positions-122.csv'))==54 and len(read('names-122.csv'))==24,'122定位')
    require(len(read('images-122.csv'))==10 and len(read('reserved-122.csv'))==5,'122图文')
    require(len(read('wayback-leads-122.csv'))==28 and set(by_id(read('wiki-rights-122.csv')))==set(batch)|{'S0343'},'122查档')
    for k,x in batch.items():
        pieces=[z for z in ch if z['编号']==k]
        require(sum(int(z['非空白字符']) for z in pieces)==int(x['非空白字符']) and x['存本SHA256']==e122[k]['整理SHA256'],k)
        require([int(z['顺序']) for z in pieces]==list(range(1,len(pieces)+1)),k)
    q123=by_id(read('queue-123.csv'))
    require(set(q123)==set(q121) and {k for k,x in q123.items()if x['版本指纹']!=q121[k]['版本指纹']}=={'2159'},'123待核')
    require(q123['2159']['版本指纹']==e123['整理SHA256'][:12] and q123['2159']['123批末']=='待核','123校后')
    ch=read('chapters-123.csv')
    require([int(x['顺序'])for x in ch]==list(range(1,24)) and sum(int(x['非空白字符'])for x in ch)==38504,'123分章')
    require(len(read('annex-123.csv'))==7 and sum(int(x['非空白字符'])for x in read('annex-123.csv'))==2157,'123附录')
    require([len(read(z+'-123.csv')) for z in ('petn','petn22','petnimg')]==[23,20,7],'123定位')
    q124=by_id(read('queue-124.csv'))
    require(set(q124)==set(q123) and all(q124[k]['版本指纹']==x['版本指纹'] and q124[k]['124批末']=='待核' for k,x in q123.items()),'124待核')
    require({k for k,x in q124.items() if x['底稿依据']!=q123[k]['底稿依据']}=={'2804','2846','2889','2818','2324','2665','2318'},'124七篇')
    require([len(read(n+'-124.csv'))for n in ('huijipages','zhaogui','agui','masked')]==[8,27,87,17],'124图位与遮字')
    require(set(by_id(read('scope-125.csv')))==set(by_id(read('scope-120.csv')))|set(e125) and set(by_id(read('release-additions-125.csv')))==set(e125),'125转载范围')
    require(len(read('names-125.csv'))==36 and len(read('witnesses-125.csv'))==3,'125排重')
    for k,x in by_id(read('review-125.csv')).items():
        parts=[z for z in read('chapters-125.csv')if z['编号']==k]
        require(len(parts)==len([z for z in read('annex-125.csv')if z['编号']==k])==int(x['分件数'])==(3 if k=='S0890' else 1),k)
        require(x['分类']=='A' and sum(int(z['非空白字符'])for z in parts)==int(e125[k]['整理字符'])=={'S0889':136,'S0890':115,'S0891':220}[k],k)
    q126=by_id(read('queue-126.csv'))
    require(set(q126)==set(q124) and {k for k,x in q126.items() if x['底稿依据']!=q124[k]['底稿依据']}=={'2916','S0883','S0724'},'126待核')
    ch126=read('chapters-126.csv')
    require([int(x['顺序'])for x in ch126]==list(range(1,51)) and len({x['SHA256']for x in ch126})==50,'126章序')
    require([x['分件名']for x in ch126[22:]]==[x['题名']for x in read('gaps-007.csv')],'126题录')
    require(sum(int(x['非空白字符'])for x in ch126[22:])==133476 and sum(int(x['非空白字符'])for x in ch126)==256542,'126补档')
    require(len(read('annex-126.csv'))==5 and len(read('reserved-126.csv'))==8 and len(read('collation-126.csv'))==22,'126对读')
    require(len(read('lookup-126.csv'))==20 and sum(bool(x['快照'])for x in read('lookup-126.csv'))==9,'126旧页')
    require(by_id(read('review-126.csv'))['S0726']['分类']=='D','126连载')
    q127=by_id(read('queue-127.csv'))
    require(set(q127)==set(q126)-{'2278-06-02'} and all(x['127批末']=='待核'for x in q127.values()),'127待核')
    require({k for k,x in q127.items()if x['底稿依据']!=q126[k]['底稿依据']}=={'2294'},'127回查')
    require(set(by_id(read('scope-127.csv')))==set(by_id(read('scope-125.csv')))|{'2278-06-02'},'127公开范围')
    r127,=read('review-127.csv')
    require(r127['分类']=='A' and r127['存本SHA256']==e127['整理SHA256']==read('chapters-127.csv')[0]['SHA256'],'127选本')
    require([len(read(n+'-127.csv'))for n in ('chapters','annex','mahjong','boundaries','names')]==[1,0,5,18,12],'127校记')
    require(set(by_id(read('scope-128.csv')))==set(by_id(read('scope-127.csv')))|set(e128),'128转载范围')
    require(set(by_id(read('release-additions-128.csv')))==set(e128)==set(by_id(read('review-128.csv'))),'128核准')
    require([len(read(n+'-128.csv'))for n in ('chapters','annex','witnesses','names')]==[2,6,2,24],'128分件')
    require([int(x['非空白字符'])for x in read('chapters-128.csv')]==[637,195] and sum(int(x['非空白字符'])for x in read('annex-128.csv'))==278,'128字数')
    lookup129 = by_id(read('lookups-129.csv'))
    assert len(lookup129)==12 and set(lookup129)<=set(catalog)
    assert [sum(int(r[f]) for r in lookup129.values()) for f in ('段数','长段数','未整段命中')]==[8119,6984,15]
    assert len(read('variants-129.csv'))==16
    pictures129=read('picture-check-129.csv')
    assert len(pictures129)==13 and all(r['状态']=='404' for r in pictures129)
    require(set(by_id(read('scope-130.csv')))==set(by_id(read('scope-128.csv')))|{'2278-04'},'130转载范围')
    require(set(by_id(read('release-additions-130.csv')))==set(by_id(read('review-130.csv')))=={'2278-04'},'130核准')
    require([len(read(n+'-130.csv'))for n in ('chapters','annex','witnesses','names','align','overlap')]==[2,3,1,12,82,4],'130分件')
    require([int(x['非空白字符'])for x in read('chapters-130.csv')]==[2817,1036] and sum(int(x['非空白字符'])for x in read('annex-130.csv'))==142,'130字数')
    e131,=read('editions-131.csv')
    require(e131['编号']=='2278-06-03' and e131['整理字符']=='13093' and e131['整理SHA256']==checks['2278-06-03']['原存本SHA256'],'131选本')
    require([int(r['非空白字符']) for r in read('chapters-131.csv')]==[6842,6251] and sum(int(r['非空白字符']) for r in read('annex-131.csv'))==93,'131分件')
    require([int(r['总集行']) for r in read('align-131.csv')]==list(range(747,1194,2)),'131对照表')
    e132,=read('editions-132.csv')
    require(e132['编号']=='S0378-01' and e132['基线字符']=='2137' and e132['整理字符']=='2136','132校读')
    require(e132['整理SHA256']==checks['S0378-01']['原存本SHA256']==read('chapters-132.csv')[0]['SHA256'],'132指纹')
    require(set(by_id(read('scope-132.csv')))==set(by_id(read('scope-130.csv')))|{'S0378-01'},'132范围')
    q132=by_id(read('queue-132.csv'))
    require(set(q132)==set(q127) and {k for k,r in q132.items() if r['本批处理']!='沿用旧记录'}=={'S0378','2575'},'132待核')
    require([r['110行'] for r in read('coffee-132.csv') if r['原字']]==['3','37'] and sum(int(r['非空白字符'])for r in read('annex-132.csv'))==189,'132校记')
    e133=by_id(read('editions-133.csv'))
    require(set(e133)=={'S0894','S0895'} and all(x['整理SHA256']==checks[k]['原存本SHA256']for k,x in e133.items()),'133选本')
    require(set(by_id(read('scope-133.csv')))==set(by_id(read('scope-132.csv')))|set(e133),'133范围')
    require([int(x['非空白字符'])for x in read('chapters-133.csv')]==[50,69,81,74,246] and sum(int(x['非空白字符'])for x in read('annex-133.csv'))==299,'133分件')
    s134=read('snapshots-134.csv')
    require(len(s134)==12 and sum(bool(r['快照'])for r in s134)==7 and sum(int(r['长段数'] or 0)for r in s134)==4019,'134快照')
    require(len(read('volume-134.csv'))==29 and len(read('image-refs-134.csv'))==10 and all(r['状态']=='404' for r in read('image-refs-134.csv')),'134异文及图位')
    d135=by_id(read('directory-135.csv'))
    require(len(d135)==58 and sum(x['目录状态']=='完结' for x in d135.values())==13 and sum(x['署名核对']=='同署'for x in d135.values())==48,'135目录对照')
    q136=by_id(read('queue-136.csv'))
    require(set(q136)==set(q132)-{'S0877'} and len(q136)==55,'136待核')
    require(set(by_id(read('scope-136.csv')))==set(by_id(read('scope-133.csv')))|{'S0877'},'136转载范围')
    require(read('chapters-136.csv')==[x for x in read('chapters-104.csv')if x['编号']=='S0877']and len(read('readings-136.csv'))==16,'136原件')
    require(read('editions-136.csv')==[e104['S0877']] and read('review-136.csv')[0]['分类']=='A','136原字')
    e137,=read('editions-137.csv')
    require(e137['编号']=='N0004-13' and e137['基线字符']=='12995' and e137['整理字符']=='12998' and e137['整理SHA256']==checks['N0004-13']['原存本SHA256'],'137选本')
    require(set(by_id(read('scope-137.csv')))==set(by_id(read('scope-136.csv')))|{'N0004-13'},'137范围')
    require(len(read('chapters-137.csv'))==6 and sum(int(x['非空白字符'])for x in read('annex-137.csv'))==170,'137分件')
    e138=by_id(read('editions-138.csv'))
    require(set(e138)=={'S0042','S0258'} and all(x['整理SHA256']==checks[k]['原存本SHA256'] for k,x in e138.items()),'138指纹')
    require(len(read('chapters-138.csv'))==16 and len(read('annex-138.csv'))==13 and sum(int(z['非空白字符'])for z in read('chapters-138.csv'))==44810,'138连载')
    q139=by_id(read('queue-139.csv'))
    require(set(q139)==set(q136) and {k for k,x in q139.items() if x['底稿依据']!=q136[k]['底稿依据']}=={'2395','S0049'},'139待核')
    require('《澳宋四百年》仍两处双星' in q139['2395']['底稿依据'] and len(read('heading-139.csv'))==86,'139题签')
    require(sum(int(x['非空白字符'])for x in read('epilogues-139.csv'))==17977,'139尾声')
    pairs140=by_id(read('wiki-pairs-140.csv'))
    require(set(pairs140)=={'S0857','S0679','S0730'} and pairs140['S0857']['已有项目']=='S0856' and pairs140['S0679']['已有项目']=='2182第3件','140同题比对')
    q141=by_id(read('queue-141.csv'))
    require(set(q141)==set(q139) and {k for k,x in q141.items() if x['底稿依据']!=q139[k]['底稿依据']}==set('S0638 S0183 S0635 S0585 S0633 S0358 S0738 S0601'.split()),'141八篇')
    require(len(read('lamp-141.csv'))==len(read('recheck-141.csv'))==7 and [r['校字']for r in read('trials-141.csv')]==['除','应'],'141校证')
    e142=by_id(read('editions-142.csv'))
    require(set(e142)=={'S0508','S0515'} and all(x['整理SHA256']==checks[k]['原存本SHA256'] for k,x in e142.items()),'142指纹')
    require(Counter(x['编号']for x in read('chapters-142.csv'))=={'S0508':7,'S0515':38} and len(read('annex-142.csv'))==7 and sum(int(z['非空白字符'])for z in read('chapters-142.csv'))==148838,'142连载')
    q143=by_id(read('queue-143.csv'))
    require(set(q143)==set(q141)|{'S0739'} and q143['S0739']['分类']=='B' and q143['S0739']['版本指纹']=='e072a512edcc','143待核')
    require(len(read('lamp-143.csv'))==12 and len(read('volumes-143.csv'))==8,'143分卷')
    e144=by_id(read('editions-144.csv'))
    require(set(e144)=={'S0555','S0816','S0858'} and all(x['整理SHA256']==checks[k]['原存本SHA256']for k,x in e144.items()),'144指纹')
    require(Counter(x['编号']for x in read('chapters-144.csv'))=={'S0555':2,'S0816':1,'S0858':3} and len(read('annex-144.csv'))==5 and sum(int(z['非空白字符'])for z in read('chapters-144.csv'))==11805,'144分件')
    require(set(by_id(read('scope-144.csv')))==set(by_id(read('scope-137.csv')))|{'S0816'},'144转载核查')
    require(len(read('queries-144.csv'))==36 and sum(bool(x['快照UTC'])for x in read('queries-144.csv'))==10,'144回执')
    e145=by_id(read('editions-145.csv'))
    require(set(e145)=={'S0826','S0828'} and all(x['整理SHA256']==checks[k]['原存本SHA256']for k,x in e145.items()),'145指纹')
    require(Counter(x['编号']for x in read('chapters-145.csv'))=={'S0826':2,'S0828':1} and not read('annex-145.csv') and sum(int(z['非空白字符'])for z in read('chapters-145.csv'))==3079,'145分件')
    require(set(by_id(read('scope-145.csv')))==set(by_id(read('scope-144.csv')))|set(e145),'145转载核查')
    require(sum(int(z['归一命中并集'])for z in read('overlap-145.csv'))==int(checks['S0826']['正篇覆盖'])==488,'145引文')
    q146=by_id(read('queue-146.csv'))
    require(set(q146)==set(q143) and {k for k,x in q146.items() if x['底稿依据']!=q143[k]['底稿依据']}=={'S0294','S0600','S0768'},'146待核')
    require(all(q146[k]['版本指纹']==q143[k]['版本指纹'] for k in q146) and set(by_id(read('originals-146.csv')))=={'S0826','S0828','S0768'},'146指纹与回执')
    e147=by_id(read('editions-147.csv'))
    require(set(e147)=={'S0855','S0859'} and all(x['整理SHA256']==checks[k]['原存本SHA256']for k,x in e147.items()),'147指纹')
    require(Counter(x['编号']for x in read('chapters-147.csv'))=={'S0855':9,'S0859':6} and len(read('annex-147.csv'))==5 and sum(int(z['非空白字符'])for z in read('chapters-147.csv'))==11493,'147分件')
    require(set(by_id(read('scope-147.csv')))==set(by_id(read('scope-145.csv')))|set(e147) and len(read('wiki-books-147.csv'))==3,'147转载及异版')
    e148=by_id(read('editions-148.csv'))
    require(set(e148)=={'S0675','S0677','S0678','S0831'} and all(x['整理SHA256']==checks[k]['原存本SHA256']for k,x in e148.items()),'148指纹')
    require(Counter(x['编号']for x in read('chapters-148.csv'))=={'S0675':6,'S0677':3,'S0678':1,'S0831':2} and len(read('annex-148.csv'))==2 and sum(int(z['非空白字符'])for z in read('chapters-148.csv'))==15732,'148分件')
    require(int(e148['S0675']['基线字符'])-int(e148['S0675']['整理字符'])==156 and len(read('cheng-pairs-148.csv'))==11,'148重段与异署')
    q149=by_id(read('queue-149.csv'))
    require(set(q149)==set(q146)-{'S0883'} and len(q149)==55,'149待核')
    require(set(by_id(read('scope-149.csv')))==set(by_id(read('scope-147.csv')))|{'S0883'},'149转载范围')
    require(read('editions-149.csv')==[e110['S0883']] and len(read('bird-149.csv'))==7 and read('review-149.csv')[0]['分类']=='A','149原字')
    e150,=read('editions-150.csv')
    require(e150['编号']=='S0896' and e150['整理SHA256']==checks['S0896']['原存本SHA256'] and e150['整理字符']=='4228','150选本')
    require(len(read('chapters-150.csv'))==5 and len(read('annex-150.csv'))==1 and len(read('hailing-edits-150.csv'))==15,'150分件及订正')
    require(set(by_id(read('scope-150.csv')))==set(by_id(read('scope-149.csv')))|{'S0896'},'150转载范围')
    e151,=read('editions-151.csv')
    require(e151['编号']=='S0897' and e151['整理SHA256']==checks['S0897']['原存本SHA256'] and e151['整理字符']=='11306','151指纹')
    require(len(read('chapters-151.csv'))==4 and len(read('annex-151.csv'))==5 and len(read('orange-reserved-151.csv'))==6,'151分件')
    q151=by_id(read('queue-151.csv'))
    require(set(q151)==set(q149)|{'S0897'} and q151['S0897']['分类']=='B','151新增待核')
    e152=by_id(read('editions-152.csv'))
    require(set(e152)==set('S0898 S0899 S0900 S0901 S0733-01 S0733-02'.split()) and all(x['整理SHA256']==checks[k]['原存本SHA256']for k,x in e152.items()),'152指纹')
    require(len(read('chapters-152.csv'))==9 and len(read('annex-152.csv'))==1 and sum(int(x['非空白字符'])for x in read('chapters-152.csv'))==11282,'152分件')
    require(set(by_id(read('scope-152.csv')))==set(by_id(read('scope-150.csv')))|(set(e152)-{'S0733-01'}),'152转载范围')
    require(len(read('queries-152.csv'))==11 and sum(bool(r['快照UTC'])for r in read('queries-152.csv'))==8 and len(read('overlap-152.csv'))==5,'152回执和对照')
    e153=by_id(read('editions-153.csv'))
    require(set(e153)==set('S0905 S0906 S0907-01 S0907-02'.split()) and all(x['整理SHA256']==checks[k]['原存本SHA256'] for k,x in e153.items()),'153指纹')
    require(len(read('chapters-153.csv'))==7 and len(read('annex-153.csv'))==1 and sum(int(x['非空白字符'])for x in read('chapters-153.csv'))==5755,'153分件')
    require(len(read('variants-153.csv'))==32 and sum(x['原页位置']=='议员反应'for x in read('voices-153.csv'))==43,'153对照')
    require(set(by_id(read('scope-153.csv')))==set(by_id(read('scope-152.csv')))|{'S0905','S0906'},'153转载范围')
    q153=by_id(read('queue-153.csv'))
    require(set(q153)==set(q151)|{'S0907-02'},'153待核')
    q154=by_id(read('queue-154.csv'))
    require(set(q154)==set(q153) and {k for k,x in q154.items() if x['底稿依据']!=q153[k]['底稿依据']}=={'S0049','S0897','S0768','S0907-02'},'154待核依据')
    require(all(q154[k]['版本指纹']==q153[k]['版本指纹'] for k in q154) and len(read('orange-edits-154.csv'))==4 and len(read('crosspages-154.csv'))==112,'154指纹与对照')
    e155,=read('editions-155.csv')
    require(e155['编号']=='N0005-01' and e155['整理SHA256']==checks['N0005-01']['原存本SHA256'] and e155['整理字符']=='2436','155讲演')
    require(len(read('dream-pairs-155.csv'))==42 and len(read('dream-reserved-155.csv'))==2,'155讲演和新闻位置')
    q155=by_id(read('queue-155.csv'))
    require(set(q155)==set(q154)|{'N0005-01'},'155新增待核')
    e156,=read('editions-156.csv')
    require(e156['编号']=='S0908' and e156['基线字符']=='3572' and e156['整理字符']=='3573' and e156['整理SHA256']==checks['S0908']['原存本SHA256'],'156引号')
    require(len(read('quotes-156.csv'))==10 and len(read('other-156.csv'))==942 and len(read('queries-156.csv'))==19,'156校记与查档')
    require(set(by_id(read('scope-156.csv')))==set(by_id(read('scope-153.csv')))|{'S0908'},'156范围')
    require(len(read('branch-lines-157.csv'))==630 and len(read('branches-157.csv'))==8,'157双线')
    require({x['编号']for x in read('names-157.csv')}=={'2309'},'157制作清单')
    q158=by_id(read('queue-158.csv'))
    require(set(q158)==set(q155) and {k for k,x in q158.items() if x['底稿依据']!=q155[k]['底稿依据']}=={'2314'},'158待核依据')
    require(all(q158[k]['版本指纹']==q155[k]['版本指纹']for k in q158) and len(read('gbk-edits-158.csv'))==6 and len(read('gbk-controls-158.csv'))==9,'158试校范围')
    a159=by_id(read('aliases-159.csv'))
    w159=by_id(read('aliases-query-159.csv'))
    require(set(w159)==set('S0073 S0465 S0556 S0571 S0587 S0203'.split()) and set(a159)==set(w159)|{'S0581','S0633'},'159异题')
    require(all(a159[k]['灰机序']==x['灰机序'] and a159[k]['官坛入口']==catalog[k]['来源']for k,x in w159.items()),'159入口')
    require(len(read('post-audit-159.csv'))==6 and all(x['492条同平台原发号命中数']=='0' for x in read('post-audit-159.csv')),'159原发号')
    require(len(read('page-pairs-160.csv'))==41 and len(read('page-files-160.csv'))==4,'160配画及附记')
    require(set(by_id(read('page-rights-160.csv')))=={'2701','2372','S0905','S0906','S0908'},'160转载范围')
    e161,=read('editions-161.csv')
    require(e161['编号']=='S0465' and e161['整理SHA256']==checks['S0465']['原存本SHA256'] and e161['整理字符']=='36553','161修订版')
    require(len(read('chapters-161.csv'))==17 and len(read('annex-161.csv'))==4 and len(read('punctuation-161.csv'))==53,'161分章与校记')
    require(len(read('old-parts-161.csv'))==20 and sum(int(x['初版命中并集'])for x in read('parallel-161.csv'))==10834,'161初版分件')
    q162=by_id(read('queue-162.csv'))
    require(set(q162)==set(q158) and {k for k,x in q162.items() if x['底稿依据']!=q158[k]['底稿依据']}=={'2178','2654','2804'},'162待核依据')
    require(all(q162[k]['版本指纹']==q158[k]['版本指纹']for k in q162) and len(read('pixel-targets-162.csv'))==6 and len(read('pixel-exclusions-162.csv'))==5,'162六处图位')
    e163,=read('editions-163.csv')
    require(e163['编号']=='S0910' and e163['整理字符']=='992' and e163['整理SHA256']==checks['S0910']['原存本SHA256'],'163兰度三则')
    require(len(read('positions-163.csv'))==6 and len(read('queries-163.csv'))==22 and sum(bool(x['快照UTC'])for x in read('queries-163.csv'))==12,'163分题与存页')
    require(set(by_id(read('scope-163.csv')))==set(by_id(read('scope-156.csv')))|{'S0910'},'163范围')
    e164=by_id(read('editions-164.csv'))
    require(set(e164)=={'S0911','S0912'} and all(v['整理SHA256']==checks[k]['原存本SHA256']for k,v in e164.items()),'164指纹')
    require(e164['S0912']['整理字符']=='2664' and e164['S0911']['整理字符']=='7110' and len(read('marks-164.csv'))==5 and len(read('stone-164.csv'))==10,'164校记')
    require(set(by_id(read('scope-164.csv')))==set(by_id(read('scope-163.csv')))|{'S0912'},'164范围')
    q165=by_id(read('queue-165.csv'))
    require(set(q165)==set(q162) and {k for k,x in q165.items() if x['底稿依据']!=q162[k]['底稿依据']}=={'S0443','S0863'},'165待核依据')
    require(all(q165[k]['版本指纹']==q162[k]['版本指纹']for k in q165) and len(read('breaks-165.csv'))==28 and len(read('mo-edits-165.csv'))==7,'165复核')
    l165=read('byline-165.csv')
    require(len(l165)==93 and len({x['编号']for x in l165})==79 and len({x['原发或转载回链']for x in l165})==81,'165旧页回链')
    require(all(by_id(read('scope-163.csv'))[x['编号']]['选本SHA256']==x['选本SHA256']for x in l165),'165回链版本')
    q166=by_id(read('queue-166.csv'))
    require(set(q166)==set(q165) and {k for k in q166 if q166[k]['底稿依据']!=q165[k]['底稿依据']}=={'S0443'},'166待核')
    require(len(read('wharf-166.csv'))==10 and sum(int(x['归一字数'])for x in read('wharf-166.csv'))==39127,'166旱码头')
    require(len(read('receipts-166.csv'))==12 and set(by_id(read('leads-166.csv')))==set('S0913 S0914 S0915 S0916 S0917'.split()),'166题录及回执')
    q167=by_id(read('queue-167.csv'))
    require(set(q167)==set(q166)and {k for k in q167 if q167[k]['底稿依据']!=q166[k]['底稿依据']}=={'2460-25','2599'},'167原帖依据')
    e167=by_id(read('editions-167.csv'))
    require(set(e167)=={'2772','2508'} and all(r['整理SHA256']==checks[k]['原存本SHA256'] for k,r in e167.items()),'167选本')
    require(len(read('edits-167.csv'))==14 and len(read('annex-167.csv'))==6 and len(read('chapters-167.csv'))==38,'167分件')
    require(sum(int(r['非空白字符'])for r in read('chapters-167.csv') if r['编号']=='2772'and int(r['顺序'])>=10)==20698,'167新增五节')
    q168=by_id(read('queue-168.csv'))
    vv168=read('variants-168.csv')
    require(set(q168)==set(q167)and {k for k in q168 if q168[k]['底稿依据']!=q167[k]['底稿依据']}=={x['编号'] for x in vv168},'168八篇依据')
    require(len(vv168)==70 and len({(x['编号'],x['疑点行'],x['疑点列'])for x in vv168})==34,'168存疑位置')
    rows168=read('counterpart-168.csv')
    require(len(rows168)==58 and len({x['编号']for x in rows168})==28,'168完整同文')
    e169=by_id(read('editions-169.csv'))
    require(set(e169)=={'2049','2094'} and all(r['整理SHA256']==checks[k]['原存本SHA256'] for k,r in e169.items()),'169选本')
    for name,n in [('edits',136),('annex',6),('chapters',45),('images',46),('nodes',1116),('related-parts',14),('related-quotes',7),('media',4)]:
        require(len(read(name+'-169.csv'))==n,'169'+name)
    e170=by_id(read('editions-170.csv'))
    require(set(e170)=={'2045','2068','2073','2076'} and all(r['整理SHA256']==checks[k]['原存本SHA256'] for k,r in e170.items()),'170选本')
    q170=by_id(read('queue-170.csv'))
    require(set(q170)==set(q168) and {k for k in q170 if q170[k]['底稿依据']!=q168[k]['底稿依据']}=={'S0724','S0635','2575'},'170代号')
    for name,n in [('edits',74),('annex',1),('chapters',32),('ranges',2),('nodes',351),('origins',6),('postmarks',57),('labels',18)]:
        require(len(read(name+'-170.csv'))==n,'170'+name)
    g171=read('ranges-171.csv')
    require(len(g171)==79 and {r['编号']for r in g171}=={'S0063','S0164','S0401','S0432','2077','2106','2192','2619'},'171八部')
    require(len(read('east-171.csv'))==9 and sum(int(x['归一长度'])for x in read('east-171.csv')if x['分区']=='正文')==13390,'171东江镇')
    require(len(read('genres-171.csv'))==4 and len(read('receipts-171.csv'))==25,'171存页')
    e172,=read('editions-172.csv')
    require(e172['编号']=='2178-11' and e172['整理字符']=='524' and e172['整理SHA256']==checks['2178-11']['原存本SHA256'],'172选本')
    q172=by_id(read('queue-172.csv'))
    require(set(q172)==set(q170) and {k for k in q172 if q172[k]['底稿依据']!=q170[k]['底稿依据']}=={'2178'},'172母集')
    require(set(by_id(read('scope-172.csv')))==set(by_id(read('scope-164.csv')))|{'2178-11'},'172转载范围')
    fol172=read('three-coverage-172.csv')
    require(len(fol172)==95 and sum(bool(r['选本'])for r in fol172)==41 and {int(r['原序位'])for r in fol172 if r['选本']=='2178-11'}=={11,12,20,28,48},'172题序')
    require(len(read('chapters-172.csv'))==5 and len(read('annex-172.csv'))==1 and len(read('three-overlap-172.csv'))==28,'172分件')
    q173=by_id(read('queue-173.csv'))
    s173=by_id(read('slots-173.csv'))
    require(set(q173)==set(q172) and {k for k in q173 if q173[k]['底稿依据']!=q172[k]['底稿依据']}==set(s173),'173原位')
    require(len(s173)==23 and sum(int(r['原正文分件数'])for r in s173.values())==345 and all(r['未唯一对齐行数']=='0'for r in s173.values()),'173分件')
    p173=read('places-173.csv')
    require(len(p173)==113 and len({r['固定阅读位置']for r in p173})==56 and sum(r['比较']=='逐字同'for r in p173)==104,'173定位')
    require(sum(x['回执批次']=='173'for x in read('receipts-173.csv'))==17 and len(read('title-173.csv'))==10,'173查档')
    q174=by_id(read('queue-174.csv'))
    rec174=by_id(read('receipts-174.csv'))
    require(set(q174)==set(q173) and {k for k in q174 if q174[k]['底稿依据']!=q173[k]['底稿依据']}==set(rec174),'174待核')
    require(len(rec174)==8 and sum(int(r['处数']) for r in rec174.values())==17,'174查档')
    for k,r in rec174.items():
        loc=[p for p in p173 if p['编号']==k and p['固定阅读位置'].split('#')[0]==r['原入口']]
        require(len(loc)==int(r['处数']) and '、'.join(dict.fromkeys(p['固定阅读位置'].split('#pid')[1] for p in loc))==r['固定发文号'],'174原发页'+k)
    cross174=read('postranges-174.csv')
    require(len(cross174)==81 and len({r['固定发文号'] for r in cross174})==80 and len({r['编号'] for r in cross174})==11,'174跨帖')
    e175=by_id(read('editions-175.csv'))
    require(set(e175)=={'2382','2085','2104','2126'} and all(r['整理SHA256']==checks[k]['原存本SHA256'] for k,r in e175.items()),'175选本')
    for name,n in [('edits',85),('annex',2),('chapters',43),('ranges',31),('nodes',1544),('origins',4),('figures',25)]:
        require(len(read(name+'-175.csv'))==n,'175'+name)
    require(sum(int(r['非空白字符']) for r in read('chapters-175.csv'))==110444 and checks['2104']['正篇覆盖']=='934','175正文与同文')
    e176,=read('editions-176.csv')
    require(e176['编号']=='2178-10' and e176['整理字符']=='305' and e176['整理SHA256']==checks['2178-10']['原存本SHA256'],'176选本')
    q176=by_id(read('queue-176.csv'))
    require(set(q176)==set(q174) and {k for k in q176 if q176[k]['底稿依据']!=q174[k]['底稿依据']}=={'2178','S0644'},'176母集及合集')
    require(set(by_id(read('scope-176.csv')))==set(by_id(read('scope-172.csv')))|{'2178-10'},'176转载范围')
    fol176=read('trade-coverage-176.csv')
    require(len(fol176)==95 and sum(bool(r['选本'])for r in fol176)==43 and {int(r['原序位'])for r in fol176 if r['选本']=='2178-10'}=={10,58},'176题序')
    require(len(read('chapters-176.csv'))==2 and not read('annex-176.csv') and len(read('trade-overlap-176.csv'))==30,'176分件')
    require(len(read('mastheads-176.csv'))==69 and len({r['编号'] for r in read('mastheads-176.csv')})==68,'176署名')
    e177=by_id(read('editions-177.csv'))
    require(set(e177)=={'2152','2171','2176','2209'} and all(r['整理SHA256']==checks[k]['原存本SHA256'] for k,r in e177.items()),'177选本')
    for name,n in [('edits',21),('annex',4),('chapters',22),('ranges',5),('nodes',609),('origins',4)]:
        require(len(read(name+'-177.csv'))==n,'177'+name)
    require(sum(int(r['非空白字符']) for r in read('chapters-177.csv'))==50073 and checks['2171']['正篇覆盖']=='41' and checks['2209']['正篇覆盖']=='15','177正文与同文')
    q178=by_id(read('queue-178.csv'))
    require(set(q178)==set(q176) and {k for k in q178 if q178[k]['底稿依据']!=q176[k]['底稿依据']}=={'2575'},'178待核')
    require(len(read('return-178.csv'))==19 and len(read('byline-178.csv'))==3,'178校勘')
    require(len(read('receipts-178.csv'))==17 and len(read('branch-178.csv'))==3,'178存页')
    toc178=read('toc-178.csv')
    require(len(toc178)==186 and len({r['编号'] for r in toc178})==70,'178分件出处')
    e179,=read('editions-179.csv')
    require(e179['编号']=='N0004-24' and e179['整理字符']=='2978' and e179['基线字符']=='2977' and e179['整理SHA256']==checks['N0004-24']['原存本SHA256'],'179选本')
    require(set(by_id(read('scope-179.csv')))==set(by_id(read('scope-176.csv')))|{'N0004-24'},'179转载范围')
    require([x['发文号']for x in read('guangzhou-179.csv')]==['10808163','10808169','10808179','10808194','10808196'],'179发文顺序')
    require([x['最长同文'] for x in read('paired-179.csv')]==['8','7','560','1792','7'],'179异版')
    require(len(read('edits-179.csv'))==3 and len(read('chapters-179.csv'))==len(read('annex-179.csv'))==2,'179分件')
    e180=by_id(read('editions-180.csv'))
    require(set(e180)=={'2147','2202'} and all(r['整理SHA256']==checks[k]['原存本SHA256'] for k,r in e180.items()),'180选本')
    for name,n in [('edits',48),('annex',4),('chapters',7),('ranges',8),('nodes',535),('origins',2),('calls',8),('serial',21),('versions5',37),('annexlinks',170)]:
        require(len(read(name+'-180.csv'))==n,'180'+name)
    require(sum(int(r['非空白字符'])for r in read('chapters-180.csv'))==36171 and sum(r['对比']=='逐字同' for r in read('versions5-180.csv'))==29,'180正文及短版')
    q180=by_id(read('queue-180.csv'))
    require(set(q180)==set(q178) and {k for k in q180 if q180[k]['底稿依据']!=q178[k]['底稿依据']}=={'2159'},'180复核')
    require(len({(r['编号'],r['附录序号'])for r in read('annexlinks-180.csv')})==168,'180附录补链')
    e181,=read('editions-181.csv')
    require(e181['编号']=='S0918' and e181['整理字符']=='377' and e181['整理SHA256']==checks['S0918']['原存本SHA256'],'181选本')
    require(set(by_id(read('scope-181.csv')))==set(by_id(read('scope-179.csv')))|{'S0918'},'181转载范围')
    require([x['发文号']for x in read('posts-181.csv')]==['11142887','11143239','11143355'],'181发文')
    require([x['归一最长同文']for x in read('comparisons-181.csv')]==['4','3','7','3'],'181同文')
    require(len(read('chapters-181.csv'))==len(read('picture-181.csv'))==1 and len(read('annex-181.csv'))==2,'181分件')
    e182,=read('editions-182.csv')
    require(e182['编号']=='S0919' and e182['整理字符']=='367' and e182['整理SHA256']==checks['S0919']['原存本SHA256'],'182选本')
    require(set(by_id(read('scope-182.csv')))==set(by_id(read('scope-181.csv')))|{'S0919'},'182转载范围')
    require([x['发文号']for x in read('posts-182.csv')]==['10833998','10383920'],'182发文')
    require(len(read('chapters-182.csv'))==len(read('annex-182.csv'))==len(read('variant-182.csv'))==1,'182两段及版本对照')
    q182=by_id(read('queue-182.csv'))
    require(set(q182)==set(q180) and {k for k in q182 if q182[k]['底稿依据']!=q180[k]['底稿依据']}=={'2460-25'},'182问号')
    require(len(read('dialogue-182.csv'))==7 and len(read('figures-182.csv'))==107 and len(read('meeting-182.csv'))==16,'182出处')
    e183=by_id(read('editions-183.csv'))
    require(set(e183)=={'2239','2436','2856','2429','2900','2819'} and all(r['整理SHA256']==checks[k]['原存本SHA256'] for k,r in e183.items()),'183选本')
    for name,n in [('edits',23),('annex',7),('chapters',33),('ranges',13),('nodes',624),('origins',19),('transfer',82)]:
        require(len(read(name+'-183.csv'))==n,'183'+name)
    require(sum(int(r['非空白字符']) for r in read('chapters-183.csv'))==59090 and checks['2239']['正篇覆盖']=='2456' and checks['2819']['正篇覆盖']=='149','183正文与同文')
    e184,=read('editions-184.csv')
    require(e184['编号']=='S0920' and e184['整理字符']=='304' and e184['整理SHA256']==checks['S0920']['原存本SHA256'],'184选本')
    require(set(by_id(read('scope-184.csv')))==set(by_id(read('scope-182.csv')))|{'S0920'},'184转载范围')
    require(len(read('posts-184.csv'))==12 and len(read('chapters-184.csv'))==2 and not read('annex-184.csv'),'184发文')
    q184=by_id(read('queue-184.csv'))
    require(set(q184)==set(q182) and {k for k in q184 if q184[k]['底稿依据']!=q182[k]['底稿依据']}=={'S0600'},'184学社')
    require(len(read('society-184.csv'))==40 and len(read('sections-184.csv'))==20 and '同作者 S0171 有已制记录' not in catalog['S0204']['复核说明'],'184同署核查')
    e185=by_id(read('editions-185.csv'))
    require(set(e185)=={'2814-18','2873'} and all(r['整理SHA256']==checks[k]['原存本SHA256'] for k,r in e185.items()),'185选本')
    for name,n in [('edits',28),('chapters',3),('annex',5),('moves',24),('posts',7),('nodes',50),('afterword',14),('bounds',4),('proposal',6)]:
        require(len(read(name+'-185.csv'))==n,'185'+name)
    require(sum(int(r['非空白字符']) for r in read('chapters-185.csv'))==6783 and checks['2873']['正篇覆盖']=='1061','185核字')
    q185=by_id(read('queue-185.csv'))
    require(set(q185)==set(q184) and {k for k in q185 if q184[k]['底稿依据']!=q185[k]['底稿依据']}=={'2599'},'185船期')
    e186=by_id(read('editions-186.csv'))
    require(set(e186)=={'S0922','F22-02'} and all(x['整理SHA256']==checks[k]['原存本SHA256'] for k,x in e186.items()),'186原件核合')
    require(set(by_id(read('scope-186.csv')))==set(by_id(read('scope-184.csv')))|set(e186),'186转载范围')
    for name,n in [('chapters',2),('edits',3),('sources',3),('nodes',24),('pamphlet',5),('letter',17)]:
        require(len(read(name+'-186.csv'))==n,'186'+name)
    require(sum(int(r['非空白字符'])for r in read('chapters-186.csv'))==998,'186计字')
    q186=by_id(read('queue-186.csv'))
    require(set(q186)==set(q185) and {k for k in q186 if q186[k]['底稿依据']!=q185[k]['底稿依据']}=={'S0907-02'},'186人名核查')
    e187,=read('editions-187.csv')
    require(e187['编号']=='2178-06' and e187['整理字符']=='147' and e187['整理SHA256']==checks['2178-06']['原存本SHA256'],'187选本')
    q187=by_id(read('queue-187.csv'))
    require(set(q187)==set(q186) and {k for k in q187 if q187[k]['底稿依据']!=q186[k]['底稿依据']}=={'2178'},'187母集')
    require(set(by_id(read('scope-187.csv')))==set(by_id(read('scope-186.csv')))|{'2178-06'},'187转载范围')
    fol187=read('battle-coverage-187.csv')
    require(len(fol187)==95 and sum(bool(r['选本'])for r in fol187)==44 and {int(r['原序位'])for r in fol187 if r['选本']=='2178-06'}=={6},'187题序')
    require(len(read('chapters-187.csv'))==1 and not read('annex-187.csv') and len(read('battle-overlap-187.csv'))==33,'187分件')
    require(len(read('pair-sources-187.csv'))==4 and len(read('pair-187.csv'))==12,'187存页')
    e188=by_id(read('editions-188.csv'))
    require(set(e188)=={'2486','2350','2457','2536'} and all(r['整理SHA256']==checks[k]['原存本SHA256'] for k,r in e188.items()),'188选本')
    for name,n in [('edits',20),('annex',2),('chapters',9),('ranges',51),('nodes',161),('links',5),('origins',12),('titles',2)]:
        require(len(read(name+'-188.csv'))==n,'188'+name)
    require(sum(int(r['非空白字符'])for r in read('chapters-188.csv'))==12629 and checks['2457']['正篇覆盖']=='128','188正文与同文')
    q188=by_id(read('queue-188.csv'))
    require(set(q188)==set(q187) and {k for k in q188 if q188[k]['底稿依据']!=q187[k]['底稿依据']}=={'S0897','2575'},'188待核')
    r189=by_id(read('receipts-189.csv'))
    require(len(r189)==8 and len(original.intersection(r189))==6 and all(catalog[k]['来源']==r['原入口']+('#pid'+r['固定发文号']if r['固定发文号']else '')for k,r in r189.items()),'189查档页')
    h189=read('headings-189.csv')
    require(len(h189)==41 and len({r['编号']for r in h189})==10,'189题名定位')
    a189=read('author-189.csv')
    require(len(a189)==15 and sum(r['参照编号']=='2010'for r in a189)==10 and max(int(r['最长连续归一字数'])for r in a189)==6,'189同署')
    e190,=read('editions-190.csv')
    require(e190['编号']=='S0049-39' and e190['整理字符']=='17977' and e190['整理SHA256']==checks['S0049-39']['原存本SHA256'],'190选本')
    q190=by_id(read('queue-190.csv'))
    require(set(q190)==set(q188) and {k for k in q190 if q190[k]['底稿依据']!=q188[k]['底稿依据']}=={'S0049'},'190母号')
    require(set(by_id(read('scope-190.csv')))==set(by_id(read('scope-187.csv')))|{'S0049-39'},'190转载范围')
    f190=read('epilogues-190.csv')
    require(len(f190)==41 and [r['发文号']for r in f190 if r['范围']=='S0049-39']==['532648929','532648953','532648987'],'190发文范围')
    require(sum(int(r['非空白字符'])for r in read('chapters-190.csv'))==17977 and checks['S0049-39']['正篇覆盖']=='21','190分章')
    e191=by_id(read('editions-191.csv'))
    require(set(e191)=={'2412','2694','2848'} and all(r['整理SHA256']==checks[k]['原存本SHA256']for k,r in e191.items()),'191旧卷')
    for name,n in [('chapters',17),('annex',3),('links',6),('edits',5),('ranges',9),('nodes',383)]:
        require(len(read(name+'-191.csv'))==n,'191'+name)
    require(sum(int(r['非空白字符'])for r in read('chapters-191.csv'))==39645 and checks['2412']['正篇覆盖']=='188','191正文')
    require([r['旧稿范围']for r in read('positions-191.csv')if r['编号']=='2412'and r['顺序']=='7']==['263–303'],'191第七章')
    e192,=read('editions-192.csv')
    require(e192['编号']=='2473' and e192['整理SHA256']==checks['2473']['原存本SHA256'],'192旧卷')
    for name,n in [('chapters',8),('links',1),('edits',64),('ranges',17),('nodes',643),('origins',6),('contexts',14)]:
        require(len(read(name+'-192.csv'))==n,'192'+name)
    require(sum(int(r['非空白字符'])for r in read('chapters-192.csv'))==54150 and checks['2473']['正篇覆盖']=='867','192正文')
    e193=by_id(read('editions-193.csv'))
    require(set(e193)=={'2584','2810'} and all(r['整理SHA256']==checks[k]['原存本SHA256']for k,r in e193.items()),'193旧卷')
    for name,n in [('chapters',9),('annex',2),('links',5),('edits',10),('ranges',2),('nodes',336),('originals',3),('singles',15)]:
        require(len(read(name+'-193.csv'))==n,'193'+name)
    require(sum(int(r['非空白字符'])for r in read('chapters-193.csv'))==28708,'193正文')
    q193=by_id(read('queue-193.csv'))
    require(set(q193)==set(q190) and {k for k in q193 if q193[k]['底稿依据']!=q190[k]['底稿依据']}=={'S0863','2178','2318'},'193复查')
    e194,=read('editions-194.csv')
    require(e194['编号']=='2178-89' and e194['整理字符']=='346' and e194['整理SHA256']==checks['2178-89']['原存本SHA256'],'194选本')
    q194=by_id(read('queue-194.csv'))
    require(set(q194)==set(q193) and {k for k in q194 if q194[k]['底稿依据']!=q193[k]['底稿依据']}=={'2178'},'194母号')
    require(set(by_id(read('scope-194.csv')))==set(by_id(read('scope-190.csv')))|{'2178-89'},'194转载范围')
    for f194,col194 in [('levy-coverage','选本'),('series','编号')]:
        seq194=read(f194+'-194.csv')
        require(len(seq194)==95 and [r['原序位']for r in seq194 if r[col194]=='2178-89']==['89','92'] and sum(bool(r[col194])for r in seq194)==46,'194分选范围')
    require(sum(int(r['非空白字符'])for r in read('chapters-194.csv'))==346 and len(read('levy-overlap-194.csv'))==33,'194分章')
    e195=by_id(read('editions-195.csv'))
    require(set(e195)=={'2834','2530'} and all(r['整理SHA256']==checks[k]['原存本SHA256']for k,r in e195.items()),'195旧卷')
    for name,n in [('chapters',3),('links',3),('edits',11),('ranges',4),('nodes',226),('receipts',2),('bylines',7),('character',17),('overlap-du',15)]:
        require(len(read(name+'-195.csv'))==n,'195'+name)
    require(sum(int(r['非空白字符'])for r in read('chapters-195.csv'))==18909,'195正文')
    q195=by_id(read('queue-195.csv'))
    require(set(q195)==set(q194) and {k for k in q195 if q195[k]['底稿依据']!=q194[k]['底稿依据']}=={'S0724','2599'},'195复查')
    r196=by_id(read('receipts-196.csv'))
    require(len(r196)==8 and set(r196)<=original and all(catalog[k]['来源']==r['原入口']for k,r in r196.items()),'196查档页')
    require({r['编号']:r['最长连续归一同文']for r in read('related-196.csv')}=={'2834':'3','2530':'7'},'196同文')
    m197=by_id(read('transfer-197.csv'))
    require(set(m197)==set(by_id(read('scope-194.csv'))) and len(m197)==134 and not read('scope-197.csv'),'197迁移')
    require(sum(int(x['正文分件'])for x in m197.values())==337 and sum(int(x['非空白字符'])for x in m197.values())==397610,'197数量')
    e198=by_id(read('editions-198.csv'))
    require(set(e198)=={'2773','2748','2432','2582'} and all(r['整理SHA256']==checks[k]['原存本SHA256']for k,r in e198.items()),'198旧卷')
    for name,n in [('chapters',4),('annex',2),('links',4),('edits',17),('ranges',8),('nodes',140),('credits',67),('cebu',11)]:
        require(len(read(name+'-198.csv'))==n,'198'+name)
    require(sum(int(r['非空白字符'])for r in read('chapters-198.csv'))==12277 and checks['2773']['正篇覆盖']=='914','198正文')
    q198=by_id(read('queue-198.csv'))
    require(set(q198)==set(q195) and {k for k in q198 if q198[k]['底稿依据']!=q195[k]['底稿依据']}=={'S0585'},'198复查')
    r199=by_id(read('receipts-199.csv'))
    require(set(r199)=={'S0004','S0008'} and set(r199)<=original and all(catalog[k]['来源']==r['原入口']for k,r in r199.items()),'199双址')
    p199=read('../parts.csv')
    for k,z199 in r199.items():
        rows199=[r for r in p199 if r['编号']==k and r['类型']=='分章或分帖']
        ids199=[r['定位'].split('cid=')[1]for r in rows199]
        require(len(set(ids199))==len(rows199)==int(z199['已知目录项']) and hashlib.sha256(''.join(i+'\n'for i in ids199).encode()).hexdigest()==z199['目录序列SHA256'],k)
    q199=by_id(read('queue-199.csv'))
    require(set(q199)==set(q198) and {k for k in q199 if q199[k]['底稿依据']!=q198[k]['底稿依据']}=={'S0358'} and len(read('cigar-199.csv'))==15,'199待核')
    post200=read('posts-200.csv')
    ch200=read('chapters-200.csv')
    e200,=read('editions-200.csv')
    require(e200['编号']=='S0005' and e200['整理SHA256']==checks['S0005']['原存本SHA256']==catalog['S0005']['存本SHA256'] and e200['整理字符']=='23418','200正文')
    require(len(post200)==len(ch200)==6 and len(read('annex-200.csv'))==5 and sum(int(x['非空白字符'])for x in ch200)==23418,'200分章')
    require([x['发文号']for x in post200]=='532624043 532625399 532625748 532625830 532625990 532626196'.split(),'200定位')
    for i,(x,y) in enumerate(zip(post200,ch200),1):
        require(x['编号']==y['编号']=='S0005' and x['章序']==y['顺序']==str(i) and x['分章SHA256']==y['SHA256'] and x['来源']==y['来源'] and y['来源'].endswith('#pid'+x['发文号']),'200逐章')
    e201=by_id(read('editions-201.csv'))
    require(set(e201)==set('2614 2426 2780 2269 2831'.split()) and all(r['整理SHA256']==checks[k]['原存本SHA256']for k,r in e201.items()),'201恢复')
    for name,n in [('chapters',14),('annex',4),('links',12),('edits',136),('ranges',10),('nodes',406),('boundaries',7),('reading',3)]:
        require(len(read(name+'-201.csv'))==n,'201'+name)
    require(sum(int(r['非空白字符']) for r in read('chapters-201.csv'))==46220 and checks['2780']['正篇覆盖']=='15','201正文')
    require(Counter(r['编号']for r in read('chapters-201.csv'))=={'2614':8,'2426':1,'2780':1,'2269':3,'2831':1},'201章数')
    q201=by_id(read('queue-201.csv'))
    require(set(q201)==set(q199) and {k for k in q201 if q201[k]['底稿依据']!=q199[k]['底稿依据']}=={'S0416','S0739'},'201待核')
    require(set(by_id(read('reading-201.csv')))=={'2053','2278-02','2281'} and all(r['选本SHA256']==catalog[r['编号']]['存本SHA256'] for r in read('boundaries-201.csv')),'201公开读本')
    q202=by_id(read('queue-202.csv'))
    require(set(q202)==set(by_id(read('queue-201.csv'))) and len(q202)==58,'202待核')
    x202,=read('release-additions-202.csv')
    require(x202['编号']=='2514-02' and x202['选本SHA256']==catalog['2514-02']['存本SHA256'] and x202['依据分类']=='项目负责人确认作者已授权转载','202转载')
    require(len(read('cigar-reply-202.csv'))==5 and len(read('flight-202.csv'))==20,'202定位')
    e203=by_id(read('editions-203.csv'))
    require(set(e203)==set('2338 2427 2673'.split()) and all(r['整理SHA256']==checks[k]['原存本SHA256']for k,r in e203.items()),'203恢复')
    for name,n in [('chapters',9),('annex',2),('links',3),('edits',42),('ranges',8),('nodes',849)]:
        require(len(read(name+'-203.csv'))==n,'203'+name)
    require(sum(int(r['非空白字符']) for r in read('chapters-203.csv'))==44152 and [r['页行'] for r in read('nodes-203.csv')if r['节点']=='pre']==['740'],'203正文')
    require(Counter(r['编号']for r in read('chapters-203.csv'))=={'2338':1,'2427':1,'2673':7},'203分件')
    q203=by_id(read('queue-203.csv'))
    require(set(q203)==set(q202) and {k for k in q203 if q203[k]['底稿依据']!=q202[k]['底稿依据']}=={'2294'},'203待核')
    q204=by_id(read('queue-204.csv'))
    require(set(q204)==set(q203) and len(q204)==58,'204待核')
    x204,=read('release-additions-204.csv')
    require(x204['编号']=='2477-02' and x204['选本SHA256']==catalog['2477-02']['存本SHA256'] and x204['依据分类']=='项目负责人确认作者已授权转载','204转载')
    require(len(read('sweets-204.csv'))==5 and int(read('chapters-204.csv')[0]['非空白字符'])==138,'204定位')
    q205=by_id(read('queue-205.csv'))
    require(set(q205)==set(q204) and {k for k in q205 if q205[k]['底稿依据']!=q204[k]['底稿依据']}=={'2178'},'205待核')
    x205,=read('release-additions-205.csv')
    require(x205['编号']=='2178-26' and x205['选本SHA256']==catalog['2178-26']['存本SHA256'] and x205['依据分类']=='项目负责人确认作者已授权转载','205转载')
    v205=read('index-coverage-205.csv')
    require(len(v205)==95 and sum(bool(x['选本'])for x in v205)==48 and [x['原序位'] for x in v205 if x['选本']=='2178-26']==['26','67'],'205分选')
    require([x['003分件SHA256']for x in v205 if x['选本']=='2178-26']==[x['SHA256']for x in read('chapters-205.csv')],'205分章')
    e206=by_id(read('editions-206.csv'))
    require({k:r['整理字符'] for k,r in e206.items()}=={'2217':'10221','S0052':'8924','S0054':'1866'} and all(r['整理SHA256']==checks[k]['原存本SHA256']for k,r in e206.items()),'206正文')
    require(len(read('annex-206.csv'))==16 and Counter(x['编号']for x in read('chapters-206.csv'))=={'2217':5,'S0052':4,'S0054':2},'206分件')
    require(len(read('edits-206.csv'))==30 and len(read('nodes-206.csv'))==322 and len(read('zhiyi-lines-206.csv'))==37,'206原位')
    require([x['发文号']for x in read('river-206.csv')]==['532635887','532635888','532635919','532635992','532635997'],'206发文')
    r206=read('receipts-206.csv')
    require(len(r206)==25 and len({x['编号']for x in r206})==20 and sum(x['结果']=='已取公开快照'for x in r206)==2,'206回执')
    require(set(by_id(read('queue-206.csv')))==set(q205)|{'S0054'},'206待核')
    a207=by_id(read('branches-207.csv'))
    require(len(a207)==5 and set(a207)==set(by_id(read('release-additions-207.csv'))) and all(catalog[k]['存本SHA256']==r['选本SHA256']for k,r in a207.items()),'207分选')
    require(len(read('chapters-207.csv'))==5 and sum(int(x['非空白字符'])for x in read('chapters-207.csv'))==1041,'207分件')
    require({k for k in a207 if int(checks[k]['正篇覆盖'])}=={'S0832-02','S0832-03','S0832-04'},'207正篇对照')
    require(set(by_id(read('queue-207.csv')))==set(by_id(read('queue-206.csv'))),'207待核')
    e208=by_id(read('editions-208.csv'))
    require({k:x['整理字符'] for k,x in e208.items()}=={'2252':'22060','2268':'15294','2458':'37874'} and all(r['整理SHA256']==checks[k]['原存本SHA256']for k,r in e208.items()),'208存稿')
    require(len(read('nodes-208.csv'))==1294 and len(read('edits-208.csv'))==16 and len(read('ranges-208.csv'))==36,'208校记')
    require(Counter(x['编号'] for x in read('chapters-208.csv'))=={'2252':1,'2268':1,'2458':5} and len(read('annex-208.csv'))==4,'208分件')
    require(sum(int(x['非空白字符']) for x in read('annex-208.csv') if x['编号']=='2268')==3999,'208另署')
    require(set(by_id(read('queue-208.csv')))==set(by_id(read('queue-207.csv'))),'208待核')
    e209=by_id(read('editions-209.csv'))
    require({k:x['整理字符'] for k,x in e209.items()}=={'2528':'17246','2612':'24844','2914':'741','2791':'2908'} and all(r['整理SHA256']==checks[k]['原存本SHA256']for k,r in e209.items()),'209存稿')
    require(len(read('nodes-209.csv'))==448 and len(read('edits-209.csv'))==4 and len(read('ranges-209.csv'))==7,'209校记')
    require(Counter(x['编号'] for x in read('chapters-209.csv'))=={'2528':7,'2612':6,'2914':1,'2791':1} and len(read('annex-209.csv'))==10,'209分件')
    require(set(by_id(read('queue-209.csv')))==set(by_id(read('queue-208.csv'))),'209待核')
    a210=by_id(read('reply-210.csv'))
    require(set(a210)=={'2802-02','2751-02'}==set(by_id(read('release-additions-210.csv'))) and all(catalog[k]['存本SHA256']==r['选本SHA256']for k,r in a210.items()),'210署名分选')
    require(len(read('chapters-210.csv'))==2 and sum(int(x['非空白字符'])for x in read('chapters-210.csv'))==3212,'210分件')
    require(len(read('positions-210.csv'))==26 and len(read('echoes-210.csv'))==18 and sum(int(x['连续归一字数'])for x in read('echoes-210.csv'))==777,'210回帖原位')
    require(set(by_id(read('queue-210.csv')))==set(by_id(read('queue-209.csv'))) and len(read('queue-210.csv'))==59,'210待核')
    e211,=read('editions-211.csv')
    require(e211['编号']=='S0060' and e211['整理字符']=='1579' and e211['整理SHA256']==checks['S0060']['原存本SHA256'],'211选本')
    require(len(read('agent-posts-211.csv'))==5 and len(read('chapters-211.csv'))==1 and len(read('annex-211.csv'))==5,'211分件')
    r211=read('receipts-211.csv')
    require(len(r211)==len({x['编号']for x in r211})==20 and [x['编号']for x in r211 if x['结果']=='已取公开快照']==['S0060'],'211线索')
    require([x['目录序']for x in read('chapters-query-211.csv')]==['7','8','93'],'211面首目录')
    require(set(by_id(read('queue-211.csv')))==set(by_id(read('queue-210.csv')))|{'S0060'},'211待核')
    e212,=read('editions-212.csv')
    require(e212['编号']=='S0095' and e212['整理字符']=='18027' and e212['整理SHA256']==checks['S0095']['原存本SHA256'],'212选本')
    require(len(read('bird-212.csv'))==23 and len(read('chapters-212.csv'))==10 and len(read('annex-212.csv'))==11 and len(read('edits-212.csv'))==17,'212分件')
    r212=read('receipts-212.csv')
    require(len(r212)==26 and len({x['编号']for x in r212})==24 and sum(x['结果']=='已取公开快照'for x in r212)==2,'212线索')
    require(set(by_id(read('queue-212.csv')))==set(by_id(read('queue-211.csv'))),'212待核')
    e213=by_id(read('editions-213.csv'))
    require({k:x['整理字符'] for k,x in e213.items()}=={'2234':'14471','2671':'6556','2909':'5599'} and all(r['整理SHA256']==checks[k]['原存本SHA256']for k,r in e213.items()),'213分订范围')
    require(len(read('nodes-213.csv'))==391 and len(read('edits-213.csv'))==49 and len(read('song-nodes-213.csv'))==136,'213校记')
    require(Counter(x['编号'] for x in read('chapters-213.csv'))=={'2234':9,'2671':3,'2909':4} and len(read('annex-213.csv'))==10,'213分件')
    i213=by_id(read('inventory-213.csv'))
    require(set(i213)=={'2533','2624'} and all(x['状态']=='未完结' and x['总集SHA256']==x['续校SHA256'] if k=='2624' else x['状态']=='未完结' and x['总集SHA256']!=x['续校SHA256'] for k,x in i213.items()),'213存本')
    require(set(by_id(read('queue-213.csv')))==set(by_id(read('queue-212.csv'))),'213待核')
    q214=by_id(read('queue-214.csv'))
    require(set(q214)==set(by_id(read('queue-213.csv'))) and len(q214)==60,'214待核')
    x214,=read('release-additions-214.csv')
    require(x214['编号']=='2178-40' and x214['选本SHA256']==catalog['2178-40']['存本SHA256'],'214选本')
    v214=read('relief-coverage-214.csv')
    require(len(v214)==95 and sum(bool(x['选本'])for x in v214)==50 and [x['原序位'] for x in v214 if x['选本']=='2178-40']==['40','41'],'214分选')
    require([x['非空白字符']for x in read('chapters-214.csv')]==['181','38'] and len(read('search-214.csv'))==8,'214分章与查档')
    a215=by_id(read('reply-215.csv'))
    require(set(a215)=={'2803-02','2029-02'}==set(by_id(read('release-additions-215.csv'))) and all(catalog[k]['存本SHA256']==r['选本SHA256']for k,r in a215.items()),'215选本')
    require([r['非空白字符']for r in read('chapters-215.csv')]==['249','486'] and len(read('positions-215.csv'))==8 and a215['2029-02']['发文PID']=='8185927','215原位')
    require(set(by_id(read('queue-215.csv')))==set(by_id(read('queue-214.csv'))) and len(read('queue-215.csv'))==60,'215待核')
    e216,=read('editions-216.csv')
    require(e216['编号']=='S0157' and e216['整理字符']=='8250' and e216['整理SHA256']==checks['S0157']['原存本SHA256'],'216选本')
    require(len(read('family-216.csv'))==19 and len(read('chapters-216.csv'))==8 and len(read('annex-216.csv'))==6 and len(read('edits-216.csv'))==1,'216分件')
    r216=read('receipts-216.csv')
    require(len(r216)==32 and len({x['编号']for x in r216})==24 and sum(x['结果']=='已取公开快照'for x in r216)==1,'216线索')
    require(set(by_id(read('queue-216.csv')))==set(by_id(read('queue-215.csv'))),'216待核')
    e217,=read('editions-217.csv')
    require(e217['编号']=='S0114-10' and e217['整理字符']=='648' and e217['整理SHA256']==checks['S0114-10']['原存本SHA256'],'217分支')
    p217=read('port-217.csv')
    require(len(p217)==13 and [x['件次']for x in p217 if x['异文处数']!='0']==['16','19'],'217对照')
    require(len(read('fork-217.csv'))==5 and len(read('search-217.csv'))==10,'217出处')
    require(set(by_id(read('queue-217.csv')))==set(by_id(read('queue-216.csv'))),'217待核')
    t218,=read('preface-218.csv')
    require(t218['编号']=='2140-00' and t218['选本SHA256']==catalog['2140-00']['存本SHA256'] and t218['非空白字符']=='9829','218选本')
    require(len(read('positions-218.csv'))==48 and len(read('echoes-218.csv'))==7 and len(read('overlap-218.csv'))==4,'218逐段')
    require(set(by_id(read('queue-218.csv')))==set(by_id(read('queue-217.csv'))),'218待核')
    d219=by_id(read('directory-219.csv'))
    require(len(d219)==28 and sum(x['目录状态']=='完结'for x in d219.values())==5 and all(x==d135[k]and x['署名核对']=='同署'for k,x in d219.items()),'219目录')
    r219=read('receipts-219.csv')
    require(len(r219)==len({x['原入口']for x in r219})==34 and len({x['编号']for x in r219})==32 and all(x['结果']=='未返回快照'for x in r219),'219回执')
    require(set(by_id(read('queue-219.csv')))==set(by_id(read('queue-218.csv'))),'219待核')
    q220=by_id(read('queue-220.csv'))
    require(set(q220)==set(by_id(read('queue-219.csv'))),'220待核')
    require({x['编号']for x in read('review-220.csv')}=={'2294','S0738'} and all(q220[x['编号']]['版本指纹']==x['选本SHA256'][:12]for x in read('review-220.csv')),'220指纹')
    require(len(read('allusions-220.csv'))==9 and len(read('lamp-220.csv'))==7 and len(read('search-220.csv'))==6,'220复核')
    e221=by_id(read('editions-221.csv'))
    require({k:int(x['整理字符'])for k,x in e221.items()}=={'S0214':14326,'S0214-13':3565} and all(x['整理SHA256']==checks[k]['原存本SHA256'] for k,x in e221.items()),'221选本')
    require(len(read('time-221.csv'))==10 and len(read('chapters-221.csv'))==7 and len(read('annex-221.csv'))==5 and len(read('edits-221.csv'))==14,'221分件')
    r221=read('receipts-221.csv')
    require(len(r221)==25 and len({x['编号']for x in r221})==24 and sum(x['结果']=='已取公开快照'for x in r221)==1,'221线索')
    require(set(by_id(read('queue-221.csv')))==set(by_id(read('queue-220.csv'))),'221待核')
    e222,=read('editions-222.csv')
    require(e222['编号']=='S0060' and e222['整理SHA256']==catalog['S0060']['存本SHA256']==by_id(read('editions-211.csv'))['S0060']['整理SHA256'] and catalog['S0060']['分类']=='A','222选本')
    require(set(by_id(read('queue-222.csv')))==set(by_id(read('queue-221.csv'))) - {'S0060'},'222待核')
    e223,=read('editions-223.csv')
    require(e223['编号']=='2851' and e223['整理SHA256']==catalog['2851']['存本SHA256']==by_id(read('editions-012.csv'))['2851']['整理SHA256'] and catalog['2851']['分类']=='A','223选本')
    require(set(by_id(read('queue-223.csv')))==set(by_id(read('queue-222.csv'))),'223待核')
    e224,=read('editions-224.csv')
    require(e224['编号']=='S0237' and e224['整理字符']=='1431' and e224['整理SHA256']==catalog['S0237']['存本SHA256']==checks['S0237']['原存本SHA256'],'224整篇')
    require(len(read('hotel-224.csv'))==3 and len(read('images-224.csv'))==6,'224发文及插图')
    r224=read('receipts-224.csv')
    require(len(r224)==len({x['编号']for x in r224})==24 and [x['编号']for x in r224 if x['结果']=='已取公开快照']==['S0237'],'224查档')
    require(set(by_id(read('queue-224.csv')))==set(by_id(read('queue-223.csv'))),'224待核')
    e225,=read('editions-225.csv')
    require(e225['编号']=='2455' and e225['整理SHA256']==catalog['2455']['存本SHA256']==by_id(read('editions-012.csv'))['2455']['整理SHA256'] and catalog['2455']['分类']=='A','225选本')
    require(set(by_id(read('queue-225.csv')))==set(by_id(read('queue-224.csv'))),'225待核')
    require(len(read('chapters-225.csv'))==21 and len(read('annex-225.csv'))==0,'225分件')
    e226,=read('editions-226.csv')
    require(e226['编号']=='S0054' and e226['整理SHA256']==catalog['S0054']['存本SHA256']==by_id(read('editions-206.csv'))['S0054']['整理SHA256'] and catalog['S0054']['分类']=='A','226选本')
    require(set(by_id(read('queue-226.csv')))==set(by_id(read('queue-225.csv'))) - {'S0054'},'226待核')
    require(len(read('chapters-226.csv'))==2 and len(read('annex-226.csv'))==2,'226分件')
    r227=read('receipts-227.csv')
    require(len(r227)==len({x['编号']for x in r227})==len({x['原入口']for x in r227})==24 and all(x['结果']=='未返回快照'for x in r227),'227查档')
    require([(x['编号'],x['卷号'],x['来源行'])for x in read('penglai-227.csv')]==[('S0299','2013','48'),('S0299','2013','151'),('S0299','2013','57'),('S0299','2021','138')],'227同题')
    require(set(by_id(read('queue-227.csv')))==set(by_id(read('queue-226.csv'))),'227待核')
    r228=read('receipts-228.csv')
    require(len(r228)==len({x['编号']for x in r228})==34 and all(x['结果']=='未返回快照'for x in r228),'228入口')
    series228=read('series-228.csv')
    require(len(series228)==len({x['原入口']for x in series228})==42 and set(by_id(series228))=={x['编号']for x in read('leads-006.csv')if x['署名']=='乐在其中2'},'228题组')
    old228={f:by_id([r for r in read(f)if r['署名']=='乐在其中2'])for f in {x['回执表']for x in series228}}
    require(all(all(x[c]==old228[x['回执表']][x['编号']][c] for c in ['原入口','结果','回执SHA256'])for x in series228),'228回执')
    require(set(by_id(read('queue-228.csv')))==set(by_id(read('queue-227.csv'))),'228待核')
    q229=by_id(read('queue-229.csv'))
    require(set(q229)==set(by_id(read('queue-228.csv'))),'229待核')
    require({x['编号']:x['分类']for x in read('review-229.csv')}=={'2625':'H','2804':'B'} and all(q229[x['编号']]['版本指纹']==x['选本SHA256'][:12]for x in read('review-229.csv')),'229指纹')
    require([len(read(f+'-229.csv'))for f in ('caption','zhaogui-figures','zhaogui-words')]==[37,27,8],'229复核')
    e230,=read('editions-230.csv')
    require(e230['编号']=='2216' and e230['整理SHA256']==catalog['2216']['存本SHA256']==by_id(read('review-040.csv'))['2216']['存本SHA256'] and catalog['2216']['分类']=='A','230选本')
    require(set(by_id(read('queue-230.csv')))==set(by_id(read('queue-229.csv'))),'230待核')
    e231,=read('editions-231.csv')
    require(e231['编号']=='2583' and e231['整理SHA256']==catalog['2583']['存本SHA256']==by_id(read('review-030.csv'))['2583']['存本SHA256'] and catalog['2583']['分类']=='A','231选本')
    require(set(by_id(read('queue-231.csv')))==set(by_id(read('queue-230.csv'))),'231待核')
    r232=read('receipts-232.csv')
    require(len(r232)==len({x['原入口']for x in r232})==28 and len({x['编号']for x in r232})==26 and all(x['结果']=='未返回快照'for x in r232),'232回执')
    require({x['主题号']for x in r232 if x['编号']=='S0338'}=={'11015','14163'}and len(read('search-232.csv'))==8,'232分帖')
    require(set(by_id(read('queue-232.csv')))==set(by_id(read('queue-231.csv'))),'232待核')
    e233,=read('editions-233.csv')
    require(e233['编号']=='S0736' and e233['整理SHA256']==catalog['S0736']['存本SHA256']==by_id(read('editions-006.csv'))['S0736']['整理SHA256'] and catalog['S0736']['分类']=='A','233选本')
    require(set(by_id(read('queue-233.csv')))==set(by_id(read('queue-232.csv'))),'233待核')
    require(len(read('chapters-233.csv'))==52 and len(read('annex-233.csv'))==6,'233分件')
    r234=read('receipts-234.csv')
    require(len(r234)==len({x['原入口']for x in r234})==len({x['编号']for x in r234})==24 and all(x['结果']=='未返回快照'for x in r234),'234回执')
    require([int(x['选本行'])for x in read('patrol-234.csv')]==list(range(285,298,2))and len(read('search-234.csv'))==11,'234巡逻段')
    require(set(by_id(read('queue-234.csv')))==set(by_id(read('queue-233.csv'))),'234待核')
    q235=by_id(read('queue-235.csv'))
    require(set(q235)==set(by_id(read('queue-234.csv'))),'235待核')
    require(q235['2916']['版本指纹']=='9bccffe47746' and len(read('excerpt-compare-235.csv'))==16 and len(read('excerpt-lines-235.csv'))==13,'235同署核查')
    e236,=read('editions-236.csv')
    require(e236['编号']=='S0727-01' and e236['整理SHA256']==catalog['S0727-01']['存本SHA256'] and catalog['S0727-01']['分类']=='A','236分选')
    require(catalog['S0727']['存本SHA256']=='2f9f327c0cd21c1009ea121fd4229aed833269b742bfc8ac64fd75dcaa1f1ab5' and sum(int(x['非空白字符'])for x in read('chapters-236.csv'))==7873,'236母稿')
    require(set(by_id(read('queue-236.csv')))==set(by_id(read('queue-235.csv'))),'236待核')
    e237,=read('editions-237.csv')
    require(e237['编号']=='2160-02' and e237['整理SHA256']==catalog['2160-02']['存本SHA256'] and catalog['2160-02']['分类']=='A','237分选')
    require(catalog['2160-01']['存本SHA256']=='598c533053f3f93813557b8022d238c4f67d0aa6a2df439ec6f16065b427d8a7' and sum(int(x['非空白字符'])for x in read('chapters-237.csv'))==3986,'237母稿')
    require(set(by_id(read('queue-237.csv')))==set(by_id(read('queue-236.csv'))),'237待核')
    r238=read('receipts-238.csv')
    require(len(r238)==len({x['原入口']for x in r238})==len({x['编号']for x in r238})==26 and all(x['结果']=='未返回快照'for x in r238),'238回执')
    require([(x['原号'],int(x['正文分件']))for x in read('series-238.csv')]==[('S0407',14),('S0437',9),('S0563',10),('S0468',7)],'238系列')
    require(set(by_id(read('queue-238.csv')))==set(by_id(read('queue-237.csv'))),'238待核')
    q239=by_id(read('queue-239.csv'))
    require(set(q239)==set(by_id(read('queue-238.csv'))),'239待核')
    require(q239['2640']['版本指纹']=='4e7b61800858' and len(read('lab-positions-239.csv'))==68 and len(read('lab-parts-239.csv'))==11,'239白大褂核查')
    r240=read('receipts-240.csv')
    require(len(r240)==len({x['原入口']for x in r240})==len({x['编号']for x in r240})==24 and all(x['结果']=='未返回快照'for x in r240),'240回执')
    require(len(read('authors-240.csv'))==29 and len({x['线索']for x in read('authors-240.csv')})==10,'240同署对照')
    require(set(by_id(read('queue-240.csv')))==set(by_id(read('queue-239.csv'))),'240待核')
    require(set(by_id(read('queue-241.csv')))==set(by_id(read('queue-240.csv'))),'241待核')
    require(len(read('cannery-map-241.csv'))==38 and len(read('cannery-gaps-241.csv'))==6,'241章节及边界')
    require(set(by_id(read('queue-242.csv')))==set(by_id(read('queue-241.csv'))),'242待核')
    require(sum(int(x['非空白字符'])for x in read('cavalry-242.csv'))==42154 and len(read('cavalry-242.csv'))==16,'242卷界')
    r243=read('receipts-243.csv')
    require(len(r243)==len({x['原入口']for x in r243})==10 and all(x['结果']=='未返回快照'for x in r243),'243查档')
    u243={x['原入口']:x['回执SHA256']for x in (r243+read('receipts-240.csv')) if x['编号'] in ('S0452','S0476','S0491')}
    require(len(u243)==13 and u243=={x['原入口']:x['回执SHA256']for x in read('threads-243.csv')},'243分帖')
    require(set(by_id(read('queue-243.csv')))==set(by_id(read('queue-242.csv'))),'243待核')
    e244,=read('editions-244.csv')
    require(e244['编号']=='S0740-11' and e244['整理SHA256']==catalog['S0740-11']['存本SHA256'] and catalog['S0740-11']['分类']=='A','244分选')
    require(catalog['S0740']['存本SHA256']=='eff626a4b44173351b020fe3ed7608fc35abc905d375287372821e9b9c2b5747' and sum(int(x['非空白字符'])for x in read('chapters-244.csv'))==9069,'244母稿')
    require(set(by_id(read('queue-244.csv')))==set(by_id(read('queue-243.csv'))),'244待核')
    e245,=read('editions-245.csv')
    require(e245['编号']=='S0923' and e245['整理SHA256']==catalog['S0923']['存本SHA256'] and catalog['S0923']['分类']=='A','245新稿')
    require(len(read('edits-245.csv'))==34 and len(read('train-245.csv'))==9 and sum(int(x['非空白字符']) for x in read('train-245.csv'))==1570,'245校读')
    require(set(by_id(read('queue-245.csv')))==set(by_id(read('queue-244.csv'))),'245待核')
    e246,=read('editions-246.csv')
    require(catalog['S0743']['分类']=='D' and e246['整理SHA256']==catalog['S0743']['存本SHA256'] and len(read('danzhou-posts-246.csv'))==58,'246连载')
    require(len(read('chapters-246.csv'))==4 and sum(int(x['非空白字符']) for x in read('chapters-246.csv'))==2477 and len(read('annex-246.csv'))==10,'246分件')
    require(set(by_id(read('queue-246.csv')))==set(by_id(read('queue-245.csv'))),'246待核')
    r247=read('receipts-247.csv')
    require(len(r247)==len({x['原入口']for x in r247})==len({x['编号']for x in r247})==24 and all(x['结果']=='未返回快照'for x in r247),'247回执')
    require(len(read('authors-247.csv'))==26 and len({x['线索']for x in read('authors-247.csv')})==11,'247同署对照')
    require(set(by_id(read('queue-247.csv')))==set(by_id(read('queue-246.csv'))),'247待核')
    r248=read('receipts-248.csv')
    require(len(r248)==len({x['原入口']for x in r248})==len({x['编号']for x in r248})==24 and all(x['结果']=='未返回快照'for x in r248),'248回执')
    require(len(read('authors-248.csv'))==14 and len({x['线索']for x in read('authors-248.csv')})==8,'248同署对照')
    require(set(by_id(read('queue-248.csv')))==set(by_id(read('queue-247.csv'))),'248待核')
    q249=by_id(read('queue-249.csv'))
    require(set(q249)==set(by_id(read('queue-248.csv'))) and len(q249)==58,'249待核')
    x249,=read('release-additions-249.csv')
    require(x249['编号']=='2178-15' and x249['选本SHA256']==catalog['2178-15']['存本SHA256'],'249选本')
    v249=read('ranks-coverage-249.csv')
    require(len(v249)==95 and sum(bool(x['选本'])for x in v249)==52 and [x['原序位'] for x in v249 if x['选本']=='2178-15']==['15','59'],'249分选')
    require([x['非空白字符']for x in read('chapters-249.csv')]==['106','132'],'249分章')
    e250,=read('editions-250.csv')
    require(e250['编号']=='S0718-03' and e250['整理SHA256']==catalog['S0718-03']['存本SHA256'],'250选本')
    require(len(read('chapters-250.csv'))==9 and sum(int(x['非空白字符'])for x in read('chapters-250.csv'))==16220,'250分件')
    require(set(by_id(read('queue-250.csv')))==set(by_id(read('queue-249.csv'))),'250待核')
    r251=read('receipts-251.csv')
    require(len(r251)==len({x['原入口']for x in r251})==len({x['编号']for x in r251})==24 and all(x['结果']=='未返回快照'for x in r251),'251回执')
    require(len(read('authors-251.csv'))==11 and len({x['线索']for x in read('authors-251.csv')})==6,'251同署对照')
    require(set(by_id(read('queue-251.csv')))==set(by_id(read('queue-250.csv'))),'251待核')
    require(set(by_id(read('queue-252.csv')))==set(by_id(read('queue-251.csv'))),'252待核')
    require(len(read('prefaces-252.csv'))==25 and len(read('followup-252.csv'))==4,'252作者说明')
    e253,=read('editions-253.csv')
    require(catalog['2523']['分类']=='D' and e253['整理SHA256']==catalog['2523']['存本SHA256'] and len(read('serial-map-253.csv'))==31,'253连载')
    require(len(read('chapters-253.csv'))==27 and sum(int(x['非空白字符'])for x in read('chapters-253.csv'))==39744 and len(read('annex-253.csv'))==24,'253目录')
    require(set(by_id(read('queue-253.csv')))==set(by_id(read('queue-252.csv'))),'253待核')
    r254=read('receipts-254.csv')
    require(len(r254)==len({x['原入口']for x in r254})==len({x['编号']for x in r254})==24 and all(x['结果']=='未返回快照'for x in r254),'254回执')
    require(len(read('authors-254.csv'))==28 and len({x['线索']for x in read('authors-254.csv')})==10,'254同署对照')
    require(set(by_id(read('queue-254.csv')))==set(by_id(read('queue-253.csv'))),'254待核')
    require(set(by_id(read('queue-255.csv')))==set(by_id(read('queue-254.csv'))),'255待核')
    require(len(read('readings-255.csv'))==5 and len(read('readings-map-255.csv'))==33,'255试校')
    e256,=read('editions-256.csv')
    require(e256['编号']=='N0004-52'and e256['整理SHA256']==catalog['N0004-52']['存本SHA256'],'256三章')
    require(len(read('chapters-256.csv'))==3 and len(read('family-quotes-256.csv'))==10,'256原位及引号')
    require(set(by_id(read('queue-256.csv')))==set(by_id(read('queue-255.csv'))),'256待核')
    e257,=read('editions-257.csv')
    require(catalog['2739']['分类']=='D'and e257['整理SHA256']==catalog['2739']['存本SHA256'] and len(read('zhaoqing-257.csv'))==15,'257连载')
    require(len(read('chapters-257.csv'))==15 and sum(int(x['非空白字符'])for x in read('chapters-257.csv'))==18155 and len(read('annex-257.csv'))==3,'257目录')
    require(set(by_id(read('queue-257.csv')))==set(by_id(read('queue-256.csv'))),'257待核')
    e258,=read('editions-258.csv')
    require(catalog['2627']['分类']=='D' and e258['整理SHA256']==catalog['2627']['存本SHA256'] and len(read('power-map-258.csv'))==9,'258连载')
    require(len(read('chapters-258.csv'))==6 and sum(int(x['非空白字符'])for x in read('chapters-258.csv'))==19197 and len(read('annex-258.csv'))==3,'258目录')
    require(set(by_id(read('queue-258.csv')))==set(by_id(read('queue-257.csv'))),'258待核')
    r259=read('receipts-259.csv')
    require(len(r259)==len({x['原入口']for x in r259})==len({x['编号']for x in r259})==20 and all(x['结果']=='未返回快照'for x in r259),'259回执')
    require(len(read('authors-259.csv'))==20 and len({x['线索']for x in read('authors-259.csv')})==7,'259同署对照')
    require(set(by_id(read('queue-259.csv')))==set(by_id(read('queue-258.csv'))),'259待核')
    require(catalog['2494']['分类']=='D' and editions['2494']['整理SHA256']==catalog['2494']['存本SHA256'],'260连载')
    require(len(read('chapters-260.csv'))==17 and len(read('waves-quotes-260.csv'))==5 and len(read('annex-260.csv'))==10,'260目录')
    require(set(by_id(read('queue-260.csv')))==set(by_id(read('queue-259.csv'))),'260待核')
    require(set(by_id(read('queue-261.csv')))==set(by_id(read('queue-260.csv'))),'261待核')
    require(len(read('alias-edits-261.csv'))==5 and len(read('alias-map-261.csv'))==13,'261试校')
    e262,=read('editions-262.csv')
    require(e262['编号']=='N0004-29'and e262['整理SHA256']==catalog['N0004-29']['存本SHA256'],'262三章')
    require(len(read('chapters-262.csv'))==3 and len(read('return-quotes-262.csv'))==3,'262原位及引号')
    require(set(by_id(read('queue-262.csv')))==set(by_id(read('queue-261.csv'))),'262待核')
    src263=read('return-sources-262.csv')
    url263=src263[0]['来源'].split('#')[0]+'#L'+src263[0]['发文头']+'-L'+src263[-1]['正文末行']
    require(catalog['N0004-29']['来源']==url263 and url263.endswith('#L1768-L1980'),'返程篇来源')
    require(len(read('boundaries-263.csv'))==21 and len(read('positions-263.csv'))==26,'263主线')
    require(set(by_id(read('queue-263.csv')))==set(by_id(read('queue-262.csv'))),'263待核')
    require(catalog['2797']['分类']=='D' and catalog['2797']['存本SHA256']==by_id(read('editions-264.csv'))['2797']['整理SHA256'],'264连载')
    require(len(read('finance-posts-264.csv'))==5 and len(read('chapters-264.csv'))==6 and len(read('finance-pictures-264.csv'))==16 and len(read('annex-264.csv'))==17,'264原件')
    require(set(by_id(read('queue-264.csv')))==set(by_id(read('queue-263.csv'))),'264待核')
    require(set(by_id(read('queue-265.csv')))==set(by_id(read('queue-264.csv'))),'265待核')
    require(len(read('river-notes-265.csv'))==3 and len(read('floor-index-265.csv'))==42 and len(read('cavalry-ii-265.csv'))==22 and len(read('cavalry-ii-map-265.csv'))==13,'265续稿')
    e266,=read('editions-266.csv')
    require(e266['编号']=='2213-21'and e266['整理SHA256']==catalog['2213-21']['存本SHA256'],'266家书')
    require(len(read('chapters-266.csv'))==2 and len(read('letters-dates-266.csv'))==4,'266两节四封')
    require(set(by_id(read('queue-266.csv')))==set(by_id(read('queue-265.csv'))),'266待核')
    require(all(catalog[q]['分类']=='D' and catalog[q]['存本SHA256']==editions[q]['整理SHA256'] for q in ['2690','2903']),'267连载')
    require(len(read('chapters-267.csv'))==14 and len(read('annex-267.csv'))==7,'267分件')
    require(set(by_id(read('queue-267.csv')))==set(by_id(read('queue-266.csv'))),'267待核')
    require(set(by_id(read('queue-268.csv')))==set(by_id(read('queue-267.csv'))),'268待核')
    require(len(read('trials-268.csv'))==2 and len(read('readings-268.csv'))==27,'268试校')
    e269,=read('editions-269.csv')
    require(e269['编号']=='2772-06' and e269['整理SHA256']==catalog['2772-06']['存本SHA256'],'269日记')
    require(len(read('chapters-269.csv'))==1 and len(read('survey-lines-269.csv'))==31 and len(read('survey-project-269.csv'))==97,'269日记分件')
    require(set(by_id(read('queue-269.csv')))==set(by_id(read('queue-268.csv'))),'269待核')
    require(catalog['2527']['分类']=='D' and catalog['2527']['存本SHA256']==by_id(read('editions-270.csv'))['2527']['整理SHA256'],'270连载')
    require(len(read('wuzhou-pids-270.csv'))==4 and len(read('chapters-270.csv'))==14 and sum(int(r['字符'])for r in read('wuzhou-repeats-270.csv'))==4465,'270核查')
    require(set(by_id(read('queue-270.csv')))==set(by_id(read('queue-269.csv'))),'270待核')
    e271,=read('editions-271.csv')
    require(e271['编号']=='S0289-01' and e271['整理SHA256']==catalog['S0289-01']['存本SHA256'],'271选本')
    require(len(read('chapters-271.csv'))==1 and len(read('group-lines-271.csv'))==35 and len(read('group-receipts-271.csv'))==7 and by_id(read('queue-271.csv'))['S0289']['分类']=='B','271核合')
    require(set(by_id(read('queue-271.csv')))==set(by_id(read('queue-270.csv'))),'271待核')
    e272,=read('editions-272.csv')
    require(e272['编号']=='2124-01' and e272['整理SHA256']==catalog['2124-01']['存本SHA256'],'272选本')
    require(len(read('chapters-272.csv'))==3 and len(read('hostage-sources-272.csv'))>0 and len(read('hostage-notes-272.csv'))>0 and catalog['2124']['分类']=='D','272核合')
    require(set(by_id(read('queue-272.csv')))==set(by_id(read('queue-271.csv'))),'272待核')
    require(catalog['2334']['分类']=='D' and catalog['2334']['存本SHA256']==editions['2334']['整理SHA256'],'273连载')
    require(len(read('chapters-273.csv'))==9 and len(read('annex-273.csv'))==11 and len(read('europe-blocks-273.csv'))==20 and len(read('europe-snapshots-273.csv'))==2,'273分段')
    require(set(by_id(read('queue-273.csv')))==set(by_id(read('queue-272.csv'))),'273待核')
    require(set(by_id(read('queue-274.csv')))==set(by_id(read('queue-273.csv')))-{'2324'},'274待核')
    require(len(read('ambon-274.csv'))==37 and by_id(read('review-274.csv'))['2324']['分类']=='C','274原文留空')
    require(catalog['2324']['存本SHA256']==by_id(read('review-274.csv'))['2324']['选本SHA256'],'274原档')
    e275,=read('editions-275.csv')
    require(e275['编号']=='2342-10' and e275['整理SHA256']==catalog['2342-10']['存本SHA256'],'275乡客')
    require(len(read('chapters-275.csv'))==1 and len(read('guests-lines-275.csv'))==22 and len(read('guests-project-275.csv'))==40,'275乡客分件')
    require(set(by_id(read('queue-275.csv')))==set(by_id(read('queue-274.csv'))),'275待核')
    require(catalog['2388']['分类']=='D' and catalog['2388']['存本SHA256']==editions['2388']['整理SHA256'],'276连载')
    require(len(read('chapters-276.csv'))==15 and len(read('taiwan-edits-276.csv'))==26 and sum(int(x['段数'])for x in read('taiwan-duplicates-276.csv'))==19,'276分段')
    require(set(by_id(read('queue-276.csv')))==set(by_id(read('queue-275.csv'))),'276待核')
    require(set(by_id(read('queue-277.csv')))==set(by_id(read('queue-276.csv'))),'277待核')
    require(len(read('agui-277.csv'))==32 and [int(x['归一字数']) for x in read('agui-matches-277.csv')]==[18,74,26,38],'277对文')
    e278,=read('editions-278.csv')
    require(e278['编号']=='2530-02' and e278['整理SHA256']==catalog['2530-02']['存本SHA256'],'278李华梅的爱情')
    require(len(read('chapters-278.csv'))==1 and len(read('painting-lines-278.csv'))==38 and len(read('painting-project-278.csv'))==14,'278李华梅的爱情分件')
    require(set(by_id(read('queue-278.csv')))==set(by_id(read('queue-277.csv'))),'278待核')
    require(set(by_id(read('queue-279.csv')))==set(by_id(read('queue-278.csv'))),'279待核')
    require(sum(int(x['段数'])for x in read('follow-posts-279.csv'))==35 and len(read('follow-images-279.csv'))==8,'279查档')
    require(set(by_id(read('queue-280.csv')))==set(by_id(read('queue-279.csv'))),'280待核')
    require(len(read('letter-positions-280.csv'))==7 and len(read('letter-boundaries-280.csv'))==4,'280发文与引唱边界')
    r281=read('receipts-281.csv')
    require(len(r281)==len({x['编号']for x in r281})==14 and sum(x['结果']=='未返回快照'for x in r281)==13,'281查档')
    require(len(read('authors-281.csv'))==20 and len(read('search-281.csv'))==10,'281对照')
    require(set(by_id(read('queue-281.csv')))==set(by_id(read('queue-280.csv'))),'281待核')
    require(set(by_id(read('queue-282.csv')))==set(by_id(read('queue-281.csv'))),'282待核')
    require(len(read('kinship-282.csv'))==4 and len(read('access-282.csv'))==8 and len(read('illustration-282.csv'))==1,'282查档与图位')
    require(set(by_id(read('queue-283.csv')))==set(by_id(read('queue-282.csv'))),'283待核')
    require(len(read('bridge-283.csv'))==34 and len(read('bridge-trials-283.csv'))==2,'283边界和重字')
    e284,=read('editions-284.csv')
    require(e284['编号']=='2675-03' and e284['整理SHA256']==catalog['2675-03']['存本SHA256'],'284吕宋的故事')
    require(len(read('chapters-284.csv'))==1 and len(read('luzon-lines-284.csv'))==54 and len(read('luzon-project-284.csv'))==81,'284吕宋的故事分件')
    require(set(by_id(read('queue-284.csv')))==set(by_id(read('queue-283.csv'))),'284待核')
    require(set(by_id(read('queue-285.csv')))==set(by_id(read('queue-284.csv'))),'285待核')
    r285=read('receipts-285.csv')
    require(len(r285)==7 and sum(bool(x['回执文件']) for x in r285)==5 and [x['前表序号']for x in r285]==['79','80','159','161','162','164','163'],'285题录次序')
    require(set(by_id(read('queue-286.csv')))==set(by_id(read('queue-285.csv'))),'286待核')
    require(len(read('atlas-286.csv'))==19 and len(read('atlas-links-286.csv'))==3,'286图题及候选')
    e287,=read('editions-287.csv')
    require(e287['编号']=='S0095-01' and e287['整理SHA256']==catalog['S0095-01']['存本SHA256']==e212['整理SHA256'],'287试飞单元')
    require(len(read('chapters-287.csv'))==10 and len(read('glider-chapters-287.csv'))==10 and len(read('glider-project-287.csv'))==9,'287试飞分章')
    require(set(by_id(read('queue-287.csv')))==set(by_id(read('queue-286.csv'))),'287待核')
    e288,=read('editions-288.csv')
    require(e288['编号']=='S0924' and e288['整理字符']=='3544' and e288['整理SHA256']==checks['S0924']['原存本SHA256'],'288右路军')
    require(len(read('preface-288.csv'))==5 and len(read('chapters-288.csv'))==2 and len(read('annex-288.csv'))==3,'288发文及附注')
    require(set(by_id(read('queue-288.csv')))==set(by_id(read('queue-287.csv'))),'288待核')
    e289,=read('editions-289.csv')
    require(e289['编号']=='S0925' and e289['整理SHA256']==catalog['S0925']['存本SHA256'],'289受勋')
    require(len(read('chapters-289.csv'))==1 and len(read('medal-edits-289.csv'))==4 and len(read('annex-289.csv'))==1,'289受勋分件')
    require(set(by_id(read('queue-289.csv')))==set(by_id(read('queue-288.csv'))),'289待核')
    require(set(by_id(read('queue-290.csv')))==set(by_id(read('queue-289.csv'))),'290待核')
    require(set(by_id(read('review-290.csv')))=={'2573','2575'},'290两稿')
    require(set(by_id(read('editions-291.csv')))=={'S0926','S0927'} and sum(int(x['整理字符']) for x in read('editions-291.csv'))==10266,'291完篇')
    require(len(read('yang-nodes-291.csv'))==232 and len(read('yang-images-291.csv'))==2,'291段落')
    require(set(by_id(read('queue-291.csv')))==set(by_id(read('queue-290.csv'))),'291待核')
    require(len(read('scenes-lines-292.csv'))==13 and len(read('scenes-project-292.csv'))==27,'292逐行及项目记录')
    require(set(by_id(read('queue-292.csv')))==set(by_id(read('queue-291.csv'))),'292待核')
    require(set(by_id(read('queue-293.csv')))==set(by_id(read('queue-292.csv'))),'293待核')
    require(len(read('nodes-293.csv'))==6 and len(read('node-places-293.csv'))==13,'293原文及校记')
    require(len(read('chapters-294.csv'))==5 and sum(int(r['非空白字符'])for r in read('chapters-294.csv'))==1080,'294五件资料')
    require(set(by_id(read('crosslinks-294.csv')))=={'S0471','S0506'},'294回帖')
    require(set(by_id(read('queue-294.csv')))==set(by_id(read('queue-293.csv'))),'294待核')
    e295,=read('editions-295.csv')
    require(e295['编号']=='S0095-38' and e295['整理SHA256']==catalog['S0095-38']['存本SHA256'],'295回帖')
    require(len(read('ginkgo-lines-295.csv'))==8 and len(read('ginkgo-project-295.csv'))==30 and len(read('ginkgo-source-295.csv'))==5,'295项目及来源')
    require(set(by_id(read('queue-295.csv')))==set(by_id(read('queue-294.csv'))),'295待核')
    e296,=read('editions-296.csv')
    require(e296['编号']=='2342-01' and e296['整理SHA256']==catalog['2342-01']['存本SHA256'],'296自立')
    require(len(read('chapters-296.csv'))==9 and len(read('inn-lines-296.csv'))==133 and len(read('inn-project-296.csv'))==41,'296分件')
    require(set(by_id(read('queue-296.csv')))==set(by_id(read('queue-295.csv'))),'296待核')
    require(set(by_id(read('queue-297.csv')))==set(by_id(read('queue-296.csv'))),'297待核')
    require(len(read('twins-297.csv'))==5 and len(read('repeat-sites-297.csv'))==11,'297校据')
    require([i for i,(a,b) in enumerate(zip(read('chapters-108.csv'),read('chapters-297.csv'),strict=True),1) if a!=b]==[2],'297章序')
    require(set(by_id(read('queue-298.csv')))==set(by_id(read('queue-297.csv'))),'298待核')
    require(len(read('receipts-298.csv'))==23 and len(read('zhihu-links-298.csv'))==102 and len(read('forum-refs-298.csv'))==3,'298追查')
    require(all(k in pending and catalog[k]['署名']=='量子玫瑰' for k in ('S0068-04','S0422-06')),'298异署')
    require(set(by_id(read('queue-299.csv')))==set(by_id(read('queue-298.csv'))),'299待核')
    require(len(read('treaty-299.csv'))==len(read('treaty-posts-299.csv'))==7 and len(read('treaty-trial-299.csv'))==1,'299条款')
    e300,=read('editions-300.csv')
    require(e300['编号']=='S0740-27' and e300['整理SHA256']==catalog['S0740-27']['存本SHA256'],'300画像')
    require(len(read('chapters-300.csv'))==1 and len(read('portrait-lines-300.csv'))==40 and len(read('portrait-project-300.csv'))==17,'300明细')
    require(set(by_id(read('queue-300.csv')))==set(by_id(read('queue-299.csv'))),'300待核')
    e301,=read('editions-301.csv')
    require(e301['编号']=='S0929' and e301['整理SHA256']==catalog['S0929']['存本SHA256'],'301博铺')
    require(len(read('chapters-301.csv'))==1 and len(read('port-project-301.csv'))==162,'301明细')
    require(set(by_id(read('queue-301.csv')))==set(by_id(read('queue-300.csv'))),'301待核')
    e302=by_id(read('editions-302.csv'))
    require(set(e302)=={'S0930','S0931','S0932'} and all(x['整理SHA256']==catalog[k]['存本SHA256']for k,x in e302.items()),'302三组回帖')
    require(len(read('dispatch-posts-302.csv'))==8 and len(read('chapters-302.csv'))==6 and len(read('dispatch-project-302.csv'))==3,'302对照')
    require(set(by_id(read('queue-302.csv')))==set(by_id(read('queue-301.csv'))),'302待核')
    require(set(by_id(read('queue-303.csv')))==set(by_id(read('queue-302.csv'))),'303待核')
    require(len(read('inline-303.csv'))==5 and len(read('inline-trials-303.csv'))==9 and sum(bool(x['试校行SHA256'])for x in read('inline-trials-303.csv'))==4,'303重字')
    e304=by_id(read('editions-304.csv'))
    require(set(e304)=={'S0009-05','S0009-11'} and all(catalog[k]['存本SHA256']==r['整理SHA256'] for k,r in e304.items()),'304铁路')
    require(len(read('rail-edits-304.csv'))==24 and len(read('chapters-304.csv'))==9 and len(read('rail-project-304.csv'))==18,'304逐章')
    require(set(by_id(read('queue-304.csv')))==set(by_id(read('queue-303.csv'))),'304待核')
    require(set(by_id(read('queue-305.csv')))==set(by_id(read('queue-304.csv'))),'305待核')
    require(len(read('earlier-access-305.csv'))==12 and len(read('earlier-parts-305.csv'))==19,'305旧域名对照')
    require(set(by_id(read('queue-306.csv')))==set(by_id(read('queue-305.csv'))),'306待核')
    require(len(read('early-306.csv'))==12 and len(read('early-points-306.csv'))==16 and len(read('early-chapters-306.csv'))==21 and len(read('source-heads-306.csv'))==8,'306旧页及来源')
    require(set(by_id(read('queue-307.csv')))==set(by_id(read('queue-306.csv'))),'307待核')
    require(len(read('early-307.csv'))==11 and len(read('early-points-307.csv'))==35 and len(read('trial-307.csv'))==6 and len(read('witness-307.csv'))==7,'307旧页及试校')
    e308=by_id(read('editions-308.csv'))
    require(set(e308)=={'S0009-01'} and all(catalog[k]['存本SHA256']==r['整理SHA256'] for k,r in e308.items()),'308铁路')
    require(len(read('rail-edits-308.csv'))==25 and len(read('chapters-308.csv'))==3 and len(read('rail-project-308.csv'))==11,'308逐章')
    require(set(by_id(read('queue-308.csv')))==set(by_id(read('queue-307.csv'))),'308待核')
    e309=by_id(read('editions-309.csv'))
    require(set(e309)=={'S0933','S0934','S0935'} and all(x['整理SHA256']==catalog[k]['存本SHA256']for k,x in e309.items()),'309三组回帖')
    require(len(read('dispatch-posts-309.csv'))==3 and len(read('chapters-309.csv'))==3 and len(read('dispatch-project-309.csv'))==27,'309对照')
    require(set(by_id(read('queue-309.csv')))==set(by_id(read('queue-308.csv'))),'309待核')
    require(set(by_id(read('queue-310.csv')))==set(by_id(read('queue-309.csv'))),'310待核')
    require(len(read('chapters-310.csv'))==9 and catalog['S0936']['分类']=='G' and catalog['S0670']['分类']=='A','310八景及梧州')
    require(set(by_id(read('queue-311.csv')))==set(by_id(read('queue-310.csv'))),'311待核')
    require(len(read('chapters-311.csv'))==10 and len(read('annex-311.csv'))==1 and all(catalog[k]['分类']=='G'for k in ('S0937','S0938','S0939','S0940')),'311资料')
    require(set(by_id(read('queue-312.csv')))==set(by_id(read('queue-311.csv'))),'312待核')
    require(len(read('voyage-312.csv'))==66 and sum(int(v['站方字数'])for v in read('voyage-312.csv'))==333439 and catalog['S0682']['分类']=='E','312目录')
    e313=by_id(read('editions-313.csv'))
    require(set(e313)=={'S0941','S0942','S0943'} and all(x['整理SHA256']==catalog[k]['存本SHA256']for k,x in e313.items()),'313三组回帖')
    require(len(read('dispatch-posts-313.csv'))==3 and len(read('chapters-313.csv'))==3 and len(read('dispatch-project-313.csv'))==27,'313对照')
    require(set(by_id(read('queue-313.csv')))==set(by_id(read('queue-312.csv'))),'313待核')
    require(set(by_id(read('queue-314.csv')))==set(by_id(read('queue-313.csv')))-{'S0739'},'314待核')
    require(len(read('chapters-314.csv'))==12 and len(read('lamp-314.csv'))==3 and len(read('annex-314.csv'))==1,'314第三部')
    require(by_id(read('editions-314.csv'))['S0739']['整理SHA256']==catalog['S0739']['存本SHA256'],'314选本')
    require(by_id(read('editions-315.csv'))['S0161-01']['整理SHA256']==catalog['S0161-01']['存本SHA256'],'315拟史双篇')
    require(len(read('voyage-lines-315.csv'))==21 and len(read('chapters-315.csv'))==2 and len(read('voyage-project-315.csv'))==16,'315源流')
    require(set(by_id(read('queue-315.csv')))==set(by_id(read('queue-314.csv'))),'315待核')
    require(set(by_id(read('queue-316.csv')))==set(by_id(read('queue-315.csv'))),'316待核')
    require(len(read('chapters-316.csv'))==7 and len(read('annex-316.csv'))==4,'316分件')
    require(set(by_id(read('queue-317.csv')))==set(by_id(read('queue-316.csv'))),'317待核')
    require(len(read('lamp-317.csv'))==4 and len(read('mask-317.csv'))==3,'317遮字对照')
    require(by_id(read('editions-318.csv'))['S0944']['整理SHA256']==catalog['S0944']['存本SHA256'],'318仿新闻')
    require(len(read('reform-lines-318.csv'))==13 and len(read('reform-posts-318.csv'))==7 and len(read('reform-project-318.csv'))==23,'318逐段')
    require(set(by_id(read('queue-318.csv')))==set(by_id(read('queue-317.csv'))),'318待核')
    require(set(by_id(read('queue-319.csv')))==set(by_id(read('queue-318.csv'))),'319待核')
    require(len(read('ridge-posts-319.csv'))==28 and len(read('ridge-names-319.csv'))==7,'319署名与时序')
    require([i for i,(a,b) in enumerate(zip([x for x in read('chapters-018.csv')if x['编号']=='2642'],read('chapters-319.csv'),strict=True),1) if a!=b]==[2],'319章序')
    require(set(by_id(read('queue-320.csv')))==set(by_id(read('queue-319.csv')))-{'S0633'},'320待核')
    require(len(read('annex-320.csv'))==3 and [x['分件名']for x in read('chapters-320.csv')]==[x['题名']for x in read('titles-085.csv')],'320四节及附录')
    require(by_id(read('editions-321.csv'))['S0092-01']['整理SHA256']==catalog['S0092-01']['存本SHA256']==catalog['S0092']['存本SHA256'],'321前两节原指纹')
    require(len(read('garrison-lines-321.csv'))==96 and len(read('chapters-321.csv'))==2 and len(read('garrison-project-321.csv'))==50,'321逐段')
    require(set(by_id(read('queue-321.csv')))==set(by_id(read('queue-320.csv'))),'321待核')
    require(set(by_id(read('queue-322.csv')))==set(by_id(read('queue-321.csv'))),'322待核')
    require(len(read('bridge-pieces-322.csv'))==57 and len(read('bridge-sites-322.csv'))==16,'322接续核查')
    require(set(by_id(read('queue-323.csv')))==set(by_id(read('queue-322.csv'))),'323待核')
    require(len(read('monologue-lines-323.csv'))==22 and len(read('monologue-posts-323.csv'))==5,'323程程独白')
    require(set(by_id(read('queue-324.csv')))==set(by_id(read('queue-323.csv')))-{'S0775'},'324待核')
    require(len(read('interview-324.csv'))==1 and len(read('chapters-324.csv'))==2,'324问答与校记')
    require(by_id(read('editions-325.csv'))['2637-02']['整理SHA256']==catalog['2637-02']['存本SHA256'],'325版本')
    require(len(read('ship-lines-325.csv'))==139 and len(read('chapters-325.csv'))==2 and len(read('ship-project-325.csv'))==17,'325逐段')
    require(set(by_id(read('queue-325.csv')))==set(by_id(read('queue-324.csv'))),'325待核')
    require(set(by_id(read('queue-326.csv')))==set(by_id(read('queue-325.csv'))),'326待核')
    require(len(read('files-parts-326.csv'))==12 and len(read('files-lines-326.csv'))==448 and len(read('files-notes-326.csv'))==10,'326连载')
    require(by_id(read('review-326.csv'))['2680']['原选本SHA256']==catalog['2680']['存本SHA256'],'326保留选本')
    require(set(by_id(read('queue-327.csv')))==set(by_id(read('queue-326.csv')))-{'S0102'},'327待核')
    require(len(read('chapters-327.csv'))==28 and len(read('annex-327.csv'))==2 and len(read('pieces-327.csv'))==28,'327分件')
    require(by_id(read('editions-328.csv'))['S0098-D']['整理SHA256']==catalog['S0098-D']['存本SHA256'],'328版本')
    require(len(read('watch-lines-328.csv'))==45 and len(read('watch-changes-328.csv'))==9 and len(read('watch-project-328.csv'))==28,'328逐段')
    require(set(by_id(read('queue-328.csv')))==set(by_id(read('queue-327.csv'))),'328待核')
    require(set(by_id(read('queue-329.csv')))==set(by_id(read('queue-328.csv'))),'329待核')
    require(len(read('chapters-329.csv'))==6 and catalog['S0945']['分类']=='G','329资料')
    require(set(by_id(read('queue-330.csv')))==set(by_id(read('queue-329.csv'))),'330待核')
    require(len(read('sisters-segments-330.csv'))==15 and len(read('sisters-differences-330.csv'))==8 and len(read('sisters-variants-330.csv'))==7,'330分件')
    require(by_id(read('review-330.csv'))['2506']['原选本SHA256']==catalog['2506']['存本SHA256'],'330保留选本')
    require(set(by_id(read('queue-331.csv')))==set(by_id(read('queue-330.csv'))),'331待核')
    require(len(read('taihang-lines-331.csv'))==88 and len(read('taihang-compare-331.csv'))==58,'331逐段与同署')
    require(by_id(read('editions-331.csv'))['S0098-E']['整理SHA256']==catalog['S0098-E']['存本SHA256'],'331选本')
    require(set(by_id(read('queue-332.csv')))==set(by_id(read('queue-331.csv'))),'332待核')
    require(len(read('terms-332.csv'))==9 and len(read('context-332.csv'))==31,'332备校字位')
    require(by_id(read('editions-333.csv'))['2233-06']['整理SHA256']==catalog['2233-06']['存本SHA256'],'333版本')
    require(len(read('loan-lines-333.csv'))==31 and len(read('loan-project-333.csv'))==18,'333逐段')
    require(set(by_id(read('queue-333.csv')))==set(by_id(read('queue-332.csv'))),'333待核')
    require(by_id(read('editions-334.csv'))['S0946']['整理SHA256']==catalog['S0946']['存本SHA256'],'334版本')
    require(len(read('flags-lines-334.csv'))==156 and len(read('flags-posts-334.csv'))==28 and len(read('flags-trial-334.csv'))==5,'334原位')
    require(set(by_id(read('queue-334.csv')))==set(by_id(read('queue-333.csv'))),'334待核')
    require(set(by_id(read('queue-335.csv')))==set(by_id(read('queue-334.csv'))),'335待核')
    require(len(read('shengjing-posts-335.csv'))==21 and len(read('shengjing-lines-335.csv'))==68,'335盛京逐行')
    require(set(by_id(read('queue-336.csv')))==set(by_id(read('queue-335.csv'))),'336待核')
    require(len(read('senses-336.csv'))==8 and len(read('evidence-336.csv'))==34,'336姓名与双星')
    require(by_id(read('editions-337.csv'))['S0947']['整理SHA256']==catalog['S0947']['存本SHA256'],'337版本')
    require(len(read('field-lines-337.csv'))==6 and len(read('field-posts-337.csv'))==7 and len(read('field-project-337.csv'))==164,'337原位')
    require(set(by_id(read('queue-337.csv')))==set(by_id(read('queue-336.csv'))),'337待核')
    require(set(by_id(read('queue-338.csv')))==set(by_id(read('queue-337.csv'))),'338待核')
    require(len(read('chapters-338.csv'))==2 and len(read('annex-338.csv'))==1,'338分件')
    require(by_id(read('editions-339.csv'))['S0948']['整理SHA256']==catalog['S0948']['存本SHA256'],'339版本')
    require(len(read('ship-parallel-339.csv'))==10 and len(read('ship-posts-339.csv'))==9,'339对读')
    require(set(by_id(read('queue-339.csv')))==set(by_id(read('queue-338.csv'))),'339待核')
    require(set(by_id(read('queue-340.csv')))==set(by_id(read('queue-339.csv'))),'340待核')
    require(len(read('bart-340.csv'))==2 and len(read('usage-340.csv'))==28 and len(read('phrases-340.csv'))==14,'340两处试读')
    require(by_id(read('editions-341.csv'))['S0951']['整理SHA256']==catalog['S0951']['存本SHA256'],'341版本')
    require(len(read('uniform-lines-341.csv'))==4 and len(read('uniform-posts-341.csv'))==3 and len(read('uniform-project-341.csv'))==62,'341原位')
    require(set(by_id(read('queue-341.csv')))==set(by_id(read('queue-340.csv'))),'341待核')
    require(all(by_id(read('editions-342.csv'))[k]['整理SHA256']==catalog[k]['存本SHA256'] for k in ['S0952','S0953']),'342版本')
    require([len(read('voices-'+i+'-342.csv'))for i in ['lines','posts','project','edits']]==[9,10,40,2],'342原位')
    require(set(by_id(read('queue-342.csv')))==set(by_id(read('queue-341.csv'))),'342待核')
    require(set(by_id(read('queue-343.csv')))==set(by_id(read('queue-342.csv'))),'343待核')
    require(len(read('revisits-343.csv'))==21 and len(read('review-343.csv'))==9,'343查档')
    require({x['发文号'] for x in read('replies-343.csv') if x['页号']=='3'}=={'532636072','532636251'},'343第三页')
    require(len(read('quota-posts-344.csv'))==4 and len(read('quota-lines-344.csv'))==33,'344署名及分段')
    require(len(read('quota-pages-344.csv'))==10 and len(read('quota-extra-344.csv'))==4,'344查档')
    require(read('editions-344.csv')[0]['整理SHA256']==catalog['S0005-301']['存本SHA256'],'344番外')
    require(set(by_id(read('queue-344.csv')))==set(by_id(read('queue-343.csv'))),'344待核')
    require(set(by_id(read('queue-345.csv')))==set(by_id(read('queue-344.csv'))),'345待核')
    require(len(read('review-345.csv'))==21 and len(read('context-345.csv'))==110 and len(read('context-hits-345.csv'))==14 and len(read('receipts-345.csv'))==28,'345原位及查档')
    require(set(by_id(read('queue-346.csv')))==set(by_id(read('queue-345.csv'))),'346待核')
    require(len(read('wards-346.csv'))==6 and len(read('usage-346.csv'))==28,'346备校及证据')
    require(by_id(read('editions-347.csv'))['S0954']['整理SHA256']==catalog['S0954']['存本SHA256'],'347版本')
    require(len(read('banquet-lines-347.csv'))==3 and len(read('banquet-posts-347.csv'))==17 and len(read('banquet-project-347.csv'))==25,'347原位')
    require(set(by_id(read('queue-347.csv')))==set(by_id(read('queue-346.csv'))),'347待核')
    require(set(by_id(read('queue-348.csv')))==set(by_id(read('queue-347.csv'))),'348待核')
    require(len(read('newyear-series-348.csv'))==5 and len(read('newyear-parts-348.csv'))==8 and len(read('receipts-348.csv'))==15,'348卷次')
    require(by_id(read('editions-349.csv'))['S0955']['整理SHA256']==catalog['S0955']['存本SHA256'],'349版本')
    require(len(read('clinic-lines-349.csv'))==3 and len(read('clinic-posts-349.csv'))==16 and len(read('clinic-project-349.csv'))==56,'349原位')
    require(set(by_id(read('queue-349.csv')))==set(by_id(read('queue-348.csv'))),'349待核')
    require(set(by_id(read('queue-350.csv')))==set(by_id(read('queue-349.csv'))),'350待核')
    require(len(read('serial-ends-350.csv'))==7 and len(read('serial-parts-350.csv'))==71 and len(read('receipts-350.csv'))==23,'350分件与回执')
    require(set(by_id(read('queue-351.csv')))==set(by_id(read('queue-350.csv'))),'351待核')
    require(len(read('chapter-pages-351.csv'))==42 and len(read('branches-351.csv'))==4 and len(read('receipts-351.csv'))==13,'351复核')
    require(set(by_id(read('queue-352.csv')))==set(by_id(read('queue-351.csv'))),'352待核')
    require(len(read('jidong-352.csv'))==16 and len(read('lwe-352.csv'))==4 and len(read('readings-352.csv'))==3,'352备校及证据')
    require(by_id(read('editions-353.csv'))['S0956']['整理SHA256']==catalog['S0956']['存本SHA256'],'353版本')
    require(len(read('seal-lines-353.csv'))==12 and len(read('seal-posts-353.csv'))==3 and len(read('seal-project-353.csv'))==23,'353原位')
    require(set(by_id(read('queue-353.csv')))==set(by_id(read('queue-352.csv'))),'353待核')
    require(set(by_id(read('queue-354.csv')))==set(by_id(read('queue-353.csv'))),'354待核')
    require(len(read('serial-parts-354.csv'))==83 and len(read('gap-354.csv'))==3 and len(read('receipts-354.csv'))==16,'354核稿')
    require(by_id(read('editions-355.csv'))['S0957']['整理SHA256']==catalog['S0957']['存本SHA256'],'355版本')
    require(len(read('radio-lines-355.csv'))==6 and len(read('radio-posts-355.csv'))==8 and len(read('radio-project-355.csv'))==21,'355原位')
    require(set(by_id(read('queue-355.csv')))==set(by_id(read('queue-354.csv'))),'355待核')
    require(set(by_id(read('queue-356.csv')))==set(by_id(read('queue-355.csv'))),'356待核')
    require(len(read('tieba-hits-356.csv'))==11 and len(read('tieba-locations-356.csv'))==16 and len(read('receipts-356.csv'))==14,'356题录')
    e357,=read('editions-357.csv')
    require(e357['编号']=='S0289-02' and e357['整理SHA256']==catalog['S0289-02']['存本SHA256'],'357选本')
    require(len(read('chapters-357.csv'))==1 and len(read('group-lines-357.csv'))==19 and len(read('group-receipts-357.csv'))==7 and by_id(read('queue-357.csv'))['S0289']['分类']=='B','357核合')
    require(set(by_id(read('queue-357.csv')))==set(by_id(read('queue-356.csv'))),'357待核')
    require(set(by_id(read('queue-358.csv')))==set(by_id(read('queue-357.csv'))),'358待核')
    require([len(read('pan'+part+'-358.csv')) for part in ('','-posts','-readings','-length')]==[11,5,3,2],'358称谓、北朝和版本')
    require(by_id(read('editions-359.csv'))['S0958']['整理SHA256']==catalog['S0958']['存本SHA256'],'359版本')
    require(len(read('patrol-lines-359.csv'))==5 and len(read('patrol-posts-359.csv'))==8 and len(read('patrol-project-359.csv'))==40,'359原位')
    require(set(by_id(read('queue-359.csv')))==set(by_id(read('queue-358.csv'))),'359待核')
    require(set(by_id(read('queue-360.csv')))==set(by_id(read('queue-359.csv'))),'360待核')
    require(len(read('author-posts-360.csv'))==33 and len(read('receipts-360.csv'))==7,'360发文与查档')
    require(set(by_id(read('queue-361.csv')))==set(by_id(read('queue-360.csv'))),'361待核')
    require([len(read(part+'-361.csv')) for part in ('terms','usage','trial')]==[14,11,3],'361用词及试校')
    require(set(by_id(read('queue-362.csv')))==set(by_id(read('queue-361.csv'))),'362待核')
    require(len(read('tieba-hits-362.csv'))==30 and len(read('tieba-locations-362.csv'))==20 and len(read('receipts-362.csv'))==15,'362题录')
    require(set(by_id(read('queue-363.csv')))==set(by_id(read('queue-362.csv'))),'363待核')
    require([len(read('qin-'+part+'-363.csv')) for part in ('sources','markers','duplicates','names')]==[4,26,18,7],'363四章')
    require(set(by_id(read('queue-364.csv')))==set(by_id(read('queue-363.csv'))),'364待核')
    require(len(read('hai-spellings-364.csv'))==55 and len(read('hai-trials-364.csv'))==3 and len(read('receipts-364.csv'))==12,'364异写与查档')
    require(set(by_id(read('queue-365.csv')))==set(by_id(read('queue-364.csv'))),'365待核')
    require([len(read(part+'-365.csv')) for part in ('figures','ratios','positions')]==[5,25,22],'365原图')
    require(by_id(read('editions-366.csv'))['S0959']['整理SHA256']==catalog['S0959']['存本SHA256'],'366版本')
    require(len(read('fruit-lines-366.csv'))==7 and len(read('fruit-posts-366.csv'))==15 and len(read('fruit-project-366.csv'))==15,'366原位')
    require(set(by_id(read('queue-366.csv')))==set(by_id(read('queue-365.csv'))),'366待核')
    require(by_id(read('editions-367.csv'))['N0004-01']['整理SHA256']==catalog['N0004-01']['存本SHA256'],'367版本')
    require([len(read('arrival-'+x+'-367.csv')) for x in ('sources','quotes','project')]==[17,20,18],'367原位及校订')
    require(set(by_id(read('queue-367.csv')))==set(by_id(read('queue-366.csv'))),'367待核')
    require(set(by_id(read('queue-368.csv')))==set(by_id(read('queue-367.csv'))),'368待核')
    require(len(read('serial-posts-368.csv'))==11 and len(read('receipts-368.csv'))==12,'368发文与查档')
    require(set(by_id(read('queue-369.csv')))==set(by_id(read('queue-368.csv'))),'369待核')
    require(len(read('release-status-369.csv'))==30 and sum(int(x['正文分件']) for x in read('release-status-369.csv'))==105,'369公开稿')
    require(set(by_id(read('queue-370.csv')))==set(by_id(read('queue-369.csv'))),'370待核')
    require([len(read('serial-'+x+'-370.csv')) for x in ('posts','edits','trials','codes')]==[38,5,3,3] and len(read('receipts-370.csv'))==18,'370发文与试校')
    require(set(by_id(read('queue-371.csv')))==set(by_id(read('queue-370.csv'))),'371待核')
    require(len(read('bridge-371.csv'))==49 and len(read('bridge-names-371.csv'))==2,'371人名校记')
    require(by_id(read('editions-372.csv'))['S0960']['整理SHA256']==catalog['S0960']['存本SHA256'],'372版本')
    require([len(read('voyage-'+f+'-372.csv'))for f in ('lines','posts','author','project')]==[1,8,4,126],'372原位')
    require(set(by_id(read('queue-372.csv')))==set(by_id(read('queue-371.csv'))),'372待核')
    require(by_id(read('editions-373.csv'))['N0004-04']['整理SHA256']==catalog['N0004-04']['存本SHA256'],'373版本')
    require([len(read('work-'+x+'-373.csv')) for x in ('sources','quotes','project')]==[8,25,19],'373原位及校订')
    require(set(by_id(read('queue-373.csv')))==set(by_id(read('queue-372.csv'))),'373待核')
    require(set(by_id(read('queue-374.csv')))==set(by_id(read('queue-373.csv'))),'374待核')
    require([len(read('interview-'+x+'-374.csv')) for x in ('cues','parts','witnesses')]==[226,6,19],'374引子')
    require(set(by_id(read('queue-375.csv')))==set(by_id(read('queue-374.csv'))),'375待核')
    require([len(read(x+'-375.csv')) for x in ('sonia','sonia-breaks','sonia-posts')]==[46,6,47],'375索尼娅')
    require(by_id(read('editions-376.csv'))['S0961']['整理SHA256']==catalog['S0961']['存本SHA256'],'376版本')
    require([len(read('parade-'+f+'-376.csv'))for f in ('lines','posts','author','project')]==[2,9,4,26] and len(read('annex-376.csv'))==1,'376原位')
    require(set(by_id(read('queue-376.csv')))==set(by_id(read('queue-375.csv'))),'376待核')
    require(set(by_id(read('queue-377.csv')))==set(by_id(read('queue-376.csv'))),'377待核')
    require(len(read('signals-377.csv'))==82 and len(read('receipts-377.csv'))==4,'377发文与查档')
    require(set(by_id(read('queue-378.csv')))==set(by_id(read('queue-377.csv'))),'378待核')
    require([len(read('ezo'+x+'-378.csv')) for x in ('parts','scenes','trials')]==[40,16,3] and len(read('receipts-378.csv'))==10,'378发文与试校')
    require(set(by_id(read('queue-379.csv')))==set(by_id(read('queue-378.csv'))),'379待核')
    require([len(read(x+'-379.csv')) for x in ('zoo-posts','zoo-variants')]==[20,6],'379动物园')
    require(by_id(read('editions-380.csv'))['S0962']['整理SHA256']==catalog['S0962']['存本SHA256'],'380版本')
    require([len(read('jingshan-'+f+'-380.csv'))for f in ('lines','posts','author','project')]==[5,7,3,23],'380原位')
    require(set(by_id(read('queue-380.csv')))==set(by_id(read('queue-379.csv'))),'380待核')
    require(set(by_id(read('queue-381.csv')))==set(by_id(read('queue-380.csv'))),'381待核')
    require([len(read('classes-'+x+'-381.csv')) for x in ('sections','compare','trials','evidence','readings')]==[30,17,5,14,2],'381精文组')
    require(set(by_id(read('queue-382.csv')))==set(by_id(read('queue-381.csv'))),'382待核')
    require([len(read(x+'-382.csv')) for x in ('letters-parts','letters')]==[4,40],'382书信')
    require(by_id(read('editions-383.csv'))['S0963']['整理SHA256']==catalog['S0963']['存本SHA256'],'383版本')
    require([len(read('prices-'+f+'-383.csv'))for f in ('lines','posts','author','project')]==[4,10,5,20],'383原位')
    require(set(by_id(read('queue-383.csv')))==set(by_id(read('queue-382.csv'))),'383待核')
    require(set(by_id(read('queue-384.csv')))==set(by_id(read('queue-383.csv'))),'384待核')
    require([len(read(x+'-384.csv')) for x in ('gaps','hussars','hussars-trials','receipts','search')]==[11,13,2,12,6],'384缺稿与称谓')
    require(set(by_id(read('queue-385.csv')))==set(by_id(read('queue-384.csv'))),'385待核')
    require(len(read('bookmarks-385.csv'))==5 and len(read('receipts-385.csv'))==6,'385出处与查档')
    require(set(by_id(read('queue-386.csv')))==set(by_id(read('queue-385.csv'))),'386待核')
    require([len(read(x+'-386.csv')) for x in ('umikey-timeline','umikey-links','umikey-other','receipts','search')]==[46,11,2,7,7],'386过年')
    require(set(by_id(read('queue-387.csv')))==set(by_id(read('queue-386.csv'))),'387待核')
    require([len(read(x+'-387.csv')) for x in ('duty','duty-trials')]==[22,6],'387白大褂')
    require(by_id(read('editions-388.csv'))['S0964']['整理SHA256']==catalog['S0964']['存本SHA256'],'388版本')
    require([len(read('roots-'+f+'-388.csv'))for f in ('lines','posts','author','project')]==[3,1,46,12],'388原位')
    require(set(by_id(read('queue-388.csv')))==set(by_id(read('queue-387.csv'))),'388待核')
    require(set(by_id(read('queue-389.csv')))==set(by_id(read('queue-388.csv'))),'389待核')
    require([len(read(x+'-389.csv')) for x in ('corpus','shared','volume2013','crosscheck','receipts')]==[1608,6,3,10,4],'389全库指纹')
    require(len({x['归一SHA256']for x in read('corpus-389.csv')})==1605 and len({x['存本SHA256']for x in read('corpus-389.csv')})==1605,'389归一')
    e390,=read('editions-390.csv')
    require(e390['编号']=='S0421-01' and e390['整理SHA256']==catalog['S0421-01']['存本SHA256'],'390选本')
    require([len(read('software-'+f+'-390.csv'))for f in ('lines','posts','receipts','compare')]==[10,7,7,8] and catalog['S0421']['分类']=='H','390核合')
    require(set(by_id(read('queue-390.csv')))==set(by_id(read('queue-389.csv'))),'390待核')
    require(set(by_id(read('queue-391.csv')))==set(by_id(read('queue-390.csv'))),'391待核')
    require([len(read(x+'-391.csv')) for x in ('doctor','doctor-trials')]==[23,10],'391神灯计划')
    require(set(by_id(read('queue-392.csv')))==set(by_id(read('queue-391.csv'))),'392待核')
    require([len(read(x+'-392.csv')) for x in ('matches','receipts')]==[6,6],'392题名近句')
    require(set(by_id(read('queue-393.csv')))==set(by_id(read('queue-392.csv'))),'393待核')
    require([len(read(x+'-393.csv')) for x in ('deng-toc','deng-posts','deng-trial','receipts')]==[19,22,1,8],'393目录及实收')
    require(set(by_id(read('queue-394.csv')))==set(by_id(read('queue-393.csv'))),'394待核')
    e394,=read('editions-394.csv')
    require(e394['编号']=='2178-04' and e394['整理SHA256']==catalog['2178-04']['存本SHA256'],'394选本')
    v394=read('stories-coverage-394.csv')
    require(len(v394)==95 and sum(bool(x['选本'])for x in v394)==72 and sum(x['选本']=='2178-04'for x in v394)==20,'394分选')
    require(len(read('chapters-394.csv'))==20 and sum(int(x['非空白字符'])for x in read('chapters-394.csv'))==1930,'394分章')
    require(set(by_id(read('queue-395.csv')))==set(by_id(read('queue-394.csv'))),'395待核')
    require([len(read(x+'-395.csv'))for x in ('clock','scenes','characters','search','access')]==[17,10,7,7,7],'395行界和查证')
    require(set(by_id(read('queue-396.csv')))==set(by_id(read('queue-395.csv'))),'396待核')
    require([len(read(x+'-396.csv'))for x in ['islands', 'islands-trial']]==[8, 1],'396核稿')
    require(set(by_id(read('queue-397.csv')))==set(by_id(read('queue-396.csv'))),'397待核')
    require([len(read(x+'-397.csv'))for x in ['bonus-posts', 'bonus-lines', 'bonus-receipts']]==[10, 18, 7],'397核稿')
    require(set(by_id(read('queue-398.csv')))==set(by_id(read('queue-397.csv'))),'398待核')
    require([len(read(x+'-398.csv'))for x in ['map-layout', 'map-ships', 'map-trial']]==[121, 14, 1],'398核稿')
    require(set(by_id(read('queue-399.csv')))==set(by_id(read('queue-398.csv'))),'399待核')
    require([len(read(x+'-399.csv'))for x in ['bonus', 'bonus-lines', 'bonus-posts', 'bonus-receipts']]==[3, 27, 3, 7],'399核稿')
    require([x['编号']for x in read('editions-400.csv')]==['S0965','2504-01'],'400选本')
    require(all(x['整理SHA256']==catalog[x['编号']]['存本SHA256']for x in read('editions-400.csv')),'400指纹')
    require([len(read('sketches-'+x+'-400.csv'))for x in ('posts','lines','audio')]==[4,4,2],'400行界')
    require(set(by_id(read('queue-400.csv')))==set(by_id(read('queue-399.csv'))),'400待核')
    require(set(by_id(read('queue-401.csv')))==set(by_id(read('queue-400.csv'))),'401待核')
    e401,=read('editions-401.csv')
    require(e401['编号']=='2178-05' and e401['整理SHA256']==catalog['2178-05']['存本SHA256'],'401选本')
    v401=read('stories-coverage-401.csv')
    require(len(v401)==95 and sum(bool(x['选本'])for x in v401)==78 and sum(x['选本']=='2178-05'for x in v401)==6,'401分选')
    require(len(read('chapters-401.csv'))==6 and sum(int(x['非空白字符'])for x in read('chapters-401.csv'))==455,'401分章')
    require(set(by_id(read('queue-402.csv')))==set(by_id(read('queue-401.csv'))),'402待核')
    require([len(read(x+'-402.csv'))for x in ['roll', 'roll-variants', 'roll-trials']]==[45, 4, 8],'402核稿')
    require(set(by_id(read('queue-403.csv')))==set(by_id(read('queue-402.csv'))),'403待核')
    require([len(read(x+'-403.csv'))for x in ['bonus', 'bonus-lines', 'bonus-posts', 'bonus-receipts', 'coverage']]==[2, 3, 1, 7, 3],'403核稿')
    require(set(by_id(read('queue-404.csv')))==set(by_id(read('queue-403.csv'))),'404待核')
    require([len(read(x+'-404.csv'))for x in ['lamp-chapters', 'lamp-overlap', 'lamp-posts', 'lamp-trial']]==[38, 8, 10, 1],'404核稿')
    require(set(by_id(read('queue-405.csv')))==set(by_id(read('queue-404.csv'))),'405待核')
    require([len(read(x+'-405.csv'))for x in ['xinan-posts', 'chapters', 'xinan-changes', 'editions', 'award']]==[35, 20, 3, 1, 1],'405核稿')
    require(set(by_id(read('queue-406.csv')))==set(by_id(read('queue-405.csv'))),'406待核')
    require([len(read(x+'-406.csv'))for x in ['trade']]==[8],'406核稿')
    require(set(by_id(read('queue-407.csv')))==set(by_id(read('queue-406.csv'))),'407待核')
    require([len(read(x+'-407.csv'))for x in ['codes', 'codes-quotes']]==[7, 16],'407核稿')
    require(set(by_id(read('queue-408.csv')))==set(by_id(read('queue-407.csv'))),'408待核')
    e408,=read('editions-408.csv')
    require(e408['编号']=='S0829-02' and e408['整理SHA256']==catalog['S0829-02']['存本SHA256'],'408选本')
    require([len(read(x+'-408.csv')) for x in ('chapters','report-lines','report-compare','report-receipts')]==[1,8,10,7],'408章及附表')
    require(set(by_id(read('queue-409.csv')))==set(by_id(read('queue-408.csv'))),'409待核')
    require([len(read(x+'-409.csv'))for x in ['night', 'night-files']]==[5, 3],'409核稿')
    require(set(by_id(read('queue-410.csv')))==set(by_id(read('queue-409.csv'))),'410待核')
    require([len(read(x+'-410.csv'))for x in ['flight', 'flight-archives']]==[4, 5],'410核稿')
    require(set(by_id(read('queue-411.csv')))==set(by_id(read('queue-410.csv'))),'411待核')
    require([len(read(x+'-411.csv'))for x in ['bunin', 'bunin-usage', 'bunin-trial']]==[12, 5, 1],'411核稿')
    require(set(by_id(read('queue-412.csv')))==set(by_id(read('queue-411.csv'))),'412待核')
    e412,=read('editions-412.csv')
    require(e412['编号']=='2570-03' and e412['整理SHA256']==catalog['2570-03']['存本SHA256'],'412选本')
    require([len(read(x+'-412.csv')) for x in ('chapters','chronicle-lines','chronicle-compare','chronicle-receipts')]==[1,16,10,7],'412章及附表')
    require(set(by_id(read('queue-413.csv')))==set(by_id(read('queue-412.csv'))),'413待核')
    require([len(read(x+'-413.csv'))for x in ['chapters', 'home-overlap']]==[4, 4],'413核稿')
    require(set(by_id(read('queue-414.csv')))==set(by_id(read('queue-413.csv'))),'414待核')
    require([len(read(x+'-414.csv'))for x in ['indent', 'indent-parts', 'indent-archives', 'indent-posts']]==[20, 11, 11, 22],'414核稿')
    require(set(by_id(read('queue-415.csv')))==set(by_id(read('queue-414.csv'))),'415待核')
    e415,=read('editions-415.csv')
    require(e415['编号']=='2178-56' and e415['整理SHA256']==catalog['2178-56']['存本SHA256'],'415选本')
    v415=read('stories-coverage-415.csv')
    require(len(v415)==95 and sum(bool(x['选本'])for x in v415)==79 and sum(x['选本']=='2178-56'for x in v415)==1,'415分选')
    require(len(read('chapters-415.csv'))==1 and sum(int(x['非空白字符'])for x in read('chapters-415.csv'))==168,'415分章')
    require(set(by_id(read('queue-416.csv')))==set(by_id(read('queue-415.csv'))),'416待核')
    e416,=read('editions-416.csv')
    require(e416['编号']=='2233-10' and e416['整理SHA256']==catalog['2233-10']['存本SHA256'],'416选本')
    require([len(read(x+'-416.csv')) for x in ('chapters','petition-lines','petition-compare','petition-receipts','petition-posts')]==[1,48,5,7,13],'416章及附表')
    require(set(by_id(read('queue-417.csv')))==set(by_id(read('queue-416.csv'))),'417待核')
    require([len(read(x+'-417.csv'))for x in ['receipts', 'pages']]==[17, 37],'417核稿')
    require(set(by_id(read('queue-418.csv')))==set(by_id(read('queue-417.csv'))),'418待核')
    require([len(read(x+'-418.csv'))for x in ['vanka', 'vanka-cross', 'vanka-trials']]==[27, 38, 4],'418核稿')
    require(set(by_id(read('queue-419.csv')))==set(by_id(read('queue-418.csv'))),'419待核')
    e419,=read('editions-419.csv')
    require(e419['编号']=='2576-02' and e419['整理SHA256']==catalog['2576-02']['存本SHA256'],'419选本')
    require([len(read(x+'-419.csv')) for x in ('chapters','wreck-lines','wreck-compare','wreck-receipts','wreck-crosscheck')]==[1,4,6,7,2],'419章及附表')
    require(set(by_id(read('queue-420.csv')))==set(by_id(read('queue-419.csv'))),'420待核')
    require([len(read(x+'-420.csv'))for x in ['trace-index', 'trace-lines', 'trace-names', 'intern', 'receipts', 'access']]==[504, 233, 3, 11, 6, 3],'420核稿')
    require(set(by_id(read('queue-421.csv')))==set(by_id(read('queue-420.csv'))),'421待核')
    require([len(read(x+'-421.csv'))for x in ['reposts', 'knut', 'receipts', 'search']]==[11, 17, 10, 6],'421核稿')
    require(set(by_id(read('queue-422.csv')))==set(by_id(read('queue-421.csv'))),'422待核')
    e422,=read('editions-422.csv')
    require(e422['编号']=='S0289-06' and e422['整理SHA256']==catalog['S0289-06']['存本SHA256'],'422选本')
    require([len(read(x+'-422.csv')) for x in ['chapters', 'supper-lines', 'supper-coverage', 'supper-readings', 'supper-receipts']]==[2, 36, 30, 4, 7],'422章及附表')
    require(set(by_id(read('queue-423.csv')))==set(by_id(read('queue-422.csv'))),'423待核')
    e423,=read('editions-423.csv')
    require(e423['编号']=='2184-01' and e423['整理SHA256']==catalog['2184-01']['存本SHA256'],'423选本')
    require([len(read(x+'-423.csv')) for x in ['chapters', 'temple-compare', 'temple-lines', 'temple-trial', 'temple-posts', 'temple-receipts']]==[1, 8, 21, 7, 7, 7],'423章及附表')
    require(set(by_id(read('queue-424.csv')))==set(by_id(read('queue-423.csv'))),'424待核')
    require([len(read(x+'-424.csv'))for x in ['outline', 'outline-posts', 'outline-author', 'outline-search']]==[15, 9, 223, 4],'424核稿')
    require(set(by_id(read('queue-425.csv')))==set(by_id(read('queue-424.csv'))),'425待核')
    require([len(read(x+'-425.csv'))for x in ['lin', 'receipts', 'search']]==[5, 7, 10],'425核稿')
    require(set(by_id(read('queue-426.csv')))==set(by_id(read('queue-425.csv'))),'426待核')
    e426,=read('editions-426.csv')
    require(e426['编号']=='S0289-08' and e426['整理SHA256']==catalog['S0289-08']['存本SHA256'],'426选本')
    require([len(read(x+'-426.csv')) for x in ['chapters', 'wedding-lines', 'wedding-coverage', 'wedding-readings', 'wedding-receipts']]==[3, 52, 30, 11, 7],'426章及附表')
    require(set(by_id(read('queue-427.csv')))==set(by_id(read('queue-426.csv'))),'427待核')
    require([len(read(x+'-427.csv'))for x in ['river-parts', 'river-posts', 'river-review', 'river-receipts']]==[7, 10, 15, 7],'427核稿')
    require(set(by_id(read('queue-428.csv')))==set(by_id(read('queue-427.csv'))),'428待核')
    require([len(read(x+'-428.csv'))for x in ['receipts', 'retry-prior', 'retry-scope']]==[15, 18, 2],'428核稿')
    require(set(by_id(read('queue-429.csv')))==set(by_id(read('queue-428.csv'))),'429待核')
    require([len(read(x+'-429.csv'))for x in ['byline', 'coauthor', 'pair-lines', 'receipts', 'search']]==[11, 9, 15, 7, 6],'429核稿')
    require(set(by_id(read('queue-430.csv')))==set(by_id(read('queue-429.csv')))-{'S0638'},'430待核')
    require(len(read('chapters-430.csv'))==5 and len(read('annex-430.csv'))==1,'430分件')
    require(set(by_id(read('queue-431.csv')))==set(by_id(read('queue-430.csv'))),'431待核')
    require(len(read('chapters-431.csv'))==5 and by_id(read('editions-431.csv'))['2080']['整理SHA256']==catalog['2080']['存本SHA256']==checks['2080']['原存本SHA256'],'431分件')
    require(set(by_id(read('queue-432.csv')))==set(by_id(read('queue-431.csv')))-{'S0635'},'432待核')
    require(len(read('chapters-432.csv'))==10 and len(read('annex-432.csv'))==2,'432分件')
    require(set(by_id(read('queue-433.csv')))==set(by_id(read('queue-432.csv'))),'433待核')
    require([len(read(x+'-433.csv'))for x in ['liu-lines', 'liu-links', 'receipts', 'project']]==[4, 4, 6, 2],'433核稿')
    require(set(by_id(read('queue-434.csv')))==set(by_id(read('queue-433.csv'))),'434待核')
    require([len(read(x+'-434.csv'))for x in ['post-map', 'post-evidence', 'receipts']]==[191, 23, 15],'434核稿')
    require(set(by_id(read('queue-435.csv')))==set(by_id(read('queue-434.csv'))),'435待核')
    require([len(read(x+'-435.csv'))for x in ['clerks-positions', 'clerks-usage', 'clerks-discussion', 'clerks-readings']]==[39, 27, 8, 2],'435核稿')
    require(set(by_id(read('queue-436.csv')))==set(by_id(read('queue-435.csv'))),'436待核')
    require(len(read('chapters-436.csv'))==4 and by_id(read('editions-436.csv'))['2775']['整理SHA256']==catalog['2775']['存本SHA256']==checks['2775']['原存本SHA256'],'436分件')
    require(set(by_id(read('queue-437.csv')))==set(by_id(read('queue-436.csv'))),'437待核')
    require([len(read(x+'-437.csv'))for x in ['topic', 'topic-lines', 'receipts']]==[33, 11, 12],'437核稿')
    require(set(by_id(read('queue-438.csv')))==set(by_id(read('queue-437.csv'))),'438待核')
    require(len(read('feng-edits-438.csv'))==6 and by_id(read('editions-438.csv'))['2434-06']['整理SHA256']==catalog['2434-06']['存本SHA256'],'438分选')
    require(set(by_id(read('queue-439.csv')))==set(by_id(read('queue-438.csv'))),'439待核')
    require([len(read(x+'-439.csv'))for x in ['agui-parts', 'agui-evidence', 'agui-trials']]==[5, 48, 3],'439核稿')
    require(set(by_id(read('queue-440.csv')))==set(by_id(read('queue-439.csv'))),'440待核')
    require(len(read('chapters-440.csv'))==2 and by_id(read('editions-440.csv'))['2065']['整理SHA256']==catalog['2065']['存本SHA256']==checks['2065']['原存本SHA256'],'440分件')
    require(set(by_id(read('queue-441.csv')))==set(by_id(read('queue-440.csv'))),'441待核')
    require([len(read(x+'-441.csv'))for x in ['world-map', 'world-parts', 'receipts']]==[20, 4, 10],'441核稿')
    require(by_id(read('editions-442.csv'))['S0966']['整理SHA256']==catalog['S0966']['存本SHA256'],'442选本')
    require(len(read('walnut-lines-442.csv'))==21 and len(read('walnut-compare-442.csv'))==4,'442原位')
    require(set(by_id(read('queue-442.csv')))==set(by_id(read('queue-441.csv'))),'442待核')
    require(set(by_id(read('queue-443.csv')))==set(by_id(read('queue-442.csv'))),'443待核')
    e443,=read('editions-443.csv')
    require(e443['编号']=='S0289-28' and e443['整理SHA256']==catalog['S0289-28']['存本SHA256'],'443选本')
    require([len(read(x+'-443.csv')) for x in ['chapters','confession-lines','confession-coverage','confession-events','confession-readings','confession-receipts']]==[2,52,30,6,18,7],'443章及附表')
    require(set(by_id(read('queue-444.csv')))==set(by_id(read('queue-443.csv'))),'444待核')
    require(len(read('chapters-444.csv'))==2 and by_id(read('editions-444.csv'))['2113']['整理SHA256']==catalog['2113']['存本SHA256'] and by_id(read('editions-444.csv'))['2113']['基线SHA256']==checks['2113']['原存本SHA256'],'444分件')
    require(set(by_id(read('queue-445.csv')))==set(by_id(read('queue-444.csv'))),'445待核')
    require([len(read(x+'-445.csv'))for x in ['entry', 'receipts', 'search', 'heroes', 'net-edits']]==[317, 16, 17, 11, 2],'445核稿')
    require(by_id(read('editions-446.csv'))['S0967']['整理SHA256']==catalog['S0967']['存本SHA256'],'446选本')
    require(len(read('fiction-lines-446.csv'))==17 and len(read('fiction-compare-446.csv'))==2,'446原位')
    require(set(by_id(read('queue-446.csv')))==set(by_id(read('queue-445.csv'))),'446待核')
    require(set(by_id(read('queue-447.csv')))==set(by_id(read('queue-446.csv'))),'447待核')
    e447,=read('editions-447.csv')
    require(e447['编号']=='S0289-30' and e447['整理SHA256']==catalog['S0289-30']['存本SHA256'],'447选本')
    require([len(read(x+'-447.csv')) for x in ['chapters','council-lines','council-coverage','council-events','council-readings','council-receipts','council-cross','council-matches']]==[1,47,30,6,13,7,2,4],'447章及附表')
    require(set(by_id(read('queue-448.csv')))==set(by_id(read('queue-447.csv'))),'448待核')
    require(len(read('chapters-448.csv'))==1 and by_id(read('editions-448.csv'))['2290']['整理SHA256']==catalog['2290']['存本SHA256'] and by_id(read('editions-448.csv'))['2290']['基线SHA256']==checks['2290']['原存本SHA256'],'448分件')
    require(set(by_id(read('queue-449.csv')))==set(by_id(read('queue-448.csv'))),'449待核')
    require([len(read(x+'-449.csv'))for x in ['entry', 'receipts', 'search', 'references', 'qiong']]==[16, 13, 7, 10, 8],'449核稿')
    require(by_id(read('editions-450.csv'))['S0968']['整理SHA256']==catalog['S0968']['存本SHA256'],'450选本')
    require(len(read('motion-lines-450.csv'))==11 and len(read('motion-compare-450.csv'))==2,'450原位')
    require(set(by_id(read('queue-450.csv')))==set(by_id(read('queue-449.csv'))),'450待核')
    require(set(by_id(read('queue-451.csv')))==set(by_id(read('queue-450.csv'))),'451待核')
    e451,=read('editions-451.csv')
    require(e451['编号']=='S0289-23' and e451['整理SHA256']==catalog['S0289-23']['存本SHA256'],'451选本')
    require([len(read(x+'-451.csv')) for x in ['chapters','overlap']]==[3,3],'451章及同文')
    require(set(by_id(read('queue-452.csv')))==set(by_id(read('queue-451.csv'))),'452待核')
    require(len(read('chapters-452.csv'))==1 and by_id(read('editions-452.csv'))['2139']['整理SHA256']==catalog['2139']['存本SHA256'] and by_id(read('editions-452.csv'))['2139']['基线SHA256']==checks['2139']['原存本SHA256'],'452分件')
    require(set(by_id(read('queue-453.csv')))==set(by_id(read('queue-452.csv'))),'453待核')
    require([len(read(x+'-453.csv'))for x in ['entry', 'receipts', 'search', 'route', 'blood', 'bart-compare', 'bart-posts']]==[11, 22, 22, 18, 3, 9, 17],'453核稿')
    require(by_id(read('editions-454.csv'))['S0969']['整理SHA256']==catalog['S0969']['存本SHA256'],'454选本')
    require(len(read('school-lines-454.csv'))==20 and len(read('school-compare-454.csv'))==5,'454原位')
    require(set(by_id(read('queue-454.csv')))==set(by_id(read('queue-453.csv'))),'454待核')
    require(set(by_id(read('queue-455.csv')))==set(by_id(read('queue-454.csv'))),'455待核')
    e455,=read('editions-455.csv')
    require(e455['编号']=='S0289-26' and e455['整理SHA256']==catalog['S0289-26']['存本SHA256'],'455选本')
    require([len(read(x+'-455.csv')) for x in ['chapters','overlap']]==[2,4],'455章及同文')
    require(set(by_id(read('queue-456.csv')))==set(by_id(read('queue-455.csv'))),'456待核')
    require(len(read('chapters-456.csv'))==1 and by_id(read('editions-456.csv'))['2834']['整理SHA256']==catalog['2834']['存本SHA256'] and by_id(read('editions-456.csv'))['2834']==by_id(read('editions-195.csv'))['2834'] and checks['2834']['原存本SHA256']==catalog['2834']['存本SHA256'],'456分件')
    require(set(by_id(read('queue-457.csv')))==set(by_id(read('queue-456.csv'))),'457待核')
    require([len(read(x+'-457.csv'))for x in ['entry', 'receipts', 'search', 'chapters-map', 'trial', 'cross']]==[14, 34, 17, 17, 1, 5],'457核稿')
    require(by_id(read('editions-458.csv'))['S0970']['整理SHA256']==catalog['S0970']['存本SHA256'],'458选本')
    require(len(read('parcel-lines-458.csv'))==7 and len(read('parcel-images-458.csv'))==3 and len(read('parcel-compare-458.csv'))==6,'458原位')
    require(set(by_id(read('queue-458.csv')))==set(by_id(read('queue-457.csv'))),'458待核')
    require(set(by_id(read('queue-459.csv')))==set(by_id(read('queue-458.csv'))),'459待核')
    e459,=read('editions-459.csv')
    require(e459['编号']=='S0289-03' and e459['整理SHA256']==catalog['S0289-03']['存本SHA256'],'459选本')
    require([len(read(x+'-459.csv')) for x in ['chapters','overlap']]==[2,5],'459章及同文')
    require(set(by_id(read('queue-460.csv')))==set(by_id(read('queue-459.csv'))),'460待核')
    require(len(read('chapters-460.csv'))==1 and by_id(read('editions-460.csv'))['2931']['整理SHA256']==catalog['2931']['存本SHA256'] and read('annex-460.csv')==[x for x in read('annex-047.csv') if x['编号']=='2931'],'460正文与背景')
    require(set(by_id(read('queue-461.csv')))==set(by_id(read('queue-460.csv'))),'461待核')
    require([len(read(x+'-461.csv'))for x in ['entry', 'receipts', 'search', 'routes', 'islands', 'gaps']]==[9, 16, 15, 6, 4, 4],'461核稿')
    require(len(read('sail-posts-462.csv'))==18 and len(read('sail-lines-462.csv'))==64 and len(read('sail-edits-462.csv'))==11,'462发文')
    require(len(read('chapters-462.csv'))==4 and len(read('annex-462.csv'))==2 and len(read('sail-images-462.csv'))==2,'462支线')
    require(set(by_id(read('queue-462.csv')))==set(by_id(read('queue-461.csv'))),'462待核')
    require(set(by_id(read('queue-463.csv')))==set(by_id(read('queue-462.csv')))-{'N0005-01'},'463讲演')
    require(len(read('chapters-463.csv'))==1 and len(read('annex-463.csv'))==1 and len(read('oration-punctuation-463.csv'))==2,'463依据')
    require(set(by_id(read('queue-464.csv')))==set(by_id(read('queue-463.csv'))),'464待核')
    require(len(read('chapters-464.csv'))==1 and by_id(read('editions-464.csv'))['2098']['整理SHA256']==catalog['2098']['存本SHA256'] and checks['2098']['原存本SHA256']==catalog['2098']['存本SHA256'],'464分件')
    require(by_id(read('editions-465.csv'))['S0971']['整理SHA256']==catalog['S0971']['存本SHA256'],'465选本')
    require(len(read('sendoff-lines-465.csv'))==2 and len(read('sendoff-posts-465.csv'))==3 and len(read('sendoff-compare-465.csv'))==6,'465原位')
    require(set(by_id(read('queue-465.csv')))==set(by_id(read('queue-464.csv'))),'465待核')
    require(set(by_id(read('queue-466.csv')))==set(by_id(read('queue-465.csv'))),'466待核')
    e466,=read('editions-466.csv')
    require(e466['编号']=='S0289-05' and e466['整理SHA256']==catalog['S0289-05']['存本SHA256'],'466选本')
    require([len(read(x+'-466.csv')) for x in ['chapters','overlap']]==[1,6],'466章及同文')
    require(set(by_id(read('queue-467.csv')))==set(by_id(read('queue-466.csv'))),'467待核')
    require(len(read('chapters-467.csv'))==2 and by_id(read('editions-467.csv'))['2830']['整理SHA256']==catalog['2830']['存本SHA256'] and read('annex-467.csv')[0]['SHA256']==by_id([x for x in read('annex-103.csv') if x['编号']=='2830'])['2830']['SHA256'],'467正文与简介')
    require(set(by_id(read('queue-468.csv')))==set(by_id(read('queue-467.csv'))),'468待核')
    require([len(read(x+'-468.csv'))for x in ['receipts', 'search', 'endlinks', 'lastchapter', 'branches']]==[12, 10, 6, 7, 9],'468核稿')
    require(len(read('case-parts-469.csv'))==25 and len(read('chapters-469.csv'))==21 and len(read('annex-469.csv'))==10,'469主线')
    require(set(by_id(read('queue-469.csv')))==set(by_id(read('queue-468.csv'))),'469待核')
    require(set(by_id(read('queue-470.csv')))==set(by_id(read('queue-469.csv'))),'470待核')
    e470,=read('editions-470.csv')
    require(e470['编号']=='S0289-16' and e470['整理SHA256']==catalog['S0289-16']['存本SHA256'],'470选本')
    require([len(read(x+'-470.csv')) for x in ['chapters','overlap']]==[2,17],'470章及同文')
    require(set(by_id(read('queue-471.csv')))==set(by_id(read('queue-470.csv'))),'471待核')
    require(len(read('chapters-471.csv'))==1 and by_id(read('editions-471.csv'))['2728']['整理SHA256']==catalog['2728']['存本SHA256'] and checks['2728']['原存本SHA256']==catalog['2728']['存本SHA256'],'471分件')
    require(len(read('case-parts-472.csv'))==26 and len(read('chapters-472.csv'))==25 and len(read('annex-472.csv'))==2,'472主线')
    require(set(by_id(read('queue-472.csv')))==set(by_id(read('queue-471.csv'))),'472待核')
    require([len(read(x+'-473.csv'))for x in ('chapters','annex','school-posts','school-edits','school-snapshots','receipts')]==[34,5,98,9,23,5],'473校勘')
    require(set(by_id(read('queue-473.csv')))==set(by_id(read('queue-472.csv'))),'473待核')
    require(set(by_id(read('queue-474.csv')))==set(by_id(read('queue-473.csv'))),'474待核')
    e474,=read('editions-474.csv')
    require(e474['编号']=='S0289-14' and e474['整理SHA256']==catalog['S0289-14']['存本SHA256'],'474选本')
    require([len(read(x+'-474.csv')) for x in ['chapters','overlap']]==[1,9],'474章及同文')
    require(set(by_id(read('queue-475.csv')))==set(by_id(read('queue-474.csv'))),'475待核')
    require(len(read('chapters-475.csv'))==3 and by_id(read('editions-475.csv'))['2618']['整理SHA256']==catalog['2618']['存本SHA256'] and read('annex-475.csv')[0]['SHA256']==by_id([x for x in read('annex-034.csv') if x['编号']=='2618'])['2618']['SHA256'],'475正文与后记')
    require(set(by_id(read('queue-476.csv')))==set(by_id(read('queue-475.csv'))),'476待核')
    require([len(read(x+'-476.csv'))for x in ('receipts','borders','border-matches','border-files','border-corpus')]==[9,4,14,100,2],'476核稿')
    require([len(read(x+'-477.csv'))for x in ('chapters','annex','college-posts','college-edits','college-parts','receipts')]==[4,4,80,45,17,5],'477校勘')
    require(set(by_id(read('queue-477.csv')))==set(by_id(read('queue-476.csv'))),'477待核')
    require(set(by_id(read('queue-478.csv')))==set(by_id(read('queue-477.csv'))),'478待核')
    e478,=read('editions-478.csv')
    require(e478['编号']=='S0289-15' and e478['整理SHA256']==catalog['S0289-15']['存本SHA256'],'478选本')
    require([len(read(x+'-478.csv')) for x in ['chapters','overlap']]==[1,10],'478章及同文')
    require(set(by_id(read('queue-479.csv')))==set(by_id(read('queue-478.csv'))),'479待核')
    require(len(read('chapters-479.csv'))==1 and by_id(read('editions-479.csv'))['2345']['整理SHA256']==catalog['2345']['存本SHA256'] and checks['2345']['原存本SHA256']==catalog['2345']['存本SHA256'],'479分件')
    require(set(by_id(read('queue-480.csv')))==set(by_id(read('queue-479.csv')))-{'2370'},'480仅移出2370')
    require(all(read(x+'-480.csv')==[r for r in read(x+'-113.csv') if r['编号']=='2370'] for x in ('chapters','annex','editions')),'480沿用原七件与首楼')
    require(set(by_id(read('queue-481.csv')))==set(by_id(read('queue-480.csv'))),'481待核')
    require([len(read(x+'-481.csv'))for x in ('receipts','battle-links','battle-equipment','lead-delta','lead-points')]==[8,3,12,27,510],'481核稿')
    require(set(by_id(read('queue-482.csv')))==set(by_id(read('queue-481.csv'))),'482待核')
    e482,=read('editions-482.csv')
    require(e482['编号']=='S0289-18' and e482['整理SHA256']==catalog['S0289-18']['存本SHA256'],'482选本')
    require([len(read(x+'-482.csv')) for x in ['chapters','overlap']]==[2,11],'482章及同文')
    require(set(by_id(read('queue-483.csv')))==set(by_id(read('queue-482.csv')))-{'2776'},'483仅移出2776')
    require(len(read('chapters-483.csv'))==1 and by_id(read('editions-483.csv'))['2776']==by_id(read('editions-026.csv'))['2776'] and catalog['2776']['存本SHA256']==read('editions-483.csv')[0]['整理SHA256'],'483沿用026整稿')
    require(by_id(read('editions-484.csv'))['S0972']['整理SHA256']==catalog['S0972']['存本SHA256'],'484选本')
    require([len(read('science-'+x+'-484.csv'))for x in ('lines','posts','compare')]==[3,9,2],'484发文')
    require(set(by_id(read('queue-484.csv')))==set(by_id(read('queue-483.csv'))),'484待核')
    require(set(by_id(read('queue-485.csv')))==set(by_id(read('queue-484.csv'))),'485待核')
    require([len(read(x+'-485.csv'))for x in ('receipts','clue-oil','clue-kim')]==[9,8,10],'485复核')
    require(set(by_id(read('queue-486.csv')))==set(by_id(read('queue-485.csv'))),'486待核')
    e486,=read('editions-486.csv')
    require(e486['编号']=='S0289-20' and e486['整理SHA256']==catalog['S0289-20']['存本SHA256'],'486选本')
    require([len(read(x+'-486.csv')) for x in ['chapters','overlap']]==[3,12],'486章及同文')
    require(set(by_id(read('queue-487.csv')))==set(by_id(read('queue-486.csv'))),'487待核')
    require(len(read('chapters-487.csv'))==1 and by_id(read('editions-487.csv'))['2031']==by_id(read('editions-012.csv'))['2031'] and catalog['2031']['存本SHA256']==read('editions-487.csv')[0]['整理SHA256'],'487沿用012全段')
    require(by_id(read('editions-488.csv'))['S0973']['整理SHA256']==catalog['S0973']['存本SHA256'],'488选本')
    require([len(read('telegram-'+x+'-488.csv'))for x in ('lines','posts','compare','links')]==[3,11,9,4],'488发文')
    require(set(by_id(read('queue-488.csv')))==set(by_id(read('queue-487.csv'))),'488待核')
    require(set(by_id(read('queue-489.csv')))==set(by_id(read('queue-488.csv'))),'489待核')
    e489,=read('editions-489.csv')
    require(e489['编号']=='S0515-01' and e489['整理SHA256']==catalog['S0515-01']['存本SHA256'],'489选本')
    require([len(read(x+'-489.csv')) for x in ['chapters','overlap']]==[16,25],'489章及同文')
    require(set(by_id(read('queue-490.csv')))==set(by_id(read('queue-489.csv'))),'490待核')
    e490,=read('editions-490.csv')
    require(e490['编号']=='S0049-01' and e490['整理SHA256']==catalog['S0049-01']['存本SHA256'],'490选本')
    require([len(read(x+'-490.csv')) for x in ['chapters','overlap']]==[23,15],'490章及同文')
    require(set(by_id(read('queue-491.csv')))==set(by_id(read('queue-490.csv'))),'491待核')
    e491,=read('editions-491.csv')
    require(e491['编号']=='2297-07' and e491['整理SHA256']==catalog['2297-07']['存本SHA256'],'491选本')
    require([len(read(x+'-491.csv')) for x in ['chapters','overlap']]==[3,1],'491章及同文')
    require(set(by_id(read('queue-492.csv')))==set(by_id(read('queue-491.csv'))),'492待核')
    require([len(read(x+'-492.csv'))for x in ('join','false-title','receipts','platforms','tracks-search')]==[4,6,12,6,4],'492交接')
    require(set(by_id(read('queue-493.csv')))==set(by_id(read('queue-492.csv'))),'493待核')
    e493,=read('editions-493.csv')
    require(e493['编号']=='2077-01' and e493['整理SHA256']==catalog['2077-01']['存本SHA256'],'493选本')
    require([len(read(x+'-493.csv')) for x in ['chapters','overlap']]==[10,3],'493章及同文')
    require(set(by_id(read('queue-494.csv')))==set(by_id(read('queue-493.csv')))-{'S0289'} and catalog['S0289']['分类']=='F' and len(read('village-coverage-494.csv'))==30,'494待核')
    e494,=read('editions-494.csv')
    require(e494['编号']=='S0289-11' and e494['整理SHA256']==catalog['S0289-11']['存本SHA256'],'494选本')
    require([len(read(x+'-494.csv')) for x in ['chapters','overlap']]==[3,23],'494章及同文')
    require(set(by_id(read('queue-495.csv')))==set(by_id(read('queue-494.csv'))),'495待核')
    e495,=read('editions-495.csv')
    require(e495['编号']=='S0777-01' and e495['整理SHA256']==catalog['S0777-01']['存本SHA256'],'495选本')
    require([len(read(x+'-495.csv')) for x in ['chapters','overlap']]==[3,50],'495章及同文')
    require(set(by_id(read('queue-496.csv')))==set(by_id(read('queue-495.csv'))),'496待核')
    e496,=read('editions-496.csv')
    require(e496['编号']=='S0401-01' and e496['整理SHA256']==catalog['S0401-01']['存本SHA256'],'496选本')
    require([len(read(x+'-496.csv')) for x in ['chapters','overlap']]==[1,6],'496章及同文')
    require(set(by_id(read('queue-497.csv')))==set(by_id(read('queue-496.csv'))),'497待核')
    e497,=read('editions-497.csv')
    require(e497['编号']=='S0777-04' and e497['整理SHA256']==catalog['S0777-04']['存本SHA256'],'497选本')
    require([len(read(x+'-497.csv')) for x in ['chapters','overlap']]==[3,55],'497章及同文')
    require(set(by_id(read('queue-498.csv')))==set(by_id(read('queue-497.csv'))),'498待核')
    e498,=read('editions-498.csv')
    require(e498['编号']=='S0224-01' and e498['整理SHA256']==catalog['S0224-01']['存本SHA256'],'498选本')
    require([len(read(x+'-498.csv')) for x in ['chapters','overlap']]==[18,2],'498章及同文')
    require(set(by_id(read('queue-499.csv')))==set(by_id(read('queue-498.csv'))),'499待核')
    require(len(read('chapters-499.csv'))==8 and len(read('annex-499.csv'))==1 and by_id(read('editions-499.csv'))['2661']==dict(by_id(read('editions-092.csv'))['2661'],归一SHA256='c83b77de2046ffdaef02b2fb162330f8cec75645249c76b6eda8093563330f92') and catalog['2661']['存本SHA256']==read('editions-499.csv')[0]['整理SHA256'],'499沿用092全稿')
    require(set(by_id(read('queue-500.csv')))==set(by_id(read('queue-499.csv'))),'500待核')
    require({k for k,r in catalog.items() if r['分类']=='F'}<={r['编号'] for r in read('excluded.csv') if r['分类']=='F' and r['证据'] and r['已核范围']},'F类缺排重依据')
    require([x['发文号'] for x in read('liang-500.csv')]==['11635555','11646349','11664894'],'500三帖')
    require(len(read('village-coverage-494.csv'))==30 and len({x['选本']for x in read('village-coverage-494.csv')})==16,'精文组篇分组')
    require([len(read(z+'-501.csv'))for z in ('reply-posts','reply-lines','platforms')]==[9,14,7],'501来源')
    require(set(by_id(read('queue-501.csv')))==set(by_id(read('queue-500.csv'))),'501待核')
    require(sum(int(x['整理字符'])for x in read('editions-501.csv'))==483,'501两篇')
    require(set(by_id(read('queue-502.csv')))==set(by_id(read('queue-501.csv')))-{'S0049'} and catalog['S0049']['分类']=='F' and len(read('treaty-map-502.csv'))==41,'502待核')
    e502,=read('editions-502.csv')
    require(e502['编号']=='S0049-24' and e502['整理SHA256']==catalog['S0049-24']['存本SHA256'],'502选本')
    require([len(read(x+'-502.csv')) for x in ['chapters','overlap']]==[15,6],'502章及同文')
    require(set(by_id(read('queue-503.csv')))==set(by_id(read('queue-502.csv'))),'503待核')
    require(len(read('chapters-503.csv'))==7 and len(read('annex-503.csv'))==2 and by_id(read('editions-503.csv'))['S0508']==by_id(read('editions-142.csv'))['S0508'] and catalog['S0508']['存本SHA256']==read('editions-503.csv')[0]['整理SHA256'],'503沿用142全稿')
    require(set(by_id(read('queue-504.csv')))==set(by_id(read('queue-503.csv')))-{'2599'},'504待核')
    require([len(read(x+'-504.csv'))for x in ('chapters','zoo-posts','zoo-links','zoo-lines')]==[11,20,8,264],'504原帖及分章')
    require(set(by_id(read('queue-505.csv')))==set(by_id(read('queue-504.csv'))),'505待核')
    require(len(by_id(read('trace-index-505.csv')))==505 and set(by_id(read('trace-index-505.csv')))==set(by_id(read('annex-count-505.csv'))),'505题名')
    require([len(read(x+'-505.csv'))for x in ('trace-lines','annex-find','receipts','search','review')]==[236,32,7,6,21],'505核查')
    require(sum(bool(x['同署名命中编号'])for x in read('annex-count-505.csv'))==10,'505署名')
    require(set(by_id(read('queue-506.csv')))==set(by_id(read('queue-505.csv'))),'506待核')
    e506,=read('editions-506.csv')
    require(e506['编号']=='S0224-30' and e506['整理SHA256']==catalog['S0224-30']['存本SHA256'],'506选本')
    require([len(read(x+'-506.csv')) for x in ['chapters','overlap']]==[9,5],'506章及同文')
    require(set(by_id(read('queue-507.csv')))==set(by_id(read('queue-506.csv'))),'507待核')
    require(read('chapters-507.csv')==[x for x in read('chapters-028.csv') if x['编号']=='2815'] and len(read('overlap-507.csv'))==4,'507对照')
    require(by_id(read('editions-507.csv'))['2815']['整理SHA256']==catalog['2815']['存本SHA256']==by_id(read('review-028.csv'))['2815']['存本SHA256'],'507版本')
    require(set(by_id(read('queue-508.csv')))==set(by_id(read('queue-507.csv'))),'508待核')
    require([len(read(x+'-508.csv')) for x in ['chapters','annex','fish-excluded','fish-posts','fish-lines','receipts','search']]==[2,1,2,7,8,10,3],'508数量')
    require([r['选本行']for r in read('fish-lines-508.csv')if r['原行SHA256']!=r['校后行SHA256']]==['9'],'508改一行')
    require(set(by_id(read('queue-509.csv')))==set(by_id(read('queue-508.csv'))),'509待核')
    require([len(read(x+'-509.csv')) for x in ['chapters','annex','battle-posts','battle-sides','battle-lines']]==[5,2,6,2,4],'509数量')
    require(read('chapters-509.csv')[:4]==[x for x in read('chapters-020.csv')if x['编号']=='2247'][:4] and read('annex-509.csv')==[x for x in read('annex-020.csv')if x['编号']=='2247'],'509沿用')
    new509=(base/'text/2247/manuscript.txt').read_bytes().splitlines(True)
    require(len(new509)==297 and hashlib.sha256(b''.join(new509[:278]+new509[286:])).hexdigest()==e509['基线SHA256'],'509复原')
    require(set(by_id(read('queue-510.csv')))==set(by_id(read('queue-509.csv'))),'510待核')
    e510,=read('editions-510.csv')
    require(e510['编号']=='2178-01' and e510['整理SHA256']==catalog['2178-01']['存本SHA256'],'510选本')
    require([len(read(x+'-510.csv')) for x in ['chapters','overlap']]==[3,4],'510章及同文')
    require(set(by_id(read('queue-511.csv')))==set(by_id(read('queue-510.csv'))),'511待核')
    require(len(read('chapters-511.csv'))==1 and len(read('overlap-511.csv'))==9,'511对照')
    require(by_id(read('editions-511.csv'))['2791']['整理SHA256']==catalog['2791']['存本SHA256']==by_id(read('review-209.csv'))['2791']['存本SHA256'],'511版本')
    require(set(by_id(read('queue-512.csv')))==set(by_id(read('queue-511.csv'))),'512待核')
    require([len(read(f+'-512.csv')) for f in ['tax-posts','tax-lines','overlap']]==[4,15,6],'512四帖')
    require({r['编号']:r['整理字符']for r in read('editions-512.csv')}=={'S0977':'177','S0978':'64'},'512两则')
    require(set(by_id(read('queue-513.csv')))==set(by_id(read('queue-512.csv'))),'513待核')
    e513,=read('editions-513.csv')
    require(e513['编号']=='2178-52' and e513['整理SHA256']==catalog['2178-52']['存本SHA256'],'513选本')
    require([len(read(x+'-513.csv')) for x in ['chapters','overlap','column','queries']]==[2,9,4,3],'513章及同文')
    import publish
    publish.main()
    progress=by_id(read('coverage.csv'))
    require(set(progress)==original,'原506条的核查进度')
    refs={k:[] for k in original}
    for name in ['tieba-003.csv','evidence-003.csv','leads-006.csv','leads-007.csv','leads-008.csv','leads-009.csv','leads-010.csv','leads-011.csv','leads-012.csv','leads-013.csv','leads-014.csv','leads-015.csv','leads-016.csv','leads-017.csv','leads-018.csv']:
        for x in read(name):
            k=x['编号']
            refs[k].append(name)
            if name in ('leads-008.csv','leads-009.csv','leads-010.csv','leads-011.csv','leads-012.csv','leads-013.csv','leads-014.csv','leads-015.csv','leads-016.csv','leads-017.csv','leads-018.csv'):
                require(x['原帖']==catalog[k]['来源'] and x['作品']==catalog[k]['作品'],k)
    refs['S0631'].append('chapters.csv')
    for k in e122:refs[k].append('review-122.csv')
    refs['S0724'].append('review-120.csv')
    refs['S0722'].append('review-117.csv')
    refs['S0033'].append('lushun-positions-115.csv')
    for k in original.intersection(d135):refs[k].append('directory-135.csv')
    for k in e138:refs[k].append('review-138.csv')
    for k in e142:refs[k].append('review-142.csv')
    refs['S0555'].append('review-144.csv')
    for k in original.intersection(e148):refs[k].append('review-148.csv')
    for k in w159:refs[k].append('aliases-159.csv')
    refs['S0465'].append('review-161.csv')
    for k in original.intersection(by_id(read('receipts-189.csv'))):refs[k].append('receipts-189.csv')
    for k in original.intersection(by_id(read('receipts-196.csv'))):refs[k].append('receipts-196.csv')
    for k in original.intersection(by_id(read('receipts-199.csv'))):refs[k].append('receipts-199.csv')
    refs['S0005'].append('review-200.csv')
    for k in {x['编号']for x in r206}:refs[k].append('receipts-206.csv')
    for k in ['S0052','S0054']:refs[k].append('review-206.csv')
    for k in {x['编号']for x in r211}:refs[k].append('receipts-211.csv')
    refs['S0060'].append('review-211.csv')
    for k in {x['编号']for x in r212}:refs[k].append('receipts-212.csv')
    refs['S0095'].append('review-212.csv')
    for k in {x['编号']for x in r216}:refs[k].append('receipts-216.csv')
    refs['S0157'].append('review-216.csv')
    for k in set(d219)&original:refs[k].append('directory-219.csv')
    for k in {x['编号']for x in r219}&original:refs[k].append('receipts-219.csv')
    for k in {x['编号']for x in r221}&original:refs[k].append('receipts-221.csv')
    refs['S0214'].append('review-221.csv')
    refs['S0060'].append('review-222.csv')
    for k in {x['编号']for x in r224}&original:refs[k].append('receipts-224.csv')
    refs['S0237'].append('review-224.csv')
    refs['S0054'].append('review-226.csv')
    for k in {x['编号']for x in r227}&original:refs[k].append('receipts-227.csv')
    refs['S0299'].append('penglai-227.csv')
    for k in {x['编号']for x in r228}&original:refs[k].append('receipts-228.csv')
    for k in {x['编号']for x in r232}&original:refs[k].append('receipts-232.csv')
    for k in {x['编号']for x in r234}&original:refs[k].append('receipts-234.csv')
    for k in {x['编号']for x in r238}&original:refs[k].append('receipts-238.csv')
    for k in {x['编号']for x in r240}&original:refs[k].append('receipts-240.csv')
    for k in {x['编号']for x in r243}&original:refs[k].append('receipts-243.csv')
    for k in {x['编号']for x in r247}&original:refs[k].append('receipts-247.csv')
    for k in {x['编号']for x in r248}&original:refs[k].append('receipts-248.csv')
    for k in {x['编号']for x in r251}&original:refs[k].append('receipts-251.csv')
    for k in {x['编号']for x in r254}&original:refs[k].append('receipts-254.csv')
    for k in {x['编号']for x in r259}&original:refs[k].append('receipts-259.csv')
    for k in {x['编号']for x in r281}&original:refs[k].append('receipts-281.csv')
    for k in {x['编号']for x in r285}&original:refs[k].append('receipts-285.csv')
    for k in {x['编号']for x in read('crosslinks-294.csv')}&original:refs[k].append('crosslinks-294.csv')
    for k in {x['编号']for x in read('voyage-access-312.csv')}&original:refs[k].append('voyage-access-312.csv')
    leads425=set(['S0184', 'S0394', 'S0399'])
    require(leads425<={x['编号']for x in read('receipts-425.csv')}&original,'425原线索回执')
    for k in leads425:refs[k].append('receipts-425.csv')
    leads428=set(['S0004', 'S0144', 'S0493', 'S0505', 'S0518', 'S0643', 'S0723', 'S0184'])
    require(leads428<={x['编号']for x in read('receipts-428.csv')}&original,'428原线索回执')
    for k in leads428:refs[k].append('receipts-428.csv')
    leads429=set(['S0230', 'S0529', 'S0679'])
    require(leads429<={x['编号']for x in read('receipts-429.csv')}&original,'429原线索回执')
    for k in leads429:refs[k].append('receipts-429.csv')
    leads433=set(['S0045', 'S0041', 'S0136', 'S0027'])
    require(leads433<={x['编号']for x in read('receipts-433.csv')}&original,'433原线索回执')
    for k in leads433:refs[k].append('receipts-433.csv')
    leads445=set(['S0001', 'S0004', 'S0008'])
    require(leads445<={x['编号']for x in read('receipts-445.csv')}&original,'445原线索回执')
    for k in leads445:refs[k].append('receipts-445.csv')
    leads449=set(['S0476', 'S0491', 'S0680'])
    require(leads449<={x['编号']for x in read('receipts-449.csv')}&original,'449原线索回执')
    for k in leads449:refs[k].append('receipts-449.csv')
    leads453=set(['S0093', 'S0717', 'S0693'])
    require(leads453<={x['编号']for x in read('receipts-453.csv')}&original,'453原线索回执')
    for k in leads453:refs[k].append('receipts-453.csv')
    leads457=set(['S0056', 'S0249', 'S0338', 'S0406', 'S0452', 'S0617', 'S0686'])
    require(leads457<={x['编号']for x in read('receipts-457.csv')}&original,'457原线索回执')
    for k in leads457:refs[k].append('receipts-457.csv')
    leads461=set(['S0681', 'S0684', 'S0688', 'S0689', 'S0695', 'S0708', 'S0710', 'S0713', 'S0714'])
    require(leads461<={x['编号']for x in read('receipts-461.csv')}&original,'461原线索回执')
    for k in leads461:refs[k].append('receipts-461.csv')
    leads468={'S0607','S0684'}
    require(leads468<={x['编号']for x in read('receipts-468.csv')}&original,'468原线索回执')
    for k in leads468:refs[k].append('receipts-468.csv')
    leads472={'S0086'}
    require(leads472<={x['编号']for x in read('receipts-472.csv')}&original,'472原线索回执')
    for k in leads472:refs[k].append('receipts-472.csv')
    leads485={'S0562', 'S0398', 'S0513'}
    require(leads485<={x['编号']for x in read('receipts-485.csv')}&original,'485原线索回执')
    for k in leads485:refs[k].append('receipts-485.csv')
    require(len(read('receipts-496.csv'))==5 and len(read('shore-titles-496.csv'))==2,'496查档与后记')
    for k in ('S0094','S0383'):refs[k].append('receipts-496.csv')
    require(by_id(read('review-503.csv'))['S0508']['分类']=='A','503原线索')
    refs['S0508'].append('review-503.csv')
    for r505 in read('review-505.csv'):
        if r505['编号'] in original:refs[r505['编号']].append('review-505.csv')
    for key508 in sorted({r['编号'] for r in read('receipts-508.csv')} & original):refs[key508].append('receipts-508.csv')
    for k,x in progress.items():
        require(x['类别']==catalog[k]['分类'] and x['作品']==catalog[k]['作品'],k)
        require(x['证据表']==('、'.join(refs[k]) or 'leads.md'),k)
        state='已取旧页七章并核准提案故事' if k=='S0508' else '已取部分缺章' if k=='S0052' else '已取旧页连载' if k in ('S0095','S0157','S0214') or k in e122 or k in e138 or k in e142 or k=='S0555' or k in e148 or k in ('S0465','S0005') else '已取完篇待校' if k=='S0724' else '已取完篇并核准' if k in ('S0722','S0060','S0237','S0054') else '已取连载两版' if k=='S0033' else '仅取得已制旧版' if k=='S0631' else '有专项核查记录' if refs[k] else '题录初筛'
        require(x['进度']==state,k)
    print(len(catalog), Counter(x['分类'] for x in catalog.values()), '未取',len(pending))

if __name__=='__main__':
    main()
