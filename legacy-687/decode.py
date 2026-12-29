from PIL import Image
import numpy as np,qr,hashlib
a=np.asarray(Image.open('qr.png'))[36::8,36::8,0][:177,:177]<128
m=np.ones_like(a)
m[:9,:9]=m[:9,-8:]=m[-8:,:9]=m[:6,-11:]=m[-11:,:6]=0
m[6]=m[:,6]=0
for i in [6,30,58,86,114,142,170]:
 for j in [6,30,58,86,114,142,170]:
  if (i,j) not in [(6,6),(6,170),(170,6)]:m[i-2:i+3,j-2:j+3]=0
alpha="0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ $%*+-./:"
for k in range(8):
 bits=[]
 for t,j in enumerate(range(176,0,-2)):
  if j<=6:j-=1
  for i in range(177)[::1 if t%2 else -1]:
   for x in (j,j-1):
    if m[i,x]:bits.append(a[i,x]^([(i+x)%2,i%2,x%3,(i+x)%3,(i//2+x//3)%2,i*x%2+i*x%3,(i*x%2+i*x%3)%2,((i+x)%2+i*x%3)%2][k]==0))
 b=np.packbits(bits).tobytes()
 s=''.join(f'{v:08b}' for j in range(25) for v in b[j:2950:25]+(b[2950+j-19:2951+j-19] if j>=19 else b''))
 if s[:4]!='0010':continue
 n=int(s[4:17],2)
 if n!=20:continue
 s=s[155:];n=int(s[4:17],2)
 url=''
 for l in range(17,17+11*(n//2),11):
  p,q=divmod(int(s[l:l+11],2),45)
  url+=alpha[p]+alpha[q]
 if n%2:url+=alpha[int(s[17+11*(n//2):23+11*(n//2)],2)]
 raw=qr.base43_decode(url)
 blob,info=qr.unpack_snq1_to_snt1(raw)
 print(info)
 assert hashlib.sha256(blob).hexdigest()=='cb102ca85ebd695099e3c3780ee01c9bc79cf53c838fd51308c1d984c394419c'
 open('teacher.bin','wb').write(blob)
 break
else:
 raise ValueError("Expected the original sanoTTS QR image")
