"""2318。依次给私存库、原书库根目录。仅在内存里还原选本，校验位置表。"""
import csv,hashlib,re,subprocess,sys
from pathlib import Path
from urllib.parse import quote

REV='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
TITLE='女归化民的新生'
BASE='https://github.com/lzjluzijie/lgqm/blob/'+REV+'/data/wikitext/'+quote(TITLE)+'.txt'
BODY='3b0d0ba4713fc08105419126b5e503b1c4f8cb0c999a359a52e8d52d6594b025'
ANNEX='90315e37b5530ebebe4a7ed4e2397ce7e93d886a308740dbd62d29e838d405f1'
# 编辑分件名，原正文行，旧页行
CHAPTERS=[
 ('何晓月的选择',1,41,36,82),
 ('服装设计与相遇',51,227,101,283),
 ('重写的相认与追查',229,349,377,503),
 ('一号客人',351,501,507,661),
 ('周素娘与书房',505,709,669,881),
 ('追查与审讯',711,927,885,1109),
 ('案件会商与试衣',929,1041,1113,1230),
 ('董小姐归来',1045,1225,1238,1424),
 ('临别前的谈话',1233,1245,1432,1444),
 ('南京行动与后事',1253,1311,1454,1512)]
# 名，历史文件号，历史行，旧页行，定性
NOTES=[
 ('三卷计划',2,43,49,88,94,'旧86至97说明框'),
 ('写作进度与征询',3,1,3,289,291,'旧287至294说明框'),
 ('改稿说明',3,5,9,364,368,'旧362至371说明框'),
 ('人员分工旁注',2,503,503,665,665,'编辑判断，旧661与669之间独段'),
 ('更新招呼',2,1043,1043,1234,1234,'编辑判断，旧1232分隔线之后'),
 ('余稿说明',2,1247,1251,1448,1452,'编辑判断，作者谈写作范围'),
 ('完结致谢',3,11,11,1518,1518,'旧1516至1520说明框')]
def sha(b):return hashlib.sha256(b).hexdigest()
def size(b):return len(re.sub(r'\s','',b.decode()))
def pack(lines):return b'\n\n'.join(lines)+b'\n'
def clean(raw):
    return re.sub(r'<!--.*?-->|\x27{2,3}|<[^>]+>','',raw.decode()).strip().encode()
def link(i,j):return BASE+'#L'+str(i)+('-L'+str(j) if i!=j else '')
def build(pri,wiki):
    pri,wiki=Path(pri),Path(wiki)
    old=subprocess.check_output(['git','-C',str(wiki),'show',REV+':data/wikitext/'+TITLE+'.txt'])
    assert sha(old)=='0540d7b03680f38b62084dc64843bb158ed6c82390f6d0cb91c3addfd777ac26'
    w=[b'']+old.splitlines()
    assert len(w)==1527
    assert [i for i,s in enumerate(w) if b'blockquote' in s]==[86,97,287,294,362,371,1516,1520]
    assert w[1232]==b'-'*20 and not any(w[662:665]+w[666:669])
    fns=['02 正文.txt','03 附录.txt']
    originals=[]
    for p in sorted((pri/'library').glob('*/*/2318 */02 正文.txt')):
        if sha(p.read_bytes())!=BODY:continue
        q=p.with_name(fns[1])
        if q.is_file() and sha(q.read_bytes())==ANNEX:originals.append((p,q))
    assert originals
    src={n:[b'']+p.read_bytes().splitlines()for n,p in enumerate(originals[0],2)}
    assert [len(src[k])-1 for k in [2,3]]==[1311,11]
    headers='编号 类别 次序 编辑题名 历史文件 历史首行 历史末行 旧页首行 旧页末行 新正文首行 新正文末行 段数 非空白字符 分件SHA256 来源 说明'.split()
    rows=[headers]
    refs={2:set(),3:set()}
    mapped=set()
    ch,ann=[],[]
    newline=1
    def part(kind,k,name,n,l,r,a,b,reason):
        nonlocal newline
        ids=set(range(l,r+1,2))
        assert refs[n].isdisjoint(ids)
        refs[n].update(ids)
        assert not any(src[n][l+1:r:2])
        lines=src[n][l:r+1:2]
        pairs=[(j,clean(w[j]))for j in range(a,b+1) if clean(w[j])]
        assert lines==[t for j,t in pairs],(kind,k)
        for j,t in pairs:
            assert j not in mapped
            mapped.add(j)
        data=pack(lines)
        assert data==b'\n'.join(src[n][l:r+1])+b'\n'
        x=y=''
        if kind=='正文':
            x=newline
            y=x+r-l
            newline=y+2
            ch.append((name,data))
        else:ann.append((name,data))
        rows.append(list(map(str,['2318',kind,k,name,fns[n-2],l,r,a,b,x,y,len(lines),size(data),sha(data),link(a,b),reason])))
    for k,(name,l,r,a,b) in enumerate(CHAPTERS,1):
        part('正文',k,name,2,l,r,a,b,'编辑分段，非原卷次' if k!=10 else '含作者发布的正文与提纲，保留至末')
        if k==8:
            for index,ln in enumerate((1227,1229,1231),1):
                i=ln+199
                refs[2].add(ln)
                rows.append(list(map(str,['2318','引唱位置',index,'',fns[0],ln,ln,i,i,'','','','','',link(i,i),'仅定位，在第8件与第9件间，未取入新稿'])))
    for k,rec in enumerate(NOTES,1):part('附录',k,*rec)
    assert refs[2]==set(range(1,1312,2)) and refs[3]==set(range(1,12,2))
    expected={i for i in range(36,1519) if not (298<=i<=358 or 1426<=i<=1430 or i==1232) and clean(w[i])}
    assert mapped==expected
    full=b'\n'.join(data for name,data in ch)
    assert len(full.splitlines())==newline-2
    assert all(b'\r' not in data for name,data in ch+ann)
    return full,ch,ann,rows
if __name__=='__main__':
    full,ch,ann,rows=build(*sys.argv[1:3])
    table=Path(__file__).with_name('guihua-107.csv')
    assert list(csv.reader(table.open(encoding='utf-8-sig')))==rows
    if len(sys.argv)>3:
        base=Path(sys.argv[3])
        assert (base/'02 整理正文.txt').read_bytes()==full
        for sub,parts in [('分章',ch),('附录',ann)]:
            for i,(_,data) in enumerate(parts,1):
                assert (base/sub/f'{i:03}.txt').read_bytes()==data
    print('2318',size(full),sha(full),len(ch),len(ann),sum(size(x) for _,x in ann))
