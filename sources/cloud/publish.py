"""从公开校核记录生成达标书目。只读取公开字段，默认检查，--write 更新。"""
import argparse
from functools import lru_cache
import csv
import re
from collections import defaultdict
from pathlib import Path
from html import escape

root = Path(__file__).resolve().parent
dest = root / 'ready'


def load(name):
    with (root / name).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def clean(value):
    return escape(value, quote=False).replace('|', '&#124;').replace('[', '&#91;').replace(']', '&#93;')


def check(ok, message):
    if not ok:
        raise ValueError(message)


@lru_cache(maxsize=None)
def group(name):
    groups = defaultdict(list)
    for row in load(name):
        groups[row['编号']].append(row)
    return groups


links_by_id165 = group('byline-165.csv')
history168 = group('counterpart-168.csv')
postmarks170 = group('postmarks-170.csv')
postranges174 = group('postranges-174.csv')
annexlinks180 = group('annexlinks-180.csv')
figures182 = group('figures-182.csv')
sections184 = group('sections-184.csv')
proposal185 = group('proposal-185.csv')
headings189 = group('headings-189.csv')
origins192 = group('origins-192.csv')
series194 = group('series-194.csv')
boundaries201 = group('boundaries-201.csv')
mastheads176 = group('mastheads-176.csv')


def previous_links(by_batch, records, chapters):
    # 只把在旧批次出现过的原号引向现行记录，不计为新增书目。
    current = {r['编号']: chapters[r['编号']][0] for r in records}
    history = defaultdict(set)
    for name in ['release-033.csv', *sorted(root.glob('release-additions-*.csv'))]:
        for r in load(name):
            k = r['编号']
            old = r['核稿批次']
            check(r['目录'].lower() == f'ready/{old}.md#{k.lower()}', k)
            if current.get(k) != old:
                history[old].add(k)
    catalog = {r['编号']: r for r in load('catalog.csv')}
    for old, keys in sorted(history.items()):
        by_batch[old] += ['---', '', '**历史编号去向**', '']
        for k in sorted(keys):
            if k in current:
                tag = current[k]
                target = f'[转至第{tag}批的现行选本]({tag}.md#{k.lower()})'
            else:
                record = catalog[k]
                check(record['分类'] != 'A', k)
                target = f"《{clean(record['作品'])}》已改列 {record['分类']} 类，见[总目](../catalog.csv)。"
                if k == '2868':
                    target += ' [第048批改列依据](../review-048.md)'
            by_batch[old] += [f'### {k}', '', target, '']


