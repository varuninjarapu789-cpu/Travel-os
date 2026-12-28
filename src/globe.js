/* Travel OS globe: the Earth, trip routes, markers and labels (Three.js r128).
   Earth data: Natural Earth (public domain). See docs/design/globe/README.md for the design decision, sources and trade-offs. */
window.GlobeEngine=(function(){
'use strict';
const D2R=Math.PI/180,FOV=36,TAN=Math.tan(FOV/2*D2R);
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x)),mix=(a,b,t)=>a+(b-a)*t;
const ease=t=>t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2,easeOut=t=>1-Math.pow(1-t,3);
function v3(lat,lon,r){r=r||1;const la=lat*D2R,lo=lon*D2R;return new THREE.Vector3(Math.cos(la)*Math.sin(lo)*r,Math.sin(la)*r,Math.cos(la)*Math.cos(lo)*r)}
function toLL(v){const n=v.clone().normalize();return{lat:Math.asin(n.y)/D2R,lon:Math.atan2(n.x,n.z)/D2R}}
/* the chosen look: natural terrain under warm champagne light. The other designs are in docs/design/globe */
const LOOK={route:'#F2CE96',mark:'#F5E9D8',coast:'#CDB993',coastFar:.08,coastNear:.28,air:'#C2BBAA',airIn:.22,airOut:.80,sheen:.20,sheenC:'#FFE2BC',gain:1.12,night:.16};
const VS=`varying vec3 vN;varying vec3 vV;varying vec2 vUv;
void main(){vUv=uv;vN=normalize(normalMatrix*normal);vec4 mv=modelViewMatrix*vec4(position,1.);vV=normalize(-mv.xyz);gl_Position=projectionMatrix*mv;}`;
/* images are stored lighter than they look so dark seas keep their detail; pow() undoes that */
const EARTH_FS=`uniform sampler2D uMap;uniform float uAlpha,uSheen,uGain,uNight,uAirIn;uniform vec3 uAir,uSheenC;varying vec3 vN;varying vec3 vV;varying vec2 vUv;
void main(){vec3 L=normalize(vec3(-.45,.5,.75));vec3 t=pow(texture2D(uMap,vUv).rgb,vec3(1.5));
 float d=dot(vN,L),f=1.-max(dot(vN,vV),0.);
 vec3 c=t*mix(uNight,uGain,smoothstep(-.18,.80,d));
 float sea=smoothstep(.15,.5,(t.b-t.r)/(t.b+.02));
 c+=uSheenC*pow(max(dot(reflect(-L,vN),vV),0.),9.)*sea*uSheen*.5;
 float lit=.25+.75*smoothstep(-.4,.7,d);
 c=mix(c,uAir*.62*lit,clamp(pow(f,3.4)*uAirIn*2.2,0.,.75));
 gl_FragColor=vec4(c,uAlpha);}`;
const AIR_FS=`uniform vec3 uAir;uniform float uAirOut;varying vec3 vN;varying vec3 vV;
void main(){float d=-dot(vN,vV);float i=pow(smoothstep(0.,.235,d),3.6);float lit=.18+.82*smoothstep(-.45,.75,dot(vN,normalize(vec3(-.45,.5,.75))));float a=i*lit*uAirOut;gl_FragColor=vec4(uAir*a,a*.6);}`;
/* routes keep one width on screen at any zoom: a fine line with a soft dark edge, so gold stays readable over bright land */
/* seen whole, a route stays close to the Earth and fades out as the ground beneath it passes the horizon */
const ROUTE_VS=`uniform float uPx,uR,uLift;attribute vec3 aDir;varying float vT;varying float vS;varying float vF;
void main(){vT=uv.x;vec3 c=position-normal*uR,g=normalize(c);c=g*(1.001+(length(c)-1.001)*uLift);vec4 gv=modelViewMatrix*vec4(g,1.);vF=dot(normalize(normalMatrix*g),normalize(-gv.xyz));vec4 mv=modelViewMatrix*vec4(c,1.);vec3 q=c+normal*(uPx*3.2*max(-mv.z,.0004));
 vec4 p=modelViewMatrix*vec4(q,1.);vS=dot(normalize(normalMatrix*normal),normalize(cross(normalize(normalMatrix*aDir),normalize(-p.xyz))+1e-5));gl_Position=projectionMatrix*p;}`;
const ROUTE_FS=`uniform float uHead,uOn,uDraw,uLift;uniform vec3 uC;varying float vT;varying float vS;varying float vF;
void main(){if(vT>uDraw)discard;float hz=smoothstep(.03,mix(.74,.22,uLift),vF);if(hz<=0.)discard;float s=abs(vS);float core=smoothstep(.56,.34,s);
 float x=vT-uHead,l=x<0.?exp(x*16.):0.;float tip=uDraw<1.?exp((vT-uDraw)*20.):0.;float g=clamp(l*uOn+tip,0.,1.);
 vec3 c=mix(uC,vec3(1.,.97,.90),g*.8);float a=core*mix(.62,1.,max(uOn,g)),edge=smoothstep(1.,.60,s)*mix(.38,.62,uOn)*(1.-a);
 gl_FragColor=vec4((c*a+vec3(.03,.04,.06)*edge)/max(a+edge,.001),(a+edge)*hz);}`;
function tex(size,draw){const c=document.createElement('canvas');c.width=c.height=size;draw(c.getContext('2d'),size);const t=new THREE.CanvasTexture(c);t.minFilter=THREE.LinearMipmapLinearFilter;return t}
const disc=(x,c,r,f)=>{x.beginPath();x.arc(c,c,r,0,Math.PI*2);x.fillStyle=f;x.fill()};
const markTex=(core,ring,home)=>tex(128,(x,s)=>{const c=s/2;x.shadowColor='rgba(0,0,0,.75)';x.shadowBlur=12;disc(x,c,34,'#0B0E14');x.shadowBlur=0;
 x.beginPath();x.arc(c,c,30,0,Math.PI*2);x.lineWidth=8;x.strokeStyle=ring;x.stroke();if(!home)disc(x,c,15,core)});
