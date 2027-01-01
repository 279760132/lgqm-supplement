"""S0102。传私存、补遗库根目录，可加109批S0102私稿目录。"""
import csv,hashlib,re,sys
from pathlib import Path

KEY='S0102'
SHA='e09efe8d3b62b60a3e7e9550d98d0cdb824a05b2f9e35f8db8e2d31ae6baa5f3'
# 旧011整稿行、题名、正文开头。后者只定位，校读稿完全使用原存本的字符。
BREAKS={
 2663:('一、堡垒内的计数','三月二十二'),
 2693:('二、崇祯的“与将士同食”','地下二层东侧'),
 2743:('三、感染的阴影与最后的抗生素','当天下午'),
 2783:('四、夜巡与交心','子夜'),
 2813:('五、临高的两份电报','三月二十一'),
 2871:('六、八天','三月二十三'),
 4603:('一、辰时·关外的孤子：静默者的主动','辰时初刻')}
def h(b):return hashlib.sha256(b).hexdigest()
def size(b):return len(re.sub(r'\s','',b.decode()))
def select(path):
    return [r for r in csv.DictReader(path.open(encoding='utf-8-sig')) if r['编号']==KEY]

def build(pri,pub):
    d=Path(pri)/'cloud/011'/KEY
    src=Path(pub)/'sources'
    records=select(src/'cloud/chapters-011.csv')
    first=select(src/'collection-6-parts.csv')
    entries=[r for r in first if r['分区']=='正文']
    extra=[r for r in first if r['分区']=='附录']
    assert len(entries)==len(records)==28 and len(extra)==2
    old=(d/'02 整理正文.txt').read_bytes()
    assert h(old)==SHA
    src_lines=['']+old.decode().splitlines()
    assert len(src_lines)==6000 and src_lines[503][6:8]=='**'
    assert src_lines[4171].endswith('动了一下手指') and '第六日' in src_lines[4173]
    assert src_lines[4781].count('“')==src_lines[4783].count('”')==1
    assert src_lines[5225].startswith('“') and src_lines[5235].endswith('”')
    assert '决议草案'in src_lines[5933] and '决议草案'in src_lines[5941]
    assert src_lines[2021]==src_lines[2037]=='---'
    assert src_lines[5999]=='（全文完）'
    rows=['编号 分件 发文号 楼层 分件原行 011整稿行 109整稿行 层次 原小题名 题末位 109正文接行 处置 原行SHA256 来源'.split()]
    ch=[];ann=[];new=[];seen=set()
    for j,(ref,entry) in enumerate(zip(records,entries),1):
        b=(d/'分章'/f'{j:03}.txt').read_bytes()
        assert h(b)==ref['整理SHA256']==entry['分件 SHA-256']
        assert entry['发文号']==ref['发文号或分区']
        assert int(entry['顺序'])==int(ref['顺序'])==j
        lo,hi=int(ref['起行']),int(ref['止行'])
        assert b==('\n'.join(src_lines[lo:hi+1])+'\n').encode()
        lines=[]
        for i in range(lo,hi+1):
            s=src_lines[i]
            before=1+len(lines)+len(new)
            kind=action=title=''
            if i in BREAKS:
                assert j in [15,24]
                seen.add(i)
                title,start=BREAKS[i]
                assert s.startswith(title+start)
                lines.extend([s[:len(title)],'',s[len(title):]])
                kind='带序小题'
                action='题文分段'
            else:
                lines.append(s)
                if i in [5227,5229,5231,5233,5235,5935,5937,5939]:
                    kind='电文条款' if i<=5235 else '决议草案条款'
                    action='保持叙事，不列小题'
                    assert re.match('^[一二三四五]、',s)
                elif re.match('^[一二三四五六七八九十]、',s):
                    kind='带序小题'
                elif re.match('^[子丑寅卯辰巳午未申酉戌亥]时·',s):
                    kind='时辰小题'
                elif i in [2303,2309,2327,2355,2437,4007,4031,4061,4079]:
                    kind='无序号小题'
                if kind and not action:title=s;action='沿用独立行'
            if kind:
                rows.append(list(map(str,[KEY,j,entry['发文号'],entry['楼层'],i-lo+1,i,before,kind,title,
                      len(title) if title else '',before+2 if title else '',action,h(s.encode()),entry['阅读地址']])))
        nb=('\n'.join(lines)+'\n').encode()
        assert nb.replace(b'\n',b'')==b.replace(b'\n',b'')
        assert len(nb)-len(b)=={15:12,24:2}.get(j,0)
        ch.append((ref['题名'],nb))
        new+=lines+['']
    assert set(BREAKS)==seen
    assert sum(r[7]=='带序小题' for r in rows)==34
    assert sum(r[7]=='时辰小题' for r in rows)==21
    assert sum(r[7]=='无序号小题' for r in rows)==9
    assert len(rows)==73
    for j,entry in enumerate(extra,1):
        b=(d/'附录'/f'{j:03}.txt').read_bytes()
        assert h(b)==entry['分件 SHA-256']
        ann.append((entry['分件名'],b))
    assert 'AI'in ann[0][1].decode() and '两楼'in ann[1][1].decode()
    full=b'\n'.join(x for _,x in ch)
    assert size(full)==212010 and len(full.splitlines())==6013
    assert full==('\n'.join(new)).encode()
    for r in reversed(rows[1:]):
        if r[11]!='题文分段':continue
        pos=int(r[6])-1
        assert new[pos+1]=='' and new[pos]==r[8]
        new[pos:pos+3]=[new[pos]+new[pos+2]]
    assert ('\n'.join(new)).encode()==old
    return full,ch,ann,rows

if __name__=='__main__':
    full,ch,ann,rows=build(*sys.argv[1:3])
    table=Path(__file__).with_name('chongzhen-109.csv')
    assert list(csv.reader(table.open(encoding='utf-8-sig')))==rows
    if len(sys.argv)>3:
        base=Path(sys.argv[3])
        assert (base/'02 整理正文.txt').read_bytes()==full
        for sub,parts in [('分章',ch),('附录',ann)]:
            for i,(_,data) in enumerate(parts,1):
                assert (base/sub/f'{i:03}.txt').read_bytes()==data
    print(KEY,size(full),h(full),len(ch),len(ann),len(rows)-1)
