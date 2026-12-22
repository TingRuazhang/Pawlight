from pathlib import Path
import numpy as np,json
P=Path(__file__).resolve().parents[1]
G=P/'assets/geometry'
def readbase():
    vert=[];face=[];g=None
    for line in (G/'base.obj').read_text(encoding='utf8').splitlines():
        if line.startswith('v '):vert.append([float(t) for t in line.split()[1:]])
        if line.startswith('g '):g=line[2:].strip()
        if line.startswith('f ') and g=='body':face.append([int(t.split('/')[0])-1 for t in line.split()[1:]])
    return np.array(vert),np.asarray(face)
def body(sex=''):
    pts,faces=readbase()
    for path in (G.glob('asian-'+sex+'-young*.target') if sex else []):
        delta=np.loadtxt(path)
        pts[delta[:,0].astype(int)]+=delta[:,1:4]
    # Convert the coordinate system, face the horizon along +Y.
    pts=pts[:,[0,2,1]]*np.array([-.1,.1,.1])
    pts[:,2]-=pts[:faces.max()+1,2].min()
    rig=json.loads((G/'default.mhskel').read_text(encoding='utf8'))
    anchors={k:pts[v].mean(axis=0) for k,v in rig['joints'].items()}
    bones={k:np.stack([anchors[b['head']],anchors[b['tail']]]) for k,b in rig['bones'].items()}
    weights=json.loads((G/'default_weights.mhw').read_text(encoding='utf8'))['weights']
    return pts[:faces.max()+1],faces,bones,weights
if __name__=='__main__':
    for sex in ['male','female']:
        pts,faces,bones,weights=body(sex)
        print(sex,pts.shape,faces.shape,'top',np.round(pts.max(axis=0),4))
        for k,b in bones.items():
            if k in ['head','neck01','neck03','upperarm01.R','lowerarm01.R','wrist.R','jaw','eye.R'] or k.endswith('-1.R') and k.startswith('finger'):
                print(k,' '.join('%.3f'%t for t in b.flatten()))
        h=pts[:,2].max()
        for z in np.arange(h-.25,h,.025):
            vs=pts[np.abs(pts[:,2]-z)<.0125]
            print('%.3f'%z,'x: %.3f~%.3f  y: %.3f~%.3f'%(vs[:,0].min(),vs[:,0].max(),vs[:,1].min(),vs[:,1].max()))
        print(weights['wrist.R'][:3])
