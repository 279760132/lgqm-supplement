"""按两个题名命中检查历史项目分件及续校正文，复核时仅输出编号和长度。"""
from pathlib import Path
import csv,sys,re,unicodedata,hashlib
from difflib import SequenceMatcher
if not __debug__:raise SystemExit('请启用断言')
def norm(b):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',b.decode('utf-8-sig')).casefold())
def digest(b):return hashlib.sha256(b).hexdigest()
def main(v):
    for k,j,f in [('2834','2014-0075',next(v.glob('library/*总集/*/2014 */正文/0075 髡人铁甲舰.txt'))),('2530','S0901',v/'cloud/152/S0901/02 整理正文.txt')]:
        raw=(v/f'cloud/195/{k}/02 整理正文.txt').read_bytes()
        other=f.read_bytes()
        a,b=map(norm,(raw,other))
        m=SequenceMatcher(None,a,b,autojunk=False).find_longest_match().size
        yield [k,j,digest(raw),digest(other),len(a),len(b),m]
if __name__=='__main__':
    with Path(__file__).with_name('related-196.csv').open(encoding='utf-8-sig')as g:
        table=list(csv.reader(g))[1:]
    rows=list(main(Path(sys.argv[1])))
    assert [list(map(str,r))for r in rows]==table and [x[-1]for x in rows]==[3,7]
    print([(x[0],x[1],x[-1])for x in rows])
