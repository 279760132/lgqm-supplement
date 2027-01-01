"""第255批。参数依次为私存、补遗及原书库根目录，只读，逐行试校后立即还原。"""
import csv,hashlib,io,subprocess,sys
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
BASE='5dc04a4f30ae1e2686ae8efd26be3bbd4b27c119'
OLD='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
def sha(b):return hashlib.sha256(b if isinstance(b,bytes)else b.encode()).hexdigest()
def one(items):
    r,=items
    return r
def git(p,rev,path):return subprocess.check_output(['git','-C',str(p),'show',rev+':'+path])
def table(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def read(f):return table(f.read_bytes())
def verify(v,p,o):
    catalog,jobs=({r['编号']:r for r in table(git(p,BASE,name))}for name in ('sources/cloud/catalog.csv','production/list.csv'))
    c=p/'sources/cloud'
    fixes={
        'S0443':[(47,77,'海','汉','逛街者与同段主人对应','27、29、47、51')],
        '2318':[(943,48,'爰','爱','同篇同词及句意','1169'),(947,3,'莆','薰','加班者与翌日醒来者对应','941、943、945、947、949'),(949,60,'捃','裙','衣柜中衣物与同篇服装列举','1153')],
        'S0289':[(2209,55,'','、','并呼两人，标点插在力字前','1161、2169、2209')]}
    anchors={
        'S0443':[(27,1,'林汉隆'),(27,120,'逛逛街'),(29,1,'逛街'),(29,38,'林汉隆'),(47,76,'林海隆'),(47,79,'特意带她'),(47,83,'逛'),(47,302,'林汉隆'),(47,307,'主人'),(51,8,'船厂'),(51,14,'林汉隆')],
        '2318':[(941,1,'李永薰'),(941,21,'案卷'),(943,8,'李永薰'),(943,37,'加班'),(943,47,'热爰'),(945,17,'单位'),(947,1,'李永莆'),(947,12,'考察期'),(947,49,'加班'),(947,58,'回到宿舍'),(949,6,'高强度'),(949,12,'李永薰'),(949,58,'连衣捃'),(1153,61,'连衣裙'),(1169,36,'热爱')],
        'S0289':[(1161,82,'随大林和苗力摩'),(2169,6,'随大林和苗力摩'),(2169,24,'清场'),(2209,50,'清场'),(2209,53,'大林力摩'),(2209,58,'你们'),(2209,62,'守好门')]}
    oldmap={941:1135,943:1137,945:1140,947:1144,949:1146,1153:1362,1169:1380}
    old=git(o,OLD,'data/wikitext/女归化民的新生.txt').decode().splitlines()
    loc=[['编号','批次','件次','分件行','选本行','首位','末位','定位词','旧页行或原发文行','来源','行SHA256']]
    edits=[['编号','选本行','改字或插前位','原字','试校','依据性质','理由','同篇行','试校行SHA256','原行及回退SHA256','原选本SHA256','同题异本']]
    for k,batch,n,sep in [('S0443','079',25,b''),('2318','107',10,b'\n'),('S0289','013',30,b'\n')]:
        assert catalog[k]['分类']=='B' and jobs[k]['可开始制作']=='待核'
        assert [jobs[k][field]for field in ('已生成音频','已制成视频','已上传B站')]==['未见']*3
        d=v/'cloud'/batch/k;blob=(d/'02 整理正文.txt').read_bytes()
        assert sha(blob)==catalog[k]['存本SHA256'] and sha(blob)[:12]==jobs[k]['版本指纹']
        parts=sorted((d/'分章').glob('*.txt'))
        assert len(parts)==n and sep.join(x.read_bytes()for x in parts)==blob
        t=blob.decode();a=['']+t.splitlines()
        if k=='S0443':assert (t.count('林海隆'),t.count('林汉隆'))==(1,106) and t.count("林翰龙")==4
        if k=='2318':assert (t.count('李永莆'),t.count('李永薰'),t.count('连衣捃'),t.count('热爰'))==(1,100,1,1)
        if k=='S0289':assert t.count('大林力摩')==1
        if k=='2318':
            tabs=[r for r in read(c/'guihua-107.csv')if r['类别']=='正文']
        else:
            tabs=[r for r in read(c/f'chapters-{batch}.csv')if r['编号']==k]
            ed,tag=('12','十二')if k=='S0443'else('9','九')
            src={int(r['顺序']):r for r in read(p/f'sources/collection-{ed}-parts.csv')if r['编号']==k and r['分区']=='正文'}
        for i,j,word in anchors[k]:
            line=a[i];assert line.startswith(word,j-1),(k,i,j)
            if k=='2318':
                row=one(r for r in tabs if int(r['新正文首行'])<=i<=int(r['新正文末行']))
                part=int(row['次序']);y=i-int(row['新正文首行'])+1;before=oldmap[i]
                assert line==old[before-1]
                url=row['来源'].split('#')[0]+f'#L{before}'
                ck=row['分件SHA256']
            else:
                row=one(r for r in tabs if int(r['起行'])<=i<=int(r['止行']))
                part=int(row['顺序']);y=i-int(row['起行'])+1;before=y
                raw=one(v.glob(f'library/*官坛{tag}辑/分书/{k} */分件/{part:03} *.txt')).read_bytes()
                assert sha(raw)==src[part]['分件 SHA-256'] and line==raw.decode().splitlines()[y-1]
                url=src[part]['阅读地址'];assert url==row['来源']
                ck=row.get('整理SHA256',row.get('SHA256'))
            b=parts[part-1].read_bytes()
            assert sha(b)==ck and line==b.decode().splitlines()[y-1]
            loc.append([k,batch,part,y,i,j,j+len(word)-1,word,before,url,sha(line)])
        for i,pos,before,after,why,cross in fixes[k]:
            line=a[i];j=pos-1
            assert line.startswith(before,j)
            trial=line[:j]+after+line[j+len(before):]
            assert trial!=line and trial.startswith(after,j)
            if not before:assert trial[52:57]=='大林、力摩'
            restored=trial[:j]+before+trial[j+len(after):]
            assert restored.encode()==line.encode()
            edits.append([k,i,pos,before or '空（插入）',after,'编辑试校',why,cross,sha(trial),sha(restored),sha(blob),'未见该处异本'])
    return {'readings':edits,'readings-map':loc}
if __name__=='__main__':
    for name,rows in verify(*map(Path,sys.argv[1:])).items():
        with Path(__file__).with_name(name+'-255.csv').open(encoding='utf-8-sig',newline='')as f:
            assert list(csv.reader(f))==[list(map(str,r))for r in rows]
        print(name,len(rows)-1)
