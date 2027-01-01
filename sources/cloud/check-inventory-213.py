"""仅核对历史存本题录、版本指纹和旧页未完标识。"""
from pathlib import Path
from urllib.parse import unquote
import csv,sys,hashlib,subprocess,io
if not __debug__:raise SystemExit('请启用断言')
V,O=map(Path,sys.argv[1:3]);lib=V/'library/临高启明同人底稿总集'
idx={r['卷号']:r for r in csv.DictReader((lib/'底稿索引.csv').open(encoding='utf-8-sig'))}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
f=io.StringIO();w=csv.writer(f,lineterminator='\n');w.writerow('编号 作品 署名 旧页 完结栏行号 状态 总集SHA256 续校SHA256 总集非空白字符 范围'.split())
for k,i in [('2533',26),('2624',15)]:
 r=idx[k];url=r['来源'];rev,path=url.split('blob/')[1].split('/',1)
 assert rev=='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
 h=subprocess.check_output(['git','-C',O,'show',rev+':'+unquote(path).split('#')[0]]).decode().splitlines()[:i]
 assert '未完结'in h[-1] and any(r['作者']in line for line in h)
 assert sha(lib/r['文件'])==r['SHA256']
 s,=V.glob('library/*续校/*/'+k+' */02 *.txt')
 w.writerow([k,r['作品'],r['作者'],url,i,'未完结',r['SHA256'],sha(s),r['非空白字符'],'历史存本核对，未分章或校订'])
p=Path(__file__).with_name('inventory-213.csv')
b=f.getvalue().encode('utf-8-sig')
if __name__=='__assemble__':p.write_bytes(b)
assert p.read_bytes()==b
print('两份总集题录、未完标识和版本指纹核合')
