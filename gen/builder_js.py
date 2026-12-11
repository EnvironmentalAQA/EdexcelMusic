"""Client-side paper builder (appended to site/app.js): pick topics and marks, build an exact-mark paper
from real Pearson questions (Section A) and the site's own questions (Section B)."""

JS = r"""
// ---------------------------------------------------------------- paper builder
function rngFrom(seed){let a=(seed>>>0)||1;return()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
// Shuffle, put preferred questions first, then a 0/1 subset-sum: the first way found to make each total wins,
// so the paper is exact whenever some combination reaches the target, and otherwise the closest total below it.
function pickExact(pool,target,rng){
  const a=pool.slice();for(let i=a.length-1;i>0;i--){const j=Math.floor(rng()*(i+1));[a[i],a[j]]=[a[j],a[i]]}
  a.sort((x,y)=>(x._pri||0)-(y._pri||0));
  if(target<=0)return{items:[],sum:0};
  const par=new Array(target+1).fill(-1);par[0]=-2;
  a.forEach((it,i)=>{const m=it.m;for(let s=target;s>=m;s--){if(par[s]===-1&&par[s-m]!==-1)par[s]=i}});
  let s=target;while(s>0&&par[s]===-1)s--;
  const out=[];let t=s;while(t>0){const i=par[t];out.push(a[i]);t-=a[i].m}
  return{items:out,sum:s}}
// ---------------------------------------------------------------- PDF export (written by hand: images + Helvetica text, no library)
const WIN={'–':150,'—':151,'‘':145,'’':146,'“':147,'”':148,'•':149,'·':183,'×':215,'°':176,'±':177,'µ':181,'²':178,'³':179,'…':133,'©':169,'®':174,'½':189,'é':233,'ö':246,'ü':252};
function pdfStr(s){let o='';for(const ch of String(s)){let c=ch.charCodeAt(0);if(c>126)c=WIN[ch]||63;
  if(c===40||c===41||c===92)o+='\\'+String.fromCharCode(c);else if(c<32||c>126)o+='\\'+c.toString(8).padStart(3,'0');else o+=String.fromCharCode(c)}return'('+o+')'}
function b64bytes(s){const bin=atob(s);const u=new Uint8Array(bin.length);for(let i=0;i<bin.length;i++)u[i]=bin.charCodeAt(i);return u}
const PW=595.28,PH=841.89;let _mctx=null;
function textW(s,size,bold){if(!_mctx)_mctx=document.createElement('canvas').getContext('2d');_mctx.font=`${bold?'bold ':''}${size}px Helvetica, Arial, sans-serif`;return _mctx.measureText(s).width}
class MiniPDF{
  constructor(){this.chunks=[];this.len=0;this.off={};this.next=5;this.kids=[];this.cur=null;this.raw('%PDF-1.4\n%\xE2\xE3\xCF\xD3\n')}
  enc(s){const u=new Uint8Array(s.length);for(let i=0;i<s.length;i++)u[i]=s.charCodeAt(i)&255;return u}
  raw(x){const u=typeof x==='string'?this.enc(x):x;this.chunks.push(u);this.len+=u.length}
  obj(n,body,stream){this.off[n]=this.len;if(stream){this.raw(`${n} 0 obj\n${body.replace('LEN',stream.length)}\nstream\n`);this.raw(stream);this.raw('\nendstream\nendobj\n')}
    else this.raw(`${n} 0 obj\n${body}\nendobj\n`)}
  image(r){const n=this.next++;this.obj(n,`<< /Type /XObject /Subtype /Image /Width ${r.w} /Height ${r.h} /ColorSpace /DeviceGray /BitsPerComponent 4 /Filter /FlateDecode /Length LEN >>`,b64bytes(r.d));return n}
  page(){this.endPage();this.cur={ops:[],xo:{}};this.np=(this.np||0)+1}
  endPage(){if(!this.cur)return;const c=this.cur;const content=this.enc(c.ops.join('\n'));const cn=this.next++;this.obj(cn,'<< /Length LEN >>',content);
    const pn=this.next++;const xo=Object.entries(c.xo).map(([k,v])=>`/${k} ${v} 0 R`).join(' ');
    this.obj(pn,`<< /Type /Page /Parent 2 0 R /MediaBox [0 0 ${PW} ${PH}] /Resources << /Font << /F1 3 0 R /F2 4 0 R >> /XObject << ${xo} >> >> /Contents ${cn} 0 R >>`);
    this.kids.push(pn);this.cur=null}
  f(v){return(+v).toFixed(2)}
  img(n,x,y,w,h){const k='I'+n;this.cur.xo[k]=n;this.cur.ops.push(`q ${this.f(w)} 0 0 ${this.f(h)} ${this.f(x)} ${this.f(PH-y-h)} cm /${k} Do Q`)}
  text(s,x,y,size,bold,align){let xx=x;if(align){const w=textW(s,size,bold);xx=align==='c'?x-w/2:x-w}
    this.cur.ops.push(`0 g BT /${bold?'F2':'F1'} ${size} Tf ${this.f(xx)} ${this.f(PH-y)} Td ${pdfStr(s)} Tj ET`)}
  rect(x,y,w,h,lw,fill){this.cur.ops.push(`${fill?fill+' g':'0 G'} ${lw||0.8} w ${this.f(x)} ${this.f(PH-y-h)} ${this.f(w)} ${this.f(h)} re ${fill?'f':'S'}`)}
  line(x1,y1,x2,y2,lw,g){this.cur.ops.push(`${g==null?0:g} G ${lw||0.5} w ${this.f(x1)} ${this.f(PH-y1)} m ${this.f(x2)} ${this.f(PH-y2)} l S`)}
  wrap(s,size,bold,width){const out=[];let line='';for(const w of String(s).split(/\s+/)){const t=line?line+' '+w:w;if(textW(t,size,bold)>width&&line){out.push(line);line=w}else line=t}if(line)out.push(line);return out}
  finish(){this.endPage();this.obj(1,'<< /Type /Catalog /Pages 2 0 R >>');
    this.obj(2,`<< /Type /Pages /Kids [${this.kids.map(k=>k+' 0 R').join(' ')}] /Count ${this.kids.length} >>`);
    this.obj(3,'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>');
    this.obj(4,'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>');
    const n=this.next,x=this.len;let s=`xref\n0 ${n}\n0000000000 65535 f \n`;for(let i=1;i<n;i++)s+=String(this.off[i]||0).padStart(10,'0')+' 00000 n \n';
    s+=`trailer\n<< /Size ${n} /Root 1 0 R >>\nstartxref\n${x}\n%%EOF\n`;this.raw(s);return new Blob(this.chunks,{type:'application/pdf'})}}
function loadPdfData(ids){window.PDFQ=window.PDFQ||{};
  return Promise.all(ids.filter(id=>!window.PDFQ[id]).map(id=>new Promise((res,rej)=>{const s=document.createElement('script');
    s.src=`pdfdata/${id}.js`;s.onload=()=>res();s.onerror=()=>rej(new Error(`print data for ${id} is missing – rebuild the site`));document.head.appendChild(s)})))}
// AQA-style boxed number "0 1 . 3" drawn where the original label was blanked
function drawLabel(pdf,X,Y,lab,num,s){const[x,y,w,h,kind,part]=lab;const qq=String(num).padStart(2,'0');
  const lx=X+x*s,ly=Y+y*s,lw=w*s,lh=h*s;
  if(kind==='ocr'){pdf.text(String(num),lx,ly+lh*0.82,Math.max(8,lh*0.95),true);return}
  if(kind==='txt'){pdf.text(part==null?qq:`${qq}.${part}`,lx,ly+lh*0.82,Math.max(8,lh*0.95),true);return}
  const bw=part==null?lw/2:lw*0.28,fs=lh*0.7,base=ly+lh*0.74;
  for(let i=0;i<2;i++){pdf.rect(lx+i*bw,ly,bw,lh,0.8);pdf.text(qq[i],lx+i*bw+bw/2,base,fs,true,'c')}
  if(part!=null){const px=lx+lw-bw;pdf.text('.',(lx+2*bw+px)/2,base,fs,true,'c');pdf.rect(px,ly,bw,lh,0.8);pdf.text(String(part),px+bw/2,base,String(part).length>1?fs*0.8:fs,true,'c')}}
async function paperPdf(P,kind){
  const items=[...P.A.map(it=>({it,sec:'A'})),...P.B.map(it=>({it,sec:'B'}))];
  await loadPdfData(items.map(x=>x.it.id));
  const pdf=new MiniPDF(),TOP=48,BOT=PH-46;let y=TOP;
  const foot=()=>{pdf.line(40,PH-34,PW-40,PH-34,0.4,0.6);pdf.text(`Custom paper · ${P.total} marks`+(kind==='ms'?' · mark scheme':''),40,PH-22,7.5,false);
    pdf.text('Section A: real Pearson questions © Pearson Education Ltd, reproduced for private revision · Section B: written for this site',PW-40,PH-22,7.5,false,'r')};
  const newPage=()=>{pdf.page();foot();pdf.text(String(pdf.np),PW/2,30,10,false,'c');y=TOP};
  // ---- first page
  pdf.page();foot();
  if(kind==='qp'){
    pdf.text('A level Music (Pearson Edexcel 9MU0)',40,70,13,true);pdf.text('Custom paper',40,104,26,true);
    let yy=128;for(const l of pdf.wrap('Topics: '+P.topics.join(', '),10.5,false,PW-80)){pdf.text(l,40,yy,10.5,false);yy+=14}
    yy+=8;pdf.text(`Total: ${P.total} marks      Suggested time: ${P.tm}`,40,yy,11,true);yy+=26;
    for(const lab of['Name','Class','Date']){pdf.text(lab,40,yy,11,false);pdf.line(90,yy+2,330,yy+2,0.5,0.4);yy+=26}
    yy+=4;pdf.text('Instructions',40,yy,11,true);yy+=16;
    for(const l of['Answer all questions in the spaces provided.','Show your working in calculations.','You need a calculator, a ruler and the Data and Formulae Booklet.',
      `Section A has real Pearson questions (${P.A.reduce((s,x)=>s+x.m,0)} marks); Section B has questions written for this site (${P.B.reduce((s,x)=>s+x.m,0)} marks).`]){
      for(const w of pdf.wrap('•  '+l,10.5,false,PW-90)){pdf.text(w,48,yy,10.5,false);yy+=14}}
    yy+=14;const cx=[40,110,380,470,PW-40];pdf.rect(cx[0],yy,cx[4]-cx[0],18,0.6,0.88);
    ['Question','From','Marks','Mark awarded'].forEach((t,i)=>pdf.text(t,cx[i]+5,yy+12.5,9.5,true));yy+=18;
    items.forEach((x,i)=>{if(yy>BOT-40)return;const src=x.it.k==='past'?x.it.n:'Written for this site';pdf.text(String(i+1),cx[0]+5,yy+12,9.5,true);
      pdf.text(src.length>48?src.slice(0,47)+'…':src,cx[1]+5,yy+12,9,false);pdf.text(String(x.it.m),cx[2]+5,yy+12,9.5,false);
      pdf.line(cx[0],yy+17,cx[4],yy+17,0.4,0.6);yy+=17});
    pdf.text('Total',cx[1]+5,yy+13,10,true);pdf.text(String(P.total),cx[2]+5,yy+13,10,true);pdf.rect(cx[0],yy-items.length*17-18,cx[4]-cx[0],items.length*17+36,0.6);
    newPage()}
  else{pdf.text('Mark scheme',40,62,11,true);pdf.text(`Custom paper · ${P.total} marks`,40,88,20,true);y=110}
  let lastSec=null;
  items.forEach((x,i)=>{const num=i+1;const d=window.PDFQ[x.it.id];const regs=kind==='qp'?d.q:d.ms;
    if(x.sec!==lastSec){if(y>BOT-120)newPage();pdf.text(x.sec==='A'?'SECTION A – Real Pearson questions':'SECTION B – Questions written for this site',PW/2,y+12,12,true,'c');y+=30;lastSec=x.sec}
    if(kind==='ms'){if(y>BOT-80)newPage();pdf.text(`Question ${num}`,40,y+11,11,true);
      pdf.text((x.it.k==='past'?x.it.n:x.it.n.replace(/\s*\(\d+ marks\)$/,''))+` · ${x.it.m} marks`,118,y+11,9,false);y+=20}
    if(!regs||!regs.length){pdf.text('(No mark scheme available for this question.)',40,y+11,9.5,false);y+=22;return}
    regs.forEach((r,j)=>{let w=r.w/r.z,h=r.h/r.z,s=1;const maxW=PW-60,maxH=BOT-TOP;if(w>maxW){s=maxW/w}if(h*s>maxH){s=maxH/h}
      if(y+h*s>BOT||(j===0&&y>TOP&&y+Math.min(h*s,160)>BOT))newPage();
      const X=(PW-w*s)/2;pdf.img(pdf.image(r),X,y,w*s,h*s);for(const lab of r.l)drawLabel(pdf,X,y,lab,num,s);y+=h*s+(j===regs.length-1?14:6)});
    if(kind==='qp')y+=4});
  if(y>BOT-30)newPage();pdf.text(kind==='qp'?'END OF QUESTIONS':'END OF MARK SCHEME',PW/2,y+16,11,true,'c');
  return pdf.finish()}

window.paperPdf=paperPdf;
let bTimer=null;
function builder(){
  const form=document.getElementById('bform');const D=window.QDATA.items.filter(it=>it.k!=='m'&&it.m);const $=id=>document.getElementById(id);
  const boxes=[...form.querySelectorAll('input[name=t]')];const order=boxes.map(i=>i.value);const names={};
  boxes.forEach(i=>names[i.value]=i.parentElement.querySelector('.code').textContent);
  const syncSec=b=>{const all=[...b.querySelectorAll('input')];const sc=form.querySelector(`.secall[data-sec="${b.dataset.sec}"]`);sc.checked=all.every(x=>x.checked);sc.indeterminate=!sc.checked&&all.some(x=>x.checked)};
  form.querySelectorAll('.secall').forEach(c=>c.onchange=()=>{form.querySelectorAll(`.btopics[data-sec="${c.dataset.sec}"] input`).forEach(i=>i.checked=c.checked);upd()});
  boxes.forEach(i=>i.onchange=()=>{syncSec(i.closest('.btopics'));upd()});
  ['btotal','bsplit','bdmin','bdmax','bstrict','bsecure','bfresh','bold'].forEach(id=>$(id).addEventListener('input',upd));
  function cfg(){return{t:boxes.filter(i=>i.checked).map(i=>i.value),total:Math.max(1,Math.min(250,Math.round(+$('btotal').value)||70)),split:+$('bsplit').value,
    dmin:+$('bdmin').value,dmax:+$('bdmax').value,strict:$('bstrict').checked,secure:$('bsecure').checked,fresh:$('bfresh').checked,old:$('bold')?+$('bold').value:1}}
  function pools(c){const sel=new Set(c.t);
    const ok=it=>it.d>=c.dmin&&it.d<=c.dmax&&!(c.secure&&LS.get('st:'+it.id,0)===2)&&!it.np;
    const onTopic=it=>{const tm=it.tm||{};let on=0,any=false;for(const k in tm)if(sel.has(k)){on+=tm[k];any=true}
      return c.strict?(on*2>=it.m||(sel.has(it.t[0])&&on>0)):any};
    return{real:D.filter(it=>it.k==='past'&&ok(it)&&onTopic(it)&&(c.old===0?!it.o:c.old===3?!!it.o:true)),gen:D.filter(it=>it.k==='q'&&ok(it)&&(c.strict?sel.has(it.t[0]):it.t.some(k=>sel.has(k))))}}
  const targets=c=>{const a=Math.round(c.total*c.split);return{a,b:c.total-a}};
  function upd(){const c=cfg();const{real,gen}=pools(c);const tg=targets(c);
    $('bsel').textContent=c.t.length?`${c.t.length} topic${c.t.length>1?'s':''} chosen: `+c.t.map(t=>names[t]).join(', '):'No topics chosen yet.';
    $('bsplitout').textContent=`Section A (real Pearson) ${tg.a} marks · Section B (generated) ${tg.b} marks`;
    const rm=real.reduce((s,x)=>s+x.m,0),gm=gen.reduce((s,x)=>s+x.m,0);
    $('bpool').textContent=c.t.length?`Available with these settings: ${real.length} real Pearson questions (${rm} marks) · ${gen.length} generated questions (${gm} marks)`:''}
  function enc(c,seed){return'#'+new URLSearchParams({t:c.t.join(','),n:c.total,s:c.split,d:c.dmin+'-'+c.dmax,x:`${+c.strict}${+c.secure}${+c.fresh}`,o:c.old,seed}).toString()}
  function dec(){const h=new URLSearchParams(location.hash.slice(1));if(!h.get('t'))return 0;const ts=h.get('t').split(',');
    boxes.forEach(i=>i.checked=ts.includes(i.value));form.querySelectorAll('.btopics').forEach(syncSec);
    $('btotal').value=h.get('n')||70;if(h.get('s')!==null)$('bsplit').value=h.get('s');const d=(h.get('d')||'1-5').split('-');$('bdmin').value=d[0];$('bdmax').value=d[1];
    const x=h.get('x')||'100';$('bstrict').checked=x[0]==='1';$('bsecure').checked=x[1]==='1';$('bfresh').checked=x[2]==='1';if($('bold')&&h.get('o')!==null)$('bold').value=h.get('o');return +h.get('seed')||1}
  function build(seed){const c=cfg();const out=$('bpaper');
    if(!c.t.length){out.innerHTML='<p class="note" style="margin-top:14px">Choose at least one topic first.</p>';return}
    if(c.dmin>c.dmax){out.innerHTML='<p class="note" style="margin-top:14px">The lowest difficulty is set above the highest.</p>';return}
    const{real,gen}=pools(c);const tg=targets(c);const rng=rngFrom(seed);
    const pri=it=>(c.fresh?(LS.get('st:'+it.id,0)||0):0)+(c.old===1&&it.o?0.5:0);real.forEach(it=>it._pri=pri(it));gen.forEach(it=>it._pri=pri(it));
    let A=pickExact(real,tg.a,rng),B=pickExact(gen,tg.b,rng);
    if(c.split>0&&c.split<1){   // one section short: the other section makes up the difference
      if(A.sum<tg.a)B=pickExact(gen,tg.b+tg.a-A.sum,rng);else if(B.sum<tg.b)A=pickExact(real,tg.a+tg.b-B.sum,rng)}
    const ord=(x,y)=>(order.indexOf(x.t[0])-order.indexOf(y.t[0]))||(x.id<y.id?-1:1);A.items.sort(ord);B.items.sort(ord);
    const total=A.sum+B.sum,mins=Math.max(5,Math.round(total*120/84/5)*5);
    if(!total){out.innerHTML='<p class="note" style="margin-top:14px">No questions match these settings. Add topics or widen the difficulty range.</p>';return}
    history.replaceState(null,'',enc(c,seed));const key='bp:'+location.hash;
    const warn=total<c.total?`<p class="note">There are not enough questions on these topics with these settings to reach ${c.total} marks, so this paper has ${total} marks. Add topics, widen the difficulty range or untick "mostly on my topics".</p>`:'';
    const tm=`${Math.floor(mins/60)?Math.floor(mins/60)+' h ':''}${mins%60?mins%60+' min':''}`.trim();
    let h=`<div class="card bhead"><h2 style="margin:0">Custom paper · ${total} marks</h2><p class="small" style="margin:6px 0">Topics: ${c.t.map(t=>names[t]).join(', ')}<br>
      Suggested time: ${tm} (Pearson's rate, about 1.4 minutes per mark)</p>
      <div class="brow noprint"><button class="btn sm" id="bpdf">Download paper (PDF)</button><button class="btn sm" id="bpdfms">Download mark scheme (PDF)</button>
      <span class="small muted" id="bpdfmsg"></span></div><div class="brow noprint"><button class="btn ghost sm" id="bnew">New paper, same settings</button>
      <button class="btn ghost sm" id="bcopy">Copy link to this paper</button><button class="btn ghost sm" id="bms">Show all mark schemes</button>
      <button class="btn ghost sm" id="bprint">Print</button></div></div>${warn}
      <div class="timer noprint"><span class="clock" id="bclock"></span><span><button class="btn sm" id="bstart">Start timer</button> <button class="btn ghost sm" id="breset">Reset</button></span><span class="score" id="bscore"></span></div>`;
    let n=1;const sec=(t,sub,items)=>{if(!items.length)return'';let s=`<div class="sechead">${t}</div><p class="muted" style="text-align:center">${sub}</p>`;
      for(const it of items){s+=`<div class="bq" data-n="${n}">${it.h}<div class="markin noprint">Marks awarded <input type="number" min="0" max="${it.m}" data-q="${it.id}"> / ${it.m}</div></div>`;n++}return s};
    h+=sec('SECTION A',`Real Pearson questions · ${A.sum} marks`,A.items)+sec('SECTION B',`Questions written for this site · ${B.sum} marks`,B.items)+'<p class="sechead">END OF QUESTIONS</p>';
    out.innerHTML=h;
    out.querySelectorAll('.bq').forEach(b=>{const k=String(b.dataset.n).padStart(2,'0');const num=b.querySelector('.num');
      if(num){const t=num.textContent;num.textContent=t.startsWith('Question')?`Question ${k}`+t.slice(8):`Question ${k} · ${t}`}
      b.querySelectorAll('.part .lab,td.ql').forEach(l=>l.textContent=l.textContent.replace(/^\d\d/,k))});
    window.bindQ(out);window.renderMath(out);
    const score=()=>{let s=0;out.querySelectorAll('.markin input').forEach(i=>s+=(+i.value||0));$('bscore').textContent=`Score: ${s} / ${total}`};
    out.querySelectorAll('.markin input').forEach(i=>{const k2=key+':'+i.dataset.q;const v=LS.get(k2,'');if(v!=='')i.value=v;
      i.addEventListener('input',()=>{i.dataset.touched=1;const v=Math.max(0,Math.min(+i.max,+i.value||0));LS.set(k2,i.value===''?'':v);score()})});score();
    if(bTimer){clearInterval(bTimer);bTimer=null}let left=mins*60;const clk=$('bclock');
    const draw=()=>{const s=Math.max(0,left);clk.textContent=`${Math.floor(s/3600)}:${String(Math.floor(s%3600/60)).padStart(2,'0')}:${String(s%60).padStart(2,'0')}`;clk.style.color=s<300?'var(--bad)':''};
    $('bstart').onclick=()=>{if(bTimer){clearInterval(bTimer);bTimer=null;$('bstart').textContent='Start timer'}else{bTimer=setInterval(()=>{left--;draw();if(left<=0){clearInterval(bTimer);bTimer=null;alert('Time is up.')}},1000);$('bstart').textContent='Pause'}};
    $('breset').onclick=()=>{left=mins*60;draw()};draw();
    const paper={A:A.items,B:B.items,total,mins,tm,seed,topics:c.t.map(t=>names[t])};
    const dl=async(kind)=>{const msg=$('bpdfmsg');msg.textContent='Making the PDF…';
      try{const blob=await paperPdf(paper,kind);const a=document.createElement('a');a.href=URL.createObjectURL(blob);
        a.download=`custom-french-paper-${total}-marks-${seed}${kind==='ms'?'-mark-scheme':''}.pdf`;document.body.appendChild(a);a.click();
        setTimeout(()=>{URL.revokeObjectURL(a.href);a.remove()},4000);msg.textContent=''}
      catch(e){msg.textContent='Could not make the PDF: '+e.message}};
    $('bpdf').onclick=()=>dl('qp');$('bpdfms').onclick=()=>dl('ms');
    $('bnew').onclick=()=>build(Math.floor(Math.random()*1e9)+1);
    $('bcopy').onclick=()=>{const u=location.href;(navigator.clipboard?navigator.clipboard.writeText(u):Promise.reject()).then(()=>{$('bcopy').textContent='Link copied'},()=>prompt('Copy this link:',u))};
    $('bms').onclick=()=>{const open=!document.body.classList.contains('printms');document.body.classList.toggle('printms',open);
      out.querySelectorAll('details.ms').forEach(d=>d.open=open);
      out.querySelectorAll('.past').forEach(p=>{p.classList.toggle('showms',open);const im=p.querySelector('.msimg img');if(im&&!im.src)im.src=im.dataset.src;
        const btn=p.querySelector('.showms-btn');if(btn)btn.textContent=open?'Hide mark scheme':'Mark scheme'});
      $('bms').textContent=open?'Hide all mark schemes':'Show all mark schemes'};
    $('bprint').onclick=()=>{out.querySelectorAll('img[loading=lazy]').forEach(im=>im.loading='eager');setTimeout(()=>window.print(),400)};
    out.scrollIntoView({behavior:'smooth'})}
  $('bgo').onclick=()=>build(Math.floor(Math.random()*1e9)+1);
  const s0=dec();upd();if(s0)build(s0);
  window.addEventListener('hashchange',()=>{const s=dec();upd();if(s)build(s)})}
"""