const glowTex=()=>tex(64,(x,s)=>{const g=x.createRadialGradient(32,32,0,32,32,32);g.addColorStop(0,'rgba(255,255,255,1)');g.addColorStop(.25,'rgba(255,255,255,.55)');g.addColorStop(1,'rgba(255,255,255,0)');x.fillStyle=g;x.fillRect(0,0,s,s)});
const image=(url,ok,no)=>new THREE.TextureLoader().load(url,ok,undefined,no||(()=>{}));

class Globe{
 constructor(canvas,opt){
  opt=Object.assign({base:'earth/',tiles:null},opt||{});this.opt=opt;this.canvas=canvas;const K=this.K=LOOK;
  const r=this.r=new THREE.WebGLRenderer({canvas,antialias:true,alpha:true,powerPreference:'high-performance'});
  this.pr=Math.min(window.devicePixelRatio||1,2);r.setPixelRatio(this.pr);
  this.rm=window.matchMedia?window.matchMedia('(prefers-reduced-motion: reduce)'):{matches:false};
  this.scene=new THREE.Scene();this.cam=new THREE.PerspectiveCamera(FOV,1,.0004,300);
  this.world=new THREE.Group();this.world.rotation.order='XYZ';this.scene.add(this.world);
  const C=h=>({value:new THREE.Color(h)});
  this.air=new THREE.Color(K.air);this.airT=this.air.clone();
  this.u={uAir:{value:this.air},uAirIn:{value:K.airIn},uAirOut:{value:K.airOut},uSheen:{value:K.sheen},uSheenC:C(K.sheenC),uGain:{value:K.gain},uNight:{value:K.night},uPx:{value:.002},uLift:{value:1}};
  this.surf=new THREE.Group();this.surf.rotation.y=-Math.PI/2;this.world.add(this.surf);
  this.earthMat=this.mat(null,1);this.earth=new THREE.Mesh(new THREE.SphereGeometry(1,192,192),this.earthMat);this.earth.visible=false;this.surf.add(this.earth);
  const b=opt.base,max=Math.min(16,r.capabilities.getMaxAnisotropy());this.times={start:performance.now()};
  const use=(t,k)=>{t.anisotropy=max;t.minFilter=THREE.LinearMipmapLinearFilter;t.wrapS=THREE.RepeatWrapping;const o=this.earthMat.uniforms.uMap.value;this.earthMat.uniforms.uMap.value=t;this.earth.visible=true;this.dirty=1;if(o)o.dispose();this.times[k]=performance.now()-this.times.start};
  image(b+'first.webp',t=>{if(!this.texOn)use(t,'first')});image(b+'globe.webp',t=>{this.texOn=true;use(t,'full')});
  this.tiles=new Map();this.tileList=opt.tiles;if(!this.tileList)fetch(b+'tiles.json').then(x=>x.ok?x.json():null).then(j=>{this.tileList=j}).catch(()=>{});
  this.coastMat=new THREE.LineBasicMaterial({color:new THREE.Color(K.coast),transparent:true,opacity:K.coastFar,depthWrite:false});
  fetch(opt.coast||'coast.txt').then(x=>x.ok?x.text():null).then(t=>t&&this.addCoast(t)).catch(()=>{});
  this.atm=new THREE.Mesh(new THREE.SphereGeometry(1.03,128,96),new THREE.ShaderMaterial({uniforms:this.u,vertexShader:VS,fragmentShader:AIR_FS,side:THREE.BackSide,blending:THREE.CustomBlending,blendSrc:THREE.OneFactor,blendDst:THREE.OneMinusSrcAlphaFactor,transparent:true,depthWrite:false}));this.scene.add(this.atm);
  const sp=[],sc=[];let sd=7;const R=()=>(sd=(sd*16807)%2147483647)/2147483647;for(let i=0;i<900;i++){const v=new THREE.Vector3(R()-.5,R()-.5,R()-.5).normalize().multiplyScalar(60);sp.push(v.x,v.y,v.z);const k=.25+R()*R()*.75;sc.push(k,k*.97,k*.92)}
  const sg=new THREE.BufferGeometry();sg.setAttribute('position',new THREE.Float32BufferAttribute(sp,3));sg.setAttribute('color',new THREE.Float32BufferAttribute(sc,3));
  this.stars=new THREE.Points(sg,new THREE.PointsMaterial({size:1.2*this.pr,sizeAttenuation:false,vertexColors:true,transparent:true,opacity:.5,depthWrite:false}));this.scene.add(this.stars);
  this.glow=glowTex();this.mark={on:markTex(K.mark,K.route),off:markTex('#C6A574','#8F7B5C'),home:markTex(K.mark,'#D6C7AE',true)};
  this.route=new THREE.Group();this.world.add(this.route);
  this.cur={rx:.6,ry:1.2,alt:3.05};this.tgt={rx:.6,ry:1.2,alt:3.05};this.vel={x:0,y:0};this.fitAlt=2.7;this.idle=0;this.T=0;
  this.pins=[];this.legs=[];this.labels=[];this.active=-1;this.mode='world';this.onPick=null;this.seen=true;
  canvas.addEventListener('webglcontextlost',e=>e.preventDefault());canvas.addEventListener('webglcontextrestored',()=>{this.dirty=1});
  this.bind();this.ro=new ResizeObserver(()=>this.resize());this.ro.observe(canvas);this.resize();
  if(window.IntersectionObserver){this.io=new IntersectionObserver(e=>{this.seen=e[e.length-1].isIntersecting});this.io.observe(canvas)}
  this.last=performance.now();this.loop=this.loop.bind(this);requestAnimationFrame(this.loop);
 }
 mat(map,alpha){return new THREE.ShaderMaterial({uniforms:Object.assign({},this.u,{uMap:{value:map},uAlpha:{value:alpha}}),vertexShader:VS,fragmentShader:EARTH_FS})}
 addCoast(b64){const bin=atob(b64.trim()),u8=new Uint8Array(bin.length);for(let i=0;i<bin.length;i++)u8[i]=bin.charCodeAt(i);const dv=new DataView(u8.buffer);let o=4,base=0;const n=dv.getUint32(0,true),pos=[],idx=[];
  for(let s=0;s<n;s++){const len=dv.getUint16(o,true);o+=2;for(let k=0;k<len;k++){const v=v3(dv.getInt16(o,true)/100,dv.getInt16(o+2,true)/100,1.0004);o+=4;pos.push(v.x,v.y,v.z);if(k)idx.push(base+k-1,base+k)}base+=len}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setIndex(idx);this.coast=new THREE.LineSegments(g,this.coastMat);this.coast.renderOrder=2;this.world.add(this.coast)}
 /* close-up detail: 45-degree pieces of a much sharper image, fetched only near the view */
 needTiles(){
  if(!this.tileList||!this.texOn)return;const t=this.tgt;if(t.alt>1.05)return;const now=performance.now();if(now-(this._tn||0)<250)return;this._tn=now;
  const lat=t.rx/D2R,lon=-t.ry/D2R,c=v3(lat,lon),reach=.13+t.alt*.62,want=[];
  this.tileList.forEach(k=>{const[i,j]=k.split('_').map(Number);const w=-180+i*45,n=90-j*45;let dl=((lon-w)%360+360)%360;const lo=dl<=45?lon:(dl<202.5?w+45:w),la=clamp(lat,n-45,n);const a=c.angleTo(v3(la,lo));if(a<reach)want.push([a,k,i,j])});
  want.sort((a,b)=>a[0]-b[0]);const cap=this.w<700?3:5;
  want.slice(0,cap).forEach(([,k,i,j])=>{const h=this.tiles.get(k);if(h){h.used=now;return}const e={used:now,fade:0};this.tiles.set(k,e);
   image(this.opt.base+'t'+k+'.webp',tx=>{tx.anisotropy=Math.min(8,this.r.capabilities.getMaxAnisotropy());tx.minFilter=THREE.LinearMipmapLinearFilter;
    const g=new THREE.SphereGeometry(1,24,48,i*Math.PI/4,Math.PI/4,j*Math.PI/4,Math.PI/4),uv=g.attributes.uv;for(let q=0;q<uv.count;q++)uv.setXY(q,(11+uv.getX(q)*2025)/2048,1-(11+(1-uv.getY(q))*2025)/2048);
    const m=this.mat(tx,0);m.transparent=true;m.depthWrite=false;m.polygonOffset=true;m.polygonOffsetFactor=-1;m.polygonOffsetUnits=-2;e.mesh=new THREE.Mesh(g,m);e.mesh.renderOrder=1;this.surf.add(e.mesh);this.dirty=1},()=>{e.bad=1})});
  if(this.tiles.size>cap+3){const old=[...this.tiles].filter(([,e])=>e.mesh&&now-e.used>4000).sort((a,b)=>a[1].used-b[1].used)[0];if(old){this.surf.remove(old[1].mesh);old[1].mesh.geometry.dispose();old[1].mesh.material.uniforms.uMap.value.dispose();old[1].mesh.material.dispose();this.tiles.delete(old[0])}}
 }
 bind(){
  const c=this.canvas,P=new Map();let lt=0,pinch=0;
  const stop=()=>{this.tween=null;this.tgt.rx=this.cur.rx;this.tgt.ry=this.cur.ry;this.tgt.alt=this.cur.alt;this.idle=0};this.stop=stop;
  c.style.touchAction='none';
  c.addEventListener('pointerdown',e=>{P.set(e.pointerId,[e.clientX,e.clientY]);lt=performance.now();if(this.tween)stop();this.vel.x=this.vel.y=0;try{c.setPointerCapture(e.pointerId)}catch(_){}c.style.cursor='grabbing';pinch=0});
  c.addEventListener('pointermove',e=>{const p=P.get(e.pointerId);if(!p)return;const dx=e.clientX-p[0],dy=e.clientY-p[1];P.set(e.pointerId,[e.clientX,e.clientY]);this.idle=0;
   if(P.size>1){const[a,b]=[...P.values()],d=Math.hypot(a[0]-b[0],a[1]-b[1]);if(pinch)this.zoom(-Math.log(d/pinch)/1.4,true);pinch=d;return}
   const now=performance.now(),dt=Math.max((now-lt)/1000,.008);lt=now;const k=.0042*Math.max(.02,this.cur.alt)/2.6;this.tgt.ry+=dx*k;this.tgt.rx=clamp(this.tgt.rx+dy*k,-1.35,1.35);this.cur.ry=this.tgt.ry;this.cur.rx=this.tgt.rx;this.vel.y=dx*k/dt;this.vel.x=dy*k/dt});
  const up=e=>{P.delete(e.pointerId);pinch=0;c.style.cursor='';if(this.rm.matches)this.vel.x=this.vel.y=0};c.addEventListener('pointerup',up);c.addEventListener('pointercancel',up);
  c.addEventListener('wheel',e=>{e.preventDefault();this.zoom(e.deltaY*.0015)},{passive:false});
 }
 zoom(d,now){if(this.tween)this.stop();this.tgt.alt=clamp(this.tgt.alt*Math.exp(d*1.4),.035,3.4);if(now)this.cur.alt=this.tgt.alt;this.idle=0}
 resetZoom(){if(this.home)this.flyTo(this.home.lat,this.home.lon,false,this.fitAlt);else this.tgt.alt=this.fitAlt}
 resize(){const w=this.canvas.clientWidth,h=this.canvas.clientHeight;if(!w||!h)return;this.r.setSize(w,h,false);this.cam.aspect=w/h;this.cam.updateProjectionMatrix();this.w=w;this.h=h}
 setMode(m){this.mode=m}
 setMood(hex){this.airT=new THREE.Color(this.K.air).lerp(new THREE.Color(hex),.18)}
 /* one eased move that can be interrupted at any moment: turns the short way round, rises on long trips, then settles closer */
 flyTo(lat,lon,quick,alt,secs){
  const c=this.cur;let ry=-lon*D2R;const rx=clamp(lat*D2R,-1.35,1.35);ry=c.ry+(((ry-c.ry+Math.PI)%(2*Math.PI)+2*Math.PI)%(2*Math.PI)-Math.PI);
  const to=alt==null?this.tgt.alt:alt,far=v3(c.rx/D2R,-c.ry/D2R).angleTo(v3(lat,lon));this.vel.x=this.vel.y=0;this.tgt.rx=rx;this.tgt.ry=ry;this.tgt.alt=to;this.idle=0;
  if(this.rm.matches){Object.assign(c,this.tgt);this.tween=null;return}
  const z=Math.abs(Math.log(to/c.alt));this.tween={t:0,dur:secs||clamp(.75+1.55*Math.sqrt(far)+.28*z,.8,3.6),a:{...c},b:{rx,ry,alt:to},lift:quick?0:Math.max(0,(far>.12?Math.min(1.7,far*1.15+.12):0)-Math.min(c.alt,to)*.35),arch:far>1?Math.max(0,.95-Math.max(c.rx,rx)):0}}
 fit(points,minAlt){if(!points.length)return;const c=new THREE.Vector3();points.forEach(p=>c.add(v3(p.lat,p.lon)));if(c.length()<1e-6)c.set(0,0,1);c.normalize();let m=0;points.forEach(p=>{m=Math.max(m,c.angleTo(v3(p.lat,p.lon)))});
  const alt=clamp(m*3.4+.08,minAlt||.2,2.7);this.fitAlt=alt;const ll=this.home=toLL(c);this.flyTo(ll.lat,ll.lon,false,alt);return ll}
 /* zoom in until the stops of a group stand apart */
 openGroup(el){const g=el&&el._g;if(!g||!this.trip)return;const h=this.home,a=this.fitAlt;this.fit(g.map(i=>this.trip.stops[i-1]).filter(Boolean),.24);this.home=h;this.fitAlt=a}
 clearRoute(){while(this.route.children.length){const o=this.route.children.pop();this.route.remove(o);if(!o.isSprite&&o.geometry)o.geometry.dispose();if(o.material){o.material.map=null;o.material.dispose()}}this.pins=[];this.legs=[]}
 setTrip(trip){
  this.clearRoute();this.drawT=0;this.trip=trip;const K=this.K,spr=(m,o)=>new THREE.Sprite(new THREE.SpriteMaterial(Object.assign({map:m,sizeAttenuation:false,depthWrite:false,depthTest:false,transparent:true},o||{})));
  const pts=[trip.origin].concat(trip.stops||[]);
  pts.forEach((p,i)=>{const n=v3(p.lat,p.lon).normalize(),home=i===0;
   const pin=spr(home?this.mark.home:this.mark.off);pin.position.copy(n).multiplyScalar(1.0012);pin.renderOrder=6;
   const ring=new THREE.Mesh(new THREE.RingGeometry(.93,1,72),new THREE.MeshBasicMaterial({color:new THREE.Color(K.route),transparent:true,depthWrite:false,side:THREE.DoubleSide}));ring.position.copy(n).multiplyScalar(1.0007);ring.quaternion.setFromUnitVectors(new THREE.Vector3(0,0,1),n);ring.visible=false;ring.renderOrder=4;
   const halo=spr(this.glow,{color:new THREE.Color(K.route),opacity:0});halo.position.copy(pin.position);halo.renderOrder=5;
   this.route.add(halo,ring,pin);this.pins.push({n,pin,ring,halo,home,rev:i===0||trip.fan?1:0,hub:home||p.kind==='hub'})});
  for(let i=0;i<pts.length-1;i++){
   const A=trip.fan?pts[0]:pts[i],a=v3(A.lat,A.lon).normalize(),b=v3(pts[i+1].lat,pts[i+1].lon).normalize(),ang=a.angleTo(b);if(ang<1e-5){this.pins[i+1].rev=1;continue}
   const N=clamp(Math.round(ang*110),32,260),h=ang*.14,P=[];
   for(let k=0;k<=N;k++){const t=k/N;P.push(a.clone().multiplyScalar(Math.sin((1-t)*ang)/Math.sin(ang)).add(b.clone().multiplyScalar(Math.sin(t*ang)/Math.sin(ang))).normalize().multiplyScalar(1.0010+h*Math.sin(Math.PI*t)))}
   const rad=.0004,uni={uPx:this.u.uPx,uLift:this.u.uLift,uR:{value:rad},uHead:{value:-1},uOn:{value:0},uC:{value:new THREE.Color(K.route)},uDraw:{value:0}};
   const tg=new THREE.TubeGeometry(new THREE.CatmullRomCurve3(P),N,rad,12,false),dir=[];tg.tangents.forEach(t=>{for(let q=0;q<=12;q++)dir.push(t.x,t.y,t.z)});tg.setAttribute('aDir',new THREE.Float32BufferAttribute(dir,3));
   const tube=new THREE.Mesh(tg,new THREE.ShaderMaterial({uniforms:uni,transparent:true,depthWrite:false,vertexShader:ROUTE_VS,fragmentShader:ROUTE_FS}));tube.renderOrder=3;tube.frustumCulled=false;
   this.route.add(tube);const dur=clamp(1.7*Math.sqrt(ang),.5,2.6);this.legs.push({uni,ang,to:i+1,dur})}
  this.setActive(this.active)}
 setActive(i){this.active=i;this.actT=0;this.pins.forEach((p,k)=>{p.on=k===i;p.pin.material.map=p.on?this.mark.on:p.home?this.mark.home:this.mark.off;p.pin.material.needsUpdate=true});this.legs.forEach(l=>{l.on=l.to===i})}
 /* play the trip again from its starting point */
 replay(){if(!this.trip)return;const o=this.trip.origin,far=this.home&&v3(o.lat,o.lon).angleTo(v3(this.home.lat,this.home.lon))>.4;this.tween=null;this.vel.x=this.vel.y=0;
  if(far&&!this.rm.matches){Object.assign(this.cur,{rx:clamp(o.lat*D2R,-1.35,1.35),ry:-o.lon*D2R,alt:1.9})}this.setTrip(this.trip);if(this.home)this.flyTo(this.home.lat,this.home.lon,false,this.fitAlt,far?4.2:null)}
 step(dt){
  this.T+=dt;const c=this.cur,t=this.tgt,still=this.rm.matches,w=this.tween;
  if(w){w.t=Math.min(1,w.t+dt/w.dur);const e=ease(w.t),s=Math.sin(Math.PI*w.t);c.rx=mix(w.a.rx,w.b.rx,e)+w.arch*s*s*.8;c.ry=mix(w.a.ry,w.b.ry,e);c.alt=Math.exp(mix(Math.log(w.a.alt),Math.log(w.b.alt),e))+w.lift*s*s;if(w.t>=1){this.tween=null;Object.assign(c,w.b)}this.idle=0}
  else{if(Math.abs(this.vel.y)+Math.abs(this.vel.x)>.001){t.ry+=this.vel.y*dt;t.rx=clamp(t.rx+this.vel.x*dt,-1.35,1.35);const f=Math.exp(-dt*3.6);this.vel.x*=f;this.vel.y*=f}
   this.idle+=dt;if(!still&&this.mode==='world'&&this.idle>3)t.ry+=dt*.012*Math.min(1,(this.idle-3)/2);
   const a=still?1:1-Math.exp(-dt*7);c.rx+=(t.rx-c.rx)*a;c.ry+=(t.ry-c.ry)*a;c.alt+=(t.alt-c.alt)*(still?1:1-Math.exp(-dt*5))}
  const alt=c.alt;this.world.rotation.x=c.rx;this.world.rotation.y=c.ry;
  const pitch=clamp((1.1-alt)/1.0,0,1)*.95;this.cam.position.set(0,-Math.sin(pitch)*alt,1+Math.cos(pitch)*alt);this.cam.up.set(0,1,0);this.cam.lookAt(0,0,clamp(1-(alt-.35)/2.1,0,1));this.cam.near=Math.max(.0004,alt*.02);
  /* seen whole, the Earth sits a little high so the control bar never covers it */
  this.cam.setViewOffset(this.w,this.h,0,this.h*.05*clamp((alt-1.2)/1.6,0,1),this.w,this.h);
  this.air.lerp(this.airT,1-Math.exp(-dt*1.4));const K=this.K,near=clamp((1.25-alt)/1.0,0,1);this.coastMat.opacity=mix(K.coastFar,K.coastNear,near);
  const close=alt<.95;if(close!==this._c){this._c=close;this.canvas.parentElement&&this.canvas.parentElement.classList.toggle('close',close)}
  this.needTiles();this.tiles.forEach(e=>{if(e.mesh){e.fade=Math.min(1,e.fade+dt*2);e.mesh.material.uniforms.uAlpha.value=e.fade*clamp((1.35-alt)/.35,0,1);e.mesh.visible=e.mesh.material.uniforms.uAlpha.value>0}});
  const px=2*TAN/this.h;this.u.uPx.value=px*1.05;this.u.uLift.value=mix(1,.12,clamp((alt-.8)/1.6,0,1));this.drawT=(this.drawT||0)+dt;this.actT=(this.actT||0)+dt;
  const hold=w&&w.dur>2?w.dur*.86:0;
  this.legs.forEach((l,k)=>{const before=this.legs[k-1],start=this.trip.fan?this.drawT>.3+k*.12:before?before.p>=.94:this.drawT>.3;if(hold&&k===0)l.dur=Math.max(l.dur,hold);if(start)l.p=Math.min(1,(l.p||0)+dt/l.dur);const q=still?1:l.p||0;l.uni.uDraw.value=q>=1?1:ease(q);l.uni.uOn.value+=((l.on?1:0)-l.uni.uOn.value)*(still?1:1-Math.exp(-dt*5));
   const pin=this.pins[l.to];if(q>=.95)pin.rev=Math.min(1,pin.rev+dt*2.6);
   const span=clamp(2.2+l.ang*2,2.4,6);l.uni.uHead.value=still||!l.on||q<1?-1:((this.T/span)%1.6)*1.1});
  if(still)this.pins.forEach(p=>p.rev=1);
  const wq=this.world.getWorldQuaternion(this._wq||(this._wq=new THREE.Quaternion())),v=this._v||(this._v=new THREE.Vector3()),u=this._u||(this._u=new THREE.Vector3());
  this.pins.forEach(p=>{v.copy(p.n).applyQuaternion(wq);u.copy(this.cam.position).sub(v).normalize();const face=clamp((v.dot(u)-.02)*9,0,1);p.pin.material.opacity=face;p.pin.visible=face>0&&!p.tucked;const e=easeOut(p.rev),m=(p.on?27:p.home?18:18)*px*2*(1/1)*.5*e;p.pin.scale.set(m*1.35,m*1.35,1);p.halo.scale.setScalar((p.on?74:0)*px*e);p.halo.material.opacity=p.on?.22*face:0;
   p.ring.visible=p.on&&e>.2;const k=still?.5:Math.min(1,((this.actT)%3.4)/2.2);const R=46*px*Math.max(.02,this.cam.position.distanceTo(p.ring.getWorldPosition(this._v||(this._v=new THREE.Vector3()))));p.ring.scale.setScalar(R*(.25+easeOut(k)*.75));p.ring.material.opacity=still?.4:(1-k)*.55});
 }
 loop(now){
  requestAnimationFrame(this.loop);if(document.hidden||!this.w||!this.seen||this.paused){this.last=now;return}
  const raw=(now-this.last)/1000;this.last=now;this.acc=(this.acc||0)+raw;const busy=this.tween||this.idle<1.5||this.legs.some(l=>(l.p||0)<1)||[...this.tiles.values()].some(e=>e.mesh&&e.fade<1);
  if(!busy&&(this._odd=!this._odd))return;const dt=Math.min(this.acc,.05);this.acc=0;this.step(dt);
  if(this.rm.matches){const c=this.cur,k=[c.rx,c.ry,c.alt,this.w,this.h,this.active,this.pins.length,this.labels.length,this.air.getHex(),!!this.coast,this.pr].join();if(k===this._still&&!busy&&!this.dirty)return;this._still=k;this.dirty=0}
  this.r.render(this.scene,this.cam);if(this.labels.length)this.placeLabels();this.frames=(this.frames||0)+1;
  /* on slow hardware draw fewer pixels instead of dropping frames */
  if(raw<.5){this._s=(this._s||0)*.95+raw*.05;if(this._s>.03&&this.frames%60===0&&this.pr>1){this.pr=Math.max(1,this.pr-.5);this.r.setPixelRatio(this.pr);this.resize()}}
 }
 screen(){const q=this._q||(this._q=new THREE.Quaternion());this.world.getWorldQuaternion(q);const wp=new THREE.Vector3(),n=new THREE.Vector3(),dir=new THREE.Vector3();
  return this.pins.map(p=>{p.pin.getWorldPosition(wp);n.copy(p.n).applyQuaternion(q);const f=n.dot(dir.copy(this.cam.position).sub(wp).normalize());wp.project(this.cam);return{x:(wp.x*.5+.5)*this.w,y:(-wp.y*.5+.5)*this.h,f,z:wp.z}})}
 /* from far away, stops only a few pixels apart become one group. A group forms at 34 px and splits at 46, so it never flickers */
 groups(pos){
  const was=this._gr||[],G=[];if(this.cur.alt>.8){const ids=this.pins.map((p,i)=>i).filter(i=>!this.pins[i].home&&this.pins[i].rev>.05&&pos[i].f>.08&&pos[i].z<1),seen=new Set();
   ids.forEach(i=>{if(seen.has(i))return;const g=[i];seen.add(i);for(let k=0;k<g.length;k++)ids.forEach(j=>{if(seen.has(j))return;const lim=was.some(o=>o.includes(j)&&o.includes(g[k]))?46:34;if(Math.hypot(pos[j].x-pos[g[k]].x,pos[j].y-pos[g[k]].y)<lim){seen.add(j);g.push(j)}});if(g.length>1)G.push(g)})}
  this.pins.forEach(p=>{p.tucked=false});G.forEach(g=>{g.lead=g.find(i=>this.pins[i].on);if(g.lead==null)g.lead=g[0];g.forEach(i=>{this.pins[i].tucked=i!==g.lead})});
  if(JSON.stringify(G)!==JSON.stringify(was))this.dirty=1;return this._gr=G}
 placeLabels(){
  const W=this.w,H=this.h,m=6;
  const cr=this.canvas.getBoundingClientRect(),s=cr.width/W||1,avoid=[...document.querySelectorAll('.hud,.gctl,.eng-pill,.dtour,.dtour-min')].map(e=>e.getBoundingClientRect()).filter(r=>r.width>0).map(r=>({l:(r.left-cr.left)/s,t:(r.top-cr.top)/s,r:(r.right-cr.left)/s,b:(r.bottom-cr.top)/s}));
  const pos=this.screen();
  const groups=this.clusters&&this.clusters.length?this.groups(pos):[],taken=new Set();
  groups.slice(0,this.clusters?this.clusters.length:0).forEach((g,k)=>{const el=this.clusters[k],t=this.trip,S=t.stops,all=g.length===this.pins.length-1&&t.region,first=(S[g.find(i=>S[i-1].kind!=='hub')-1]||S[g[0]-1]).name,name=all?t.region:first+' and '+(g.length-1)+' more',sub=g.length+(t.fan?' places':' stops')+' · Zoom in';
   if(el._n!==name+sub){el._n=name+sub;el.querySelector('.lic').textContent=g.length;el.querySelector('b').textContent=name;el.querySelector('.sub').textContent=sub;el.setAttribute('aria-label','Zoom in to '+g.length+(t.fan?' places: ':' stops: ')+g.map(i=>S[i-1].name).join(', '))}
   el._g=g;el.classList.toggle('on',g.some(i=>this.pins[i].on));g.forEach(i=>taken.add(i))});
  (this.clusters||[]).forEach((el,k)=>{if(!el)return;if(!groups[k]){el.style.opacity=0;el.style.pointerEvents='none';el.tabIndex=-1;el.setAttribute('aria-hidden','true')}else{el.tabIndex=0;el.removeAttribute('aria-hidden')}});
  this.labels.forEach((el,i)=>{if(el&&taken.has(i)){el.style.opacity=0;el.style.pointerEvents='none'}});
  const spots=pos.map((o,i)=>o.f>.05&&o.z<1&&!this.pins[i].tucked?{l:o.x-9,t:o.y-9,r:o.x+9,b:o.y+9}:null).filter(Boolean);
  const placed=[],order=groups.map((g,k)=>({i:g.lead,el:this.clusters[k],p:{on:true,rev:Math.max(...g.map(i=>this.pins[i].rev))}})).concat(this.pins.map((p,i)=>({i,p,el:this.labels[i]})).filter(o=>!taken.has(o.i)).sort((a,b)=>(b.p.on?1:0)-(a.p.on?1:0)));
  order.forEach(({i,p,el})=>{if(!el)return;const{x,y,f,z}=pos[i],ow=el.offsetWidth||180,oh=el.offsetHeight||48,g=p.on?17:13;
   const fitIn=(a,b)=>[clamp(a,m,Math.max(m,W-ow-m)),clamp(b,m,Math.max(m,H-oh-m))];
   const hits=(q,list)=>list.reduce((t,o)=>t+Math.max(0,Math.min(q[0]+ow,o.r)-Math.max(q[0],o.l))*Math.max(0,Math.min(q[1]+oh,o.b)-Math.max(q[1],o.t)),0);
   const L=x-g-ow,R=x+g,U=y-oh-6,D=y+6,M=y-oh/2,C=x-ow/2,near=[[R,U],[L,U],[R,D],[L,D],[R,M],[L,M],[C,y-oh-g],[C,y+g]];
   avoid.forEach(o=>near.push([o.r+8,U],[o.l-ow-8,U],[R,o.b+8],[L,o.b+8],[R,o.t-oh-8],[L,o.t-oh-8]));
   const gap=q=>Math.hypot(Math.max(q[0]-x,0,x-q[0]-ow),Math.max(q[1]-y,0,y-q[1]-oh)),only=W<480&&H<420&&this.active>=0&&!p.on;
   const on=f>.08&&z<1&&x>-20&&x<W+20&&y>-20&&y<H+40&&p.rev>.05;let best=null,bc=1e9,bk=0;
   if(on&&!only)near.forEach((q0,k)=>{const q=fitIn(q0[0],q0[1]),far=Math.hypot(q[0]-q0[0],q[1]-q0[1]);if(!p.on&&gap(q)>48)return;const c=hits(q,avoid)*50+hits(q,placed)*20+hits(q,spots)*(p.on?60:20)+far*2+(k>7?Math.hypot(q[0]+ow/2-x,q[1]+oh/2-y)*.6+40:k*6)-(el._k===k?8:0);if(c<bc){bc=c;best=q;bk=k}});
   let op=0,lx=x,ly=y;if(best){[lx,ly]=best;el._k=bk;const clear=!hits(best,placed)&&(p.on||(!hits(best,avoid)&&!hits(best,spots)));if(clear){op=Math.min(1,(f-.08)*5)*p.rev;placed.push({l:lx-2,t:ly-2,r:lx+ow+2,b:ly+oh+2})}}
   if(op>0)el.style.transform=`translate(${lx.toFixed(1)}px,${ly.toFixed(1)}px)`;el.style.opacity=op;el.style.pointerEvents=op>.5?'auto':'none'})}
}

