"""Discrete coordinate descent on the output layer and biases, keeping packed size fixed."""
from pico import *
from train import X,P,Y
from seeds import codebook

def refine(name):
    path=Path(name)
    e,h,o,b=load(path)
    buf=bytearray(path.read_bytes())
    seeded=buf[:4]==b'SED1'
    step=float(np.frombuffer(buf,'<f2',3,4)[2])
    raw=np.frombuffer(buf,'u1',offset=77)
    x=X.numpy()
    f=np.vstack([e,np.zeros(10)])[x].reshape(len(x),30)@h[:30]+h[-1]
    a=silu(f+P.numpy()@h[30:33])
    d=silu(f)
    target=Y.numpy()/SCALE
    n=len(x)
    a=np.column_stack([a,np.ones(n)])
    d=np.column_stack([d,np.ones(n)])
    g=a.T@a
    gd=d.T@d
    u=a.T@target
    u[:,0]=d.T@target[:,0]
    v=np.vstack([o,b])
    importance=np.array([4,1,1]+[5/40]*40+[3/24]*24)
    def loss():
        res=a@v-target
        res[:,0]=d@v[:,0]-target[:,0]
        return res.var(0)@importance+res.mean(0)**2@importance
    print(name,loss())
    stride=4 if seeded else 1
    book=codebook() if seeded else np.arange(-3,4)[:,None]
    for _ in range(12):
        for i in range(0,o.size,stride):
            row,col=np.divmod(np.arange(i,min(i+stride,o.size)),67)
            grad=(g@v-u)[row,col]
            diag=g[row,row].copy()
            mask=col==0
            grad[mask]=(gd@v[:,0]-u[:,0])[row[mask]]
            diag[mask]=gd[row[mask],row[mask]]
            diff=book[:,:len(row)]*step-v[row,col]
            pick=np.argmin((2*grad*diff+diag*diff**2)@importance[col])
            v[row,col]=book[pick,:len(row)]*step
            if seeded:raw[(1232+i)//4]=pick
        v[-1]=np.clip(np.round((u[-1]-g[-1,:18]@v[:18])/n*16),-127,127)/16
        v[-1,0]=np.clip(round((u[-1,0]-gd[-1,:18]@v[:18,0])/n*16),-127,127)/16
    print('after',loss())
    buf[10:77]=(v[-1]*16).astype('i1').tobytes()
    if not seeded:
        bits=np.unpackbits(raw)
        bits[1232*3:2438*3]=(((np.rint(v[:18]/step).astype(int).flatten()+3)[:,None]>>np.arange(3))&1).flatten()
        raw[:]=np.packbits(bits)
    path.write_bytes(buf)
    assert np.allclose(load(path)[2],v[:18])

for name in ['pico.bin','seed.bin']:refine(name)
