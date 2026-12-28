"""NumPy inference for the PIC1 and SED1 distilled English voices."""
import argparse, wave
from pathlib import Path
import numpy as np
from base import nano_tiny as nt
from seeds import codebook

ROOT=Path(__file__).resolve().parent
IDS=np.array([1,2,3,4,8,10,11,12,13,15,17,18,19,20,21,22,23,24,25,26,27,28,29,31,32,33,34,35,38,39,41,44,50,51,54,59,60,61,62,64,66,74,88,92,96,100,102,108,109,119,120,121,122,126,128,141,144,161,162,163,164,165])
SHAPES=[(62,10),(34,18),(18,67)]
SCALE=np.array([.55,.22,4]+[3]*40+[2]*24)

def load(path):
    data=Path(path).read_bytes()
    if (data[:4],len(data)) not in [(b'PIC1',992),(b'SED1',687)]:
        raise ValueError('Bad voice header or length')
    steps=np.frombuffer(data,'<f2',3,4).astype(float)
    bias=np.frombuffer(data,'i1',67,10)/16
    raw=np.frombuffer(data,'u1',offset=77)
    if data.startswith(b'PIC1'):
        vals=np.unpackbits(raw)[:7314].reshape(-1,3)@[1,2,4]-3
    else:
        vals=codebook()[raw].flatten()[:2438]
    if not np.all(np.isfinite(steps)&(steps>0)):
        raise ValueError('Invalid scale')
    return [v.reshape(s)*a for v,s,a in zip(np.split(vals,[620,1232]),SHAPES,steps)]+[bias]

def silu(x):
    return x/(1+np.exp(-np.clip(x,-60,60)))

def predict(model,ids,durations=None):
    e,h,o,b=model
    if len(ids)<2 or not np.isin(ids,IDS).all():
        raise ValueError('Expected at least two supported Piper IDs')
    z=np.vstack([e,np.zeros(10)])[np.pad(np.searchsorted(IDS,ids),1,constant_values=62)]
    f=np.concatenate([z[:-2],z[1:-1],z[2:]],1)@h[:30]+h[-1]
    if durations is None:
        logd=(silu(f)@o[:,0]+b[0])*SCALE[0]+1.6
        durations=np.maximum(1,np.rint(np.exp(np.clip(logd,0,4))).astype(int))
    i=np.repeat(np.arange(len(ids)),durations)
    a=(np.arange(len(i))-(np.cumsum(durations)-durations)[i]+.5)/durations[i]
    p=np.column_stack([2*a-1,4*a*(1-a),np.log(durations[i])-1.6])
    y=(silu(f[i]+p@h[30:33])@o[:,1:]+b[1:])*SCALE[1:]
    return durations,y

def render(y):
    sp=nt.SynthParams(np.zeros(80),True,True,40,24,512)
    return nt.render_controls(sp,y)

def save(path,x):
    if not np.isfinite(x).all() or abs(x).max()==0:raise ValueError('Invalid audio')
    with wave.open(str(path),'wb') as out:
        out.setparams((1,2,24000,0,'NONE','NONE'))
        out.writeframes((x*(29000/abs(x).max())).astype('<i2').tobytes())

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--voice',default=ROOT/'pico.bin')
    parser.add_argument('--ids',default='1,20,59,24,120,165,3,35,120,62,122,24,17,10,2')
    parser.add_argument('-o',default='hello.wav')
    parser.add_argument('--text',help='English text via optional piper-tts >= 1.8')
    parser.add_argument('--ipa',help='Piper-style phonemes, e.g. həlˈoʊ wˈɜːld.')
    args=parser.parse_args()
    if args.text or args.ipa:
        from base.piper_front import PiperFront
        front=PiperFront(ROOT/'config.json')
        seqs=front.sentences(args.text) if args.text else [front.ids_for_phonemes(list(args.ipa))]
    else:
        seqs=[list(map(int,args.ids.split(',')))]
    model=load(args.voice)
    save(args.o,np.concatenate([render(predict(model,seq)[1]) for seq in seqs]))