/* For browsers without 3D graphics: the same Earth image as a flat map, with the same trips, labels and controls. */
class FlatMap{
 constructor(canvas,opt){opt=Object.assign({base:'earth/'},opt||{});this.canvas=canvas;this.flat=true;this.x=canvas.getContext('2d');if(!this.x)throw new Error('No canvas support');this.rm=window.matchMedia?window.matchMedia('(prefers-reduced-motion: reduce)'):{matches:false};
  this.cur={rx:.6,ry:1.2,alt:2.7};this.tgt={...this.cur};this.vel={x:0,y:0};this.fitAlt=2.7;this.pins=[];this.legs=[];this.labels=[];this.active=-1;this.idle=0;this.tiles=new Map();
  /* the stored image is lighter than it should look: darken it once */
  this.dark=(im,max)=>{const c=document.createElement('canvas'),k=Math.min(1,max/im.width);c.width=im.width*k;c.height=im.height*k;const x=c.getContext('2d');x.drawImage(im,0,0,c.width,c.height);const d=x.getImageData(0,0,c.width,c.height),q=new Uint8ClampedArray(256).map((_,i)=>Math.pow(i/255,1.5)*255);for(let i=0;i<d.data.length;i++)if(i%4<3)d.data[i]=q[d.data[i]];x.putImageData(d,0,0);return c};
  this.base=opt.base;fetch(opt.base+'tiles.json').then(r=>r.ok?r.json():null).then(j=>{this.tileList=j;this.dirty=1}).catch(()=>{});
  const im=new Image();im.onload=()=>{this.map=this.dark(im,2048);this.texOn=true;this.dirty=1};im.src=opt.base+'globe.webp';
  this.stop=()=>{this.tween=null;this.tgt={...this.cur};this.idle=0};Globe.prototype.bind.call(this);
  this.ro=new ResizeObserver(()=>this.resize());this.ro.observe(canvas);this.resize();this.last=performance.now();this.loop=this.loop.bind(this);requestAnimationFrame(this.loop)}
 resize(){const w=this.canvas.clientWidth,h=this.canvas.clientHeight,r=Math.min(window.devicePixelRatio||1,2);if(!w||!h)return;this.canvas.width=w*r;this.canvas.height=h*r;this.pr=r;this.w=w;this.h=h;this.dirty=1}
 setMode(){}setMood(){}
 clearRoute(){this.pins=[];this.legs=[]}
 setTrip(t){this.trip=t;this.pins=[t.origin].concat(t.stops||[]).map((p,i)=>({lat:p.lat,lon:p.lon,n:v3(p.lat,p.lon),home:i===0,rev:1}));this.legs=this.pins.slice(1).map((b,i)=>{const a=(t.fan?this.pins[0]:this.pins[i]).n,g=a.angleTo(b.n),P=[];if(g>1e-5)for(let k=0;k<=64;k++){const u=k/64,q=toLL(a.clone().multiplyScalar(Math.sin((1-u)*g)/Math.sin(g)).add(b.n.clone().multiplyScalar(Math.sin(u*g)/Math.sin(g))));P.push(q)}return{P,to:i+1,p:1}});this.setActive(this.active)}
 setActive(i){this.active=i;this.pins.forEach((p,k)=>{p.on=k===i});this.dirty=1}
 /* degrees to pixels: the same framing as the globe at the same distance */
 scale(){return this.h/Math.min(178,2*this.cur.alt*TAN/D2R*1.05)}
 at(la,lo){const k=this.scale(),dx=((lo+this.cur.ry/D2R+180)%360+360)%360-180;return[this.w/2+dx*k,this.h/2-(la-this.cur.rx/D2R)*k]}
 screen(){return this.pins.map(p=>{const[x,y]=this.at(p.lat,p.lon);return{x,y,f:1,z:0}})}
 loop(now){requestAnimationFrame(this.loop);if(document.hidden||!this.w||this.paused){this.last=now;return}const dt=Math.min((now-this.last)/1000,.05);this.last=now;const w=this.tween,c=this.cur,t=this.tgt;
  if(w){w.t=Math.min(1,w.t+dt/w.dur);const e=ease(w.t);c.rx=mix(w.a.rx,w.b.rx,e);c.ry=mix(w.a.ry,w.b.ry,e);c.alt=Math.exp(mix(Math.log(w.a.alt),Math.log(w.b.alt),e))+w.lift*Math.pow(Math.sin(Math.PI*w.t),2);if(w.t>=1)this.tween=null}else{c.rx=t.rx;c.ry=t.ry;c.alt+=(t.alt-c.alt)*(this.rm.matches?1:1-Math.exp(-dt*6))}
  const key=[c.rx,c.ry,c.alt.toFixed(4),this.w,this.h,this.active,this.labels.length].join();if(key===this._key&&!this.dirty)return;this._key=key;this.dirty=0;this.draw();if(this.labels.length)this.placeLabels()}
 draw(){const x=this.x,W=this.w,H=this.h,k=this.scale();x.setTransform(this.pr,0,0,this.pr,0,0);x.fillStyle='#0B1219';x.fillRect(0,0,W,H);if(this.map){const w=360*k,top=this.at(90,0)[1];let l=this.at(0,-180)[0];l=((l%w)+w)%w-w;for(;l<W;l+=w)x.drawImage(this.map,l,top,w,180*k);if(this.tileList&&k*45>700)this.tileList.forEach(t=>{const[i,j]=t.split('_').map(Number),s=45*k,y=this.at(90-j*45,0)[1];let u=this.at(0,-180+i*45)[0];if(u>W)u-=w;if(u+s<0)u+=w;if(u>W||u+s<0||y>H||y+s<0)return;const e=this.tiles.get(t);if(e){if(e.c)x.drawImage(e.c,11,11,2025,2025,u,y,s+.5,s+.5);return}if(this.tiles.size>6)this.tiles.clear();const n={};this.tiles.set(t,n);const im=new Image();im.onload=()=>{n.c=this.dark(im,2048);this.dirty=1};im.src=this.base+'t'+t+'.webp'})}
  x.lineJoin='round';this.legs.forEach(L=>{const on=L.to===this.active,path=()=>{x.beginPath();let px=null;L.P.forEach(q=>{const[a,b]=this.at(q.lat,q.lon);if(px==null||Math.abs(a-px)>W)x.moveTo(a,b);else x.lineTo(a,b);px=a});x.stroke()};x.lineWidth=5;x.strokeStyle='rgba(8,10,15,.55)';path();x.lineWidth=2;x.strokeStyle=on?LOOK.route:'rgba(242,206,150,.65)';path()});
  this.pins.map((p,i)=>i).filter(i=>!this.pins[i].tucked).sort((a,b)=>(this.pins[a].on?1:0)-(this.pins[b].on?1:0)).forEach(i=>{const p=this.pins[i],[a,b]=this.at(p.lat,p.lon),r=p.on?8:5.5;x.beginPath();x.arc(a,b,r+1.5,0,7);x.fillStyle='#0B0E14';x.fill();x.lineWidth=2;x.strokeStyle=p.on?LOOK.route:'#A98F68';x.stroke();if(!p.home){x.beginPath();x.arc(a,b,r*.45,0,7);x.fillStyle=p.on?LOOK.mark:'#C6A574';x.fill()}})}
}
['flyTo','fit','zoom','resetZoom','groups','openGroup','placeLabels'].forEach(k=>{FlatMap.prototype[k]=Globe.prototype[k]});

/* 3D where the browser can draw it, the flat map where it can't */
function Engine(canvas,opt){try{return new Globe(canvas,opt)}catch(e){console.warn('3D globe unavailable, showing the flat map.',e);return new FlatMap(canvas,opt)}}
Engine.toLL=toLL;Engine.v3=v3;Engine.Globe=Globe;Engine.FlatMap=FlatMap;
return Engine;
})();
