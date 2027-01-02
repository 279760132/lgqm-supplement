"""离线复原第400批公开、私存分件差集。参数为公库 私库，须有相应历史。"""
from pathlib import Path
import csv,hashlib,io,sys,subprocess,collections,re
PUB='9479f5ce42238b5962dd69211395494170a71d92'
PRIVATE='63fd36d1f8ef97c06335a0f0754764727eb956d8'
def sha(b):return hashlib.sha256(b).hexdigest()
def byid(data):
    entries=list(csv.DictReader(io.StringIO(data.decode('utf-8-sig'))))
    index={r['编号']:r for r in entries}
    assert len(index)==len(entries)
    return index
class Snapshot:
    def __init__(self,path,ref,prefix):
        self.ref=ref+':'+prefix
        self.path=path
        self.proc=subprocess.Popen(['git','-C',path,'cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    def get(self,file):
        msg=(self.ref+file+'\n').encode()
        self.proc.stdin.write(msg);self.proc.stdin.flush()
        row=self.proc.stdout.readline()
        if row.endswith(b' missing\n'):return None
        oid,kind,size=row.split()
        if kind==b'tree':raise ValueError(file)
        assert kind==b'blob'
        data=self.proc.stdout.read(int(size));assert self.proc.stdout.read(1)==b'\n'
        return data
    def close(self):
        self.proc.stdin.close();assert self.proc.wait()==0
def verify(public,private):
    p=Snapshot(public,PUB,'sources/cloud/');v=Snapshot(private,PRIVATE,'cloud/')
    try:
        index=byid(p.get('text/index.csv'));ready=byid(p.get('ready.csv'))
        cat={k:x for k,x in byid(p.get('catalog.csv')).items()if x['分类']=='A'}
        assert set(cat)==set(ready)==set(index)
        files=subprocess.check_output(['git','-C',private,'ls-tree','-rz','--name-only',PRIVATE,'--','cloud']).decode().split('\0')
        dirs={f.rsplit('/',1)[0]+'/' for f in files}
        stats=collections.defaultdict(lambda:[0,0,0]);results=[]
        for k,r in index.items():
            pub='text/'+k+'/'
            ms=p.get(pub+'manuscript.txt')
            h=sha(ms)
            assert h==r['选本SHA256']==cat[k]['存本SHA256']==ready[k]['存本SHA256']
            n=int(r['正文分件']);chars=int(r['非空白字符'])
            assert len(''.join(ms.decode().split()))==chars
            pieces=[p.get(pub+f'chapters/{x:03d}.txt')for x in range(1,n+1)]
            assert b''.join(pieces)==ms
            tag=re.search(rb'\.\./\.\./ready/(\d{3})\.md#',p.get(pub+'README.md'))[1].decode()
            priv=tag+'/'+('开工/'if tag=='013'else'')+k+'/'
            full=v.get(priv+'02 整理正文.txt') or v.get(priv+'整理正文.txt')
            if full:
                assert full==ms
                for j,b in enumerate(pieces,1):assert v.get(priv+f'分章/{j:03d}.txt')==b
                label='同批私存整理稿及分件逐字节一致'
            elif 'cloud/'+priv in dirs:label='同批留原件等，未另置整理稿'
            else:label='同批未置同号目录，按公库主稿及分章验收'
            tot=stats[label];tot[0]+=1;tot[1]+=n;tot[2]+=chars
            results.append([k,tag,label,h,sha(b''.join(hashlib.sha256(t).digest()for t in pieces))])
        assert len(index)==985 and sum(t[1]for t in stats.values())==3922 and sum(t[2]for t in stats.values())==8013094
        with Path(__file__).with_name('coverage-403.csv').open(encoding='utf-8-sig')as fh:
            proof=list(csv.DictReader(fh))
        assert len(proof)==len(stats)==3
        for row,(s,vv)in zip(proof,sorted(stats.items()),strict=True):
            sig=sha('\n'.join('|'.join(z)for z in sorted(results)if z[2]==s).encode())
            assert list(row.values())==[s,*map(str,vv),sig]
            print(s,*vv,sig)
        return stats,results
    finally:
        p.close();v.close()
if __name__=='__main__':
    if not __debug__:raise SystemExit('请启用断言')
    verify(Path(sys.argv[1]),Path(sys.argv[2]))
