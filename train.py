"""Distill the sanoTTS QR voice into a quantized context MLP."""
import numpy as np, torch as t, json
from pathlib import Path
from base import nano_tiny as nt

w=nt.parse_blob(Path('teacher.bin').read_bytes())
ids=np.flatnonzero(w.emb.any(1))
assert len(ids)==62
cfg=json.load(open('config.json'))
def dataset(seed,n):
    rng=np.random.default_rng(seed)
    def draw(chars):
        return [cfg['phoneme_id_map'][c][0] for c in chars]
    consonants=draw('bdfhjklmn pstvwzðŋɡɹɾʃʒθ'.replace(' ',''))
    vowels=draw('iuæɐɑɔəɚɛɜɪʊʌᵻ')+[161,162,163,164,165]
    rows=[]
    for _ in range(n):
        seq=[1]
        for word in range(rng.integers(3,10)):
            if word:seq.append(3)
            for syll in range(rng.choice([1,1,1,2,2,3])):
                if rng.random()<.84:seq.append(rng.choice(consonants))
                if rng.random()<.52:seq.append(rng.choice([120,120,121]))
                seq.append(rng.choice(vowels+[59,74]))
                if rng.random()<.27:seq.append(122)
                if rng.random()<.69:seq.append(rng.choice(consonants))
                if rng.random()<.07:seq.append(rng.choice(ids[2:]))
        seq.extend([rng.choice([10,10,10,13,4]),2])
        x,d=nt.durations(w,seq)
        y=nt.controls(w,x,d)
        i=np.repeat(np.arange(len(seq)),d)
        tri=np.lib.stride_tricks.sliding_window_view(np.pad(np.searchsorted(ids,seq),1,constant_values=62),3)
        a=(np.arange(len(i))-(np.cumsum(d)-d)[i]+.5)/d[i]
        rows.append(np.column_stack([tri[i],a*2-1,4*a*(1-a),np.log(d[i])-1.6,np.clip(y,-16,10)]))
    z=t.tensor(np.concatenate(rows),dtype=t.float32)
    return z[:,:3].long(),z[:,3:6],z[:,5:]

t.set_num_threads(1)
t.manual_seed(7)
X,P,Y=dataset(42,650)
V=dataset(43,40)
scale=t.tensor([.55,.22,4]+[3]*40+[2]*24)
bias=(Y.mean(0)/scale*16).round().clamp(-127,127)/16
params=[t.nn.Parameter(t.randn(*s)*r) for s,r in [((62,10),.5),((34,18),.21),((18,67),.15)]]
opt=t.optim.Adam(params,lr=.014)
def forward(x,p,y,q):
    weights=[]; codes=[]; steps=[]
    for v in params:
        step=(v.detach().square().mean().sqrt()*.68).half().float()
        if i==3500: frozen.append(step)
        if i>=3500: step=frozen[len(weights)]
        code=(v.detach()/step).round().clamp(-3,3)
        if seeded:
            step=(step/.68).half().float()
            blocks=t.nn.functional.pad(v.detach().flatten()/step,(0,-v.numel()%4)).view(-1,4)
            pick=(book.square().sum(1)-2*blocks@book.T).argmin(1)
            code=book[pick].flatten()[:v.numel()].reshape_as(v)
        weights.append(v+q*(code*step-v).detach())
        codes.append(pick.numpy() if seeded else code.numpy().astype(int).ravel()+3)
        steps.append(step.item())
    e,h,o=weights
    f=t.cat([t.cat([e,t.zeros(1,10)])[x].flatten(1),p,t.ones(len(p),1)],1)
    dur=t.nn.functional.silu(f[:,:30]@h[:30]+h[-1])@o[:,0]
    pred=t.cat([dur[:,None],t.nn.functional.silu(f@h)@o[:,1:]],1)+bias
    err=pred-y/scale
    loss=(err[:,0]**2*4+err[:,1]**2+err[:,2]**2+err[:,3:43].square().mean(1)*5+err[:,43:].square().mean(1)*3).mean()
    return loss,steps,codes

import sys
seeded='--seeded' in sys.argv
from seeds import codebook
book=t.tensor(codebook(),dtype=t.float32)
best=1e9
frozen=[]
for i in range(13001 if __name__=='__main__' else 0):
    q=min(1,max(0,(i-3500)/5500))
    if i in (3500,6200,7800,8800,9500,10200,11000,11800,12400):opt.param_groups[0]['lr']*=.53
    j=t.randint(len(Y),(384,))
    loss,_,_=forward(X[j],P[j],Y[j],q)
    opt.zero_grad();loss.backward();opt.step()
    if i%100==0:
        with t.no_grad():
            val,steps,codes=forward(*V,1)
            if val.item()<best:
                best=val.item()
                bits=(np.concatenate(codes)[:,None]>>np.arange(3))&1
                Path('seed.bin' if seeded else 'pico.bin').write_bytes((b'SED1' if seeded else b'PIC1')+np.asarray(steps,'<f2').tobytes()+(bias.numpy()*16).astype('i1').tobytes()+(np.concatenate(codes).astype('u1').tobytes() if seeded else np.packbits(bits).tobytes()))
        print(i,loss.item(),best,flush=True)