CSS = r"""
.builder h3{margin:4px 0 6px}.bsecs{display:grid;gap:6px}
details.bsec{border:1px solid var(--line);border-left:5px solid var(--mc);border-radius:10px;padding:6px 12px;background:var(--card)}
details.bsec summary{cursor:pointer}details.bsec summary label{cursor:pointer}
.btopics{display:grid;grid-template-columns:repeat(2,1fr);gap:2px 16px;padding:8px 0 4px 22px}@media(max-width:760px){.btopics{grid-template-columns:1fr}}
label.bt{display:flex;gap:6px;align-items:baseline;font-size:.93rem;cursor:pointer}label.bt .code{font-family:var(--display);font-weight:700;color:var(--mc);min-width:56px}
.brow{display:flex;flex-wrap:wrap;gap:10px 18px;align-items:center;margin:8px 0}
.brow input[type=number]{width:80px;font:inherit;padding:6px 8px;border:1px solid var(--line);border-radius:8px;background:var(--input);color:var(--ink)}
.bhead{margin-top:18px}.bq .markin{margin:-8px 0 14px 6px}
@media print{#bform,.noprint,.stbtns,.acts,.showms-btn{display:none!important}body.printms details.ms{display:block}body.printms .past .msimg{display:block}.bhead{box-shadow:none;border:0}}
"""
