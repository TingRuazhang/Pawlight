from pathlib import Path
import subprocess as sp,sys,os,shutil,time
P=Path(__file__).resolve().parents[1]
os.chdir(P)
# 通过环境变量 BLENDER_BIN 或系统 PATH 自动解析 Blender 可执行路径
b=os.environ.get('BLENDER_BIN') or shutil.which('blender') or 'blender'
def run(job,script,params):
    path=P/'render'/(job+'.log')
    with path.open('a',encoding='utf8') as out:
        print(time.strftime('%F %T'),script,params,file=out,flush=True)
        a=[b,'-b','--factory-startup','--disable-autoexec','--python-exit-code','1','-P','src/'+script+'.py','--',*params.split()]
        result=sp.run(a,stdout=out,stderr=sp.STDOUT,creationflags=sp.CREATE_NO_WINDOW)
        print(time.strftime('%F %T'),'Exit',result.returncode,file=out,flush=True)
        if result.returncode:raise SystemExit(result.returncode)
if __name__=='__main__':
    a=sys.argv[1:]
    if a[0]=='outside':
        run('01','wide','outside 0:124 1920 26 raw shots resume')
        run('01','wide','bell 124:180 1920 29 raw shots resume')
    else:
        for i in range(0,len(a),3):
            run(a[i],a[i+1],a[i+2])
