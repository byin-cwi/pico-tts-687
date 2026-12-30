// Node 22+. Static data transformation only.
const fs=require('node:fs'),z=require('node:zlib'),assert=require('node:assert/strict'),path=require('node:path')
const [file,out,flag]=process.argv.slice(2)
if(!file||!out||flag&&flag!='--repack')throw Error('node compress.cjs input.html NEW_DIR [--repack]')
const input=fs.readFileSync(file),html=input.toString()
assert(input.equals(Buffer.from(html)),'Expected UTF-8 HTML')
const br=s=>z.brotliCompressSync(s,{params:{[z.constants.BROTLI_PARAM_QUALITY]:11}})
const gzip=s=>z.gzipSync(s,{level:9})
const sizes=s=>({raw:Buffer.byteLength(s),brotli:br(s).length,gzip:gzip(s).length})
const report={before:sizes(html),chosen:'original',tested:[],verified:false}
let best=html,limit=report.before.brotli
function once(s,key,val){
 assert(s.split(key).length===2,'Unsupported or ambiguous source marker '+key.slice(0,40))
 return s.replace(key,()=>val)
}
function inspect(page){
 const match=page.match(/let _D="([A-Za-z0-9+/]+)",PH="[^"]+",NS=63,H=40,_E="([^"]+)"/)
 assert(match&&match[2].split('_').length===116,'Incompatible spelling data')
 const inc=page.match(/n==Y.length\?(\d+):n==15\?(\d+):(\d+)/)
 const params=page.match(/\(q>>6\)\*([.\d]+)\)\)\*([.\d]+)\//)
 assert(inc&&params&&page.includes('f<=10?20:20+f')&&page.includes('D(f)-72'),'Unsupported codec')
 let stream=Buffer.from(match[1],'base64'),p=0,c=0,r=2**48
 assert(stream.length>8000&&stream.length<16000)
 function next(){assert(p<stream.length+6);c=c*256+(stream[p++]||0)}
 for(let i=0;i<6;i++)next()
 function read(a,l=0){
 let total=0,i=l
 for(let j=l;j<a.length;j++)total+=a[j]
 r=Math.floor(r/total);assert(r>0)
 while(i<a.length&&c>=a[i]*r)c-=a[i++]*r
 assert(i<a.length)
 r*=a[i]
 while(r<2**40){r*=256;next()}
 return i
 }
 let events=[],tables=new Map
 function g(key,n,l=0){
 let a=tables.get(key)||Array(n).fill(1);tables.set(key,a)
 let i=read(a,l)
 events.push([key,n,l,i]);assert(events.length<30000)
 a[i]+=Number(inc[n===116?1:n===15?2:3]);return i
 }
 function tree(letter,d=0){
 assert(d<40)
 g('s'+letter,116)
 let f=g(Math.min(d,3),15),n=f<11?28:f<14?4:43,q=0
 while(f&&(q=g(f<=10?20:20+f,n+1,q))<n){tree(letter,d+1);q++}
 }
 for(let i=1;i<=27;i++)tree(i)
 let block=[200,40,40,1600,40,1600,40],u=Array(256).fill(1)
 let weights=[504,320,40,...block,...block,40,1,120,40,...block,...block,...block,2640,66].map(n=>{
 let scale=read(u),m=read(u)-128,q=read(u)
 let a=Array.from({length:143},(_,i)=>Math.floor(1e6*Math.exp(-(Math.abs(i-72-m)**(1+(q>>6)*Number(params[1])))*Number(params[2])/(1+(q&63))))+1)
 return [scale,Array.from({length:n},()=>read(a)-72)]
 })
 assert(p>=stream.length)
 return {events,weights}
}
function encode(ops){
 let a=0n,r=2**48,bytes=6
 for(let [v,f,t] of ops){
 let q=Math.floor(r/t)
 assert(q>0&&f>0&&v+f<=t)
 a+=BigInt(v*q);r=q*f
 while(r<2**40){r*=256;a*=256n;bytes++}
 }
 let b=a+BigInt(r)-1n
 while(bytes>1&&b/256n*256n>=a){b/=256n;a=(a+255n)/256n;bytes--}
 return Buffer.from(b.toString(16).padStart(bytes*2,'0'),'hex').toString('base64').replace(/=+$/,'')
}
function trees(events,inc){
 let tables=new Map,ops=[]
 for(let [key,n,l,i] of events){
 let a=tables.get(key)||Array(n).fill(1);tables.set(key,a)
 assert.equal(a.length,n)
 let v=0,t=0
 for(let j=l;j<n;j++){t+=a[j];if(j<i)v+=a[j]}
 ops.push([v,a[i],t]);a[i]+=inc[n===15?1:n===116?0:2]
 }
 return ops
}
function voice(weights,scale,step){
 let ops=[]
 for(let [c,a] of weights){
 let avg=Math.round(a.reduce((s,x)=>s+x,0)/a.length)
 let hist=new Map
 for(let x of a)hist.set(x,(hist.get(x)||0)+1)
 let bestCost=Infinity,winner
 for(let m of new Set([0,avg,avg-1,avg+1]))for(let q=0;q<256;q++){
 let f=[],sum=0
 for(let i=0;i<143;i++){
 let h=Math.floor(1e6*Math.exp(-(Math.abs(i-72-m)**(1+(q>>6)*step))*scale/(1+(q&63))))+1
 f.push(h);sum+=h
 }
 let cost=0
 for(let [x,k] of hist)cost+=k*Math.log2(sum/f[x+72])
 if(cost<bestCost){bestCost=cost;winner={m,q,f,sum}}
 }
 let {m,q,f,sum}=winner
 for(let x of [c,m+128,q])ops.push([x,1,256])
 let prefix=[0];for(let x of f)prefix.push(prefix.at(-1)+x)
 for(let x of a)ops.push([prefix[x+72],f[x+72],sum])
 }
 return ops
}
if(flag){
 const ref=inspect(html),payload=html.match(/let _D="([A-Za-z0-9+/]+)"/)[1]

 let candidates=[]
 for(let [scale,step] of [[2,.25],[3,.25],[2,.2],[4,.3]]){
 let v=voice(ref.weights,scale,step)
 for(let inc of [[36,3,1],[32,4,1],[40,3,1]]){
 let data=encode(trees(ref.events,inc).concat(v))
 let s=once(html,payload,data)
 s=once(s,'36:n==15?3:1',inc[0]+':n==15?'+inc[1]+':'+inc[2])
 s=once(s,'(q>>6)*.25))*2/','(q>>6)*'+step+'))*'+scale+'/')
 let bytes=br(s).length,label=[scale,step,...inc].join('/')
 report.tested.push({label,bytes})
 candidates.push({s,bytes,label})
 }
 }
 for(let {s,bytes,label} of candidates.sort((a,b)=>a.bytes-b.bytes)){
 if(bytes>=limit||Buffer.byteLength(s)>input.length)continue
 let other=inspect(s)
 assert.deepEqual(other,ref)
 best=s;limit=bytes;report.chosen=label;break
 }
 assert.deepEqual(inspect(best),ref)
 report.verified=true;report.spellingSymbols=ref.events.length
 report.voiceParameters=ref.weights.reduce((n,[,a])=>n+a.length,0)
}
let data=Buffer.from(best),b=br(data),g=gzip(data)
assert(z.brotliDecompressSync(b).equals(data)&&z.gunzipSync(g).equals(data))
report.after=sizes(best)
fs.mkdirSync(out)
for(let [n,v] of Object.entries({'index.html':data,'index.html.br':b,'index.html.gz':g,'report.json':JSON.stringify(report,null,2)}))fs.writeFileSync(path.join(out,n),v,{flag:'wx'})
console.log(JSON.stringify(report))
