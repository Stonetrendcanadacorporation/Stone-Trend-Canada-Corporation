{
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
const RM=matchMedia('(prefers-reduced-motion: reduce)').matches;
const BASE='';
document.getElementById('yr').textContent=new Date().getFullYear();

// nav
const nav=$('#nav'),mb=$('#mb'),hd=$('#hd');
const closeAll=except=>$$('#nav .tl').forEach(b=>{if(b!==except){b.setAttribute('aria-expanded','false');$('#'+b.getAttribute('aria-controls')).classList.remove('open')}});
$$('#nav .tl').forEach(b=>b.addEventListener('click',e=>{e.stopPropagation();const o=b.getAttribute('aria-expanded')!=='true';closeAll(b);b.setAttribute('aria-expanded',o);$('#'+b.getAttribute('aria-controls')).classList.toggle('open',o)}));
document.addEventListener('click',e=>{if(!e.target.closest('#nav'))closeAll()});
document.addEventListener('keydown',e=>{if(e.key==='Escape'){closeAll();nav.classList.remove('open');mb.setAttribute('aria-expanded','false')}});
mb.addEventListener('click',()=>{const o=nav.classList.toggle('open');mb.setAttribute('aria-expanded',o)});
nav.addEventListener('click',e=>{if(e.target.closest('a')){closeAll();nav.classList.remove('open');mb.setAttribute('aria-expanded','false')}});

// footer directory: open on wide screens, collapsible on phones
const fq=matchMedia('(max-width:900px)');
const setF=()=>$$('.fcol').forEach(d=>{d.open=!fq.matches});setF();fq.addEventListener('change',setF);
$$('.fcol summary').forEach(s=>s.addEventListener('click',e=>{if(!fq.matches)e.preventDefault()}));

// quote prefill
const syncOther=()=>{const on=$('#pt').value==='Other'||!!document.querySelector('#f input[type=checkbox][name=project-type][value=Other]:checked');$('#oth').hidden=!on};$('#pt').addEventListener('change',syncOther);document.querySelectorAll('#f input[name=project-type]').forEach(i=>i.addEventListener('change',syncOther));$('#bud').addEventListener('change',()=>{$('#budc').hidden=$('#bud').value!=='Custom amount'});
const setPT=v=>{const sel=$('#pt');if([...sel.options].some(o=>o.value===v))sel.value=v};
document.addEventListener('click',e=>{const a=e.target.closest('[data-pt]');if(a)setPT(a.dataset.pt)});
document.addEventListener('click',e=>{const a=e.target.closest('[data-req]');if(!a)return;const d=document.querySelector('#f textarea[name=details]');if(d&&(!d.value||/^Request type:/.test(d.value)))d.value='Request type: '+a.dataset.req+'\n'});
// Arrive from a product page ("Request a quote"): ?product=Name&material=Quartz pre-fills the form
try{const q=new URLSearchParams(location.search),pr=q.get('product'),mt=q.get('material'),pt=q.get('type');
  if(pr)$('#prod').value=pr.slice(0,400);
  if(mt){const m=$('#mat');if([...m.options].some(o=>o.value===mt||o.text===mt)){const o=[...m.options].find(o=>o.value===mt||o.text===mt);m.value=o.value}}
  if(pt)setPT(pt);
  const dt=q.get('details');if(dt){const d=document.querySelector('#f textarea[name=details]');if(d&&!d.value)d.value=dt.slice(0,1500)}}catch(e){}
// commercial details: open the optional block for commercial projects; typing in it selects the project type
{const cd=$('#cdet'),sync=()=>{if($('#pt').value==='Commercial project')cd.open=true};$('#pt').addEventListener('change',sync);sync();
document.addEventListener('click',e=>{if(e.target.closest('[data-pt]'))setTimeout(sync,0)});
cd.addEventListener('input',e=>{if(!$('#pt').value&&e.target.value)setPT('Commercial project')})}

// footer stars
{const c=$('#fstars'),x=c.getContext('2d');const draw=()=>{c.width=c.clientWidth;c.height=c.clientHeight;let s=11;const r=()=>(s=(s*16807)%2147483647)/2147483647;for(let i=0;i<Math.round(c.width/7);i++){const a=.15+r()*.55;x.fillStyle=`rgba(245,242,235,${a})`;const z=r()<.06?1.6:.9;x.fillRect(r()*c.width,r()*c.height,z,z)}};draw();addEventListener('resize',draw)}

// form. A quick sum, a hidden trap field and a minimum fill time filter basic bots here; api/send-form.js does the real checking.
const f=$('#f'),msg=$('#msg'),cap=$('#cap'),T0=Date.now();let capAns=0;
const rnd=n=>{const a=new Uint32Array(1);crypto.getRandomValues(a);return a[0]%n};
const newCap=()=>{const x=2+rnd(8),y=2+rnd(8);if(rnd(2)){capAns=x+y;$('#capq').textContent=x+' + '+y}else{const hi=Math.max(x,y),lo=Math.min(x,y);capAns=hi-lo;$('#capq').textContent=hi+' − '+lo}};newCap();
const EMAIL='info@stonetrendcanada.com';
const cfold=t=>{const rows=[...document.querySelectorAll('#cdet [data-c]')].map(i=>[i.dataset.c,(i.value||'').trim()]).filter(r=>r[1]);if(!rows.length)return t;return 'Commercial project details:\n'+rows.map(r=>'- '+r[0]+': '+r[1]).join('\n')+(t&&t.trim()?'\n\nProject details:\n'+t.trim():'')};
f.addEventListener('formdata',e=>{const t=f.elements.details?f.elements.details.value:'';const r=cfold(t);if(r!==t)e.formData.set('details',r);try{const a=window.stTrack&&window.stTrack.attribution();if(a)for(const k in a)e.formData.set('src_'+k,a[k])}catch(_){}});
const quoteRef=()=>{const d=new Date(),p=n=>String(n).padStart(2,'0'),ch='ABCDEFGHJKLMNPQRSTUVWXYZ23456789',b=new Uint8Array(4);crypto.getRandomValues(b);let r='';for(const x of b)r+=ch[x%ch.length];return 'ST-'+String(d.getFullYear()).slice(2)+p(d.getMonth()+1)+p(d.getDate())+'-'+r};
const mailto=()=>{const v=n=>(f.elements[n]?f.elements[n].value:'').trim();
  const body=['Project submission from Stone Trend website','','Name: '+v('name'),'Phone: '+v('phone'),'Email: '+v('email'),'City or postal code: '+v('location'),'Project type: '+[...new Set(new FormData(f).getAll('project-type'))].filter(Boolean).join(', '),'Preferred material: '+v('material'),'Selected product: '+v('product'),'Timeline: '+v('timeline'),'','Project details:',cfold(v('details'))].join('\n');
  return 'mailto:'+EMAIL+'?subject='+encodeURIComponent('Stone Trend – Project submission'+(v('name')?' from '+v('name'):''))+'&body='+encodeURIComponent(body)};
const say=(t,html)=>{msg.className=t||'';if(html)msg.innerHTML=html;else msg.textContent=''};
// point at the field that needs fixing: the message shows under it, the field is marked invalid, and screen readers hear why
const NEED={name:'Please add your full name.',location:'Please add your city or postal code.','project-type':'Please choose a project type.','human-check':'Please answer the quick check.',consent:'Please tick this box so we can contact you about your project.'};
const clearBad=()=>{f.querySelectorAll('[aria-invalid]').forEach(i=>{i.removeAttribute('aria-invalid');i.removeAttribute('aria-describedby')});f.querySelectorAll('.ferr').forEach(s=>s.remove());say()};
const flag=(el,text)=>{clearBad();say('err',text);el.setAttribute('aria-invalid','true');el.setAttribute('aria-describedby','msg');
  const s=document.createElement('span');s.className='ferr';s.setAttribute('aria-hidden','true');s.textContent=text;const lab=el.closest('label');(lab.querySelector('span:not(.ferr) a')?lab.querySelector('span'):lab).appendChild(s);el.focus()};
f.addEventListener('input',e=>{if(e.target.getAttribute('aria-invalid'))clearBad()});
f.addEventListener('submit',e=>{
  e.preventDefault();
  if(f.website.value){say('ok','Thank you. Your project has been submitted.');return}
  if(Date.now()-T0<4000){say('err','Please take a moment to fill in the form, then submit again.');return}
  const bad=[...f.querySelectorAll('[required]')].find(i=>i.type==='checkbox'?!i.checked:!i.value.trim()||(i.type==='email'&&!/^\S+@\S+\.\S+$/.test(i.value)));
  clearBad();
  if(bad){flag(bad,NEED[bad.name]||'Please fill in the required fields marked *.');return}
  {const ph=f.phone.value.trim(),em=f.email.value.trim();
   if(!ph&&!em){flag(f.phone,'Please add a phone number or an email so we can reply.');return}
   if(em&&!/^\S+@\S+\.\S+$/.test(em)){flag(f.email,'That email address doesn’t look right. Please check it, or leave it blank and add a phone number.');return}
   if(ph&&ph.replace(/\D/g,'').length<7){flag(f.phone,'That phone number looks too short. Please check it, or leave it blank and add an email.');return}}
  if(cap.value.trim()!==String(capAns)){newCap();cap.value='';flag(cap,'That answer isn’t right. Here is a new question to try.');return}
  const att=$('#attachment');
  if(att&&att.files.length&&att.files[0].size>4194304){flag(att,'That file is over the 4 MB limit. Please choose a smaller file, or email it to us after you submit.');return}
  if(att&&att.files.length&&!/\.(jpe?g|png|webp|hei[cf]|gif|avif|tiff?|bmp|pdf|docx)$/i.test(att.files[0].name)){flag(att,'Please choose a photo, a PDF or a Word .docx file. Anything else you can email to us after you submit.');return}
  const ref=quoteRef();$('#qref').value=ref;
  const fd=new FormData(f);fd.delete('human-check');fd.set('form_type','quote');{const pts=[...new Set(fd.getAll('project-type'))].filter(Boolean);fd.delete('project-type');pts.forEach(t=>fd.append('project-type',t))}
  const info={details:String(fd.get('details')||''),projectType:[...new Set(fd.getAll('project-type'))].filter(Boolean).join(', '),material:String(fd.get('material')||''),contactMethod:(f.phone.value.trim()&&f.email.value.trim())?'both':f.phone.value.trim()?'phone':'email',hasAttachment:!!(att&&att.files.length)};
  const btn=f.querySelector('button[type=submit]'),label=btn.textContent;btn.disabled=true;btn.textContent='Sending…';
  fetch('/api/send-form',{method:'POST',body:fd})
    .then(r=>r.status===429?{ok:false,error:'You have sent a few requests already. Please wait ten minutes and try again, or call us at +1 (905) 512-5163.'}:r.json().then(d=>{if(r.status>=500)throw new Error('server');return d}))
    .then(d=>{btn.disabled=false;btn.textContent=label;
      if(d&&d.ok){try{window.stTrack&&window.stTrack.quoteSubmitted(info)}catch(_){}say('ok','Thank you. Your project has been submitted. Your reference number is '+ref+'. We’ll review it and get back to you shortly.');f.reset();newCap()}
      else{try{window.stTrack&&window.stTrack.quoteFailed('server')}catch(_){}say('err',(d&&d.error?d.error:'Something went wrong.')+' <a href="'+mailto()+'">Send it from your email app instead</a>')}})
    .catch(()=>{btn.disabled=false;btn.textContent=label;try{window.stTrack&&window.stTrack.quoteFailed('network')}catch(_){}say('err','We couldn’t send the form from this page. <a href="'+mailto()+'">Send it from your email app instead</a>, or email <a href="mailto:'+EMAIL+'">'+EMAIL+'</a>.')});
});

// office map (same Google Maps embed as the original site), loaded when it scrolls near the viewport
{const box=$('#mapbox');let done=false;
const load=asked=>{if(done)return;
  // visitors who declined cookies keep the address card and load the Google map only if they ask for it
  if(asked!==true&&window.stTrack&&window.stTrack.consent()==='no'){const fb=box.querySelector('.fb');if(!fb.querySelector('button')){const b=document.createElement('button');b.type='button';b.className='tlink mapgo';b.textContent='Show the Google map';b.addEventListener('click',()=>load(true));fb.appendChild(document.createElement('br'));fb.appendChild(b)}return}
  done=true;
  const fr=document.createElement('iframe');
  fr.title='Office location map';fr.loading='lazy';fr.allowFullscreen=true;fr.referrerPolicy='no-referrer-when-downgrade';
  fr.src='https://www.google.com/maps?q=Pandora+Porcelain+and+Quartz,+795+Middlefield+Rd,+Scarborough,+ON+M1V+2T9&output=embed';
  // if a host page blocks embedded maps, drop the frame so the address card underneath stays visible
  document.addEventListener('securitypolicyviolation',e=>{if(/frame|child/.test(e.violatedDirective)&&/google\./.test(e.blockedURI))fr.remove()});
  box.appendChild(fr);box.classList.add('live')};
if('IntersectionObserver' in window){const io=new IntersectionObserver(en=>{if(en.some(x=>x.isIntersecting)){io.disconnect();load()}},{rootMargin:'400px'});io.observe(box)}else load()}

// visualizer data: real products
const SL=[
 {kind:'QUARTZ',name:'Carrara Gold',mat:'Quartz',desc:'Soft beige-gold streaks running diagonally across a creamy white background in loose, parallel layers.',url:'quartz/carrara-gold-quartz-slab-toronto.html',tex:'images/redesign/white-quartz-slab-texture-soft-grey-veins.webp',r:.14},
 {kind:'MARBLE',name:'Calacatta FV',mat:'Marble',desc:'Bright white marble with bold gold and grey veins sweeping diagonally across the slab.',url:'marble/calacatta-fv-white-gold-grey-veined-marble-slab.html',tex:'images/redesign/white-calacatta-marble-slab-texture.webp',r:.16},
 {kind:'QUARTZITE',name:'Aust Dream',mat:'Quartzite',desc:'Warm beige quartzite in soft cream, with a crackled network of golden-tan veins and pale white clouding.',url:'quartzite/aust-dream-cream-gold-veined-quartzite-slab.html',tex:'images/redesign/cream-gold-quartzite-slab-texture.webp',r:.2},
 {kind:'PORCELAIN',name:'Noir Gold',mat:'Porcelain slabs & tiles',desc:'A black marble-look porcelain slab with fine, delicate gold veins.',url:'porcelain/noir-gold-black-gold-vein-porcelain-slab-ontario.html',tex:'images/redesign/black-gold-vein-porcelain-slab-texture.webp',r:.14},
 {kind:'GRANITE',name:'Via Lattea',mat:'Granite',desc:'Black granite with fine white streaks and thin veins running mostly horizontally, keeping the black dominant.',url:'granite/via-lattea-black-white-veined-granite-slab-ontario.html',tex:'images/redesign/black-granite-slab-texture-silver-veins.webp',r:.22},
 {kind:'TRAVERTINE',name:'Travertine Navona',mat:'Travertine',desc:'Soft cream-beige travertine with gentle horizontal banding and small natural pores.',url:'travertine/navona-travertine-slab-ontario.html',tex:'images/redesign/ivory-beige-travertine-slab-texture.webp',r:.45},
 {kind:'SINTERED STONE',name:'Sapphire G8034',mat:'Sintered stone',desc:'Vivid blue sintered stone with a crystal-like pattern, crossed by charcoal and gold-brown veins.',url:'sintered-stone/sapphire-blue-charcoal-gold-veined-sintered-stone-slab.html',tex:'images/redesign/blue-sapphire-sintered-stone-slab-texture.webp',r:.14},
 {kind:'ONYX & GEMSTONE',name:'Golden Aura',mat:'Onyx & gemstone',desc:'Angular crystal fragments in olive gold, bronze and deep moss green, separated by fine pale lines.',url:'onyx-gemstone/golden-aura.html',tex:'images/redesign/green-gold-onyx-slab-texture.webp',r:.1}
];
let cur=0;
function showInfo(i){
  const s=SL[i];cur=i;$('#skind').textContent=s.kind;$('#sname').textContent=s.name;$('#sdesc').textContent=s.desc;$('#slink').href=BASE+s.url;
  $$('#sw button').forEach(b=>b.setAttribute('aria-pressed',+b.dataset.i===i));
}
$('#squote').addEventListener('click',()=>{const s=SL[cur];$('#prod').value=s.name;$('#mat').value=s.mat});
let applyStone=()=>{};
$('#sw').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;showInfo(+b.dataset.i);applyStone(+b.dataset.i)});
$('#sw').addEventListener('keydown',e=>{if(e.key!=='ArrowRight'&&e.key!=='ArrowLeft')return;const bs=$$('#sw button'),i=bs.indexOf(document.activeElement);if(i<0)return;const n=bs[(i+(e.key==='ArrowRight'?1:bs.length-1))%bs.length];n.focus();n.click();e.preventDefault()});

