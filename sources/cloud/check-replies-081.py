"""按源仓库固定版本复验回复边界、版本和作者声明。"""
import csv,difflib,hashlib,io,re,subprocess,sys,unicodedata
from functools import lru_cache
from pathlib import Path
N='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
M='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
def check(test,label):
 if not test:raise ValueError(label)
def source(n,mirror):
 if mirror:return 'lgqm-sjk',M,'content/9025/'+str(n)+'.md'
 return 'beichao',N,'content/beichao/'+str(n)+'.md'
@lru_cache(None)
def lines(n,mirror=False):
 _,rev,name=source(n,mirror)
 return subprocess.check_output(['git','-C',sys.argv[2 if mirror else 1],'show',rev+':'+name]).decode().splitlines()
def seg(n,i,j,mirror=False):
 t=lines(n,mirror)
 check(1<=i<=j<=len(t),'定位越界')
 return '\n'.join(t[i-1:j])+'\n'
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def longest(a,b):return difflib.SequenceMatcher(None,norm(a),norm(b),autojunk=False).find_longest_match().size
def clean(v):
 font_residue=r'\$&size=14.6667px\$&'
 check(v.count(font_residue)==1 and v.endswith(font_residue+'……\n'),'字号残码位置')
 return v.replace(font_residue,'')
rows=[['编号','项目','所见及边界','固定出处','原行段SHA256','净文归一字符','净文归一SHA256']]
def add(n,i,j,label,note,mirror=False,text=None):
 repo,rev,path=source(n,mirror)
 link=f'https://github.com/lzjluzijie/{repo}/blob/{rev}/{path}#L{i}-L{j}'
 rows.append([key,label,note,link,sha(seg(n,i,j,mirror)),len(norm(text)) if text else '',sha(norm(text)) if text else ''])
key='S0837'
a=670553
x=seg(a,3574,3582)
y=seg(a,3080,3088,True)
check(norm(x)==norm(y) and len(norm(x))==464 and len(x.split())==5,'五段归一')
check('波尔布特 于 ' in seg(a,3552,3552) and '波尔布特 于 ' in seg(a,3062,3062,True),'署名')
check(lines(a)[3583]=='---------','场景末界')
add(a,3552,3558,'发文头','波尔布特发于2016年11月1日17时19分，20时04分编辑。引文不入叙事。')
add(a,3562,3568,'讨论','解释历史概念，非故事内容。')
add(a,3570,3572,'引入','作者说明以下是即兴构想，分隔线后才开始叙事。')
add(a,3574,3582,'正文范围','五个自然段，无独立原题。末段结束本场景，完篇属编辑判断。',text=x)
add(a,3080,3088,'同帖镜像','五段与北朝归一相同。',True,y)
add(a,3584,3600,'后帖','下一则同署回答卫所人口问题，无接续情节。')
add(668753,214,220,'别名','波尔布特自报super1854。')
add(556826,376,382,'转载范围','异帖仅表态支持同人进入临高启明Wiki，不作为GitHub全文许可。')
key='S0838'
a=775771
x=clean(seg(a,2330,2330))
y=clean(seg(a,2094,2094,True))
check(norm(x)==norm(y) and len(norm(x))==1172,'试写归一')
check(x.startswith('……') and x.endswith('……\n') and lines(a)[2331]=='---------','试写边界')
check('晚到的约瑟 于 ' in seg(a,2312,2312) and '晚到的约瑟 于 ' in seg(a,2080,2080,True),'署名')
check(longest(x,seg(733296,38,38))==8 and longest(x,seg(789936,44,138))==3,'前两部')
check('tid=733296' in seg(764200,12,12).split('手动阀门控制系统]')[1][:100],'索引链接')
add(a,2298,2308,'前帖','同署讨论工艺，非本段叙事。')
add(a,2312,2326,'发文头','晚到的约瑟发于2018年10月15日16时45分，17时02分编辑。引文和答复与叙事分开。')
add(a,2328,2328,'作者声明','明确为神灯计划将来拟写的未成熟设想，独立保留。')
add(a,2330,2330,'试写范围','首尾省略号均保留，归一前只移去末尾20字符字号残码，未改原字。',text=x)
add(a,2094,2094,'同帖镜像','字号残码与两端省略号同存，净文归一相同。',True,y)
add(a,2332,2342,'后帖','另署Wuqiong0628回应，非续文。')
add(733296,32,38,'第一部','原文有同名系统，和本段最长同文8字。')
add(764200,10,12,'他帖索引','同名系统链接指向第一部733296，并非这则试写。')
add(789936,40,44,'第二部出处','作者标明所摘为神灯计划第二部。')
add(789936,138,138,'摘文界限','第44至138行与本段最长同文3字。')
add(789936,296,308,'后续讨论','2019年1月16日仍向同一讨论者提及后续升级计划，系统为暂定目标，未确认本段已定稿。')
add(776808,352,362,'转载范围','作者在别帖向他人询问机械加工文字的并入许可，授权方向与内容均不同。')
out=io.StringIO()
csv.writer(out,lineterminator='\n').writerows(rows)
blob=out.getvalue().encode('utf-8-sig')
dest=Path(__file__).with_name('replies-081.csv')
check(dest.read_bytes()==blob,'公开证据表')
print('通过',len(rows)-1,'条',hashlib.sha256(blob).hexdigest())
