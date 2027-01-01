"""离线检查 S0358 原分件、跨节动作、品名位置和异作用例。参数为私存、公库根目录。"""
from pathlib import Path
import csv, hashlib, sys

if not __debug__:
    raise SystemExit('请启用断言')

def sha(b):
    return hashlib.sha256(b if isinstance(b, bytes) else b.encode()).hexdigest()

def rows(p):
    with p.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

def verify(v, p):
    s = p/'sources'
    posts = {int(r['顺序']):r for r in rows(s/'forum-chapters.csv') if r['编号']=='S0358' and r['分区']=='正文'}
    f = v/'cloud/081/S0358/02 整理正文.txt'
    assert sha(f.read_bytes())=='2db0e521d2ad82c326d234c188cb52480982ea507dc46cbb4a7b02dc8348b906'
    base = f.read_text(encoding='utf-8').splitlines()
    assert [i for i,l in enumerate(base,1) if '初晴' in l] == [103,685,733,735,999]
    assert base[684][33:40] == '初晴版**雪茄'
    assert base[732][33:40] == '初晴**版雪茄'
    points = [
        (103,'初晴限量版','早段明用限量版，另场对白'),
        (679,'第十二节','前节题头'),
        (685,'初晴版**雪茄','董时叶在咖啡厅，双星在版后'),
        (685,'放到烟灰缸上','董时叶放下雪茄'),
        (727,'第十三节','后节题头'),
        (731,'节选自','节首引语有署出处'),
        (733,'从桌子上摸起','潘律拿起一支'),
        (733,'初晴**版雪茄','询问董时叶，双星在版前'),
        (735,'讲到兴头上','董时叶被潘律的话打断，回应询问'),
        (737,'放下雪茄','潘律放下接谈'),
        (999,'初晴雪茄','后段董时叶再拿出雪茄，无版别')]
    others = [('S0003','054',1261,'初晴限定版'),('2190','113',85,'初晴限定版'),
              ('2315','041',103,'初晴限量版'),('2504','070',81,'初晴限量版')]
    cases = [('S0358','081',i,key,label) for i,key,label in points]
    cases += [(k,b,i,key,'异作称谓对照，非校补本') for k,b,i,key in others]
    result=[['编号','选本批次','分件','选本行','定位首位','长度','星号首位','说明','选本行SHA256','分件行','原分件行SHA256','来源']]
    for k,b,i,key,why in cases:
        root = v/'cloud'/b/k
        rec, = [r for r in rows(s/f'cloud/chapters-{b}.csv') if r['编号']==k and int(r['起行'])<=i<=int(r['止行'])]
        n = int(rec['顺序'])
        j = i-int(rec['起行'])+1
        part = (root/f'分章/{n:03}.txt').read_bytes()
        assert sha(part) == rec['SHA256']
        line = part.decode().splitlines()[j-1]
        assert line==(root/'02 整理正文.txt').read_text(encoding='utf-8').splitlines()[i-1]
        assert line.count(key)==1
        col=line.index(key)+1
        orig=''
        if k=='S0358':
            a,=v.glob(f'library/*官坛补收/分书/S0358 */分件/{n:03} *.txt')
            post=posts[n]
            assert sha(a.read_bytes()) == post['校读分件 SHA-256']
            assert post['阅读地址']==rec['来源'] and post['署名']=='潘律'
            orig=sha(a.read_text(encoding='utf-8').splitlines()[j-1])
            assert orig==sha(line)
        pos = col + key.index('**') if '**' in key else ''
        result.append(list(map(str,[k,b,n,i,col,len(key),pos,why,sha(line),j,orig,rec['来源']])))
    return result

if __name__=='__main__':
    result = verify(*map(Path,sys.argv[1:]))
    with Path(__file__).with_name('cigar-199.csv').open(encoding='utf-8-sig',newline='') as f:
        assert result == list(csv.reader(f))
    print('S0358 原稿 11 处与四篇异作对照通过，未改字')