def section(k, entry, book, tag, parts, extras):
    digest = entry['存本SHA256']
    count = int(entry['非空白字符'])
    check(parts and sum(int(x['非空白字符']) for x in parts) == count, k)
    check(book['可开始制作'] == '是' and digest.startswith(book['版本指纹']), k)
    note = entry['复核说明']
    suffix = book['底稿依据'].rstrip('。')
    if suffix and note.rstrip('。').endswith(suffix):
        note = re.sub(r'\s*\d{3}复核。$', '', note.rstrip('。')[:-len(suffix)]).strip()
    if tag in ('035','036','037','038','039','040','041','042','043','044','045','046','047','048','049','050','051','052','053','054','055','056','057','058','059','060','061','062','063','064','065','066','067','068','069','070','071','072','073','074','075','076','077','078','079','080','081','082','083','085','086','087','089','090','091','092','093','094','095','096','097','098','099','100','101','102','103','104','105','106','109','110','111','112','114','115','117','222','223','224','225','226','230','231','233','236','237','244','245','249','250','256','262','266','269','271','272','275','278','284','287','289','291','292','295','296','300','301','302','304','308','309','313','314','315','316','318','320','321','324','325','327','328','331','333','334','337','338','339','341','342','347','349','353','355','357','359','366','367','372','373','376','380','383','388','390','394','400','401','408','412','415','416','419','422','423','426','430','431','432','436','438','440','442','443','444','446','447','448','450','451','452','454','455','456','458','459','460','463','464','465','466','467','470','471','474','475','478','479','480','482','483','484','486','487','488','489','490','491','493','494','495','496','497','498','499','501','502','503','504','506','507','508','509','510','511','512','513') and note:
        note = '历史记录，现行判定见核准依据。' + note
    lines = [f'## {k}', '', f"**{clean(entry['作品'])}**　{clean(entry['署名'])}", '',
             f"[作品来源]({entry['来源']}) · [第{tag}批](../review-{tag}.md) · [版本对照](../versions.csv) · [返回书目](README.md)", '',
             f"选本范围　{clean(entry['选用范围'])}　{count:,} 字　核稿日 {book['底稿核查日']}", '',
             f"核准依据　{clean(book['底稿依据'])}", '',
             *([f"校记　{clean(note)}", ''] if note and note != "原帖见 sources-019.csv。" else []),
             f"选本 SHA-256　`{digest}`", '']
    if (root / 'text' / k / 'manuscript.txt').is_file():
        lines[4:4] = [f"[阅读完整正文](../text/{k}/manuscript.txt) · [分章阅读](../text/{k}/README.md)", '']
    if (root / 'text' / k / 'bonus' / 'index.csv').is_file():
        lines[4] = f"[主稿](../text/{k}/manuscript.txt) · [含番外的合读顺序](../text/{k}/README.md) · [番外与校记](../bonus-397.md)"
    if k in ('2285', '2296', '2828'):
        lines[4] = f"[主稿](../text/{k}/manuscript.txt) · [附件位置](../text/{k}/README.md) · [来源与校读](../bonus-399.md)"
    if k in ('2044', 'N0051'):
        lines[4] = f"[主稿](../text/{k}/manuscript.txt) · [附件位置](../text/{k}/README.md) · [来源与校读](../bonus-403.md)"
    if k == 'N0051':
        lines[2] += '（转帖保存，原作者待核）'
    links165 = [r for r in links_by_id165.get(k, ()) if r['选本SHA256'] == digest]
    if links165:
        lines.extend(['**旧页所列回链**　[出处与范围](../byline-165.md)', ''])
        for r in links165:
            label = r['原发或转载回链'].split('/')[2]
            source = clean(r['证据']) + '第' + r['证据行'] + '行'
            lines.append(f"- [{label}](<{r['原发或转载回链']}>) · [{source}](<{r['核对页']}>)　{clean(r['对应范围'])}")
        lines.append('')

    if k == 'S0912' and digest == '0fe526497eb8bb36b8445490f55f56e8946b10bc52851ad64d426c79e5024762':
        lines.extend(['[文集原发题号5529](https://lgqmonline.top/thread-5529-1-1.html) · [旧页与末篇范围](../review-164.md)', ''])
    matches168 = [r for r in history168.get(k, ()) if r['选本SHA256'] == digest]
    if matches168:
        lines.extend(['**历史版本对照**　[同文与转载范围](../counterpart-168.md)', ''])
        for r in matches168:
            h, path = r['原库提交'], r['文件路径']
            a, b = r['原页起行'], r['原页末行']
            ref = f'https://github.com/lzjluzijie/lgqm/blob/{h}/{path}#L{a}-L{b}'
            lines.append(f'- [{path} 第{a}至{b}行](<{ref}>) · 修订 {h[:8]}')
        lines.append('')
    links170 = [r for r in postmarks170.get(k, ()) if r['选本SHA256'] == digest]
    if links170:
        lines.extend(['**北朝固定发文号**　[分件对照与转载范围](../postmarks-170.md)', ''])
        for r in links170:
            lines.append(f"- 第{r['顺序']}件 · [PID {r['固定发文号']}](<{r['分件存档']}>) · {clean(r['发文署名'])} · {r['定位性质']}")
        lines.append('')
    links174 = [r for r in postranges174.get(k, ()) if r['选本SHA256'] == digest]
    if links174:
        lines.extend(['**北朝分件定位补录**　[跨帖范围与差异](../postranges-174.md)', ''])
        chapters174 = defaultdict(list)
        for r in links174:
            chapters174[r['顺序']].append(f"[PID {r['固定发文号']}](<{r['分件存档']}>)")
        for ord174, pointers174 in chapters174.items():
            lines.append(f"- 第{ord174}件 · " + ' · '.join(pointers174))
        lines.append('')
    heads176 = [r for r in mastheads176.get(k, ()) if r['选本SHA256'] == digest]
    if heads176:
        lines.extend(['**署名与旧页刊期**　[范围和权属](../mastheads-176.md)', ''])
        for r in heads176:
            loc176 = r['页址'] + ('#L' + r['署名行'].split('/')[0] if r['证据页']=='旧页' else '')
            date176 = r['记载起日'] + ' 至 ' + r['记载更新'] if r['记载起日'] else '日期空缺'
            ref176 = f" · [贴吧母帖](<{r['补录母帖']}>)" if r['补录母帖'] else ''
            lines.append(f"- [{r['证据页']} 第{r['署名行']}行](<{loc176}>) · {clean(r['署名依据'])} · {date176}（{r['适用范围']}）{ref176}")
        lines.append('')
    if k in ('S0786','S0787','S0788','S0789'):
        lines.extend(['[日报汇编页署名与逐段对照](../release-042.md) · [补署记录](../release-042.csv)', ''])
    if k in group('anchors-042.csv'):
        lines.extend(['[来源行号补充表](../anchors-042.csv)（按编号查找）', ''])
    if k in group('release-034.csv'):
        lines.extend(['[核对作者旧名与转载范围](../release-034.md)', ''])
    if k == '2118':
        lines.extend(['[篇外存稿 · 程程独白](../monologue-323.md) · [作者删稿说明与新笔名](../review-323.md)。保留主篇四件原顺序。', ''])
    if k == '2506':
        lines.extend(['[十五帖与两次接龙](../review-330.md) · 定稿回填及异文核对。', ''])
    if k == '2680':
        lines.extend(['[序曲和十一章存档、遮字校补](../review-326.md) · 仍仅选第三至五章。', ''])
        lines.extend(['[第三章与《大图书馆之谶》的关联](../review-323.md)', ''])
    if k == '2309':
        lines.extend(['[两版署名与改写说明](../branches-157.md)', ''])
    if k == '2041':
        lines.extend(['[附录中YYYYY补写另归S0716](035.md#S0716)，本篇只读从天降鹰原作。', ''])
    if k in group('anchors-043.csv'):
        lines.extend(['[补核来源行号和分段差异](../anchors-043.csv) · [来源说明](../release-043.md)', ''])
    if k in group('anchors-044.csv'):
        lines.extend(['[余差复验](../anchors-044.csv) · [勘误与图注](../release-044.md)', ''])
    if k in group('release-046.csv'):
        lines.extend(['[第046批署名和转载核查](../release-046.md) · [行段证据](../release-046.csv)', ''])
    if k in group('handoff-046.csv'):
        lines.extend(['[第046批前成品范围待核的选本](../handoff-046.csv)（排期以[制作总表](../../../production/list.csv)为准）', ''])
    if k in group('release-045.csv'):
        lines.extend(['[原始署名与转载核查](../release-045.md) · [行段证据](../release-045.csv)', ''])
    if k in group('release-047.csv'):
        lines.extend(['[报刊异本、作者答复与续稿核查](../release-047.md) · [行段依据](../release-047.csv)', ''])
    if k in group('release-048.csv'):
        lines.extend(['[作者回帖与异本](../release-048.md) · [行段依据](../release-048.csv)', ''])
    if k in group('release-049.csv'):
        lines.extend(['[回帖与分章](../release-049.md) · [行段依据](../release-049.csv)', ''])
    if k in group('release-050.csv'):
        lines.extend(['[原稿补证](../release-050.md) · [行段依据](../release-050.csv)', ''])
    if k in group('release-051.csv'):
        lines.extend(['[原稿补证](../release-051.md) · [行段依据](../release-051.csv)', ''])
    if k in group('release-052.csv'):
        lines.extend(['[旧稿原页](../release-052.md) · [附记核对](../notes-052.csv)', ''])
    if k in group('release-053.csv'):
        lines.extend(['[补篇与转载答复](../release-053.md) · [分段](../boundaries-053.csv)', ''])
    if k in group('release-054.csv'):
        lines.extend(['[附篇及署名](../release-054.md) · [附篇分段](../boundaries-054.csv)', ''])
    if tag == '127':
        lines.extend(['[核稿依据](../review-127.md) · [转载范围](../release-additions-127.csv)', ''])
    if tag == '128':
        lines.extend(['[核稿依据](../review-128.md) · [转载范围](../release-additions-128.csv)', ''])
    if tag == '130':
        lines.extend(['[核稿依据](../review-130.md) · [转载范围](../release-additions-130.csv)', ''])
    if tag == '132':
        lines.extend(['[核稿依据](../review-132.md) · [转载范围](../release-additions-132.csv)', ''])
    if tag == '133':
        lines.extend(['[核稿依据](../review-133.md) · [转载范围](../release-additions-133.csv)', ''])
    if tag == '136':
        lines.extend(['[核稿依据](../review-136.md) · [转载范围](../release-additions-136.csv)', ''])
    if tag == '137':
        lines.extend(['[核稿依据](../review-137.md) · [转载范围](../release-additions-137.csv)', ''])
    if tag == '144':
        lines.extend(['[核稿依据](../review-144.md) · [转载范围](../release-additions-144.csv)', ''])
    if tag == '145':
        lines.extend(['[核稿依据](../review-145.md) · [转载范围](../release-additions-145.csv)', ''])
    if tag == '147':
        lines.extend(['[核稿依据](../review-147.md) · [转载范围](../release-additions-147.csv)', ''])
    if tag == '150':
        lines.extend(['[核稿依据](../review-150.md) · [转载范围](../release-additions-150.csv)', ''])
    if tag == '152':
        lines.extend(['[核稿依据](../review-152.md) · [转载范围](../release-additions-152.csv)', ''])
    if tag == '153':
        lines.extend(['[核稿依据](../review-153.md) · [转载范围](../release-additions-153.csv)', ''])
    if tag == '156':
        lines.extend(['[核稿依据](../review-156.md) · [转载范围](../release-additions-156.csv)', ''])
    if tag == '163':
        lines.extend(['[核稿依据](../review-163.md) · [转载范围](../release-additions-163.csv)', ''])
    if tag == '164':
        lines.extend(['[核稿依据](../review-164.md) · [转载范围](../release-additions-164.csv)', ''])
    if tag == '172':
        lines.extend(['[核稿依据](../review-172.md) · [转载范围](../release-additions-172.csv)', ''])
    if tag == '176':
        lines.extend(['[核稿依据](../review-176.md) · [转载范围](../release-additions-176.csv)', ''])
    if tag == '179':
        lines.extend(['[核稿依据](../review-179.md) · [转载范围](../release-additions-179.csv)', ''])
    if tag == '181':
        lines.extend(['[核稿依据](../review-181.md) · [转载范围](../release-additions-181.csv)', ''])
    if tag == '182':
        lines.extend(['[核稿依据](../review-182.md) · [转载范围](../release-additions-182.csv)', ''])
    if tag == '184':
        lines.extend(['[核稿依据](../review-184.md) · [转载范围](../release-additions-184.csv)', ''])
    if tag == '186':
        lines.extend(['[核稿依据](../review-186.md) · [转载范围](../release-additions-186.csv)', ''])
    if tag == '187':
        lines.extend(['[核稿依据](../review-187.md) · [转载范围](../release-additions-187.csv)', ''])
    if tag == '190':
        lines.extend(['[核稿依据](../review-190.md) · [转载范围](../release-additions-190.csv)', ''])
    if tag == '194':
        lines.extend(['[核稿依据](../review-194.md) · [转载范围](../release-additions-194.csv)', ''])
    if tag == '202':
        lines.extend(['[核稿依据](../review-202.md) · [转载范围](../release-additions-202.csv)', ''])
    if tag == '204':
        lines.extend(['[核稿依据](../review-204.md) · [转载范围](../release-additions-204.csv)', ''])
    if tag == '205':
        lines.extend(['[核稿依据](../review-205.md) · [转载范围](../release-additions-205.csv)', ''])
    if tag == '207':
        lines.extend(['[核稿依据](../review-207.md) · [转载范围](../release-additions-207.csv)', ''])
    if tag == '210':
        lines.extend(['[核稿依据](../review-210.md) · [转载范围](../release-additions-210.csv)', ''])
    if tag == '214':
        lines.extend(['[核稿依据](../review-214.md) · [转载范围](../release-additions-214.csv)', ''])
    if tag == '215':
        lines.extend(['[核稿依据](../review-215.md) · [转载范围](../release-additions-215.csv)', ''])
    if tag == '218':
        lines.extend(['[核稿依据](../review-218.md) · [转载范围](../release-additions-218.csv)', ''])
    if tag == '222':
        lines.extend(['[核稿依据](../review-222.md) · [转载范围](../release-additions-222.csv)', ''])
    if tag == '223':
        lines.extend(['[核稿依据](../review-223.md) · [转载范围](../release-additions-223.csv)', ''])
    if tag == '224':
        lines.extend(['[核稿依据](../review-224.md) · [转载范围](../release-additions-224.csv)', ''])
    if tag == '225':
        lines.extend(['[核稿依据](../review-225.md) · [转载范围](../release-additions-225.csv)', ''])
    if tag == '226':
        lines.extend(['[核稿依据](../review-226.md) · [转载范围](../release-additions-226.csv)', ''])
    if tag == '230':
        lines.extend(['[核稿依据](../review-230.md) · [转载范围](../release-additions-230.csv)', ''])
    if tag == '231':
        lines.extend(['[核稿依据](../review-231.md) · [转载范围](../release-additions-231.csv)', ''])
    if tag == '233':
        lines.extend(['[核稿依据](../review-233.md) · [转载范围](../release-additions-233.csv)', ''])
    if tag == '236':
        lines.extend(['[核稿依据](../review-236.md) · [转载范围](../release-additions-236.csv)', ''])
    if tag == '237':
        lines.extend(['[核稿依据](../review-237.md) · [转载范围](../release-additions-237.csv)', ''])
    if tag == '244':
        lines.extend(['[核稿依据](../review-244.md) · [转载范围](../release-additions-244.csv)', ''])
    if tag == '245':
        lines.extend(['[核稿依据](../review-245.md) · [转载范围](../release-additions-245.csv)', ''])
    if tag == '249':
        lines.extend(['[核稿依据](../review-249.md) · [转载范围](../release-additions-249.csv)', ''])
    if tag == '250':
        lines.extend(['[核稿依据](../review-250.md) · [转载范围](../release-additions-250.csv)', ''])
    if tag == '256':
        lines.extend(['[核稿依据](../review-256.md) · [转载范围](../release-additions-256.csv)', ''])
    if tag == '262':
        lines.extend(['[核稿依据](../review-262.md) · [转载范围](../release-additions-262.csv)', ''])
    if tag == '266':
        lines.extend(['[核稿依据](../review-266.md) · [转载范围](../release-additions-266.csv)', ''])
    if tag == '269':
        lines.extend(['[核稿依据](../review-269.md) · [转载范围](../release-additions-269.csv)', ''])
    if tag == '271':
        lines.extend(['[核稿依据](../review-271.md) · [转载范围](../release-additions-271.csv)', ''])
    if tag == '272':
        lines.extend(['[核稿依据](../review-272.md) · [转载范围](../release-additions-272.csv)', ''])
    if tag == '275':
        lines.extend(['[核稿依据](../review-275.md) · [转载范围](../release-additions-275.csv)', ''])
    if tag == '278':
        lines.extend(['[核稿依据](../review-278.md) · [转载范围](../release-additions-278.csv)', ''])
    if tag == '284':
        lines.extend(['[核稿依据](../review-284.md) · [转载范围](../release-additions-284.csv)', ''])
    if tag == '287':
        lines.extend(['[核稿依据](../review-287.md) · [转载范围](../release-additions-287.csv)', ''])
    if tag == '289':
        lines.extend(['[核稿依据](../review-289.md) · [转载范围](../release-additions-289.csv)', ''])
    if tag == '291':
        lines.extend(['[核稿依据](../review-291.md) · [转载范围](../release-additions-291.csv)', ''])
    if tag == '292':
        lines.extend(['[核稿依据](../review-292.md) · [转载范围](../release-additions-292.csv)', ''])
    if tag == '295':
        lines.extend(['[核稿依据](../review-295.md) · [转载范围](../release-additions-295.csv)', ''])
    if tag == '296':
        lines.extend(['[核稿依据](../review-296.md) · [转载范围](../release-additions-296.csv)', ''])
    if tag == '300':
        lines.extend(['[核稿依据](../review-300.md) · [转载范围](../release-additions-300.csv)', ''])
    if tag == '301':
        lines.extend(['[核稿依据](../review-301.md) · [转载范围](../release-additions-301.csv)', ''])
    if tag == '302':
        lines.extend(['[核稿依据](../review-302.md) · [转载范围](../release-additions-302.csv)', ''])
    if tag == '304':
        lines.extend(['[核稿依据](../review-304.md) · [转载范围](../release-additions-304.csv)', ''])
    if tag == '308':
        lines.extend(['[核稿依据](../review-308.md) · [转载范围](../release-additions-308.csv)', ''])
    if tag == '309':
        lines.extend(['[核稿依据](../review-309.md) · [转载范围](../release-additions-309.csv)', ''])
    if tag == '313':
        lines.extend(['[核稿依据](../review-313.md) · [转载范围](../release-additions-313.csv)', ''])
    if tag == '314':
        lines.extend(['[核稿依据](../review-314.md) · [转载范围](../release-additions-314.csv)', ''])
    if tag == '315':
        lines.extend(['[核稿依据](../review-315.md) · [转载范围](../release-additions-315.csv)', ''])
    if tag == '316':
        lines.extend(['[核稿依据](../review-316.md) · [转载范围](../release-additions-316.csv)', ''])
    if tag == '318':
        lines.extend(['[核稿依据](../review-318.md) · [转载范围](../release-additions-318.csv)', ''])
    if tag == '320':
        lines.extend(['[核稿依据](../review-320.md) · [转载范围](../release-additions-320.csv)', ''])
    if tag == '321':
        lines.extend(['[核稿依据](../review-321.md) · [转载范围](../release-additions-321.csv)', ''])
    if tag == '324':
        lines.extend(['[核稿依据](../review-324.md) · [转载范围](../release-additions-324.csv)', ''])
    if tag == '325':
        lines.extend(['[核稿依据](../review-325.md) · [转载范围](../release-additions-325.csv)', ''])
    if tag == '327':
        lines.extend(['[核稿依据](../review-327.md) · [转载范围](../release-additions-327.csv)', ''])
    if tag == '328':
        lines.extend(['[核稿依据](../review-328.md) · [转载范围](../release-additions-328.csv)', ''])
    if tag == '331':
        lines.extend(['[核稿依据](../review-331.md) · [转载范围](../release-additions-331.csv)', ''])
    if tag == '333':
        lines.extend(['[核稿依据](../review-333.md) · [转载范围](../release-additions-333.csv)', ''])
    if tag == '334':
        lines.extend(['[核稿依据](../review-334.md) · [转载范围](../release-additions-334.csv)', ''])
    if tag == '337':
        lines.extend(['[核稿依据](../review-337.md) · [转载范围](../release-additions-337.csv)', ''])
    if tag == '338':
        lines.extend(['[核稿依据](../review-338.md) · [转载范围](../release-additions-338.csv)', ''])
    if tag == '339':
        lines.extend(['[核稿依据](../review-339.md) · [转载范围](../release-additions-339.csv)', ''])
    if tag == '341':
        lines.extend(['[核稿依据](../review-341.md) · [转载范围](../release-additions-341.csv)', ''])
    if tag == '342':
        lines.extend(['[核稿依据](../review-342.md) · [转载范围](../release-additions-342.csv)', ''])
    if tag == '347':
        lines.extend(['[核稿依据](../review-347.md) · [转载范围](../release-additions-347.csv)', ''])
    if tag == '349':
        lines.extend(['[核稿依据](../review-349.md) · [转载范围](../release-additions-349.csv)', ''])
    if tag == '353':
        lines.extend(['[核稿依据](../review-353.md) · [转载范围](../release-additions-353.csv)', ''])
    if tag == '355':
        lines.extend(['[核稿依据](../review-355.md) · [转载范围](../release-additions-355.csv)', ''])
    if tag == '357':
        lines.extend(['[核稿依据](../review-357.md) · [转载范围](../release-additions-357.csv)', ''])
    if tag == '359':
        lines.extend(['[核稿依据](../review-359.md) · [转载范围](../release-additions-359.csv)', ''])
    if tag == '366':
        lines.extend(['[核稿依据](../review-366.md) · [转载范围](../release-additions-366.csv)', ''])
    if tag == '367':
        lines.extend(['[核稿依据](../review-367.md) · [转载范围](../release-additions-367.csv)', ''])
    if tag == '372':
        lines.extend(['[核稿依据](../review-372.md) · [转载范围](../release-additions-372.csv)', ''])
    if tag == '373':
        lines.extend(['[核稿依据](../review-373.md) · [转载范围](../release-additions-373.csv)', ''])
    if tag == '376':
        lines.extend(['[核稿依据](../review-376.md) · [转载范围](../release-additions-376.csv)', ''])
    if tag == '380':
        lines.extend(['[核稿依据](../review-380.md) · [转载范围](../release-additions-380.csv)', ''])
    if tag == '383':
        lines.extend(['[核稿依据](../review-383.md) · [转载范围](../release-additions-383.csv)', ''])
    if tag == '388':
        lines.extend(['[核稿依据](../review-388.md) · [转载范围](../release-additions-388.csv)', ''])
    if tag == '390':
        lines.extend(['[核稿依据](../review-390.md) · [转载范围](../release-additions-390.csv)', ''])
    if tag == '394':
        lines.extend(['[核稿依据](../review-394.md) · [转载范围](../release-additions-394.csv)', ''])
    if tag == '400':
        lines.extend(['[核稿依据](../review-400.md) · [转载范围](../release-additions-400.csv)', ''])
    if tag == '401':
        lines.extend(['[核稿依据](../review-401.md) · [转载范围](../release-additions-401.csv)', ''])
    if tag == '408':
        lines.extend(['[核稿依据](../review-408.md) · [转载范围](../release-additions-408.csv)', ''])
    if tag == '412':
        lines.extend(['[核稿依据](../review-412.md) · [转载范围](../release-additions-412.csv)', ''])
    if tag == '415':
        lines.extend(['[核稿依据](../review-415.md) · [转载范围](../release-additions-415.csv)', ''])
    if tag == '416':
        lines.extend(['[核稿依据](../review-416.md) · [转载范围](../release-additions-416.csv)', ''])
    if tag == '419':
        lines.extend(['[核稿依据](../review-419.md) · [转载范围](../release-additions-419.csv)', ''])
    if tag == '422':
        lines.extend(['[核稿依据](../review-422.md) · [转载范围](../release-additions-422.csv)', ''])
    if tag == '423':
        lines.extend(['[核稿依据](../review-423.md) · [转载范围](../release-additions-423.csv)', ''])
    if tag == '426':
        lines.extend(['[核稿依据](../review-426.md) · [转载范围](../release-additions-426.csv)', ''])
    if tag == '430':
        lines.extend(['[核稿依据](../review-430.md) · [转载范围](../release-additions-430.csv)', ''])
    if tag == '431':
        lines.extend(['[核稿依据](../review-431.md) · [转载范围](../release-additions-431.csv)', ''])
    if tag == '432':
        lines.extend(['[核稿依据](../review-432.md) · [转载范围](../release-additions-432.csv)', ''])
    if tag == '436':
        lines.extend(['[核稿依据](../review-436.md) · [转载范围](../release-additions-436.csv)', ''])
    if tag == '438':
        lines.extend(['[核稿依据](../review-438.md) · [转载范围](../release-additions-438.csv)', ''])
    if tag == '440':
        lines.extend(['[核稿依据](../review-440.md) · [转载范围](../release-additions-440.csv)', ''])
    if tag == '442':
        lines.extend(['[核稿依据](../review-442.md) · [转载范围](../release-additions-442.csv)', ''])
    if tag == '443':
        lines.extend(['[核稿依据](../review-443.md) · [转载范围](../release-additions-443.csv)', ''])
    if tag == '444':
        lines.extend(['[核稿依据](../review-444.md) · [转载范围](../release-additions-444.csv)', ''])
    if tag == '446':
        lines.extend(['[核稿依据](../review-446.md) · [转载范围](../release-additions-446.csv)', ''])
    if tag == '447':
        lines.extend(['[核稿依据](../review-447.md) · [转载范围](../release-additions-447.csv)', ''])
    if tag == '448':
        lines.extend(['[核稿依据](../review-448.md) · [转载范围](../release-additions-448.csv)', ''])
    if tag == '450':
        lines.extend(['[核稿依据](../review-450.md) · [转载范围](../release-additions-450.csv)', ''])
    if tag == '451':
        lines.extend(['[核稿依据](../review-451.md) · [转载范围](../release-additions-451.csv)', ''])
    if tag == '452':
        lines.extend(['[核稿依据](../review-452.md) · [转载范围](../release-additions-452.csv)', ''])
    if tag == '454':
        lines.extend(['[核稿依据](../review-454.md) · [转载范围](../release-additions-454.csv)', ''])
    if tag == '455':
        lines.extend(['[核稿依据](../review-455.md) · [转载范围](../release-additions-455.csv)', ''])
    if tag == '456':
        lines.extend(['[核稿依据](../review-456.md) · [转载范围](../release-additions-456.csv)', ''])
    if tag == '458':
        lines.extend(['[核稿依据](../review-458.md) · [转载范围](../release-additions-458.csv)', ''])
    if tag == '459':
        lines.extend(['[核稿依据](../review-459.md) · [转载范围](../release-additions-459.csv)', ''])
    if tag == '460':
        lines.extend(['[核稿依据](../review-460.md) · [转载范围](../release-additions-460.csv)', ''])
    if tag == '463':
        lines.extend(['[核稿依据](../review-463.md) · [转载范围](../release-additions-463.csv)', ''])
    if tag == '464':
        lines.extend(['[核稿依据](../review-464.md) · [转载范围](../release-additions-464.csv)', ''])
    if tag == '465':
        lines.extend(['[核稿依据](../review-465.md) · [转载范围](../release-additions-465.csv)', ''])
    if tag == '466':
        lines.extend(['[核稿依据](../review-466.md) · [转载范围](../release-additions-466.csv)', ''])
    if tag == '467':
        lines.extend(['[核稿依据](../review-467.md) · [转载范围](../release-additions-467.csv)', ''])
    if tag == '470':
        lines.extend(['[核稿依据](../review-470.md) · [转载范围](../release-additions-470.csv)', ''])
    if tag == '471':
        lines.extend(['[核稿依据](../review-471.md) · [转载范围](../release-additions-471.csv)', ''])
    if tag == '474':
        lines.extend(['[核稿依据](../review-474.md) · [转载范围](../release-additions-474.csv)', ''])
    if tag == '475':
        lines.extend(['[核稿依据](../review-475.md) · [转载范围](../release-additions-475.csv)', ''])
    if tag == '478':
        lines.extend(['[核稿依据](../review-478.md) · [转载范围](../release-additions-478.csv)', ''])
    if tag == '479':
        lines.extend(['[核稿依据](../review-479.md) · [转载范围](../release-additions-479.csv)', ''])
    if tag == '480':
        lines.extend(['[核稿依据](../review-480.md) · [转载范围](../release-additions-480.csv)', ''])
    if tag == '482':
        lines.extend(['[核稿依据](../review-482.md) · [转载范围](../release-additions-482.csv)', ''])
    if tag == '483':
        lines.extend(['[核稿依据](../review-483.md) · [转载范围](../release-additions-483.csv)', ''])
    if tag == '484':
        lines.extend(['[核稿依据](../review-484.md) · [转载范围](../release-additions-484.csv)', ''])
    if tag == '486':
        lines.extend(['[核稿依据](../review-486.md) · [转载范围](../release-additions-486.csv)', ''])
    if tag == '487':
        lines.extend(['[核稿依据](../review-487.md) · [转载范围](../release-additions-487.csv)', ''])
    if tag == '488':
        lines.extend(['[核稿依据](../review-488.md) · [转载范围](../release-additions-488.csv)', ''])
    if tag == '489':
        lines.extend(['[核稿依据](../review-489.md) · [转载范围](../release-additions-489.csv)', ''])
    if tag == '490':
        lines.extend(['[核稿依据](../review-490.md) · [转载范围](../release-additions-490.csv)', ''])
    if tag == '491':
        lines.extend(['[核稿依据](../review-491.md) · [转载范围](../release-additions-491.csv)', ''])
    if tag == '493':
        lines.extend(['[核稿依据](../review-493.md) · [转载范围](../release-additions-493.csv)', ''])
    if tag == '494':
        lines.extend(['[核稿依据](../review-494.md) · [转载范围](../release-additions-494.csv)', ''])
    if tag == '495':
        lines.extend(['[核稿依据](../review-495.md) · [转载范围](../release-additions-495.csv)', ''])
    if tag == '496':
        lines.extend(['[核稿依据](../review-496.md) · [转载范围](../release-additions-496.csv)', ''])
    if tag == '497':
        lines.extend(['[核稿依据](../review-497.md) · [转载范围](../release-additions-497.csv)', ''])
    if tag == '498':
        lines.extend(['[核稿依据](../review-498.md) · [转载范围](../release-additions-498.csv)', ''])
    if tag == '499':
        lines.extend(['[核稿依据](../review-499.md) · [转载范围](../release-additions-499.csv)', ''])
    if tag == '501':
        lines.extend(['[核稿依据](../review-501.md) · [转载范围](../release-additions-501.csv)', ''])
    if tag == '502':
        lines.extend(['[核稿依据](../review-502.md) · [转载范围](../release-additions-502.csv)', ''])
    if tag == '503':
        lines.extend(['[核稿依据](../review-503.md) · [转载范围](../release-additions-503.csv)', ''])
    if tag == '504':
        lines.extend(['[核稿依据](../review-504.md) · [转载范围](../release-additions-504.csv)', ''])
    if tag == '506':
        lines.extend(['[核稿依据](../review-506.md) · [转载范围](../release-additions-506.csv)', ''])
    if tag == '507':
        lines.extend(['[核稿依据](../review-507.md) · [转载范围](../release-additions-507.csv)', ''])
    if tag == '508':
        lines.extend(['[核稿依据](../review-508.md) · [转载范围](../release-additions-508.csv)', ''])
    if tag == '509':
        lines.extend(['[核稿依据](../review-509.md) · [转载范围](../release-additions-509.csv)', ''])
    if tag == '510':
        lines.extend(['[核稿依据](../review-510.md) · [转载范围](../release-additions-510.csv)', ''])
    if tag == '511':
        lines.extend(['[核稿依据](../review-511.md) · [转载范围](../release-additions-511.csv)', ''])
    if tag == '512':
        lines.extend(['[核稿依据](../review-512.md) · [转载范围](../release-additions-512.csv)', ''])
    if tag == '513':
        lines.extend(['[核稿依据](../review-513.md) · [转载范围](../release-additions-513.csv)', ''])
    if tag == '125':
        lines.extend(['[原帖与异文](../replies-125.md) · [转载范围](../release-additions-125.csv)', ''])
    if tag == '120':
        lines.extend(['[选本说明](../review-120.md) · [同文对照](../overlap-120.csv) · [转载范围](../release-additions-120.csv)', ''])
    if tag == '117':
        lines.extend(['[原刊及备份](../fenghuang-117.md) · [46段定位](../fenghuang-paragraphs-117.csv) · [转载范围](../release-additions-117.csv)', ''])
    if tag == '115':
        lines.extend(['[选本与校记](../review-115.md) · [符号核查](../spacing-115.md) · [转载范围](../release-additions-115.csv)', ''])
    if tag == '114':
        lines.extend(['[选本与校记](../review-114.md) · [逐篇来源](../chapters-114.csv) · [转载范围](../release-additions-114.csv)', ''])
    if tag == '112':
        lines.extend(['[选本与校记](../review-112.md) · [分帖定位](../nanyang-112.csv) · [署名与许可](../rights-112.md)', ''])
    if tag == '111':
        lines.extend(['[选本与校记](../review-111.md) · [三版对照](../rights-111.md) · [转载范围](../release-additions-111.csv)', ''])
    if tag == '110' and k == 'S0883':
        lines.extend(['[开工依据](../review-149.md) · [原字核对](../bird-149.md) · [转载范围](../release-additions-149.csv)', ''])
    elif tag == '110':
        lines.extend(['[选本与校记](../review-110.md) · [三版对照](../rights-110.md) · [转载范围](../release-additions-110.csv)', ''])
    if tag == '109':
        info = '[末联校读](../s0880-109.md)' if k == 'S0880' else '[末段校记](../lighter-109.csv)'
        lines.extend([info + ' · [署名与选本](../rights-109.md) · [转载范围](../release-additions-109.csv)', ''])
    if tag == '106':
        lines.extend(['[选本说明](../review-106.md) · [分署位置](../origins-106.csv) · [转载核查](../release-additions-106.csv)', ''])
    if tag == '105':
        lines.extend(['[选本说明](../review-105.md) · [署名及出处](../rights-105.md) · [转载核查](../release-additions-105.csv)', ''])
    if tag == '104':
        lines.extend(['[选本说明](../review-104.md) · [分题复核](../seventeen-104.md) · [署名及出处](../rights-104.md) · [转载核查](../release-additions-104.csv)', ''])
    if tag == '103':
        lines.extend(['[选本说明](../review-103.md) · [分题复核](../folio-103.md) · [署名及出处](../rights-103.md) · [转载核查](../release-additions-103.csv)', ''])
    if tag == '102':
        lines.extend(['[选本说明](../review-102.md) · [分题复核](../segments-102.md) · [署名及出处](../rights-102.md) · [转载核查](../release-additions-102.csv)', ''])
    if tag == '101':
        lines.extend(['[选本说明](../review-101.md) · [原发核对](../bonex-101.md) · [署名及出处](../rights-101.md) · [转载核查](../release-additions-101.csv)', ''])
    if tag == '100':
        lines.extend(['[选本说明](../review-100.md) · [三景](../scenes-100.md) · [署名及出处](../rights-100.md) · [转载核查](../release-additions-100.csv)', ''])
    if tag == '099':
        lines.extend(['[转帖与署名](../candidates-099.md) · [转载核查](../release-additions-099.csv)', ''])
    if tag == '098' or (tag == '019' and k == 'F19'):
        lines.extend(['[选本说明](../review-098.md) · [五次传话](../relay-098.md) · [署名及出处](../rights-098.md) · [转载核查](../release-additions-098.csv)', ''])
    if tag == '097':
        lines.extend(['[选本说明](../review-097.md) · [广西剿匪记](../guangxi-097.md) · [署名及出处](../rights-097.md) · [转载核查](../release-additions-097.csv)', ''])
    if tag == '096':
        lines.extend(['[选本说明](../review-096.md) · [异名核查](../names-096.md) · [署名及出处](../rights-096.md) · [转载核查](../release-additions-096.csv)', ''])
    if tag == '095':
        lines.extend(['[选本说明](../review-095.md) · [两篇读法](../pending-095.md) · [署名及出处](../rights-095.md) · [转载核查](../release-additions-095.csv)', ''])
    if tag == '094':
        lines.extend(['[选本说明](../review-094.md) · [署名及出处](../rights-094.md) · [转载核查](../release-additions-094.csv)', ''])
    if tag == '093':
        lines.extend(['[选本说明](../review-093.md) · [署名及出处](../rights-093.md) · [转载核查](../release-additions-093.csv)', ''])
    if tag == '092':
        lines.extend(['[选本说明](../review-092.md) · [校读依据](../zheng-092.md) · [转载核查](../release-additions-092.csv)', ''])
    if tag == '091':
        lines.extend(['[选本说明](../review-091.md) · [纪年依据](../alignment-091.csv) · [同形对读](../evidence-091.md) · [转载核查](../release-additions-091.csv)', ''])
    if tag == '090':
        lines.extend(['[选本说明](../review-090.md) · [案注对读](../cases-090.md) · [纪年依据](../year-090.csv) · [转载核查](../release-additions-090.csv)', ''])
    if tag == '089':
        lines.extend(['[篇目及范围](../review-089.md) · [转载核查](../release-additions-089.csv) · [疑字校读](../canon-089.md) · [案注位置](../cites-089.csv)', ''])
    if tag == '087':
        lines.extend(['[完篇判断及选本说明](../review-087.md) · [转载核查](../release-additions-087.csv) · [发文行号](../replies-087.csv)', ''])
    if tag == '086':
        lines.extend(['[完篇判断与署名](../replies-086.md) · [转载核查](../release-additions-086.csv) · [发文行号](../replies-086.csv)', ''])
    if tag == '085':
        lines.extend(['[完篇判断及转载范围](../stories-085.md) · [转载核查](../release-additions-085.csv) · [发文行号](../stories-085.csv)', ''])
    if tag == '083':
        lines.extend(['[完篇判断与异文](../witness-083.md) · [转载核查](../release-additions-083.csv) · [十一稿复核](../review-083.md)', ''])
    if tag == '082':
        lines.extend(['[分题署名](../byline-034.csv) · [转载核查](../release-additions-082.csv) · [十六则复核](../review-082.md) · [原选本](../chapters-034.csv)', ''])
    if tag == '081':
        lines.extend(['[转载核查](../release-additions-081.csv) · [本批报告](../review-081.md) · [分章](../chapters-081.csv) · [逐行校记](../edits-081.csv)', ''])
    if tag == '080':
        lines.extend(['[转载核查](../release-additions-080.csv) · [本批报告](../review-080.md) · [分章](../chapters-080.csv) · [逐行校记](../edits-080.csv)', ''])
    if tag == '079':
        lines.extend(['[转载核查](../release-additions-079.csv) · [本批报告](../review-079.md) · [分章](../chapters-079.csv) · [逐行校记](../edits-079.csv)', ''])
    if tag == '078':
        lines.extend(['[转载核查](../release-additions-078.csv) · [本批报告](../review-078.md) · [分章](../chapters-078.csv) · [逐行校记](../edits-078.csv)', ''])
    if tag == '077':
        lines.extend(['[转载核查](../release-additions-077.csv) · [本批报告](../review-077.md) · [分章](../chapters-077.csv) · [六篇复核](../release-077.md)', ''])
    if tag == '076':
        lines.extend(['[转载核查](../release-additions-076.csv) · [本批报告](../review-076.md) · [分章](../chapters-076.csv) · [拟史四题](../release-076.md)', ''])
    if tag == '075':
        lines.extend(['[转载核查](../release-additions-075.csv) · [本批报告](../review-075.md) · [分章](../chapters-075.csv) · [两篇溯源](../release-075.md)', ''])
    if tag == '074':
        lines.extend(['[转载核查](../release-additions-074.csv) · [本批报告](../review-074.md) · [分章](../chapters-074.csv) · [三篇溯源](../release-074.md)', ''])
    if tag == '073':
        lines.extend(['[转载核查](../release-additions-073.csv) · [本批报告](../review-073.md) · [分章](../chapters-073.csv) · [四题溯源](../release-073.md)', ''])
    if tag == '072':
        lines.extend(['[转载核查](../release-additions-072.csv) · [本批报告](../review-072.md) · [分章](../chapters-072.csv) · [摘录与双署](../release-072.md)', ''])
    if tag == '071':
        lines.extend(['[转载核查](../release-additions-071.csv) · [本批报告](../review-071.md) · [分章](../chapters-071.csv) · [旧页与异署](../release-071.md)', ''])
    if tag == '070':
        lines.extend(['[转载核查](../release-additions-070.csv) · [本批报告](../review-070.md) · [分章](../chapters-070.csv) · [原帖及附言](../release-070.md)', ''])
    if tag == '069':
        lines.extend(['[转载核查](../release-additions-069.csv) · [本批报告](../review-069.md) · [分章](../chapters-069.csv)', ''])
        lines.extend([{'2257-02':'[北朝本与旧版逐段核对](../consul-069.csv)','N0098':'[回帖与镜像逐行定位](../play-069.csv)'}[k], ''])
    if tag == '068':
        lines.extend(['[转载核查](../release-additions-068.csv) · [本批报告](../review-068.md) · [分章](../chapters-068.csv)', ''])
        lines.extend([{'2379':'[公文与节读](../document-068.csv) · [逐段](../paragraphs-068.csv)','N0017':'[证词](../context-068.csv) · [停顿](../pauses-068.csv)'}.get(k,'[原帖、旧页与总集](../release-068.md)'), ''])
    if tag == '067':
        lines.extend(['[转载核查](../release-additions-067.csv) · [本批报告](../review-067.md) · [分章](../chapters-067.csv)', ''])
        lines.extend([{'N0096':'[回帖署名](../release-067.md)','N0097':'[戏仿对照](../interview-067.csv)','2153-01':'[番外原序与指纹](../side-067.csv)'}[k], ''])
    if tag == '066':
        lines.extend(['[转载核查](../release-additions-066.csv) · [本批报告](../review-066.md) · [分章](../chapters-066.csv)', ''])
        lines.extend(['[改编与另拟结尾](../release-066.md)' if k=='N0095' else '[同署及同篇例证](../structure-066.csv) · [四源核验](../lu-sources-059.csv)', ''])
    if tag == '065':
        lines.extend(['[转载核查](../release-additions-065.csv) · [本批报告](../review-065.md) · [分章](../chapters-065.csv)', ''])
        lines.extend([{'N0094':'[回帖归属](../attribution-N0094.md)','2257-01':'[中段五题](../release-065.md)','2501':'[逐行对照](../li-lines-065.csv)'}.get(k,'[署名和使用范围](../pending-evidence-065.csv)'), ''])
    if tag == '064':
        lines.extend(['[转载核查](../release-additions-064.csv) · [本批报告](../review-064.md) · [分章](../chapters-064.csv)', ''])
        lines.extend(['[卷一与续卷构想](../release-064.md)' if k=='S0035' else '[原序及署名](../parts-2178-064.csv) · [逐行复核](../lines-2178-064.csv)', ''])
    if tag == '063':
        lines.extend(['[转载核查](../release-additions-063.csv) · [本批报告](../review-063.md) · [分章](../chapters-063.csv)', ''])
        lines.extend(['[十四题与续篇](../volume-063.csv) · [校读定位](../lines-2226-063.csv)' if k=='2226' else '[番外出处](../release-063.md) · [图位](../pictures-2785-063.csv)', ''])
    if tag == '062':
        lines.extend(['[转载核查](../release-additions-062.csv) · [本批报告](../review-062.md) · [分章](../chapters-062.csv)', ''])
        lines.extend([{'2542':'[首案与停更](../release-062.md) · [逐段对照](../collation-2542.csv)', 'N0093':'[三处同源存本](../lines-93-062.csv)'}[k], ''])
    if tag == '061':
        lines.extend(['[转载核查](../release-additions-061.csv) · [本批报告](../review-061.md) · [分章](../chapters-061.csv)', ''])
        lines.extend([{'S0758':'[十一处原注](../festival-061.csv) · [引文对照](../citations-061.csv)', 'N0087':'[逐段校记](../night-positions-061.csv)'}.get(k,'[北朝版本](../release-061.md)'), ''])
    if tag == '060':
        lines.extend(['[转载核查](../release-additions-060.csv) · [本批报告](../review-060.md) · [分章](../chapters-060.csv)', ''])
        lines.extend([{'S0152':'[问答校记](../edits-060.csv)', 'S0261-02':'[番外原楼及读法](../forum-positions-060.csv)'}.get(k,'[北朝原帖及选本](../release-060.md)'), ''])
    if tag == '059':
        lines.extend(['[转载核查](../release-additions-059.csv) · [本批报告](../review-059.md) · [分章](../chapters-059.csv)', ''])
        lines.extend([{'2638':'[原帖次序及回引](../timeline-059.csv)', 'N0086':'[2649异署插篇](../versions-2649.md)', 'N0083':'[北朝同署用例](../lu-style-059.csv)'}[k], ''])
    if tag == '058':
        lines.extend(['[转载核查](../release-additions-058.csv) · [本批报告](../review-058.md) · [分章](../chapters-058.csv)', ''])
        if k=='S0783':
            lines.extend(['[前期逐则](../early-items-058.csv) · [版本取舍](../early-editions-058.csv) · [后十四期](../pending-items-057.csv) · [待补](../remaining-058.csv)', ''])
        elif k=='S0124':
            lines.extend(['[七件原楼](../forum-parts-058.csv) · [另题待补](../remaining-058.csv)', ''])
    if tag == '057':
        lines.extend(['[转载核查](../release-additions-057.csv) · [本批报告](../review-057.md) · [分章](../chapters-057.csv)', ''])
        if k=='S0783':
            lines.extend(['[分期署名](../pending-parts-057.csv) · [逐则指纹](../pending-items-057.csv) · [前期另核范围](../remaining-057.csv)', ''])
        else:
            lines.extend(['[北朝分署与原帖](../external-057.md)', ''])
    if tag == '056':
        lines.extend(['[转载核查](../release-additions-056.csv) · [本批报告](../review-056.md) · [分章](../chapters-056.csv) · [未核准部分](../remaining-056.csv)', ''])
    if tag == '055':
        lines.extend(['[转载核查](../release-additions-055.csv) · [本批报告](../review-055.md) · [分章](../chapters-055.csv)', ''])
        if k in group('boundaries-055.csv'):
            lines.extend(['[补篇署名](../release-055.md) · [逐篇出处](../boundaries-055.csv)', ''])
    if tag == '054':
        lines.extend(['[转载核查](../release-additions-054.csv) · [本批报告](../review-054.md) · [分章](../chapters-054.csv)', ''])
    if tag == '053':
        lines.extend(['[转载核查](../release-additions-053.csv) · [本批报告](../review-053.md) · [分章](../chapters-053.csv)', ''])
    if tag == '052':
        lines.extend(['[转载核查](../release-additions-052.csv) · [本批报告](../review-052.md) · [分章](../chapters-052.csv)', ''])
    if tag == '051':
        lines.extend(['[转载核查](../release-additions-051.csv) · [核稿与分署](../review-051.md) · [分段](../boundaries-051.csv)', ''])
    if tag == '050':
        lines.extend(['[转载核查](../release-additions-050.csv) · [核稿与分署](../review-050.md) · [分段](../boundaries-050.csv)', ''])
    if tag == '049':
        lines.extend(['[转载核查](../release-additions-049.csv) · [选本与分署](../review-049.md) · [附录边界](../boundaries-049.csv)', ''])
    if tag == '048':
        lines.extend(['[转载核查](../release-additions-048.csv) · [选本与分署](../review-048.md) · [附录边界](../scope-048.csv)', ''])
    if tag == '047':
        lines.extend(['[转载核查](../release-additions-047.csv) · [核稿依据](../review-047.md) · [逐段对照](../collation-047.csv)', ''])
    if tag == '046':
        lines.extend(['[转载核查](../release-additions-046.csv) · [选本及校订](../review-046.md) · [对照](../collation-046.csv)', ''])
    if tag == '045':
        lines.extend(['[本批转载核查](../release-additions-045.csv) · [校订依据](../review-045.md) · [选本范围](../scope-045.csv)', ''])
    if tag == '044':
        lines.extend(['[本批转载核查](../release-additions-044.csv) · [校订依据](../review-044.md)', ''])
    if tag == '043':
        lines.extend(['[本批转载核查](../release-additions-043.csv) · [校订依据](../review-043.md)', ''])
    if tag == '042':
        lines.extend(['[本批转载核查](../release-additions-042.csv) · [校订依据](../review-042.md)', ''])
    if tag == '041':
        lines.extend(['[本批转载核查](../release-additions-041.csv) · [校订依据](../review-041.md)', ''])
    if tag == '040':
        lines.extend(['[本批转载核查](../release-additions-040.csv) · [校订依据](../review-040.md)', ''])
        if k == 'S0098':
            lines.extend(['[全部十六件的选用依据](../selection-040.csv)', ''])
    if tag == '039':
        lines.extend(['[本批转载核查](../release-additions-039.csv) · [校订依据](../review-039.md)', ''])
    if tag == '038':
        if k in ('2108','2491','2591','2879'):
            lines.extend(['[分署证据与转载范围](../release-038.md)', ''])
        else:
            lines.extend(['[本批转载核查](../release-additions-038.csv) · [校订依据](../review-038.md)', ''])
    if tag == '037':
        lines.extend(['[本批转载核查](../release-additions-037.csv) · [校订依据](../review-037.md)', ''])
    if k == '2136':
        lines.extend(['[37则分篇署名及转引关系](../release-037.md)', ''])
    if tag == '036':
        lines.extend(['[本批转载核查](../release-additions-036.csv) · [校订依据](../review-036.md)', ''])
    if k == 'N0055':
        lines.extend(['[与重开版第二部第五章对照](../address-036.csv)，同一讲话只排一次。', ''])
    if tag == '035':
        lines.extend(['[转载核查](../release-additions-035.csv) · [选本和分章依据](../review-035.md)', ''])
    if tag == '034':
        lines.extend(['[本批逐号转载范围](../release-additions-034.csv)', ''])
    if k == '2390':
        lines.extend(['[完整选本及七个分章](../text/2390/README.md) · [原帖](http://bbs.northdy.com/thread-33847-1-1.html) · [转载许可](https://github.com/lzjluzijie/beichao/blob/d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa/content/beichao/33847.md#L1564-L1572)', ''])
    if tag == '019' and k in group('sources-019.csv'):
        source, = group('sources-019.csv')[k]
        lines.extend([f"[原帖入口]({source['原始入口']}) · [存档定位](../sources-019.csv)", ''])
    if k == 'S0006':
        lines.extend(['[作者声明](https://lgqmonline.top/plugin.php?id=novel:chapter&cid=1180)提到可按设定续写或改写，并明确原作终篇。整篇转载范围待核。', ''])
    if k == 'S0484':
        bonus, = group('bonus-018.csv')[k]
        lines.extend([f"含番外合读本 {int(bonus['非空白字符']):,} 字　SHA-256　`{bonus['合读SHA256']}`", ''])
    # 仅更正目录里的页码，旧表和发文号保持原样。
    fixes = [x for x in group('release-056.csv').get(k, []) if x['批次'] == tag]
    if fixes:
        lines.extend(['[目录页码复核](../release-056.md) · [原辑及分件证据](../release-056.csv)', ''])
    previous = {}
    if k in ('S0722','S0856','S0919'):
        src184, = group('scope-182.csv')[k]
        if src184['选本SHA256'] == digest:
            detail184 = {'S0722':'fenghuang-117.md','S0856':'answer-119.md','S0919':'review-182.md'}[k]
            address184 = src184['来源']
            label184 = '发文与范围' if k == 'S0919' else '知乎原页快照'
            lines.extend([f"**转载依据**　[{label184}](<{address184}>) · [{src184['依据分类']}](../{detail184}) · [复核范围](../sections-184.md)", ''])
    if k == 'S0920':
        chain185 = [r for r in proposal185[k] if r['选本SHA256'] == digest]
        if chain185:
            lines.extend(['**原帖提议、回引与使用声明**　[发文范围](../proposal-185.md) · [发文核验表](../proposal-185.csv) · [同版对照](../bounds-185.csv)', ''])
            for r in chain185:
                lines.append(f"- [PID {r['发文号']}](<{r['固定链接']}>) · {clean(r['署名'])} · {clean(r['范围'])}")
            lines.append('')
    refs192 = [r for r in origins192.get(k, ()) if r['选本SHA256'] == digest and r['核稿批次'] == tag]
    if refs192:
        lines.extend(['**署名及使用范围**　[声明与章节入口](../origins-192.md) · [位置与指纹](../origins-192.csv)', ''])
        if k == 'S0049-39':
            lines.extend([f"[首帖征题与目录](<{refs192[0]['目录或原帖']}>) · [母稿用词核对](../contexts-192.csv)", ''])
        else:
            lines.extend(['作者对设定引用提出两项要求，勿提及家人，勿安排其人物死亡。原页的修正建议另列附录。', ''])
        for r in refs192:
            item192 = (parts if r['类别'] == '分章' else extras)[int(r['顺序']) - 1]
            check(item192['SHA256'] == r['分件SHA256'], k)
            label192 = clean(r['目录题名或标签'])
            if k == 'S0049-39':
                label192 = f"目录{r['目录或条件行']}行 {label192} · 第{r['楼层']}楼 {r['发表时间或题录日期']}"
            elif r['类别'] == '附录' and r['顺序'] == '1':
                label192 += '，第485至490行'
            lines.append(f"- [{label192}](<{r['分件位置']}>)")
        lines.append('')
    if k in ('2178-81', '2178-95', '2178-89'):
        refs194 = [r for r in series194[k] if r['选本SHA256'] == digest and r['核稿批次'] == tag]
        if refs194:
            check(len(refs194) == len(parts), k)
            lines.extend(['**分题与署名**　[母集95题位置](../series-194.csv) · [分题署名和权属说明](../series-194.md)', ''])
            for r in refs194:
                idx194 = int(r['顺序'])
                check(parts[idx194 - 1]['SHA256'] == r['分件SHA256'], k)
                lines.append(f"- 第{idx194}件 · [灰机目录第{r['存页目录序']}项](<{r['存页直达']}>) · [原书库行段](<{r['旧页']}>)")
            lines.append('')
    refs189 = [r for r in headings189.get(k, ()) if r['选本SHA256'] == digest and r['核稿批次'] == tag]
    if refs189:
        first189 = refs189[0]
        check(len(refs189) == len(parts), k)
        lines.extend([f"**原页与选段**　[题录所列原帖](<{first189['署名页所列原帖']}>) · [版本与转载范围](../headings-189.md) · [分段对照表](../headings-189.csv)", ''])
        for r in refs189:
            n189 = int(r['顺序'])
            check(parts[n189-1]['SHA256'] == r['分件SHA256'], k)
            spot189 = '灰机修订' + r['修订']
            if k.startswith('2178-'):
                spot189 += ' · ' + clean(r['分件名'])
            elif k == 'F22-02':
                spot189 += ' · 第二题'
            other189 = '北朝 PID 10473477' if k == 'F22-02' else '原书库行段'
            lines.append(f"- 第{n189}件 · [{spot189}](<{r['存页直达']}>) · [{other189}](<{r['对照页']}>)")
        lines.append('')
    refs184 = [r for r in sections184.get(k, ()) if r['选本SHA256'] == digest and r['核稿批次'] == tag]
    if refs184:
        links184 = []
        for r in refs184:
            seq184 = int(r['顺序'])
            src184 = (parts if r['类别'] == '分章' else extras)[seq184-1]
            check(src184['SHA256'] == r['分件SHA256'] and r['原页标题锚点'].startswith(src184['来源']+'#'), k)
            label184 = '正文' if r['类别'] == '分章' else '附录'
            links184.append(f"[{label184}{seq184}](<{r['原页标题锚点']}>)")
        lines.extend(['**旧页小标题直达**　[目录、校订与范围](../sections-184.md) · [定位表](../sections-184.csv)', '', ' · '.join(links184), ''])
    refs182 = [r for r in figures182.get(k, ()) if r['选本SHA256'] == digest]
    if refs182:
        lines.extend([f"**原帖图位**　[图位与使用范围](../figures-182.md) · [图件指纹](../figures-182.csv) · 共{len(refs182)}处", ''])
        if k == 'S0763':
            lines.extend(['[两件正文与两件附录的16处段落定位](../meeting-182.csv) · 下列链接按发文号分组，指向每组首图所在行。', ''])
            for pid182 in dict.fromkeys(r['发文号'] for r in refs182):
                group182 = [r for r in refs182 if r['发文号'] == pid182]
                lines.append(f"- [PID {pid182}](<{group182[0]['原帖行链']}>) · {len(group182)}处")
        else:
            lines.extend(f"- [第{r['图序']}图所在行](<{r['原帖行链']}>) · PID {r['发文号']} · {clean(r['选本位置'])}" for r in refs182)
        lines.append('')
    refs180 = [r for r in annexlinks180.get(k, ()) if r['选本SHA256'] == digest and r['核稿批次'] == tag]
    if refs180:
        lines.extend(['**附录出处补录**　[发文及行段对照](../annexlinks-180.md)', ''])
        for r in refs180:
            seq180 = int(r['附录序号'])
            check(extras[seq180 - 1]['SHA256'] == r['附录SHA256'], k)
            spans180 = r['复核行段']
            label180 = r['标签']
            if r['署名行及发文号']:
                label180 = 'PID ' + '、'.join(x.split('/')[1] for x in r['署名行及发文号'].split('|'))
            lines.append(f"- 附录{seq180} · [{label180}，第{spans180}行](<{r['复核出处']}>)")
        lines.append('')
    refs201 = [r for r in boundaries201.get(k, ()) if r['选本SHA256'] == digest and r['核稿批次'] == tag]
    if refs201:
        lines.extend(['**题注与叙事分界**　[核稿说明](../boundaries-201.md) · [分章位置和指纹](../boundaries-201.csv)', ''])
        for r in refs201:
            seq201 = int(r['顺序'])
            check(parts[seq201 - 1]['SHA256'] == r['分件SHA256'], k)
            lines.append(f"- 第{seq201}件第{r['分章行']}行{r['起位']}至{r['止位']}位 · [{r['类型']}](<{r['原位']}>)　{r['朗读提示']}")
        lines.append('')
    for label, seq in [('正文分件', parts), ('附录', extras)]:
        if not seq:
            continue
        lines += [f'**{label}**', '', '| 顺序 | 名称与来源 | 字数 | SHA-256 |', '|---:|---|---:|---|']
        start = 1
        for i, x in enumerate(seq, 1):
            check(int(x['顺序']) == i and re.fullmatch('[a-f0-9]{64}', x['SHA256']), k)
            if label == '正文分件':
                check(int(x['起行']) == start <= int(x['止行']), k)
                start = int(x['止行']) + 1
            name = clean(x['分件名'] or label)
            check(x['来源'].startswith('https://'), k)
            url = x['来源']
            if refs201 and label == '正文分件' and i == int(refs201[0]['顺序']):
                check(all(r['旧目录地址'] == url and r['分件复核地址'] == refs201[0]['分件复核地址'] for r in refs201), k)
                url = refs201[0]['分件复核地址']
            if label == '附录':
                for item in fixes:
                    if item['类别'] != '附录' or item['次序或原行'] != str(i):
                        continue
                    check(item['附录SHA256'] == x['SHA256'] and item['旧地址'] == url, k)
                    address = item['校正地址']
                    check(parts[int(item['章节序']) - 1]['来源'] == address, k)
                    check(url.partition('#pid')[2] == address.partition('#pid')[2] == item['发文号'], k)
                    previous.setdefault(url, []).append(str(i))
                    url = address
            lines.append(f"| {i} | [{name}](<{url}>) | {int(x['非空白字符']):,} | `{x['SHA256']}` |")
        lines.append('')
    if previous:
        lines.extend(['<details><summary>附录旧页码记录，查阅请用上表链接</summary>', ''])
        for url, ids in previous.items():
            lines.extend([f"附录 {'、'.join(ids)} 的原表地址为 `{url}`。", ''])
        lines.extend(['</details>', ''])
    return lines


