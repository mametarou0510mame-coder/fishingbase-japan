# GLB(Fish Kit) → C++ が読む素の形式（.mesh：頂点数・三角形数・pos3 nrm3 uv2・index）と .ppm テクスチャ
import json,struct,sys,subprocess,os
src,dst=sys.argv[1],sys.argv[2]
b=open(src,'rb').read(); l=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+l])
binoff=20+l+8; B=b[binoff:]
def acc(i):
    a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; off=v.get('byteOffset',0)+a.get('byteOffset',0)
    n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]; ct=a['componentType']
    fmt={5126:'f',5125:'I',5123:'H'}[ct]; sz=struct.calcsize(fmt); st=v.get('byteStride',sz*n)
    return [struct.unpack_from('<'+fmt*n,B,off+k*st) for k in range(a['count'])]
pr=j['meshes'][0]['primitives'][0]; at=pr['attributes']
P,N,U=acc(at['POSITION']),acc(at['NORMAL']),acc(at['TEXCOORD_0']); I=[x[0] for x in acc(pr['indices'])]
with open(dst+'.mesh','wb') as f:
    f.write(struct.pack('<II',len(P),len(I)//3))
    for p,n,u in zip(P,N,U): f.write(struct.pack('<8f',*p,*n,*u))
    f.write(struct.pack('<%dI'%len(I),*I))
im=j['images'][0]; v=j['bufferViews'][im['bufferView']]; o=v.get('byteOffset',0)
open(dst+'.webp','wb').write(B[o:o+v['byteLength']])
subprocess.run(['ffmpeg','-v','error','-y','-i',dst+'.webp',dst+'.ppm'],check=True); os.remove(dst+'.webp')
xs=[p[0] for p in P];ys=[p[1] for p in P];zs=[p[2] for p in P]
print(os.path.basename(dst),len(P),len(I)//3,'x',min(xs),max(xs),'y',min(ys),max(ys),'z',min(zs),max(zs))
