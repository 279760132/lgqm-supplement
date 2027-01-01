"""S0416 角色指代离线复核。按序接私存、补遗根目录。"""
import csv, hashlib, sys
from pathlib import Path

if not __debug__:
    raise SystemExit('需启用断言')

def rows(p):
    with p.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

def sha(b):
    return hashlib.sha256(b if isinstance(b, bytes) else b.encode()).hexdigest()

def verify(v,p):
    d = v/'cloud/079/S0416'
    s = p/'sources'
    c = s/'cloud'
    original = {int(r['顺序']):r for r in rows(s/'collection-11-parts.csv') if r['编号']=='S0416' and r['分区']=='正文'}
    chosen = {int(r['顺序']):r for r in rows(c/'chapters-079.csv') if r['编号']=='S0416'}
    forms = {(int(r['079行']),int(r['079符号位'])):r for r in rows(c/'pending-forms0416-090.csv') if r['编号']=='S0416'}
    raw = (d/'02 整理正文.txt').read_bytes()
    assert sha(raw)=='304113fa0c5da9cc07cd2e69190e3c7def060e9008135435fe191d3ceb043bb7'
    body = raw.decode().splitlines()
    assert len(forms)==48
    assert {pos for pos,r in forms.items() if r['形式']=='王□□'}=={(27,32),(27,131),(71,110)}
    assert {pos for pos,r in forms.items() if r['形式']=='马□□'}=={(3,154),(7,198),(17,26),(47,80),(47,454)}
    points = [
        (4,25,1,'共和历三十三年',0,'前段纪年'),
        (4,27,1,'同年修宪会议',0,'承前段纪年'),
        (4,27,27,'二代元老王□□',32,'王姓甲，二代，借视察作安排'),
        (4,27,130,'王□□竟挟持',131,'王姓甲，挟持人质'),
        (4,27,158,'王的狂妄',0,'本段另以单姓承指'),
        (4,27,193,'人质柳长官',0,'空输应对挟持，柳长官顾忌人质'),
        (6,47,76,'叛逃的马□□',80,'马姓代称，叛逃者'),
        (6,47,451,'导师马□□',454,'马姓代称，明李的导师，原名和身份关系未明'),
        (6,51,127,'前指挥官柳□□',132,'前指挥官称谓，未取作下节纪年'),
        (7,67,42,'**',42,'内心评价双星，不按人名解释'),
        (7,71,72,'柳□□',73,'致电者，非本句的最高指挥官'),
        (7,71,96,'松府的最高指挥官',0,'受话者的职务'),
        (7,71,105,'三代元老王□□',110,'王姓乙，三代，受话者'),
        (7,71,117,'紧急号',0,'电话内容涉及示警'),
        (9,111,283,'尼□',284,'并列谩骂，非人物代称'),
        (9,139,11,'前空输指挥官柳□□',18,'后文前职称谓')]
    out=[['编号','原分件','发文号','分件行','079行','定位首位','长度','090符号位','上下文依据','分件行SHA256','选本行SHA256','原址']]
    for n,i,col,key,mark,label in points:
        r,t=original[n],chosen[n]
        f,=v.glob(f'library/*官坛十一辑/分书/S0416 */分件/{n:03} *.txt')
        a,b=f.read_bytes(),(d/f'分章/{n:03}.txt').read_bytes()
        assert sha(a)==r['分件 SHA-256'] and sha(b)==t['SHA256']
        assert r['阅读地址']==t['来源']
        j=i-int(t['起行'])+1
        x,y=a.decode().splitlines()[j-1],b.decode().splitlines()[j-1]
        assert y==body[i-1] and x.startswith(key,col-1) and y.startswith(key,col-1)
        if mark:
            ref=forms[(i,mark)]
            assert ref['发文号']==r['发文号'] and int(ref['分件行'])==j
            assert ref['分件行SHA256']==sha(x) and ref['079行SHA256']==sha(y)
            assert y[mark-1] in '□*' and col<=mark<col+len(key)
        out.append(list(map(str,['S0416',n,r['发文号'],j,i,col,len(key),mark or '',label,sha(x),sha(y),r['阅读地址']])))
    return out

if __name__=='__main__':
    table=verify(*map(Path,sys.argv[1:]))
    with Path(__file__).with_name('roles-201.csv').open(encoding='utf-8-sig',newline='') as f:
        assert table==list(csv.reader(f))
    print('S0416 16处原分件和选本位置核合，王姓三处按世代区分')
