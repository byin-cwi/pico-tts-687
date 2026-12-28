"""Generate an A/B/C listening test and a small control prediction smoke test."""
from pico import *
from base.piper_front import PiperFront
front=PiperFront(ROOT/'config.json')
phrases=['həlˈoʊ wˈɜːld.', 'ðɪs ɪz ɐ tˈaɪni vˈɔɪs.', 'ɡˈʊd mˈɔːɹnɪŋ.', 'wˈʌn tˈuː θɹˈiː.', 'kæn juː hˈɪɹ miː?']
seqs=[front.ids_for_phonemes(list(p)) for p in phrases]
teacher=nt.parse_blob((ROOT/'teacher.bin').read_bytes())
parts=[]
for name in ['teacher.bin','pico.bin','seed.bin']:
    errors=[];controls=[];clips=[]
    for seq in seqs:
        x,d=nt.durations(teacher,seq)
        y=nt.controls(teacher,x,d)
        if name=='teacher.bin':
            clip=nt.render_controls(teacher.synth,y)
        else:
            model=load(ROOT/name)
            dur,pred=predict(model,seq)
            errors.extend(abs(d-dur))
            controls.extend(abs(y-predict(model,seq,d)[1]))
            clip=render(pred)
        assert np.isfinite(clip).all() and np.max(abs(clip))>1.e-6
        clips.append(clip/np.max(abs(clip)))
    if errors:
        print(name,len(errors),'tokens, duration MAE (frames)',round(np.mean(errors),3),
              'aligned harmonic log amplitude MAE',round(np.mean(np.array(controls)[:,2:42]),3))
    parts.extend([clips[0],np.zeros(7200),clips[1],np.zeros(18000)])
save('comparison.wav',np.concatenate(parts[:-1]))
