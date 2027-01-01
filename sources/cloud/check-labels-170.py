"""依次传私存根目录与原书库根目录，只读。"""
import csv,re,hashlib,sys,subprocess
from pathlib import Path
from urllib.parse import quote
if not __debug__:raise SystemExit("请启用断言")
W='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
def sh(t):
    return hashlib.sha256(t if isinstance(t,bytes) else t.encode()).hexdigest()
def load(p,h):
    b=p.read_bytes()
    assert sh(b)==h
    return ['']+b.decode().splitlines()
def work(v,orig):
    rows=[['编号','选本行','来源定位','行内首位','核查项','非空白字符','选本行SHA256不含换行','说明','来源']]
    def add(i,src,term,note,url):
        assert term in a[i]
        rows.append([k,i,src,a[i].index(term)+1,term,len(''.join(a[i].split())),sh(a[i]),note,url])
    k='S0724'
    d=v/'cloud/120'/k
    a=load(d/'02 整理正文.txt','a2fc2def4c224de6a81278a0c977a31e56ad12098f3d0eb462bd2b11b5c55543')
    raw=load(d/'原页/题署与全文.txt','ac262fffd3f0dc669d08525bc9346c036a4123670bf8522d31792fc38e685b4f')
    with (d/'目录.csv').open(encoding='utf-8-sig') as f:url=list(csv.DictReader(f))[6]['来源']
    assert [(i,m.start()+1,len(m[0]))for i,l in enumerate(a) for m in re.finditer('X{2,}',l)]==[(125,j,3 if j==191 else 2)for j in (151,157,162,167,170,191)]
    assert all(s in a[125]for s in ('1到11号','1到23号','男子1号','男子2号XXX','现年XX岁','性格XX','爱好XX','特长XX','XX地方人'))
    assert a[333][14:17]=='***'
    for i,j,t,n in [(119,80,'11个工人','交代人数，另有23名女方'),(123,82,'杜易斌','介绍人到场'),(125,83,'现年XX岁','一号五栏两字母，二号姓名位置三字母'),(127,84,'等两边都介绍完了','双方介绍完成后分桌'),(333,192,'***','警察答话中的三星不能按介绍栏处理')]:
        assert a[i]==raw[j]
        add(i,'题署与全文 '+str(j),t,n,url)
    k='S0635'
    d=v/'cloud/016'/k
    a=load(d/'02 整理正文.txt','d932c7e1979331c83aa09eb160f8be4699edc2c03b3021a1b1335bf10cd928d6')
    assert [(i,m.start()+1,len(m[0]))for i,l in enumerate(a) for m in re.finditer('X{2,}|[*]+',l)]==[(43,392,2),(63,25,5),(63,35,4),(145,105,2),(157,8,2)]
    assert '方向，距离大概XXXXX，速度约为XXXX。' in a[63]
    for seq,pid,h,lo,hi in [(4,532223122,'85bef55d83162dcec0c02249124be739fa8dd82e3b8d0f83206d805155d419f9',49,61),(5,532224364,'726a9aec827d3de882a057c8b7dbbeb982893c5f3b8f33e2ad8b3c336731fc9c',63,87)]:
        p,=v.glob(f'library/*/分书/S0635 */分件/{seq:03} *.txt')
        b=load(p,h)
        assert b[1:]==a[lo:hi+1]
        for i,t,n in [(61,'浓烟','第四更末段，发现烟柱'),(63,'距离大概','第五更开头距离五位、速度四位'),(65,'交火的双方','转到舰桥评论，未重报数字')]:
            if lo<=i<=hi:add(i,f'{pid} 第{i-lo+1}行',t,n,f'https://lgqmonline.top/thread-3369-1-1.html#pid{pid}')
    k='2575'
    a=load(v/'cloud/029/2575/02 整理正文.txt','d891d76f61fc538e7fccd467d3a2adbbf60b87937ae67061f4e7d1e8147a93ca')
    name='data/wikitext/澳宋外传——顺天人在广州.txt'
    w=['']+subprocess.check_output(['git','-C',str(orig),'show',W+':'+name]).decode().splitlines()
    assert a[693][:3]+a[849][3:6]+a[693][6:]==a[849] and a[693][7:12]==a[849][7:12]=='16xx年'
    assert a[687]==a[845] and a[695]==a[851]
    assert a[837:840]==a[1025:1028] and a[699]!=a[839]
    assert '墙壁上的三证' in a[835] and '李丝雅' in a[1023] and '东家' in a[1029]
    for i,j,t,n in [(687,862,'员工','前店雇员三人均用某某'),(693,870,'16xx年','前店年份留位，姓名亦留位'),(699,878,'股权结构','前店两名股东'),(835,1040,'墙壁上的三证','潘家小店墙上展示'),(837,1045,'个体户登记证','第一次展示'),(839,1047,'股权结构','三名股东，下文再现'),(845,1057,'员工','仍列三组某某'),(849,1065,'16xx年','仅姓名异于693行'),(1025,1287,'个体户登记证','会上再次出示'),(1027,1289,'股权结构','与839行完全相同')]:
        assert w[j].replace("'''",'').strip()==a[i]
        add(i,'原库 '+str(j),t,n,'https://github.com/lzjluzijie/lgqm/blob/'+W+'/'+quote(name)+'#L'+str(j))
    return rows
if __name__=='__main__':
    rows=work(*map(Path,sys.argv[1:]))
    with Path(__file__).with_name('labels-170.csv').open(encoding='utf-8-sig',newline='') as f:
        assert list(csv.reader(f))==[list(map(str,r))for r in rows]
    print('三份选本，核验行数',len(rows)-1)
