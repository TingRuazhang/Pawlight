"""Acquire core CC0 digital geometry for the rear-facing winter portraits."""
from pathlib import Path
import subprocess as sp, json, concurrent.futures
P=Path(__file__).resolve().parents[1]/'assets/geometry'
P.mkdir(exist_ok=True,parents=True)
base='https://api.github.com/repos/makehumancommunity/makehuman/contents/'
files=['LICENSE.ASSETS.md','makehuman/data/3dobjs/base.obj','makehuman/data/rigs/default.mhskel','makehuman/data/rigs/default_weights.mhw']
files+=['makehuman/data/targets/macrodetails/'+mask.format(sex)+'.target' for sex in ('male','female') for mask in ('asian-{}-young','universal-{}-young-averagemuscle-averageweight')]
def get(path):
    f=P/path.split('/')[-1]
    if f.exists() and f.stat().st_size>100:return
    try:
        data=sp.check_output(['curl.exe','--max-time','160','--retry','2','-fsSL','-H','Accept: application/vnd.github.raw+json',base+path+'?ref=master'])
        if len(data)>100:
            f.write_bytes(data);print(f.name,len(data),data[:47],flush=True)
    except Exception as e: print(path,e,flush=True)
if __name__=='__main__':
    with concurrent.futures.ThreadPoolExecutor(4) as ex:list(ex.map(get,files))

