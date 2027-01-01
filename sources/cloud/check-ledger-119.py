"""在补遗库运行。以提交中的项目制作字段和当时的选本指纹复验快照。"""
import csv,io,subprocess,re
from pathlib import Path
from collections import Counter
base=Path(__file__).resolve().parent
rev='5c447d983e752486f98f40b6ef54517e1a065285'
def load(path):
    s=subprocess.check_output(['git','-C',base,'show',rev+':'+path])
    return {r['编号']:r for r in csv.DictReader(io.StringIO(s.decode('utf-8-sig')))}
def snapshot():
    prod=load('production/list.csv')
    ready=load('sources/cloud/ready.csv')
    for k,r in ready.items():
        p=prod[k]
        assert p['可开始制作']=='是' and p['版本指纹'] and r['存本SHA256'].startswith(p['版本指纹'])
        state=p['已生成音频']
        if state not in ('是','部分'):continue
        scope=p['制作范围'].split('，视频')[0]
        if state=='是':
            assert re.match(r'音频 ([1-9]\d*)/\1 集',scope)
            hint='项目所列音频已齐，不重复录制'
        else:
            assert '缺P' in scope
            hint='仅补所列缺集，已录部分保留'
        yield dict(编号=k,作品=p['作品'],选本SHA256=r['存本SHA256'],项目音频=state,范围快照=scope,核对日=p['制作核查日'],安排=hint)
if __name__=='__main__':
    data=list(snapshot())
    assert data==list(csv.DictReader((base/'ledger-119.csv').open(encoding='utf-8-sig')))
    assert Counter(r['项目音频']for r in data)=={'是':249,'部分':7}
    print('按原号和指纹匹配256项，249项音频已齐，7项只补缺集')
