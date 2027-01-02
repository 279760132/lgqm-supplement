"""依次传补遗、存本、北朝仓库和北朝帖子 JSONL.gz。"""
import csv,gzip,hashlib,json,sys,re,unicodedata,subprocess
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
REF='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
LINK='https://github.com/lzjluzijie/beichao/blob/'+REF+'/content/beichao/'
def sha(b):return hashlib.sha256(b.encode()if isinstance(b,str)else b).hexdigest()
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def read(f):return list(csv.DictReader(f.open(encoding='utf-8-sig')))
def size(s):return len(''.join(s.split()))
def bundle(p,v,b,t):
    c=p/'sources/cloud'
    cat={r['编号']:r for r in read(c/'catalog.csv')}
    src=v/'cloud/005/S0740'
    table=[r for r in read(c/'chapters-005.csv')if r['编号']=='S0740']
    ext=(src/'00 存本.txt').read_text()
    pub=(src/'02 整理正文.txt').read_text()
    assert sha(ext)=='4e2e982b8846ba86f76f26150dfa26b85ab8a0cc96ef1d06ac87d4d2237ff12e'
    assert sha(pub)==cat['S0740']['存本SHA256']=='eff626a4b44173351b020fe3ed7608fc35abc905d375287372821e9b9c2b5747'
    assert len(table)==38 and size(pub)==128090
    def md(n):return ['']+subprocess.check_output(['git','-C',b,'show',f'{REF}:content/beichao/{n}.md']).decode().splitlines()
    parts=[]; author={};posts={}
    for data in gzip.open(t):
        if b'110056' not in data:continue
        x=json.loads(data)
        for z in x['posts']:
            if z['uid']!=110056:continue
            k=z['pid']
            assert k not in author
            author[k]=(x['tid'],z['post_time'],z['content'])
            if x['tid']==767321:
                assert z['post_time']not in posts
                posts[z['post_time']]=k
    assert len(author)==922 and len(posts)==118 and len({x[0]for x in author.values()})==142
    assert max(posts.values())==13017185 and author[13017185][-1].strip()=='排版占位'
    found=[k for k,(_,_,z)in author.items()if re.search('神灯计划.{0,2}五|神灯五|神灯5|神灯计划.{0,2}5',z)]
    assert sorted(found)==[11302786,12167207,12612231],found
    full=md(767321);start=1
    base=(c/'text/2496/manuscript.txt').read_text()
    assert sha(base)==cat['2496']['存本SHA256']=='047d3f27b435341bd940074147d47af89f7bac5fb1c15ddc5336d5599ea942ca'
    a=norm(base);grams={a[i:i+15]for i in range(len(a)-14)}
    lines=[['序','题名','发文号','时间','存本起','存本止','整理起','整理止','分章字数','分章SHA256','原段SHA256','分章与存本同字节','去向','来源']]
    near=[['章','归一长度','与2496连续至少十五字覆盖并集','最长连续','最长起位','2496对应起位','改编声明']]
    notice=(src/'附录/032-036 改编说明.txt').read_text().strip()
    for j,r in enumerate(table,1):
        assert int(r['章序'])==j
        lo,hi=int(r['存本起行']),int(r['存本止行'])
        origin='\n'.join(ext.splitlines()[lo-1:hi])+'\n'
        assert sha(origin)==r['存本分件SHA256']
        url=r['来源']
        lin=int(re.search('#L([0-9]+)',url)[1])
        stamp=full[lin-2].split(' 于 ')[1].split(' 发表')[0]
        assert full[lin-2].startswith('晚到的约瑟 于 ')
        k=posts[stamp]
        f=src/f'原段/{j:03}.md'
        if j not in (4,9):
            z=f.read_text()
            assert sha(z)==r['原段SHA256']
            if j in range(32,37):assert notice in re.sub(r'\s|\*','',z)
        else:assert not f.exists()and '略引唱'in r['原段类型']
        part=(src/f'分章/{j:03}.txt').read_text()
        assert sha(part)==r['SHA256'] and size(part)==int(r['非空白字符'])
        end=start+len(part.splitlines())-1
        assert pub.splitlines()[start-1:end]==part.splitlines()
        label='S0740-11' if 11<=j<=13 else 'S0740-27' if j==27 else '引唱另核' if j in [4,9] else '改编留母稿' if 32<=j<=36 else '连载母稿'
        lines.append([j,r['题目'],k,stamp,lo,hi,start,end,size(part),sha(part),r['原段SHA256'],'是' if part==origin else '否',label,url])
        start=end+2;parts.append(part)
        if 31<=j<=38:
            from difflib import SequenceMatcher
            y=norm(part);hit=set()
            for i in range(len(y)-14):
                if y[i:i+15]in grams:hit.update(range(i,i+15))
            u,w,n=SequenceMatcher(None,y,a,autojunk=False).find_longest_match()
            near.append([j,len(y),len(hit),n,u+1,w+1,'原帖有' if 32<=j<=36 else '无'])
    assert '\n'.join(parts)==pub and len(set(r[2]for r in lines[1:]))==38
    assert [r[0]for r in lines[1:]if r[11]=='否']==[5,23,27,28,30,32,33]
    assert parts[36].splitlines()[-3:]==parts[37].splitlines()[2:5]
    assert sum(r[2] for r in near[1:])==10433 and sum(r[1]for r in near[2:7])==12869
    z=pub.splitlines()[3164];x=base.splitlines()[238]
    assert z==ext.splitlines()[3166]==parts[34].splitlines()[20]
    assert z.count('1”的电子水平仪')==1 and '1″的电子水平仪' in x
    fixed=z.replace('1”的电子水平仪','1″的电子水平仪')
    i=z.index('1”的电子水平仪')+1;j=x.index('1″的电子水平仪')+1
    assert fixed[i-48:i+50]==x[j-48:j+50] and abs(x.count('“')-x.count('”'))==0
    trial=parts[34].replace(z,fixed)
    assert trial.count('“')==trial.count('”') and trial.replace(fixed,z)==parts[34]
    change=[['章','发文号','原存本行','整理本行','章行','章内行列','原字','试校','依据','对照行','对照列','原分章SHA256','试校分章SHA256'],[35,lines[35][2],3167,3165,21,i+1,'”','″','改编原作2496，水平仪分辨率单位，后文有角秒',239,j+1,sha(parts[34]),sha(trial)]]
    notes=[['帖号','发文号','时间','署名行','位置','原发HTML摘要','说明','来源']]
    for k,line,msg in [(11302786,598,'第五部预告，电解铝'),(12167207,2128,'第五部预告，煤焦化'),(12406180,2330,'炼油厂试段S0838，不标部次'),(12612231,1234,'第五部升级构想，非章节'),(12813830,42,'回指第二部'),(12820392,298,'继续讨论升级构想，未标部次'),(12820410,314,'写作说明，未标部次'),(12881474,3248,'午休时间后说明休更'),(13017182,3278,'佛山铁匠，当前存本末章'),(13017185,3284,'仅占位')]:
        tid,stamp,z=author[k]
        m=md(tid)
        j0,=[q for q,row in enumerate(m)if row.startswith('晚到的约瑟 于 '+stamp+' 发表')]
        assert j0<line and '---------' not in m[j0:line] and m[line]
        notes.append([tid,k,stamp,j0,line,sha(z),msg,LINK+str(tid)+'.md#L'+str(j0)+'-L'+str(line)])
    frag=(v/'cloud/081/S0838/02 整理正文.txt').read_bytes()
    assert sha(frag)==cat['S0838']['存本SHA256'] and (v/'cloud/081/S0838/分章/001.txt').read_bytes()==frag
    assert cat['N0739-05']['云端存档']=='仅线索' and not cat['N0739-05']['存本SHA256']
    return {'lamp-posts':notes,'lamp-chapters':lines,'lamp-overlap':near,'lamp-trial':change}
if __name__=='__main__':
    for name,rs in bundle(*map(Path,sys.argv[1:])).items():
        with Path(__file__).with_name(name+'-404.csv').open(encoding='utf-8-sig',newline='')as f:assert list(csv.reader(f))==[list(map(str,r))for r in rs]
    print('核142帖922次发言，38章与005存本及分件指纹一致，五章改编，一处角秒单位试校')
