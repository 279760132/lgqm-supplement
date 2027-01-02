"""离线验收。参数 私存根或 -、补遗根、候选书目录（可选）、--beichao 北朝库根（可选）。"""
from pathlib import Path
import argparse,csv,hashlib,html,io,re,subprocess,unicodedata
if not __debug__:raise SystemExit('启用断言')
K='2599'
BASE='14603dc5484a5188752bc731aef5ca3e72fd90cc'
N='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
FP='042d833da3a778c0c643306a2bdb2d45259cb72534a886921f3c5028db153d4b'
def sha(x):return hashlib.sha256(x if isinstance(x,bytes)else x.encode()).hexdigest()
def parse(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def read(f):return parse(f.read_bytes())
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',html.unescape(s)).casefold())
def flat(s):return ''.join(x for x in unicodedata.normalize('NFKC',s)if x.isalnum())
def git(d,t):return subprocess.check_output(['git','-C',str(d),'show',t])
def build(v,p,stage=None,north=None):
    def old(f):return git(p,BASE+':'+f)
    def rows(k):return [r for r in parse(old('sources/cloud/'+k+'.csv'))if r.get('编号',K)==K]
    jobs={r['编号']:r for r in parse(old('production/list.csv'))}
    cat={r['编号']:r for r in parse(old('sources/cloud/catalog.csv'))}
    assert cat[K]['署名']=='duyiqun0203'and cat[K]['分类']=='B'and jobs[K]['可开始制作']=='待核'
    assert all(jobs[K][k]=='未见'for k in ['已生成音频','已制成视频','已上传B站'])
    assert {k for k,r in jobs.items()if '动物园'in r['作品']or '灭绝濒危动物'in r['作品']}=={K,'S0204'}
    assert cat['S0204']['作品']=='肇庆动物园' and not cat['S0204']['存本SHA256']
    root=p/'sources/cloud'
    if stage:
        f=stage/'02 整理正文.txt';folder=stage/'分章';toc=read(stage/'目录.csv')
    else:
        f=root/'text'/K/'manuscript.txt';folder=f.parent/'chapters'
        toc=[x for x in read(root/'chapters-504.csv') if x['编号']==K]
        for name in ('catalog','ready'):
            r,=[x for x in read(root/(name+'.csv'))if x['编号']==K]
            assert r['存本SHA256']==FP and r['分类']=='A'
    b=f.read_bytes();s=b.decode();a=['']+s.splitlines();t=norm(s)
    assert sha(b)==FP and len(b)==122455 and len(t)==37435 and len(''.join(s.split()))==40896
    assert len(a)==528 and len(set(x for x in a if x))==264 and not re.search('见图|下图|插图|歌词|歌曲|[*□█�]',s)
    assert [i for i,l in enumerate(a)if l.count('“')!=l.count('”')]==[273,277]and s.count('“')==s.count('”')==157
    assert a[285].startswith('1637年3月')and a[287].startswith('1637年的月，五艘')and '毛里求斯'in a[287]
    assert a[325].startswith('到了1638年初')and '200元'in a[329]and '南宝'in a[333]and '选址考察'in a[333]
    assert '1639年底'in a[337]and '通过了建设动物园的提案'in a[337]and '250元'in a[341]
    assert '第一任园长'in a[343]and '正式开业'in a[407]and '第一批进入'in a[443]and '广州动物园'in a[523]and a[527].startswith('全文完')
    ch=rows('chapters-011');alt=rows('indent-parts-414');ed=rows('indent-414');posts=rows('zoo-posts-379');copies=rows('indent-posts-414')
    assert len(ch)==len(alt)==len(toc)==11 and len(ed)==20 and len(posts)==20 and len(copies)==22
    assert [r['题名']for r in ch]=='一 二 三 四 五 六 七 九 十 十一 十二'.split()
    oldlines=[''];back=[];parts=[];loc={}
    index=[['编号','原序','原题','旧页题头行','011起','011止','本选起','本选止含分隔','011分章SHA256','本选分章SHA256','原页']]
    for j,(x,y,z)in enumerate(zip(ch,alt,toc),1):
        i,h=int(y['试排起行']),int(y['试排止行'])+int(j<11)
        piece=(folder/f'{j:03}.txt').read_bytes()
        parts.append(piece)
        core=piece[:-1]if j<11 else piece
        assert core.endswith(b'\n')and sha(core)==y['试排SHA256']and a[i].strip()==x['题名']
        url=x['来源'].replace('#L26#','#')
        assert list(z.values())[:7]==[K,str(j),x['题名'],str(i),str(h),x['整理字符'],sha(piece)]
        assert z['来源']==url
        index.append([K,j,x['题名'],url.split('#L')[-1],x['起行'],x['止行'],i,h,x['整理SHA256'],sha(piece),url])
    assert b''.join(parts)==b
    shift=0;changes=[r for r in ed if r['处理'].startswith('分段')]
    assert len(changes)==18
    for n in range(1,492):
        loc[n]=n+shift
        nn=[r for r in changes if int(r['原选行'])==n]
        end=n+shift+2*len(nn)
        q='\n'.join(a[n+shift:end+1])
        for r in nn:
            i=int(r['原起位'])-1
            assert q[i:i+2]=='\n\n'
            q=q[:i]+' '*int(r['原空格数'])+q[i+2:]
        assert all(sha(q)==r['原选行SHA256']for r in nn)
        oldlines.append(q);shift+=2*len(nn)
    pre=('\n'.join(oldlines[1:])+'\n').encode();oldbook,=rows('editions-011')
    assert sha(pre)==cat[K]['存本SHA256']==oldbook['整理SHA256']
    assert loc[257]==285 and loc[303]==333 and loc[307]==337
    for x in ch:
        assert sha('\n'.join(oldlines[int(x['起行']):int(x['止行'])+1])+'\n')==x['整理SHA256']
    memo={3:'婚礼后返临高',115:'寻求进一步合作',281:'提出南宝选址',285:'第一批，三月金猫',287:'第二批月份未载，某月为编辑提示，未入正文',289:'货物检视',325:'葡英商船归来',329:'象鸟本次与后续报价',331:'抵达后围观',333:'选址，旧页方案面积下限',337:'表决通过，沿旧页年份',339:'北朝历史补段，讲述建园依据',341:'动物供给和园长人选',343:'杜易斌任园长',407:'预告开业',425:'开园前部署',429:'开会点名',437:'游客候场',443:'第一批参观人员进场',515:'广州商人建园意向',523:'广州选址',525:'总园长感想',527:'北朝全文完及作者括注'}
    lines=[['编号','本选行','011母行','分帖序','发文号','说明','行SHA256','北朝来源']]
    for i in range(1,528,2):
        o=max(n for n in loc if n%2 and loc[n]<=i)
        x=next((r for r in posts if int(r['选本起行'])<=o<=int(r['选本止行'])),{})
        heading=any(r['起行']==str(o)for r in ch)
        lines.append([K,i,o,''if heading else x['北朝分帖序'],''if heading else x['发文号'],memo.get(i,'原题'if heading else'正文'),sha(a[i]),''if heading else x['来源']])
    result={'zoo-book':index,'zoo-lines':lines}
    hit=[['编号','对照号','本选偏移','对照偏移','归一连续字数','同文SHA256','对照SHA256']]
    for k,triples in [('2678',[(17317,39,98),(17415,220,65),(16785,1075,98),(17569,1099,31),(17986,1727,47)]),('S0292',[(26089,11265,28),(26132,11337,61),(26213,11398,73)])]:
        raw=old('sources/cloud/text/'+k+'/manuscript.txt');y=norm(raw.decode())
        assert sha(raw)==cat[k]['存本SHA256']
        for i,j,n in triples:
            assert t[i:i+n]==y[j:j+n]and t[i-1]!=y[j-1]and t[i+n]!=y[j+n]
            hit.append([K,k,i,j,n,sha(t[i:i+n]),sha(raw)])
    result['zoo-hits']=hit
    if north:
        bb=['']+git(north,N+':content/beichao/762399.md').decode().splitlines()
        assert [i for i in range(2125,2147)if bb[i].endswith('发表了：')]==[2128,2134,2140,2146]
        assert [i for i in range(2125,2147)if bb[i]and not bb[i].endswith('发表了：')and bb[i]!='---------']==[2130,2136,2142]
        assert bb[2140].startswith('duyiqun0203 于')and '休息几天'in bb[2142] and '繁育中心'in bb[2130] and '勤奋'in bb[2136]
        assert '建立野生动物园的提案'in bb[2124]and '通过了建设动物园的提案'in bb[2148]
        assert '1637年底'in bb[2148]and '全文完'in bb[2636]
        assert [i for i,t0 in enumerate(bb)if i>2636 and t0.startswith('duyiqun0203 于')]==[2676,2704,2732,2756,2768,2786,2824,2846,2870]
        after=rows('afterword-185')[-9:]
        assert all(sha(bb[int(r['北朝行'])])==r['北朝原行SHA256']and r['直接回复发文号']for r in after)
        notes=[['编号','北朝行','角色或位置','原行SHA256','来源']]
        for i,msg in [(2116,'象鸟商船回航'),(2124,'提案通过、选址及面积'),(2130,'读者问繁育中心'),(2136,'读者评价更新'),(2142,'作者表示休息几天'),(2148,'下一帖重述通过，年份不同'),(2150,'历史与经营材料'),(2636,'作者明标全文完')]:
            notes.append([K,i,msg,sha(bb[i]),f'https://github.com/lzjluzijie/beichao/blob/{N}/content/beichao/762399.md#L{i}'])
        result['zoo-links']=notes
    if str(v)!='-':
        home=v/'cloud/011'/K;trial=v/'cloud/414'/K
        assert sha((home/'00 存本.txt').read_bytes())==oldbook['基线SHA256']
        assert pre==(home/'02 整理正文.txt').read_bytes() and b==(trial/'候校稿.txt').read_bytes()
        wiki=['']+(home/'来源/旧Wiki.txt').read_text().splitlines()
        assert '完结情况'in wiki[26]and wiki[26].endswith('完结')and wiki[33]=='__TOC__'
        assert [i for i,r in enumerate(wiki)if r.startswith('==')]==[int(row[3])for row in index[1:]]
        assert all(wiki[int(r[3])]=='=='+r[2]+'=='for r in index[1:])
        assert '1637年的月'in wiki[273] and wiki[319]==a[333]and wiki[323]==a[337]
        assert wiki[498].strip()==a[523].strip()and wiki[500].strip()==a[525].strip()
        source={r['发文号']:r for r in copies};nv={}
        for pid,x in source.items():
            nr=(trial/f'发文原段/{pid}.txt').read_bytes()
            nv[pid]=nr.decode()
            assert sha(nr)==x['原段SHA256']and sha(flat(nr.decode()))==x['归一SHA256']
        assert {pid for pid,q in nv.items()if '1637年的月'in q}=={'12026898','12027948','12027965'}
        assert '通过了'in nv['12037237']and '3个平方公里'in nv['12037237'] and '1637年底'in nv['12061716']
        assert '全文完'in nv['12247397']
        report=[['编号','北朝序','发文号','011起','011止','现起','现止','选本归一SHA256','北朝归一SHA256','判定','来源']]
        for r in posts:
            i,h=int(r['选本起行']),int(r['选本止行']);pid=r['发文号']
            y=''.join(oldlines[n]for n in range(i,h+1)if n not in {int(q['起行'])for q in ch})
            assert sha(flat(y))==r['选本归一SHA256']
            assert sha(flat(nv[pid]))==r['北朝归一SHA256']
            equal=flat(y)==flat(nv[pid])
            assert equal==(int(r['北朝分帖序'])not in(11,12,14,15,16))
            report.append([K,r['北朝分帖序'],pid,i,h,loc[i],loc[h+1]-1 if h<491 else 527,sha(flat(y)),sha(flat(nv[pid])),'归一同文'if equal else'异文另存',source[pid]['来源']])
        result['zoo-posts']=report
        receipts=[['项目表','SHA256','标题或发文命中数']]
        for file in sorted((v/'records/audio').glob('*')):
            if file.suffix not in ('.csv','.json'):continue
            txt=file.read_text(encoding='utf-8-sig')
            assert not any(x in txt for x in ['灭绝濒危动物','12037237','12061716','12247397'])
            receipts.append([file.name,sha(file.read_bytes()),0])
        assert len(receipts)==8
        result['zoo-receipts']=receipts
    return result
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('private',type=Path);ap.add_argument('public',type=Path)
    ap.add_argument('stage',type=Path,nargs='?');ap.add_argument('--beichao',type=Path)
    args=ap.parse_args()
    for k,table in build(args.private,args.public,args.stage,args.beichao).items():
        with Path(__file__).with_name(k+'-504.csv').open(encoding='utf-8-sig')as f:expected=list(csv.reader(f))
        assert expected==[list(map(str,r))for r in table],k
        print(k,len(table)-1)