const bar=$('#bar'),visEl=$('#visualizer');
const head=()=>{hd.classList.toggle('sc',scrollY>innerHeight*.6);bar.style.width=(100*scrollY/Math.max(1,document.documentElement.scrollHeight-innerHeight))+'%'};
addEventListener('scroll',head,{passive:true});head();

const fail=()=>document.documentElement.classList.add('no3d');
let ok=false;
try{
  if(!window.THREE)throw 0;
  const T=THREE,cv=$('#c');
  // phones sometimes refuse the first context request under memory pressure: retry with lighter settings before giving up
  const mkR=o=>{try{return new T.WebGLRenderer(Object.assign({canvas:cv},o))}catch(_){return null}};
  const R=mkR({antialias:true,powerPreference:'high-performance'})||mkR({antialias:false})||mkR({antialias:false,powerPreference:'low-power'});
  if(!R)throw 0;
  // No graphics chip (remote desktops, some old laptops): the browser would draw the 3D on the main processor, about one frame a second, and freeze the page.
  // Show the kitchen photo there instead. Add ?3d to the address to see the 3D anyway.
  let gpu='';try{const g=R.getContext(),x=g.getExtension('WEBGL_debug_renderer_info');gpu=String(g.getParameter(x?x.UNMASKED_RENDERER_WEBGL:g.RENDERER))}catch(_){}
  if(/swiftshader|llvmpipe|softpipe|software|basic render/i.test(gpu)&&!/[?&]3d\b/.test(location.search)){R.dispose();throw 0}
  let dead=false,lost=false;   // dead: the photo fallback is showing
  R.setPixelRatio(Math.min(devicePixelRatio,1.75));
  R.outputEncoding=T.sRGBEncoding;R.toneMapping=T.ACESFilmicToneMapping;R.toneMappingExposure=1.05;
  R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;
  R.shadowMap.autoUpdate=false;R.shadowMap.needsUpdate=true;   // the lamps and the kitchen never move, so the shadows are worked out once, not on every frame
  const S=new T.Scene(),cam=new T.PerspectiveCamera(50,1,.05,400);
  // night sky
  {const c=document.createElement('canvas');c.width=2;c.height=256;const g=c.getContext('2d'),l=g.createLinearGradient(0,0,0,256);
   l.addColorStop(0,'#020304');l.addColorStop(.55,'#05070a');l.addColorStop(.85,'#0b0d10');l.addColorStop(1,'#16140f');g.fillStyle=l;g.fillRect(0,0,2,256);
   const t=new T.CanvasTexture(c);t.encoding=T.sRGBEncoding;S.background=t}
  S.fog=new T.Fog(0x0a0b0d,40,140);
  // stars: many faint, few brighter
  const stars=new T.Group();
  {let s=7;const r=()=>(s=(s*16807)%2147483647)/2147483647;
   [[1400,.35,.55],[120,.8,.9]].forEach(([n,sz,op])=>{const p=new Float32Array(n*3);for(let i=0;i<n;i++){const a=r()*Math.PI*2,e=.08+r()*1.4,R_=180;p.set([Math.cos(a)*Math.cos(e)*R_,Math.sin(e)*R_,Math.sin(a)*Math.cos(e)*R_],i*3)}
    const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(p,3));stars.add(new T.Points(g,new T.PointsMaterial({color:0xf3efe6,size:sz,sizeAttenuation:true,fog:false,transparent:true,opacity:op,depthWrite:false})))});}
  S.add(stars);
  const moon=new T.Mesh(new T.SphereGeometry(3,24,16),new T.MeshBasicMaterial({color:0xe9e6dc,fog:false}));moon.position.set(-90,70,-120);S.add(moon);
  const moonL=new T.DirectionalLight(0xa9b6c6,.55);moonL.position.set(-90,70,-60);S.add(moonL);
  S.add(new T.HemisphereLight(0x8090a8,0x1a140e,.32));

  const M=(c,r=.8,m=0)=>new T.MeshStandardMaterial({color:c,roughness:r,metalness:m});
  const add=(geo,mat,x,y,z,cs=true,rs=true)=>{const o=new T.Mesh(geo,mat);o.position.set(x,y,z);o.castShadow=cs;o.receiveShadow=rs;S.add(o);return o};
  const box=(w,h,d,m,x,y,z,cs,rs)=>add(new T.BoxGeometry(w,h,d),m,x,y,z,cs,rs);

  // grounds
  const gr=new T.Mesh(new T.PlaneGeometry(400,400),M('#0c0d0e',1));gr.rotation.x=-Math.PI/2;gr.receiveShadow=true;S.add(gr);
  box(3.2,.03,16,M('#2a2826',.85),0,.015,8,false,true);
  [-1.9,1.9].forEach(x=>{for(let z=3;z<16;z+=3.2){const l=new T.Mesh(new T.CylinderGeometry(.04,.04,.14,8),new T.MeshBasicMaterial({color:0xd9b77c}));l.position.set(x,.07,z);S.add(l)}});
  const leaf=M('#0e1512',1),bark=M('#16120f',1),trees=[];
  [[-12,4],[-16,10],[-11,15],[17,1],[20,9],[19,17],[-22,-6],[23,-8],[-8,-18],[9,-20]].forEach(([x,z],i)=>{const h=3.4+(i%3);box(.25,1.2,.25,bark,x,.6,z);const c=add(new T.ConeGeometry(1.1+(i%2)*.4,h,7),leaf,x,1.2+h/2,z);trees.push(c)});

  // architecture
  const clad=M('#0f1010',.6,.1),wall=M('#ebe5da',.92),floor=M('#7b5b40',.55),goldM=M('#C9AD72',.32,1),esp=M('#2a1f18',.5);
  box(12.3,.1,12.3,floor,0,.05,-6,false,true);
  box(12.6,3.6,.3,wall,0,1.8,-12.15);
  box(.3,3.6,12.3,wall,-6.15,1.8,-6);box(.3,3.6,12.3,wall,6.15,1.8,-6);
  box(14.6,.32,15.2,clad,0,3.76,-5.2);
  box(14.6,.04,.04,goldM,0,3.6,2.38,false,false);
  box(1.4,3.6,.3,clad,-5.6,1.8,.15);box(1.4,3.6,.3,clad,5.6,1.8,.15);
  const glass=new T.Mesh(new T.PlaneGeometry(9.8,3.6),new T.MeshPhysicalMaterial({color:0xb9c6cc,transparent:true,opacity:.12,roughness:.04,metalness:.1,side:T.DoubleSide,depthWrite:false}));glass.position.set(0,1.8,.15);S.add(glass);
  [-2.45,2.45].forEach(x=>box(.05,3.6,.08,M('#111',.4,.5),x,1.8,.15,false,false));
  // soffit lights
  [-4,-1.3,1.3,4].forEach(x=>{const d=new T.Mesh(new T.CircleGeometry(.09,16),new T.MeshBasicMaterial({color:0xffe1b0}));d.rotation.x=Math.PI/2;d.position.set(x,3.59,1.4);S.add(d)});
  // side window glow


  // stone materials (one per face shape so veining keeps its scale)
  const mk=()=>new T.MeshPhysicalMaterial({color:0xe9e5de,roughness:.15,clearcoat:.55,clearcoatRoughness:.12});
  const mTop=mk(),mSide=mk(),mBack=mk(),mSplash=mk();
  const faces=[[mTop,3.5,1.4],[mSide,1.4,.9],[mBack,6.1,.72],[mSplash,6,2.45]];

  // kitchen
  box(8,.88,.66,esp,0,.44,-11.66);
  box(6.1,.05,.72,mBack,0,.905,-11.62);
  box(6,2.45,.03,mSplash,0,2.16,-11.985,false,true);
  [-3.55,3.55].forEach(x=>{box(1.1,3.38,.66,esp,x,1.69,-11.66);box(.03,1.1,.03,goldM,x+(x<0?.46:-.46),1.5,-11.31,false,false)});
  for(let x=-2.6;x<2.7;x+=1.3)box(.5,.025,.025,goldM,x,.78,-11.31,false,false);
  // floating shelf with warm light under it
  box(4.2,.05,.28,esp,0,2.25,-11.84);box(4.2,.012,.012,goldM,0,2.276,-11.70,false,false);
  const strip=new T.Mesh(new T.PlaneGeometry(4,.02),new T.MeshBasicMaterial({color:0xffcf8a}));strip.rotation.x=Math.PI/2;strip.position.set(0,2.222,-11.8);S.add(strip);
  const ul=new T.PointLight(0xffc27a,.9,4,2);ul.position.set(0,2.1,-11.6);S.add(ul);
  const ul2=new T.PointLight(0xffc27a,.5,3.4,2);ul2.position.set(0,.98,-11.7);S.add(ul2);
  // island
  box(3.3,.86,1.16,esp,0,.43,-7.5);
  box(3.5,.06,1.4,mTop,0,.89,-7.5);
  [-1.72,1.72].forEach(x=>box(.06,.86,1.4,mSide,x,.43,-7.5));
  box(1.6,.02,.02,goldM,0,.7,-6.91,false,false);
  const metal=M('#C9AD72',.4,1),seat=M('#1b1a19',.6);
  [-1,0,1].forEach(x=>{
    box(.035,.7,.035,metal,x,.35,-6.42);
    add(new T.CylinderGeometry(.2,.2,.06,24),seat,x,.72,-6.42);
    box(.01,.95,.01,metal,x,2.95,-7.5,false,false);
    const sh=new T.Mesh(new T.CylinderGeometry(.08,.2,.22,24,1,true),new T.MeshStandardMaterial({color:0xC9AD72,metalness:1,roughness:.35,side:T.DoubleSide}));sh.position.set(x,2.42,-7.5);S.add(sh);
    const b=new T.Mesh(new T.SphereGeometry(.06,16,10),new T.MeshBasicMaterial({color:0xfff0d0}));b.position.set(x,2.36,-7.5);S.add(b);
    const pl=new T.PointLight(0xffc98f,.7,5,2);pl.position.set(x,2.2,-7.5);S.add(pl)});
  const spot=new T.SpotLight(0xffd6a3,1.6,10,Math.PI/5,.6,1.5);spot.position.set(.4,3.35,-7.2);spot.target.position.set(0,.9,-7.5);spot.castShadow=true;spot.shadow.mapSize.set(1024,1024);spot.shadow.bias=-.0004;S.add(spot);S.add(spot.target);
  const room=new T.PointLight(0xfff0dc,.55,16,2);room.position.set(0,3.2,-5);S.add(room);

  // textures
  const L=new T.TextureLoader(),cache={},maxA=R.capabilities.getMaxAnisotropy();
  const fit=(base,fw,fh)=>{const t=base.clone();t.needsUpdate=true;t.encoding=T.sRGBEncoding;t.anisotropy=maxA;const k=base.image.width/base.image.height;let ru=1,rv=1;if(fw/fh>k)rv=k*fh/fw;else ru=(fw/fh)/k;t.repeat.set(ru,rv);t.offset.set((1-ru)/2,(1-rv)/2);return t};
  applyStone=i=>{const s=SL[i];const go=base=>{faces.forEach(([m,w,h])=>{if(m.map)m.map.dispose();m.map=fit(base,w,h);m.color.set(0xffffff);m.roughness=s.r;m.clearcoat=s.r>.3?.1:.55;m.needsUpdate=true})};
    if(cache[s.tex])go(cache[s.tex]);else L.load(s.tex,t=>{cache[s.tex]=t;if(cur===i)go(t)})};
  applyStone(0);

  // camera path
  const V=(x,y,z)=>new T.Vector3(x,y,z);
  const P=new T.CatmullRomCurve3([V(11,5.2,24),V(5,3,13),V(0,1.75,5),V(0,1.65,-1.4),V(2.3,1.6,-4.4),V(1.25,1.38,-6.1)]);
  const LK=new T.CatmullRomCurve3([V(-7,2.4,-3),V(-2,1.8,-4),V(0,1.5,-7),V(0,1.25,-9),V(0,1,-8.2),V(0,.92,-7.7)]);
  const END=.6,IC=V(0,.95,-7.5);   // END = the point on the path facing the island straight on; IC = the island's centre
  let tc=0,tg=0,live=false,touched=false,azT=0,elT=0,zmT=1,az=0,el=0,zm=1;
  const heroEl=document.querySelector('.hero'),pkEl=document.querySelector('.pick'),capEls=[...document.querySelectorAll('.wcap')];let CW=null;
  const rootEl=document.documentElement,clampN=(v,a,b)=>Math.min(b,Math.max(a,v));
  const psY=()=>Math.max(1,visEl.offsetTop-pkEl.offsetHeight-20);   // the scroll position where the slab picker starts to show
  const pts=new Map();let gs=null;
  const home=()=>{az-=6.2831853*Math.round(az/6.2831853);azT=0;elT=0;zmT=1};   // back to the start the short way round, however many turns were made
  const onS=()=>{const y=scrollY,top=psY();tg=clampN(y/top,0,1)*END;
    const lv=y>=top-8&&y<visEl.offsetTop+visEl.offsetHeight-innerHeight*.35;
    if(lv!==live){live=lv;rootEl.classList.toggle('stage-live',lv);if(!lv){pts.clear();gs=null;rootEl.classList.remove('stage-drag')}}
    if(y<top-8)home()};   // back up in the fly-in: the view returns to the start
  addEventListener('scroll',onS,{passive:true});
  const calcCaps=()=>{const he=heroEl.offsetTop+heroEl.offsetHeight,ps=visEl.offsetTop-pkEl.offsetHeight-20,a0=he+30,a1=ps-30,span=a1-a0;if(span<240||capEls.length<2){CW=null;return}const w=span*.44;CW={s:[[a0,a0+w],[a1-w,a1]],f:Math.min(90,w*.2)}};
  const capOp=(y,s,e,f)=>y<=s||y>=e?0:y<s+f?(y-s)/f:y>e-f?(e-y)/f:1;
  addEventListener('load',()=>{calcCaps();solveLift()});
  let tilt=0;
  const tpP=V(0,0,0),tpL=V(0,0,0),tpL2=V(0,0,0),tpI=V(0,0,0);
  const solveLift=()=>{   // how far to tilt the end view down so the island's centre sits midway between the header and the picker card
    try{const H=innerHeight,stk=visEl.querySelector('.stick'),pb=stk?parseFloat(getComputedStyle(stk).paddingBottom)||0:0,hd=document.querySelector('header'),hb=hd?hd.getBoundingClientRect().bottom:64;
      const want=(Math.max(hb,0)+(H-pb-pkEl.offsetHeight-8))/2,ndc=1-2*want/H;
      P.getPoint(END,tpP);LK.getPoint(END,tpL);
      const f=y=>{tpL2.copy(tpL);tpL2.y=y;cam.position.copy(tpP);cam.lookAt(tpL2);cam.updateMatrixWorld(true);return tpI.copy(IC).project(cam).y-ndc};
      let y0=tpL.y,y1=tpL.y-1.5,f0=f(y0),f1=f(y1);
      for(let i=0;i<5&&Math.abs(f1-f0)>1e-6;i++){const y2=y1-f1*(y1-y0)/(f1-f0);y0=y1;f0=f1;y1=y2;f1=f(y1)}
      tilt=clampN(tpL.y-y1,0,3.4)}catch(_){tilt=0}};
  const size=()=>{const w=cv.clientWidth,h=cv.clientHeight;R.setSize(w,h,false);cam.aspect=w/h;cam.fov=cam.aspect<.8?64:46;cam.updateProjectionMatrix();calcCaps();solveLift();onS()};
  addEventListener('resize',size);size();
  const pos=V(0,0,0),look=V(0,0,0);let t0=performance.now(),frames=0,skip=0;
  const loop=now=>{
    tc+=(tg-tc)*.07;az+=(azT-az)*.16;el+=(elT-el)*.16;zm+=(zmT-zm)*.16;
    if(CW){const ye=scrollY;capEls.forEach((el,i)=>{const o=Math.round(capOp(ye,CW.s[i][0],CW.s[i][1],CW.f)*100)/100;if(el._o!==o){el._o=o;el.style.opacity=o;el.style.transform='translateY('+((1-o)*12).toFixed(1)+'px)'}})}
    P.getPoint(tc,pos);LK.getPoint(tc,look);
    if(tilt)look.y-=tilt*clampN((tc-.3)/.3,0,1);   // the picker card covers the bottom of the screen: frame the island in the space above it
    if(Math.abs(az)>1e-4||Math.abs(el)>1e-4||Math.abs(zm-1)>1e-4){
      const ox=pos.x-IC.x,oz=pos.z-IC.z,a=Math.atan2(ox,oz)+az;let r=Math.hypot(ox,oz)*zm;
      if(tc>END-.03){   // all the way round, but never through a wall, the cabinets or the island
        const sn=Math.sin(a),cs=Math.cos(a);
        if(Math.abs(sn)>1e-3)r=Math.min(r,5.4/Math.abs(sn));
        if(cs<-1e-3)r=Math.min(r,(IC.z+10.7)/-cs);
        if(cs>1e-3)r=Math.min(r,(.6-IC.z)/cs);
        r=Math.max(r,2.3)}
      pos.x=IC.x+r*Math.sin(a);pos.z=IC.z+r*Math.cos(a);pos.y+=el*3;
      const lx=look.x-IC.x,lz=look.z-IC.z,c=Math.cos(az),sz=Math.sin(az);   // what it looks at turns with it
      look.x=IC.x+lx*c+lz*sz;look.z=IC.z-lx*sz+lz*c}
    cam.position.copy(pos);cam.lookAt(look);
    if(!RM){stars.rotation.y=now*.000004;trees.forEach((t,i)=>t.rotation.z=Math.sin(now*.0006+i)*.012)}
    // Full speed while the view moves. When it is still: half speed outside (stars and trees drift), 10 frames a second inside. Saves battery and keeps taps quick.
    const still=Math.abs(tg-tc)<1e-4&&Math.abs(azT-az)<1e-3&&Math.abs(elT-el)<1e-3&&Math.abs(zmT-zm)<1e-3&&frames>30;
    const draw=!still||++skip>=(tc<.5&&!RM?2:6);
    if(draw&&scrollY<visEl.offsetTop+visEl.offsetHeight){skip=0;R.render(S,cam);frames++;if(dead&&!lost)recover()}
    requestAnimationFrame(loop)};
  requestAnimationFrame(loop);
  // ---- interactive stage: starts the moment the slab picker shows ----
  const EL=[-.2,.4],ZM=[.55,1.12],SPIN=.0075;   // no limit on the turn: a full 360 is allowed
  const stageOK=t=>t&&t.closest&&t.closest('.beat,.vis')&&!t.closest('.pick,a,button,input,select,textarea,summary,label');
  const note=()=>{if(!touched){touched=true;dispatchEvent(new Event('stagetouch'))}};
  const base=()=>{const a=[...pts.values()];if(!a.length){gs=null;return}
    gs={x:a[0].x,y:a[0].y,az:azT,el:elT,zm:zmT};
    if(a.length>1){gs.d=Math.max(8,Math.hypot(a[0].x-a[1].x,a[0].y-a[1].y));gs.mx=(a[0].x+a[1].x)/2}};
  addEventListener('pointerdown',e=>{
    if(!live||(e.pointerType==='mouse'&&e.button!==0)||!stageOK(e.target))return;
    pts.set(e.pointerId,{x:e.clientX,y:e.clientY});
    try{e.target.setPointerCapture(e.pointerId)}catch(_){}
    base();if(e.pointerType==='mouse')rootEl.classList.add('stage-drag')});
  addEventListener('pointermove',e=>{
    const p=pts.get(e.pointerId);if(!p||!gs)return;p.x=e.clientX;p.y=e.clientY;
    if(pts.size===1){azT=gs.az-(p.x-gs.x)*SPIN;
      if(e.pointerType==='mouse')elT=clampN(gs.el+(p.y-gs.y)*.004,EL[0],EL[1]);
      if(Math.abs(p.x-gs.x)+Math.abs(p.y-gs.y)>6)note()}
    else{const a=[...pts.values()];zmT=clampN(gs.zm*gs.d/Math.max(8,Math.hypot(a[0].x-a[1].x,a[0].y-a[1].y)),ZM[0],ZM[1]);
      azT=gs.az-((a[0].x+a[1].x)/2-gs.mx)*SPIN;note()}});
  const lift=e=>{if(pts.delete(e.pointerId)){base();if(!pts.size)rootEl.classList.remove('stage-drag')}};
  addEventListener('pointerup',lift);addEventListener('pointercancel',lift);
  addEventListener('wheel',e=>{if(!live||!e.ctrlKey||!stageOK(e.target))return;e.preventDefault();zmT=clampN(zmT*Math.exp(e.deltaY*.01),ZM[0],ZM[1]);note()},{passive:false});
  addEventListener('dblclick',e=>{if(live&&stageOK(e.target))home()});
  let gz=1;   // Safari trackpad pinch
  addEventListener('gesturestart',e=>{if(live&&stageOK(e.target)){e.preventDefault();gz=zmT}},{passive:false});
  addEventListener('gesturechange',e=>{if(live&&stageOK(e.target)){e.preventDefault();if(pts.size<2){zmT=clampN(gz/e.scale,ZM[0],ZM[1]);note()}}},{passive:false});
  ok=true;
  // Safety net: if WebGL still has not drawn after 6 s of the page being visible with the 3D scene in view, show the photo instead.
  // The clock only runs while that is true (a tab opened in the background, or a page restored part-way down, used to
  // leave the photo on for good), and the photo steps aside again as soon as frames arrive or a lost context comes back.
  const recover=()=>{if(!dead)return;dead=false;R.shadowMap.needsUpdate=true;document.documentElement.classList.remove('no3d');size()};
  {let ms=0,last=performance.now();
   const wd=setInterval(()=>{const n=performance.now(),dt=n-last;last=n;
     if(frames){clearInterval(wd);return}
     if(document.hidden||scrollY>=visEl.offsetTop+visEl.offsetHeight)return;
     ms+=Math.min(dt,1000);
     if(ms>=6000){clearInterval(wd);dead=true;fail()}},400)}
  cv.addEventListener('webglcontextlost',e=>{e.preventDefault();lost=true;dead=true;fail()});
  cv.addEventListener('webglcontextrestored',()=>{lost=false;recover()});
}catch(e){fail()}
}