def render():
    group.cache_clear()  # 同一轮生成中每张分组表只读一次
    records = load('ready.csv')
    production = {x['编号']: x for x in load('../../production/list.csv')}
    chapters = {}
    for path in sorted(root.glob('chapters-[0-9][0-9][0-9].csv')):
        tag = path.stem[-3:]
        if tag < '013':
            continue
        prefix = 'ready-' if tag == '013' else ''
        primary = 'ready-parts-013.csv' if prefix else path.name
        joins = group(prefix + 'annex-' + tag + '.csv')
        for k, subs in group(primary).items():
            chapters[k] = tag, subs, joins[k]
    by_batch = defaultdict(list)
    total = sum(int(r['非空白字符']) for r in records)
    n = m = 0
    links = []
    for x in sorted(records, key=lambda r: r['编号']):
        k = x['编号']
        tag, parts, extras = chapters[k]
        by_batch[tag].extend(section(k, x, production[k], tag, parts, extras))
        n += len(parts)
        m += len(extras)
        links.append(f"| [{k}]({tag}.md#{k.lower()}) | {clean(x['作品'])} | {clean(x['署名'])}{'（转帖保存，原作者待核）' if k=='N0051' else ''} | {len(parts)} | {len(extras)} | {int(x['非空白字符']):,} |")
    intro = ['# 达标作品完整书目', '',
             f'{len(records)} 项 · {n:,} 个正文分件 · {m:,} 件附录 · 选本共 {total:,} 个非空白字符', '',
             '按原编号打开条目，可查选本、署名、校记、分章、附录、来源和完整 SHA-256。分件按校读目录计，可能是跨楼的一部分或合并的几章。附录不计入选本总字数。', '',
             '[达标选本全文与分章](../text/README.md) · [下载书目](../ready.csv) · [校订说明](../notes.md) · [制作状态](../../../production/list.csv)', '',
             '本页只列底稿达标作品。排期请按制作总表过滤已制和待核范围。存档栏说明正文所在位置。[《弘光笔记》七题全文](../text/2390/README.md) · [逐号转载核查](../release-033.md) · [034 增补](../release-034.md) · [035 增补](../release-035.md) · [036 增补](../release-036.md) · [037 增补](../release-037.md) · [038 增补](../release-038.md) · [039 增补](../release-039.md) · [040 增补](../release-040.md) · [041 增补](../release-041.md) · [042 补署](../release-042.md) · [043 来源](../release-043.md) · [044 余差复验](../release-044.md) · [045 旧附编](../release-045.md) · [046 补署与异版](../release-046.md) · [047 续稿](../release-047.md) · [048 异本](../release-048.md) · [049 分署](../release-049.md) · [050 补文](../release-050.md) · [051 长本](../release-051.md) · [052 附记](../release-052.md) · [053 补篇](../release-053.md) · [054 异题](../release-054.md) · [055 分署](../release-055.md) · [056 旧目录修复](../release-056.md) · [057 转载依据](../release-057.md) · [058 陆李仙三稿](../release-058.md) · [059 转载复验](../release-059.md) · [060 回帖与转引](../release-060.md) · [061 异尾与收录答复](../release-061.md) · [062 曾卷首案](../release-062.md) · [063 西加勒比公司番外](../release-063.md) · [064 髡夏录卷一](../release-064.md) · [065 吧城与李子玉](../review-065.md) · [066 美洲独立与邯郸善堂](../review-066.md) · [067 两篇对话与迫击炮番外](../review-067.md) · [068 广府纪事与钟表分题](../review-068.md) · [069 领事与台词小品](../review-069.md) · [070 广州报告与李富贵日志](../review-070.md) · [071 本纪与坠艇报道](../review-071.md) · [072 血与骨及秘密报告](../review-072.md) · [073 社团与髡人起源考](../review-073.md) · [074 琼州折与白练横江](../review-074.md) · [075 田横、高队与临交所](../review-075.md) · [076 福建奏报与澳宋史](../review-076.md) · [077 临高医事与五次传话](../review-077.md) · [078 尚羽公开信与江南宣传战](../review-078.md) · [079 天津议和与登基大业](../review-079.md) · [080 住房革命与黄安德的饭局](../review-080.md) · [081 行刑场景与炼油厂试段](../review-081.md) · [082 澳宋笑话与秦元老](../review-082.md) · [083 广州大捷与两部异本](../review-083.md) · [085 外务省的插曲](../review-085.md) · [086 北朝三篇与官坛缺段](../review-086.md) · [087 蚕农告状与旅顺三稿](../review-087.md) · [089 乙亥纪略与津廊案](../review-089.md) · [090 邯郸事件与五份连载](../review-090.md) · [091 钱朵朵与玻璃剑](../review-091.md) · [092 郑家篇与八份连载](../review-092.md) · [093 三篇短稿及风起逍遥](../review-093.md) · [094 五百废的末日与北朝十二稿](../review-094.md) · [095 刘主任升官记与故乡的云](../review-095.md) · [096 广州的新生活运动等四篇](../review-096.md) · [097 在旧世界等四篇](../review-097.md) · [098 五次传话等四篇](../review-098.md) · [099 狒狒的名义](../review-099.md) · [100 石轨计划等五篇](../review-100.md) · [101 酱油元老等三篇](../review-101.md) · [102 王启年等五项](../review-102.md) · [103 水景等九项](../review-103.md) · [104 黑历史十七则等六项](../review-104.md) · [105 桂林府小品](../review-105.md) · [106 五皇之战与戴鄂回复](../review-106.md)。', '',
             '| 编号 | 作品 | 署名 | 分件 | 附录 | 字数 |', '|---|---|---|---:|---:|---:|']
    previous_links(by_batch, records, chapters)
    pages = {'README.md': intro + links}
    for tag, lines in by_batch.items():
        pages[tag + '.md'] = [f'# 达标作品目录 · {tag}', '', '[总书目](README.md) · [制作总表](../../../production/list.csv)', ''] + lines
    return {name: ('\n'.join(lines).rstrip() + '\n').encode() for name, lines in pages.items()}


def main(write=False):
    pages = render()
    if write:
        dest.mkdir(exist_ok=True)
    for name, data in pages.items():
        target = dest / name
        if write:
            target.write_bytes(data)
        check(target.read_bytes() == data, str(target))
    check({p.name for p in dest.glob('*.md')} == set(pages), '检查旧书目页')
    print(pages['README.md'].decode().splitlines()[2])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    main(parser.parse_args().write)
