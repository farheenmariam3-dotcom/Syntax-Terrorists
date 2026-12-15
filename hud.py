"""
hud.py - Team Syntax Terrorists
3D "Supply Chain Neural Grid" command center for the dashboard.

Use in app.py:
    import hud
    hud.command_center()
"""
import json

import streamlit as st

import database as db

_KEYS = ["id", "name", "category", "location", "risk_level", "risk_score", "status", "risk_reasons"]


def command_center(height=760):
    """Show the live 3D supplier network. Data comes straight from the database."""
    data = {"suppliers": [{k: s[k] for k in _KEYS} for s in db.list_suppliers()],
            "stats": db.get_stats()}
    page = TEMPLATE.replace("__DATA__", json.dumps(data).replace("</", "<\\/"))
    if hasattr(st, "iframe"):          # newer Streamlit
        st.iframe(page, height=height)
    else:                               # older Streamlit
        import streamlit.components.v1 as components
        components.html(page, height=height, scrolling=False)


TEMPLATE = r"""<!DOCTYPE html>
<html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Orbitron:wght@500;700;900&family=Share+Tech+Mono&display=swap" rel="stylesheet">
<style>
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:100%;height:100%;overflow:hidden;background:#02040a;font-family:'Share Tech Mono',monospace;color:#cfe8ff}
#scene{position:absolute;inset:0}
.hud{position:absolute;pointer-events:none;z-index:5}
/* scanlines + vignette */
#fx{position:absolute;inset:0;pointer-events:none;z-index:4;
  background:repeating-linear-gradient(0deg,rgba(255,255,255,.025) 0 1px,transparent 1px 3px),
  radial-gradient(ellipse at center,transparent 55%,rgba(0,0,0,.75) 100%);}
#sweep{position:absolute;left:0;right:0;height:120px;z-index:4;pointer-events:none;
  background:linear-gradient(180deg,transparent,rgba(0,229,255,.06),transparent);animation:sweep 6s linear infinite}
@keyframes sweep{from{top:-120px}to{top:100%}}
/* corner brackets */
.corner{position:absolute;width:38px;height:38px;border:2px solid #00e5ff;z-index:6;opacity:.8}
.tl{top:12px;left:12px;border-right:none;border-bottom:none}.tr{top:12px;right:12px;border-left:none;border-bottom:none}
.bl{bottom:12px;left:12px;border-right:none;border-top:none}.br{bottom:12px;right:12px;border-left:none;border-top:none}
/* title */
#title{top:26px;left:34px}
#title .k{font-size:11px;letter-spacing:.45em;color:#ff3b5c}
#title h1{font-family:'Orbitron',sans-serif;font-weight:900;font-size:26px;letter-spacing:.08em;color:#e6f7ff;
  text-shadow:0 0 12px rgba(0,229,255,.7);position:relative}
#title h1::before,#title h1::after{content:attr(data-t);position:absolute;left:0;top:0;width:100%;overflow:hidden}
#title h1::before{color:#ff3b5c;animation:glitch 3.2s infinite steps(1);clip-path:inset(0 0 60% 0)}
#title h1::after{color:#00e5ff;animation:glitch 2.7s infinite reverse steps(1);clip-path:inset(55% 0 0 0)}
@keyframes glitch{0%,92%,100%{transform:none;opacity:0}93%{transform:translate(-3px,1px);opacity:.9}95%{transform:translate(3px,-1px);opacity:.9}97%{transform:translate(-1px,2px);opacity:.9}}
#title .live{display:inline-block;margin-top:6px;font-size:11px;letter-spacing:.3em;color:#7dd3fc}
#title .live b{display:inline-block;width:8px;height:8px;border-radius:50%;background:#ff3b5c;margin-right:8px;box-shadow:0 0 10px #ff3b5c;animation:blink 1s infinite}
@keyframes blink{50%{opacity:.2}}
/* KPIs */
#kpis{top:24px;right:34px;display:flex;gap:12px}
.kpi{width:128px;padding:10px 12px;border:1px solid rgba(0,229,255,.35);background:rgba(2,12,24,.55);
  backdrop-filter:blur(6px);clip-path:polygon(0 0,88% 0,100% 22%,100% 100%,12% 100%,0 78%);position:relative}
.kpi .l{font-size:10px;letter-spacing:.25em;color:#7dd3fc}
.kpi .v{font-family:'Orbitron';font-weight:900;font-size:30px;color:var(--c);text-shadow:0 0 14px var(--c)}
.kpi .bar{height:3px;background:rgba(255,255,255,.08);margin-top:4px}
.kpi .bar i{display:block;height:100%;width:0;background:var(--c);box-shadow:0 0 8px var(--c);transition:width 1.8s cubic-bezier(.2,.8,.2,1)}
/* radar */
#radar{left:34px;bottom:34px;width:170px;height:170px;border-radius:50%;border:1px solid rgba(0,229,255,.4);
  background:radial-gradient(circle,rgba(0,229,255,.08) 0 1px,transparent 1px) 0 0/100% 100%,
  repeating-radial-gradient(circle,transparent 0 27px,rgba(0,229,255,.18) 27px 28px),rgba(2,12,24,.5);overflow:hidden}
#radar::before{content:"";position:absolute;inset:0;border-radius:50%;
  background:conic-gradient(from 0deg,rgba(0,229,255,.55),rgba(0,229,255,0) 60deg,transparent 360deg);animation:spin 3s linear infinite}
#radar::after{content:"";position:absolute;left:50%;top:0;bottom:0;border-left:1px solid rgba(0,229,255,.25)}
@keyframes spin{to{transform:rotate(360deg)}}
.blip{position:absolute;width:6px;height:6px;border-radius:50%;transform:translate(-50%,-50%);animation:blink 1.6s infinite}
#radar-l{left:34px;bottom:212px;font-size:10px;letter-spacing:.3em;color:#7dd3fc}
/* feed */
#feed{right:34px;bottom:34px;width:330px;max-height:52%;padding:12px 14px;border:1px solid rgba(255,59,92,.4);
  background:rgba(14,2,8,.55);backdrop-filter:blur(6px);overflow:hidden}
#feed h3{font-family:'Orbitron';font-size:12px;letter-spacing:.3em;color:#ff3b5c;margin-bottom:8px}
#feed .row{font-size:12px;line-height:1.35;padding:6px 0;border-bottom:1px dashed rgba(255,255,255,.08);opacity:0;animation:fin .5s forwards}
#feed .row b{color:#fff}
@keyframes fin{from{opacity:0;transform:translateX(16px)}to{opacity:1;transform:none}}
/* legend */
#legend{left:50%;bottom:22px;transform:translateX(-50%);font-size:11px;letter-spacing:.2em;color:#7dd3fc;display:flex;gap:18px;align-items:center}
#legend span i{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:6px;box-shadow:0 0 8px currentColor}
/* tooltip + panel */
#tip{position:absolute;z-index:8;pointer-events:none;padding:8px 12px;border:1px solid #00e5ff;background:rgba(2,12,24,.85);
  font-size:12px;display:none;white-space:nowrap;box-shadow:0 0 18px rgba(0,229,255,.35)}
#panel{position:absolute;z-index:9;top:110px;right:34px;width:330px;padding:16px 18px;border:1px solid var(--c,#00e5ff);
  background:rgba(2,10,20,.9);backdrop-filter:blur(8px);transform:translateX(120%);transition:transform .45s cubic-bezier(.2,.8,.2,1);
  box-shadow:0 0 30px -6px var(--c,#00e5ff)}
#panel.on{transform:none}
#panel .x{position:absolute;right:12px;top:8px;cursor:pointer;color:#7dd3fc;font-size:16px}
#panel h2{font-family:'Orbitron';font-size:16px;color:#fff;margin:4px 0 2px}
#panel .m{font-size:11px;color:#7dd3fc;letter-spacing:.08em}
#panel .score{font-family:'Orbitron';font-weight:900;font-size:40px;color:var(--c);text-shadow:0 0 16px var(--c);margin:8px 0 2px}
#panel ul{list-style:none;margin-top:8px}
#panel li{font-size:12px;padding:5px 0 5px 12px;border-left:2px solid var(--c);margin-bottom:5px;background:rgba(255,255,255,.03)}
/* boot */
#boot{position:absolute;inset:0;z-index:20;background:#02040a;display:flex;flex-direction:column;justify-content:center;
  padding-left:12%;font-size:15px;color:#00e5ff;transition:opacity .8s}
#boot div{opacity:0;margin:4px 0}
#boot .ok{color:#22ff88}
#boot .bar{width:340px;height:4px;background:rgba(0,229,255,.15);margin-top:14px;opacity:1}
#boot .bar i{display:block;height:100%;width:0;background:#00e5ff;box-shadow:0 0 12px #00e5ff;transition:width 2.2s linear}
@media (max-width:1250px){#title h1{font-size:17px}#title .k{font-size:9px;letter-spacing:.3em}
.kpi{width:98px;padding:8px 10px}.kpi .v{font-size:22px}.kpi .l{font-size:9px;letter-spacing:.15em}
#feed{width:270px;max-height:46%}#feed .row{font-size:11px}#legend{font-size:9px;gap:10px;white-space:nowrap}
#legend span:last-child{display:none}#radar{width:130px;height:130px}#radar-l{bottom:172px}#panel{width:280px;top:96px}}
</style></head>
<body>
<div id="scene"></div><div id="fx"></div><div id="sweep"></div>
<div class="corner tl"></div><div class="corner tr"></div><div class="corner bl"></div><div class="corner br"></div>

<div class="hud" id="title"><div class="k">AUTOMOTIVE PROCUREMENT // RISK INTELLIGENCE</div>
  <h1 data-t="SUPPLY CHAIN NEURAL GRID">SUPPLY CHAIN NEURAL GRID</h1>
  <div class="live"><b></b>LIVE · <span id="clock"></span></div></div>
<div class="hud" id="kpis"></div>
<div class="hud" id="radar-l">THREAT RADAR</div>
<div class="hud" id="radar"></div>
<div class="hud" id="feed"><h3>⚠ LIVE RISK FEED</h3><div id="feedrows"></div></div>
<div class="hud" id="legend">
  <span style="color:#22ff88"><i style="background:#22ff88"></i>LOW</span>
  <span style="color:#ffb020"><i style="background:#ffb020"></i>MEDIUM</span>
  <span style="color:#ff3b5c"><i style="background:#ff3b5c"></i>HIGH</span>
  <span>· DRAG TO ROTATE · SCROLL TO ZOOM · CLICK A NODE</span></div>
<div id="tip"></div>
<div id="panel"><span class="x" id="px">✕</span><div id="pbody"></div></div>
<div id="boot"><div>&gt; BOOTING SUPPLIER RISK ENGINE v2.6 ...</div><div>&gt; CONNECTING TO PROCUREMENT DATABASE ... <span class="ok">OK</span></div>
<div id="bootn">&gt; LOADING SUPPLIER NODES ... <span class="ok">OK</span></div><div>&gt; CALIBRATING RISK MATRIX ... <span class="ok">OK</span></div>
<div class="ok">&gt; ACCESS GRANTED</div><div class="bar"><i id="bootbar"></i></div></div>

<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js",
"three/addons/":"https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"}}</script>
<script type="module">
import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';

const DATA = __DATA__;
const esc = v => String(v ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const S = DATA.suppliers.map(s => ({...s, name: esc(s.name), location: esc(s.location), category: esc(s.category), status: esc(s.status), risk_reasons: (s.risk_reasons||[]).map(esc)})), ST = DATA.stats;
const COL = {Low:0x22ff88, Medium:0xffb020, High:0xff3b5c};
const CSS = {Low:'#22ff88', Medium:'#ffb020', High:'#ff3b5c'};
const CATS = ['Raw Materials','Spare Parts','Electronic Components','Other'];

/* ---------- boot sequence ---------- */
const boot = document.getElementById('boot');
document.getElementById('bootn').innerHTML = `&gt; LOADING ${S.length} SUPPLIER NODES ... <span class="ok">OK</span>`;
[...boot.children].forEach((d,i)=>setTimeout(()=>d.style.opacity=1, 250+i*330));
setTimeout(()=>document.getElementById('bootbar').style.width='100%', 300);
setTimeout(()=>{boot.style.opacity=0; setTimeout(()=>boot.remove(),800); startHud();}, 2700);

/* ---------- clock ---------- */
setInterval(()=>document.getElementById('clock').textContent = new Date().toLocaleTimeString(), 1000);

/* ---------- three.js scene ---------- */
const el = document.getElementById('scene');
const W = ()=>el.clientWidth, H = ()=>el.clientHeight;
const renderer = new THREE.WebGLRenderer({antialias:true});
renderer.setPixelRatio(Math.min(devicePixelRatio,2)); renderer.setSize(W(),H());
el.appendChild(renderer.domElement);
const scene = new THREE.Scene(); scene.fog = new THREE.FogExp2(0x02040a, 0.012);
const camera = new THREE.PerspectiveCamera(55, W()/H(), 0.1, 1000); camera.position.set(0, 26, 58);
const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true; controls.autoRotate = true; controls.autoRotateSpeed = 0.6;
controls.maxDistance = 120; controls.minDistance = 14; controls.maxPolarAngle = Math.PI*0.49;

const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
composer.addPass(new UnrealBloomPass(new THREE.Vector2(W(),H()), 0.85, 0.5, 0.1));

// seeded random so the layout is stable
let seed = 7; const rnd = ()=>{seed=(seed*16807)%2147483647; return (seed-1)/2147483646;};

// stars
{const g=new THREE.BufferGeometry(), n=1800, p=new Float32Array(n*3);
 for(let i=0;i<n;i++){const r=150+rnd()*250, t=rnd()*Math.PI*2, f=Math.acos(2*rnd()-1);
  p[i*3]=r*Math.sin(f)*Math.cos(t); p[i*3+1]=Math.abs(r*Math.cos(f)); p[i*3+2]=r*Math.sin(f)*Math.sin(t);}
 g.setAttribute('position',new THREE.BufferAttribute(p,3));
 scene.add(new THREE.Points(g,new THREE.PointsMaterial({color:0x9bdcff,size:0.7,transparent:true,opacity:.7})));}

// floor grid + polar rings
const grid = new THREE.GridHelper(240, 96, 0x0a4a66, 0x072233); grid.position.y=-6; scene.add(grid);
const polar = new THREE.PolarGridHelper(34, 16, 6, 64, 0x0b5d80, 0x0b5d80); polar.position.y=-5.95; scene.add(polar);

// factory core
const core = new THREE.Group(); scene.add(core);
const coreMesh = new THREE.Mesh(new THREE.IcosahedronGeometry(3.4,1), new THREE.MeshBasicMaterial({color:0xff3b5c,wireframe:true}));
core.add(coreMesh);
core.add(new THREE.Mesh(new THREE.SphereGeometry(1.7,32,32), new THREE.MeshBasicMaterial({color:0xffffff})));
const rings=[];
[[5.2,0x00e5ff,0.6],[6.6,0xff3b5c,-0.4],[8,0x00e5ff,0.25]].forEach(([r,c,s],i)=>{
  const m=new THREE.Mesh(new THREE.TorusGeometry(r,0.045,8,140),new THREE.MeshBasicMaterial({color:c,transparent:true,opacity:.85}));
  m.rotation.x=Math.PI/2+i*0.5; m.rotation.y=i*0.7; m.userData.s=s; core.add(m); rings.push(m);});
// core beam
const beam = new THREE.Mesh(new THREE.CylinderGeometry(0.05,0.35,60,16,1,true),
  new THREE.MeshBasicMaterial({color:0xff3b5c,transparent:true,opacity:.12,side:THREE.DoubleSide}));
beam.position.y=27; scene.add(beam);

// label sprites
function label(text, color, size=1){
  const c=document.createElement('canvas'); c.width=1024; c.height=96; const x=c.getContext('2d');
  x.font='700 40px Orbitron, sans-serif'; x.fillStyle=color; x.textAlign='center'; x.shadowColor=color; x.shadowBlur=14;
  x.fillText(text,512,62);
  const s=new THREE.Sprite(new THREE.SpriteMaterial({map:new THREE.CanvasTexture(c),transparent:true,depthWrite:false}));
  s.scale.set(20*size,1.9*size,1); return s;}
const coreLabel = label('ASSEMBLY CORE','#ff8fa3',0.9); coreLabel.position.y=6.2; scene.add(coreLabel);

// glow texture
const glowTex = (()=>{const c=document.createElement('canvas');c.width=c.height=128;const x=c.getContext('2d');
  const g=x.createRadialGradient(64,64,0,64,64,64);g.addColorStop(0,'rgba(255,255,255,1)');g.addColorStop(.25,'rgba(255,255,255,.5)');
  g.addColorStop(1,'rgba(255,255,255,0)');x.fillStyle=g;x.fillRect(0,0,128,128);return new THREE.CanvasTexture(c);})();

// supplier nodes
const nodes=[], packets=[], pickables=[];
const byCat = {}; S.forEach(s=>{(byCat[s.category]||(byCat[s.category]=[])).push(s);});
CATS.forEach((cat,ci)=>{
  const list = byCat[cat]||[]; const ang = ci*Math.PI/2 + Math.PI/4; const R = 24;
  const cx=Math.cos(ang)*R, cz=Math.sin(ang)*R;
  const cl = label(cat.toUpperCase(),'#7dd3fc',0.8); cl.position.set(cx*1.25, 9, cz*1.25); scene.add(cl);
  const ring = new THREE.Mesh(new THREE.RingGeometry(7.2,7.35,64), new THREE.MeshBasicMaterial({color:0x00e5ff,transparent:true,opacity:.35,side:THREE.DoubleSide}));
  ring.rotation.x=-Math.PI/2; ring.position.set(cx,-5.9,cz); scene.add(ring);
  list.forEach((s,i)=>{
    const a = i/Math.max(list.length,1)*Math.PI*2 + rnd()*0.4, r = 2.5+rnd()*4.2;
    const pos = new THREE.Vector3(cx+Math.cos(a)*r, -1+rnd()*7, cz+Math.sin(a)*r);
    const col = COL[s.risk_level]||0x00e5ff, size = 0.45+(s.risk_score/100)*0.7;
    const m = new THREE.Mesh(new THREE.OctahedronGeometry(size,0), new THREE.MeshBasicMaterial({color:col}));
    m.position.copy(pos); m.userData = {s, base:size, phase:rnd()*6}; scene.add(m); nodes.push(m); pickables.push(m);
    const g = new THREE.Sprite(new THREE.SpriteMaterial({map:glowTex,color:col,transparent:true,blending:THREE.AdditiveBlending,depthWrite:false,opacity:.9}));
    g.scale.setScalar(size*3.2); m.add(g);
    // stem to floor
    const stem = new THREE.Line(new THREE.BufferGeometry().setFromPoints([pos, new THREE.Vector3(pos.x,-6,pos.z)]),
      new THREE.LineBasicMaterial({color:col,transparent:true,opacity:.18})); scene.add(stem);
    // supply line to core
    const mid = pos.clone().multiplyScalar(0.5); mid.y += 9+rnd()*5;
    const curve = new THREE.QuadraticBezierCurve3(pos, mid, new THREE.Vector3(0,0,0));
    const line = new THREE.Line(new THREE.BufferGeometry().setFromPoints(curve.getPoints(48)),
      new THREE.LineBasicMaterial({color:col,transparent:true,opacity:s.risk_level==='High'?.55:.28}));
    scene.add(line); m.userData.line=line;
    const n = s.risk_level==='High'?1:3;
    for(let k=0;k<n;k++){
      const p = new THREE.Sprite(new THREE.SpriteMaterial({map:glowTex,color:col,transparent:true,blending:THREE.AdditiveBlending,depthWrite:false}));
      p.scale.setScalar(0.9); p.userData={curve,t:k/n+rnd()*0.2,speed:0.08+(1-s.risk_score/100)*0.22}; scene.add(p); packets.push(p);}
    if(s.risk_level==='High'){
      const hr = new THREE.Mesh(new THREE.RingGeometry(size*1.6,size*1.8,40), new THREE.MeshBasicMaterial({color:0xff3b5c,transparent:true,side:THREE.DoubleSide}));
      hr.userData.alarm=true; m.add(hr); m.userData.alarm=hr;}
  });
});

/* ---------- interaction ---------- */
const ray=new THREE.Raycaster(), mouse=new THREE.Vector2(), tip=document.getElementById('tip');
let hovered=null, focus=null;
renderer.domElement.addEventListener('pointermove',e=>{
  const r=renderer.domElement.getBoundingClientRect(); mouse.x=((e.clientX-r.left)/r.width)*2-1; mouse.y=-((e.clientY-r.top)/r.height)*2+1;
  ray.setFromCamera(mouse,camera); const hit=ray.intersectObjects(pickables,false)[0];
  hovered = hit?hit.object:null; renderer.domElement.style.cursor=hovered?'pointer':'grab';
  if(hovered){const s=hovered.userData.s; tip.style.display='block'; tip.style.left=(e.clientX+16)+'px'; tip.style.top=(e.clientY+12)+'px';
    tip.innerHTML=`<b style="color:${CSS[s.risk_level]}">${s.name}</b><br>${s.risk_level.toUpperCase()} RISK · ${s.risk_score}/100 · ${s.status}`;}
  else tip.style.display='none';});
renderer.domElement.addEventListener('click',()=>{ if(hovered) openPanel(hovered); });
document.getElementById('px').onclick=()=>{document.getElementById('panel').classList.remove('on'); focus=null; controls.autoRotate=true;};
function openPanel(m){
  const s=m.userData.s, p=document.getElementById('panel'); focus=m; controls.autoRotate=false;
  p.style.setProperty('--c',CSS[s.risk_level]);
  document.getElementById('pbody').innerHTML=`<div class="m">NODE #${s.id} · ${s.category.toUpperCase()}</div><h2>${s.name}</h2>
   <div class="m">📍 ${s.location||'—'} · STATUS: ${s.status.toUpperCase()}</div>
   <div class="score">${s.risk_score}<span style="font-size:16px"> /100 · ${s.risk_level.toUpperCase()}</span></div>
   <div class="m">RISK ANALYSIS</div><ul>${(s.risk_reasons||[]).map(r=>`<li>${r}</li>`).join('')}</ul>`;
  p.classList.add('on');}

/* ---------- HUD widgets ---------- */
function startHud(){
  const total=ST.total||1;
  const k=[['TOTAL',ST.total,'#00e5ff',1],['APPROVED',ST.approved,'#22ff88',ST.approved/total],
           ['PENDING',ST.pending,'#ffb020',ST.pending/total],['HIGH RISK',ST.high_risk,'#ff3b5c',ST.high_risk/total]];
  const box=document.getElementById('kpis');
  box.innerHTML=k.map(([l,v,c,f],i)=>`<div class="kpi" style="--c:${c}"><div class="l">${l}</div><div class="v" data-v="${v}">0</div><div class="bar"><i data-f="${f}"></i></div></div>`).join('');
  box.querySelectorAll('.v').forEach(v=>{const end=+v.dataset.v, t0=performance.now();
    const step=t=>{const q=Math.min(1,(t-t0)/1600); v.textContent=Math.round(end*(1-Math.pow(1-q,3))); if(q<1) requestAnimationFrame(step);}; requestAnimationFrame(step);});
  setTimeout(()=>box.querySelectorAll('.bar i').forEach(b=>b.style.width=(b.dataset.f*100)+'%'),100);
  // radar blips
  const rad=document.getElementById('radar');
  S.forEach(s=>{const a=rnd()*Math.PI*2, d=(1-s.risk_score/100)*0.42+0.06;
    const b=document.createElement('div'); b.className='blip'; b.style.left=(50+Math.cos(a)*d*100)+'%'; b.style.top=(50+Math.sin(a)*d*100)+'%';
    b.style.background=CSS[s.risk_level]; b.style.boxShadow=`0 0 8px ${CSS[s.risk_level]}`; b.style.animationDelay=(rnd()*1.6)+'s'; rad.appendChild(b);});
  // feed
  const risky=S.filter(s=>s.risk_level!=='Low').sort((a,b)=>b.risk_score-a.risk_score);
  const rows=document.getElementById('feedrows'); let i=0;
  const push=()=>{ if(!risky.length) return; const s=risky[i++%risky.length];
    const d=document.createElement('div'); d.className='row';
    d.innerHTML=`<span style="color:${CSS[s.risk_level]}">[${s.risk_level.toUpperCase()} ${s.risk_score}]</span> <b>${s.name}</b><br><span style="color:#8fb3c9">${(s.risk_reasons||[''])[0]}</span>`;
    rows.prepend(d); while(rows.children.length>7) rows.lastChild.remove(); };
  for(let j=0;j<4;j++) setTimeout(push, j*250); setInterval(push, 2600);
}

/* ---------- animate ---------- */
const clock=new THREE.Clock();
function tick(){
  const t=clock.getElapsedTime(), dt=clock.getDelta?0.016:0.016;
  coreMesh.rotation.y=t*0.4; coreMesh.rotation.x=t*0.15; coreMesh.scale.setScalar(1+Math.sin(t*2)*0.05);
  rings.forEach(r=>{r.rotation.z+=r.userData.s*0.01;});
  beam.material.opacity=0.08+Math.sin(t*3)*0.05;
  nodes.forEach(m=>{const u=m.userData; m.rotation.y=t*0.8+u.phase; m.position.y+=Math.sin(t*1.2+u.phase)*0.004;
    if(u.alarm){const k=(t*1.2+u.phase)%1; u.alarm.scale.setScalar(1+k*1.3); u.alarm.material.opacity=1-k; u.alarm.lookAt(camera.position);}
    const sc = (m===hovered||m===focus)?1.6:1; m.scale.lerp(new THREE.Vector3(sc,sc,sc),0.15);});
  packets.forEach(p=>{const u=p.userData; u.t=(u.t+u.speed*0.016)%1; p.position.copy(u.curve.getPoint(u.t));});
  if(focus){controls.target.lerp(focus.position,0.06);} else {controls.target.lerp(new THREE.Vector3(0,0,0),0.04);}
  controls.update(); composer.render(); requestAnimationFrame(tick);}
tick();
addEventListener('resize',()=>{camera.aspect=W()/H(); camera.updateProjectionMatrix(); renderer.setSize(W(),H()); composer.setSize(W(),H());});
</script></body></html>
"""
