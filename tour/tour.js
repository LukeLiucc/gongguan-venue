{
// 立體導覽引擎。各樓層的內容在 f4.js、f3.js、f2.js、pool.js，載入順序就是樓層順序。
const KEYS=Object.keys(FLOORS),Z=[];
for(const k of KEYS)for(const i of FLOORS[k].items)Z.push({...i,fl:k});
const EMB=window.parent!==window;if(EMB)document.documentElement.classList.add('emb');
let fl=KEYS.includes(location.hash.slice(1))?location.hash.slice(1):'4f',PUB=[];
const $=i=>document.getElementById(i),still=matchMedia('(prefers-reduced-motion:reduce)').matches;
let cur=-1,go=()=>{},reset=()=>{};
$('floors').innerHTML=KEYS.map(k=>`<button data-fl="${k}">${FLOORS[k].tab}</button>`).join('');
let show=()=>{};
function setFloor(k,quiet){
 fl=k;const f=FLOORS[k];PUB=f.pub;$('h').textContent=f.name;
 const mine=Z.map((z,i)=>z.fl===k?`<button data-i="${i}">${z.n}</button>`:'').join('');
 $('nav').innerHTML=mine;$('nav').scrollLeft=0;
 $('pins').innerHTML=mine+PUB.map(p=>`<span>${p[0]}</span>`).join('');
 document.querySelectorAll('[data-fl]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.fl===k));
 if(!quiet)history.replaceState(null,'','#'+k);
 if(EMB)parent.postMessage({type:'floor',floor:k},'*');
 show(k);
}
function open(i){
 cur=(i+Z.length)%Z.length;const z=Z[cur];if(z.fl!==fl)setFloor(z.fl);
 $('card').classList.toggle('np',!!z.np);$('im').hidden=!!z.np;if(!z.np){$('im').src=z.id+'.jpg?v=3';$('im').alt=z.n+'實景照片'}$('nm').textContent=z.n;$('en').textContent=z.e;$('tx').textContent=z.t;$('wh').textContent='位置：'+z.w;
 $('card').hidden=false;$('card').scrollTop=0;$('all').hidden=false;document.body.classList.add('open');mark();go(z);
 const q=$('qt');if(q){q.hidden=z.fl!=='4f';q.onclick=()=>parent.postMessage({type:'quote',id:z.id,name:z.n,floor:z.fl},'*')}
 const ln=$('site');if(ln)ln.hidden=EMB&&z.fl==='4f';
}
function close(){cur=-1;$('card').hidden=true;$('all').hidden=true;document.body.classList.remove('open');mark();reset()}
function mark(){document.querySelectorAll('[data-i]').forEach(b=>b.classList.toggle('on',+b.dataset.i===cur));
 const b=$('nav').querySelector('.on');if(b)$('nav').scrollTo({left:b.offsetLeft-($('nav').clientWidth-b.offsetWidth)/2,behavior:still?'auto':'smooth'})}
document.addEventListener('click',e=>{const b=e.target.closest('[data-i]'),q=e.target.closest('[data-fl]');if(b)open(+b.dataset.i);if(q){if(cur>=0)close();setFloor(q.dataset.fl)}});
addEventListener('hashchange',()=>{const k=location.hash.slice(1);if(KEYS.includes(k)&&k!==fl){if(cur>=0)close();setFloor(k,1)}});
$('x').onclick=$('all').onclick=close;$('pv').onclick=()=>open(cur-1);$('nx').onclick=()=>open(cur+1);
addEventListener('keydown',e=>{if(e.key==='Escape')close();if(cur>=0&&e.key==='ArrowRight')open(cur+1);if(cur>=0&&e.key==='ArrowLeft')open(cur-1)});

const TOP=()=>$('floors').getBoundingClientRect().bottom+30;
const VH=()=>Math.max(200,innerHeight-$('nav').offsetHeight);
function start(){
const T=THREE,R=new T.WebGLRenderer({antialias:false,alpha:true});
const el=R.domElement;$('stage').appendChild(el);
R.shadowMap.enabled=true;R.shadowMap.type=T.PCFShadowMap;
const S=new T.Scene(),C=new T.PerspectiveCamera(32,1,.5,500);
S.add(new T.HemisphereLight(0xffffff,0x6a76a0,.6));
const sun=new T.DirectionalLight(0xfff3e4,.42);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);sun.shadow.bias=-.0015;S.add(sun,sun.target);

// ---- 畫布貼圖（低解析度，像素風）
function tex(w,h,fn){const c=document.createElement('canvas');c.width=w;c.height=h;fn(c.getContext('2d'),w,h);const t=new T.CanvasTexture(c);t.magFilter=T.NearestFilter;t.minFilter=T.LinearFilter;t.generateMipmaps=false;return t}
const F=(g,c,...r)=>{g.fillStyle=c;g.fillRect(...r)},P=(g,c,a)=>{g.fillStyle=c;g.beginPath();a.forEach((p,i)=>i?g.lineTo(...p):g.moveTo(...p));g.fill()};
const pic={
 road:tex(64,36,(g,w,h)=>{F(g,'#9fd8ff',0,0,w,h);F(g,'#55a45a',0,16,w,20);P(g,'#474d5c',[[28,16],[36,16],[60,36],[4,36]]);for(const[y,s]of[[18,1],[23,2],[30,3]])F(g,'#fff',32-s/2,y,s,s+1);F(g,'#e33',28,24,8,5);F(g,'#1b2c55',30,20,4,5)}),
 track:tex(160,48,(g,w,h)=>{F(g,'#7cc4ff',0,0,w,h);F(g,'#fff',0,13,w,4);F(g,'#f58220',0,17,w,4);F(g,'#3b414f',0,21,w,27);for(let i=0;i<w;i+=16)F(g,'#fff',i,33,9,1);for(const[x,y,c]of[[24,25,'#e5262b'],[74,37,'#0a84d6'],[118,27,'#8dc63f']]){F(g,'#111',x-1,y+4,5,4);F(g,'#111',x+16,y+4,5,4);F(g,c,x,y+2,21,4);F(g,c,x+7,y,7,3)}}),
 arena:tex(110,48,(g,w,h)=>{F(g,'#2a1060',0,0,w,h);for(let i=0;i<9;i++)F(g,i%2?'#d233c8':'#5a2bd1',i*13,8+i%3*4,8,26);F(g,'#160833',0,38,w,10);F(g,'#ff4d6d',6,3,40,3);F(g,'#35d0ff',64,3,40,3);F(g,'#fff',30,22,8,16);F(g,'#ffd23f',72,22,8,16)}),
 snow:tex(24,42,(g,w,h)=>{F(g,'#5fb2ff',0,0,w,h);P(g,'#fff',[[0,17],[9,10],[24,20],[24,42],[0,42]]);P(g,'#cfe2ff',[[9,20],[14,20],[20,42],[4,42]]);F(g,'#e33',11,26,3,5);F(g,'#1d7a4c',3,16,3,6);F(g,'#1d7a4c',19,17,3,6)}),
 river:tex(64,36,(g,w,h)=>{F(g,'#bfe6ff',0,0,w,12);F(g,'#3f8f4b',0,10,w,6);F(g,'#2f86d6',0,16,w,20);for(let i=0;i<8;i++)F(g,'#8cc8ff',i*9%60,19+i*2,7,1);P(g,'#fff',[[30,20],[34,20],[35,34],[29,34]]);F(g,'#e8b04a',20,26,24,1)}),
 dance:tex(64,36,(g,w,h)=>{F(g,'#6a2bd8',0,0,w,h);F(g,'#28b5ff',32,0,32,h);for(const[x,c]of[[17,'#ffd23f'],[47,'#ff4fa0']]){F(g,'#ffe0c2',x-2,6,5,5);F(g,c,x-3,11,7,9);F(g,c,x-8,10,5,2);F(g,c,x+4,8,5,2);F(g,'#fff',x-4,20,3,9);F(g,'#fff',x+2,20,3,9)}}),
 ball:tex(76,48,(g,w,h)=>{F(g,'#8fd0ff',0,0,w,h);F(g,'#2f55b8',0,12,w,10);F(g,'#fff',0,11,w,1);F(g,'#4aa84a',0,22,w,10);P(g,'#d98540',[[0,48],[0,38],[38,28],[76,38],[76,48]]);F(g,'#fff',35,41,6,3);F(g,'#fff',37,25,3,6)}),
 court:tex(60,38,(g,w,h)=>{F(g,'#1c9a55',0,0,w,h);F(g,'#7be08f',0,3,w,2);P(g,'#2b6fd6',[[18,18],[42,18],[56,38],[4,38]]);F(g,'#fff',14,22,32,1);F(g,'#fff',30,22,1,16);F(g,'#ffe14a',40,10,4,4)}),
 mount:tex(72,48,(g,w,h)=>{F(g,'#4d86dd',0,0,w,h);F(g,'#7aa9ec',0,10,w,10);P(g,'#fff',[[0,24],[12,14],[24,24],[38,9],[54,24],[64,17],[72,22],[72,48],[0,48]]);P(g,'#b9cff2',[[38,9],[54,24],[44,24]]);P(g,'#b9cff2',[[12,14],[24,24],[15,24]]);F(g,'#dfe9fb',0,34,w,2)}),
 wood:tex(72,48,(g,w,h)=>{F(g,'#78aee6',0,0,w,h);for(let i=0;i<13;i++){const x=i*6,t=4+i*7%9;P(g,i%2?'#1f5a35':'#2f7a45',[[x-5,33],[x+1,t],[x+7,33]])}F(g,'#2c7cc9',0,33,w,15);for(let i=0;i<9;i++)F(g,'#7fbdf0',i*17%68,35+i%6*2,8,1)}),
 stripe:tex(72,48,(g,w,h)=>{F(g,'#ef5a1c',0,0,w,h);P(g,'#f6e9f2',[[0,40],[72,10],[72,24],[20,48],[0,48]])}),
 dark:tex(72,48,(g,w,h)=>{F(g,'#17122e',0,0,w,h);P(g,'#3b2a78',[[30,48],[52,0],[72,0],[72,48]]);F(g,'#a878ff',6,19,24,5);F(g,'#17122e',12,19,1,5);F(g,'#17122e',18,19,1,5);F(g,'#17122e',24,19,1,5)}),
 redcar:tex(72,48,(g,w,h)=>{F(g,'#2a1b52',0,0,w,h);P(g,'#c92a35',[[0,14],[72,4],[72,14],[0,26]]);F(g,'#fff',6,33,30,4)}),
 team:tex(110,48,(g,w,h)=>{F(g,'#1c2f7e',0,0,w,h);F(g,'#0d1530',58,0,52,h);for(let i=0;i<5;i++){F(g,'#f0c9a8',7+i*10,14,5,6);F(g,'#0a84d6',5+i*10,20,9,12)}F(g,'#fff',8,37,42,4);F(g,'#fff',66,12,36,5);P(g,'#cdd9f5',[[74,24],[94,24],[90,42],[78,42]])}),
 floor:tex(220,360,(g,w,h)=>{F(g,'#e6d9cf',0,0,w,h);const G=(x,y,r,c)=>{const q=g.createRadialGradient(x,y,0,x,y,r);q.addColorStop(0,c);q.addColorStop(1,c.slice(0,7)+'00');g.fillStyle=q;g.fillRect(0,0,w,h)};
  // 貼圖範圍：x 0–22、z -12–24
  G(105,185,85,'#ff4fd6aa');G(55,235,70,'#8a5bffaa');G(190,235,75,'#ff8a3daa');G(170,285,60,'#ff8a3d88');G(30,160,55,'#ff5a4a77')})
};
const lam=o=>new T.MeshLambertMaterial(o),bas=o=>new T.MeshBasicMaterial(o);

// ---- 用方塊與圓柱組出設備；每個區域合併成少量 instanced mesh
const BG=new T.BoxGeometry(1,1,1),CG=new T.CylinderGeometry(.5,.5,1,14);
let A=null,pick=[],sides=[]; // 目前正在建的樓層群組、可點選物件、會自動隱藏的牆
function build(id,fn,par=A){
 const b=[],c=[],l=[],g=new T.Group();let M=new T.Matrix4();
 const add=(arr,x,y,z,w,h,d,col,rx=0,ry=0,rz=0)=>arr.push([M.clone().multiply(new T.Matrix4().compose(new T.Vector3(x,y,z),new T.Quaternion().setFromEuler(new T.Euler(rx,ry,rz)),new T.Vector3(w,h,d))),new T.Color(col)]);
 const k={box:(...a)=>add(b,...a),cyl:(...a)=>add(c,...a),lit:(...a)=>add(l,...a),
  at(x,z,ry,f){const o=M;M=M.clone().multiply(new T.Matrix4().makeRotationY(ry).setPosition(x,0,z));f();M=o},
  scr(t,x,y,z,w,h,ry=0,rx=0,m=bas){const q=new T.Mesh(new T.PlaneGeometry(w,h),m({map:pic[t]}));q.applyMatrix4(M.clone().multiply(new T.Matrix4().compose(new T.Vector3(x,y,z),new T.Quaternion().setFromEuler(new T.Euler(rx,ry,0,'YXZ')),new T.Vector3(1,1,1))));q.userData.id=id;g.add(q);if(id)pick.push(q);return q}};
 fn(k);
 for(const[a,G,m,sh]of[[b,BG,lam({}),1],[c,CG,lam({}),1],[l,BG,bas({}),0]])if(a.length){const n=new T.InstancedMesh(G,m,a.length);a.forEach((v,i)=>{n.setMatrixAt(i,v[0]);n.setColorAt(i,v[1])});n.castShadow=!!sh;n.receiveShadow=!!sh;n.frustumCulled=false;n.userData.id=id;g.add(n);if(id)pick.push(n)}
 par.add(g);return g}
// 會隨視角自動隱藏的牆：nx,nz 為朝外方向，d 為牆面到原點的有號距離
const wall=(nx,nz,at,fn)=>{const g=new T.Group();A.add(g);sides.push({g,nx,nz,d:(nx+nz)*at});build('',fn,g);return g};
// 沿折線立牆，center 為室內任一點，用來判斷哪一面朝外
const pathWall=(pts,h,col,center,base=0)=>{for(let i=0;i<pts.length-1;i++){const[a,b]=pts[i],[c,e]=pts[i+1],L=Math.hypot(c-a,e-b),mx=(a+c)/2,mz=(b+e)/2;let nx=(e-b)/L,nz=-(c-a)/L;if(nx*(mx-center[0])+nz*(mz-center[1])<0){nx=-nx;nz=-nz}
 const g=new T.Group();A.add(g);sides.push({g,nx,nz,d:nx*mx+nz*mz});build('',k=>k.box(mx,base+h/2,mz,L+.12,h,.2,col,0,-Math.atan2(e-b,c-a)),g)}};
const curve=(pts,n=14)=>new T.CatmullRomCurve3(pts.map(p=>new T.Vector3(p[0],0,p[1]))).getPoints(n).map(p=>[p.x,p.z]);
// 任意平面形狀的板，可挖洞（泳池、曲線樓板）
const poly=(id,pts,y,h,col,holes=[])=>{const mk=(C,a)=>{const s=new C();a.forEach(([x,z],i)=>i?s.lineTo(x,-z):s.moveTo(x,-z));return s};const s=mk(T.Shape,pts);s.holes=holes.map(q=>mk(T.Path,q));
 const geo=new T.ExtrudeGeometry(s,{depth:h,bevelEnabled:false});geo.rotateX(-Math.PI/2);const m=new T.Mesh(geo,lam({color:col}));m.position.y=y;m.receiveShadow=true;m.userData.id=id;A.add(m);if(id)pick.push(m);return m};
const W='#eef3fb',N='#12336f',K='#1c2130',H=2.7,PI=Math.PI;
const built={};
show=k=>{
 for(const q in built)built[q].g.visible=q===k;
 if(!built[k]){A=new T.Group();pick=[];sides=[];S.add(A);FLOORS[k].build({T,lam,bas,tex,pic,F,P,BG,build,wall,pathWall,poly,curve,W,N,K,H,PI,get A(){return A}});built[k]={g:A,pick,sides}}
 ({pick,sides}=built[k]);
 const[x,z,r]=FLOORS[k].sun;sun.position.set(x+15,34,z+13);sun.target.position.set(x,0,z);Object.assign(sun.shadow.camera,{left:-r,right:r,top:r,bottom:-r,near:1,far:120});sun.shadow.camera.updateProjectionMatrix();R.shadowMap.needsUpdate=true;
 btn=[...$('pins').children];nz=Z.filter(q=>q.fl===k);first=Z.indexOf(nz[0]);
 if(cur<0){reset();v={...to};off={...offT}}else{const f=Z[cur].f;v={x:f[0],z:f[1],a:f[2]+25,p:f[3],d:f[4]*3}}
 dirty=true;
};

// ---- 鏡頭
const home=()=>{const[x,z,a,p,d]=innerWidth<700?FLOORS[fl].homeM:FLOORS[fl].home;return{x,z,a,p,d}};
let btn=[],nz=[],first=0;
let v=home(),to={...v},pixel=true,dirty=true,off={x:0,y:0},offT={x:0,y:0};
const norm=a=>((a+180)%360+360)%360-180;
go=z=>{const[x,q,a,p,d]=z.f,m=innerWidth<700,w=innerWidth-(m?0:380),h=VH()*(m?.42:.85);
 to={x,z:q,a:v.a+norm(a-v.a),p,d:d*Math.max(1.05,1.25/(w/h))*(m?1.9:1.15)};offT=m?{x:0,y:VH()*.24}:{x:190,y:0};if(still){v={...to};off={...offT}}dirty=true};
reset=()=>{const h=home();to={...h,a:v.a+norm(h.a-v.a)};offT={x:0,y:0};if(still){v={...to};off={...offT}}dirty=true};
function size(){const w=innerWidth,h=VH();$('stage').style.bottom=innerHeight-h+'px';const pr=pixel?.5:Math.min(devicePixelRatio||1,2);R.setPixelRatio(pr);R.setSize(w,h,false);el.style.imageRendering=pixel?'pixelated':'auto';C.aspect=w/h;dirty=true}
addEventListener('resize',()=>{size();cur<0?reset():go(Z[cur])});
$('style').onclick=()=>{pixel=!pixel;$('style').textContent=pixel?'切換清晰畫面':'切換像素風';size()};
const pt=new Map();let moved=0,gap=0;
el.addEventListener('pointerdown',e=>{el.setPointerCapture(e.pointerId);pt.set(e.pointerId,[e.clientX,e.clientY]);if(pt.size===1)moved=0;gap=0;el.classList.add('drag')});
el.addEventListener('pointermove',e=>{const o=pt.get(e.pointerId);if(!o)return;const dx=e.clientX-o[0],dy=e.clientY-o[1];pt.set(e.pointerId,[e.clientX,e.clientY]);moved+=Math.abs(dx)+Math.abs(dy);
 if(pt.size===1&&!(e.buttons&2)&&!e.shiftKey){to.a-=dx*.35;to.p=Math.min(82,Math.max(18,to.p+dy*.25))}
 else{const k=to.d*.0011/pt.size,a=v.a*PI/180;to.x-=(dx*Math.cos(a)+dy*Math.sin(a))*k;to.z-=(-dx*Math.sin(a)+dy*Math.cos(a))*k;const[sx,sz,sr]=FLOORS[fl].sun;to.x=Math.min(sx+sr,Math.max(sx-sr,to.x));to.z=Math.min(sz+sr,Math.max(sz-sr,to.z));
  if(pt.size===2){const[p,q]=[...pt.values()],g=Math.hypot(p[0]-q[0],p[1]-q[1]);if(gap)zoom(gap/g);gap=g;moved=99}}
 dirty=true});
const zoom=f=>{to.d=Math.min(190,Math.max(5,to.d*f));dirty=true};
const ray=new T.Raycaster();
const end=e=>{if(!pt.delete(e.pointerId))return;gap=0;if(!pt.size)el.classList.remove('drag');if(e.type==='pointerup'&&moved<8&&!pt.size){ray.setFromCamera(new T.Vector2(e.clientX/innerWidth*2-1,1-e.clientY/VH()*2),C);const h=ray.intersectObjects(pick)[0];if(h)open(Z.findIndex(z=>z.id===h.object.userData.id))}};
el.addEventListener('pointerup',end);el.addEventListener('pointercancel',end);el.addEventListener('contextmenu',e=>e.preventDefault());
el.addEventListener('wheel',e=>{e.preventDefault();zoom(Math.exp(e.deltaY*.0011))},{passive:false});

const V=new T.Vector3();
function pins(){
 const used=[],W=innerWidth,Hh=VH(),ord=btn.map((b,i)=>i).sort((a,b)=>(b===cur-first)-(a===cur-first)||a-b);
 for(const i of ord){const b=btn[i],z=i<nz.length;if(z)V.set(...nz[i].p);else V.set(PUB[i-nz.length][1],1.4,PUB[i-nz.length][2]);
  V.project(C);let x=(V.x+1)/2*W;const y=(1-V.y)/2*Hh;let show=x>10&&x<W-10&&y>TOP()&&y<Hh-4&&V.z<1&&(cur<0||i===cur-first);
  if(z)b.classList.remove('dot');let w=b._w||(b._w=b.offsetWidth);if(z&&show)x=Math.min(W-w/2-6,Math.max(w/2+6,x));const h=z?32:21;let r=[x-w/2-3,y-h-9,x+w/2+3,y+2],hit=q=>used.some(u=>q[0]<u[2]&&q[2]>u[0]&&q[1]<u[3]&&q[3]>u[1]);
  if(z){if(show&&hit(r)){b.classList.add('dot');w=22;r=[x-12,y-24,x+12,y]}}else if(hit(r)||W<700)show=false;
  b.style.visibility=show?'visible':'hidden';if(show){used.push(r);b.style.transform=`translate(${Math.round(x-w/2)}px,${Math.round(y-(b.classList.contains('dot')?22:h+6))}px)`}}
}
function draw(){
 const a=v.a*PI/180,p=v.p*PI/180;C.position.set(v.x+v.d*Math.sin(a)*Math.cos(p),.8+v.d*Math.sin(p),v.z+v.d*Math.cos(a)*Math.cos(p));C.lookAt(v.x,.8,v.z);
 if(off.x||off.y)C.setViewOffset(innerWidth,VH(),off.x,off.y,innerWidth,VH());else C.clearViewOffset();C.updateProjectionMatrix();C.updateMatrixWorld();
 for(const s of sides)s.g.visible=(s.nx*C.position.x+s.nz*C.position.z)<s.d;
 R.render(S,C);pins()}
function loop(){requestAnimationFrame(loop);if(!dirty)return;let m=0;for(const k in v){const d=to[k]-v[k];m=Math.max(m,Math.abs(d));v[k]+=d*(still?1:.13)}for(const k in off){const d=offT[k]-off[k];m=Math.max(m,Math.abs(d)*.1);off[k]+=d*(still?1:.13)}
 if(m<.02){v={...to};off={...offT};dirty=false}draw()}
size();R.shadowMap.autoUpdate=false;show(fl);loop();
document.fonts?.ready.then(()=>{btn.forEach(b=>b._w=0);dirty=true});
}
setFloor(fl,1);
try{start()}catch(e){console.error(e);$('stage').innerHTML='<p style="padding:170px 20px">這台裝置無法顯示立體畫面，請從下方列表點選設備看照片與說明。</p>';$('pins').hidden=$('style').hidden=true}
}
