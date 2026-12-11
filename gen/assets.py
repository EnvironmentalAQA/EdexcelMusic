"""Static CSS and JS for the site (written to site/style.css and site/app.js)."""

CSS = r"""
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Inter:ital,wght@0,400;0,500;0,600;0,700;1,400&family=JetBrains+Mono:wght@500&family=Playfair+Display:wght@600;700&display=swap');
:root{--ink:#1d2433;--muted:#5d6577;--paper:#f4f7f9;--card:#fff;--line:#dbe3ea;--soft:#e9eff4;--accent:#0b7fab;--accent-2:#086a8f;--accent-soft:#e0f1f8;
--navy:#0d2233;--copper:#b5652b;--ms:#f1f7f6;--ms-line:#cfe5e1;--input:#fff;--good:#2f8f4e;--bad:#c2413b;--warn:#d59a1f;
--m0:#5b6474;--m1:#2f5fa7;--m2:#0f766e;--m3:#c46a1c;--m4:#6d3fa6;--m5:#4f8a1c;--m6:#b23a48;--m7:#8a5a14;--m8:#1f6f8b;--m9:#a3337a;--m10:#3c3f9e;--m11:#b5442c;--m12:#4a6b2a;--m13:#7a3fa0;--m14:#1d7a6e;--d1:#3f9a5a;--d2:#7aa83c;--d3:#d2a019;--d4:#e0712f;--d5:#c2393b;
--p1:#2f5fa7;--p2:#b23a48;--p3:#6d3fa6;--shadow:0 1px 2px rgba(20,30,50,.06),0 4px 14px rgba(20,30,50,.05)}
[data-theme=dark]{--ink:#e7e9ee;--muted:#a3aab8;--paper:#0f151b;--card:#16202a;--line:#263442;--soft:#1d2a36;--accent:#5cc6f0;--accent-2:#8ad6f5;--accent-soft:#12303f;
--navy:#0c1220;--ms:#16231f;--ms-line:#264139;--input:#11151c;--shadow:0 1px 2px rgba(0,0,0,.3)}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;font-family:Inter,Segoe UI,Arial,sans-serif;font-size:17px;line-height:1.55;color:var(--ink);background:var(--paper)}
h1,h2,h3,.brand,.num{font-family:var(--display),'Segoe UI',sans-serif;letter-spacing:-.01em}
a{color:var(--accent)}sub,sup{font-size:.72em;line-height:0}
.wrap{max-width:1140px;margin:0 auto;padding:0 20px}
header.top{background:var(--navy);color:#fff;position:sticky;top:0;z-index:30}
header.top .wrap{display:flex;align-items:center;justify-content:space-between;gap:10px;min-height:60px;flex-wrap:wrap}
.brand{display:flex;align-items:center;gap:10px;color:#fff;text-decoration:none;font-weight:700;font-size:1.15rem}
.brand svg{width:30px;height:30px}
nav.main{display:flex;flex-wrap:wrap;align-items:center;gap:2px}nav.main a{color:#d9def0;text-decoration:none;padding:7px 11px;border-radius:8px;font-size:.95rem}
nav.main a:hover,nav.main a.on{background:rgba(255,255,255,.12);color:#fff}
.tbtn{background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.25);color:#fff;border-radius:8px;padding:5px 10px;cursor:pointer;font:inherit;font-size:.88rem;margin-left:6px}
.hero{background:linear-gradient(135deg,#0d2233 0%,#0b5f86 60%,#3aa0c8 120%);color:#fff;padding:46px 0 40px;position:relative;overflow:hidden}
.hero:after{content:"";position:absolute;right:-60px;top:-40px;width:420px;height:420px;background:radial-gradient(circle,rgba(255,255,255,.10) 0 2px,transparent 3px) 0 0/22px 22px;transform:rotate(12deg);opacity:.7}
.hero .wrap{position:relative;z-index:1}.hero h1{margin:0 0 8px;font-size:2.3rem;line-height:1.15}.hero p{margin:0;max-width:780px;color:#dfe6f3}
.hero.small{padding:30px 0 26px}.hero.small h1{font-size:1.8rem}
.crumbs{font-size:.88rem;margin-bottom:10px;color:#bcc7dc}.crumbs a{color:#fff}
.pill{display:inline-block;border:1px solid rgba(255,255,255,.35);background:rgba(255,255,255,.1);border-radius:999px;padding:2px 11px;font-size:.82rem;margin:10px 6px 0 0}
main{padding:26px 0 50px}
h2.sec{font-size:1.45rem;margin:30px 0 12px;display:flex;align-items:center;gap:12px}h2.sec:after{content:"";flex:1;height:1px;background:var(--line)}
.grid{display:grid;gap:16px}.g2{grid-template-columns:repeat(2,1fr)}.g3{grid-template-columns:repeat(3,1fr)}.g4{grid-template-columns:repeat(4,1fr)}
@media(max-width:900px){.g3,.g4{grid-template-columns:1fr 1fr}}@media(max-width:640px){.g2,.g3,.g4{grid-template-columns:1fr}}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px 20px;box-shadow:var(--shadow)}
.card h3{margin:0 0 6px;font-size:1.15rem}.card p{margin:0 0 8px;color:var(--muted)}
.stat{font-family:var(--display),sans-serif;font-size:2rem;font-weight:700;color:var(--accent);line-height:1.1}
.btn{display:inline-block;background:var(--accent);color:#fff!important;text-decoration:none;border:0;border-radius:9px;padding:8px 14px;font:inherit;font-weight:600;font-size:.93rem;cursor:pointer}
.btn:hover{background:var(--accent-2)}.btn.ghost{background:transparent;color:var(--accent)!important;border:1.5px solid var(--accent)}.btn.ghost:hover{background:var(--accent-soft)}
.btn.sm{padding:4px 10px;font-size:.84rem}
.mod{border-left:5px solid var(--mc,var(--accent))}
.mod-0{--mc:var(--m0)}.mod-1{--mc:var(--m1)}.mod-2{--mc:var(--m2)}.mod-3{--mc:var(--m3)}.mod-4{--mc:var(--m4)}.mod-5{--mc:var(--m5)}.mod-6{--mc:var(--m6)}.mod-7{--mc:var(--m7)}.mod-8{--mc:var(--m8)}.mod-9{--mc:var(--m9)}.mod-10{--mc:var(--m10)}.mod-11{--mc:var(--m11)}.mod-12{--mc:var(--m12)}.mod-13{--mc:var(--m13)}.mod-14{--mc:var(--m14)}
.modhead{display:flex;align-items:baseline;gap:12px;margin:26px 0 10px}.modhead .tag{background:var(--mc);color:#fff;border-radius:8px;padding:2px 10px;font-family:var(--display);font-weight:600;font-size:.95rem}
.modhead h2{margin:0;font-size:1.3rem}.modhead .pp{color:var(--muted);font-size:.9rem}
.tlist{display:grid;grid-template-columns:repeat(2,1fr);gap:10px}@media(max-width:760px){.tlist{grid-template-columns:1fr}}
a.trow{display:flex;gap:12px;align-items:center;text-decoration:none;color:inherit;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px 14px;transition:transform .1s,box-shadow .1s}
a.trow:hover{transform:translateY(-1px);box-shadow:var(--shadow)}
a.trow .code{font-family:var(--display);font-weight:700;color:var(--mc);min-width:62px}a.trow .nm{font-weight:600}a.trow .meta{font-size:.84rem;color:var(--muted)}
.bar{height:6px;background:var(--soft);border-radius:4px;overflow:hidden;margin-top:6px}.bar i{display:block;height:100%;background:var(--good);width:0}
.ppill{display:inline-block;font-size:.74rem;font-weight:700;border-radius:5px;padding:0 6px;color:#fff;margin-right:3px}.ppill.p1{background:var(--p1)}.ppill.p2{background:var(--p2)}.ppill.p3{background:var(--p3)}
.diff{display:inline-flex;align-items:center;gap:5px;font-size:.8rem;font-weight:600;color:var(--dc);white-space:nowrap}
.diff i{display:inline-block;width:8px;height:8px;border-radius:50%;background:var(--soft);border:1px solid var(--dc)}.diff i.on{background:var(--dc)}
.d1{--dc:var(--d1)}.d2{--dc:var(--d2)}.d3{--dc:var(--d3)}.d4{--dc:var(--d4)}.d5{--dc:var(--d5)}
.tabs{display:flex;gap:6px;flex-wrap:wrap;border-bottom:1px solid var(--line);margin:18px 0 12px}
.tabs button{background:none;border:0;border-bottom:3px solid transparent;padding:9px 12px;font:inherit;font-weight:600;color:var(--muted);cursor:pointer}
.tabs button.on{color:var(--ink);border-color:var(--accent)}.tabs .n{font-size:.78rem;background:var(--soft);border-radius:999px;padding:1px 7px;margin-left:4px}
.panel{display:none}.panel.on{display:block}
.filters{display:flex;flex-wrap:wrap;gap:10px 16px;align-items:center;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0 14px;font-size:.92rem}
.filters label{display:inline-flex;gap:5px;align-items:center;cursor:pointer}.filters .grp{display:flex;gap:10px;align-items:center;flex-wrap:wrap}.filters b{color:var(--muted);font-weight:600}
.q{background:var(--card);border:1px solid var(--line);border-left:5px solid var(--line);border-radius:14px;padding:16px 20px;margin:16px 0;box-shadow:var(--shadow)}
.q[data-st="1"]{border-left-color:var(--warn)}.q[data-st="2"]{border-left-color:var(--good)}
.qh{display:flex;flex-wrap:wrap;gap:8px 14px;align-items:center;justify-content:space-between;border-bottom:1px solid var(--line);padding-bottom:8px;margin-bottom:10px}
.qh .num{font-weight:700;font-size:1.08rem}.qh .meta{color:var(--muted);font-size:.84rem}.qh .right{display:flex;gap:10px;align-items:center;flex-wrap:wrap}
.listen{background:var(--soft);border:1px solid var(--line);border-radius:10px;padding:8px 10px;margin:8px 0;display:flex;flex-wrap:wrap;gap:8px;align-items:center}.listen details.tr{flex-basis:100%}.listen details.tr p{margin:6px 0 0;font-size:.92rem}
.stbtns{display:inline-flex;gap:4px}.stbtns button{font:inherit;font-size:.78rem;border:1px solid var(--line);background:var(--soft);color:var(--ink);border-radius:999px;padding:2px 9px;cursor:pointer}
.stbtns button.on1{background:var(--warn);border-color:var(--warn);color:#fff}.stbtns button.on2{background:var(--good);border-color:var(--good);color:#fff}
.part{display:grid;grid-template-columns:38px 1fr;gap:4px;margin:10px 0}.part .lab{font-weight:700}.part .sub{display:grid;grid-template-columns:36px 1fr;gap:4px;margin:8px 0}
.mk{float:right;font-weight:700;margin-left:10px}.pd{margin-left:8px;vertical-align:middle}
.ansline{border-bottom:1px dotted var(--muted);height:1.6em;margin:2px 0 8px;color:var(--muted);font-size:.86rem;display:flex;justify-content:flex-end;align-items:flex-end}
.ansline.calc{justify-content:space-between}
.lor{display:inline-block;background:var(--copper);color:#fff;font-size:.74rem;font-weight:700;border-radius:5px;padding:0 6px;margin-left:6px}
figure{margin:12px 0;text-align:center}figure .paperbg{display:inline-block;background:#fff;border-radius:8px;padding:6px;max-width:100%}
figure img{max-width:100%;height:auto;vertical-align:middle}figcaption{font-weight:700;font-size:.92rem;margin-top:4px}
.structs{display:flex;flex-wrap:wrap;justify-content:center;gap:10px 24px;align-items:flex-end}
.scheme{display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:6px;background:#fff;border-radius:8px;padding:8px;color:#111}
.scheme .arrow{display:flex;flex-direction:column;align-items:center;font-size:.8rem;min-width:70px}.scheme .arrow b{font-size:1.6rem;line-height:1}
.scheme .it{text-align:center;font-size:.9rem}
table.dt{border-collapse:collapse;margin:10px auto;background:var(--card)}table.dt th,table.dt td{border:1px solid var(--muted);padding:5px 10px;font-size:.93rem;text-align:center}
table.dt th{background:var(--soft)}table.dt td.blank{min-width:90px;height:2.1em}
details.ms{margin-top:12px;border:1px solid var(--ms-line);background:var(--ms);border-radius:10px}
details.ms>summary{cursor:pointer;padding:8px 12px;font-weight:700;color:var(--accent);list-style:none}details.ms>summary:before{content:"▸ ";}details.ms[open]>summary:before{content:"▾ "}
table.mst{border-collapse:collapse;width:100%;font-size:.9rem}table.mst th,table.mst td{border-top:1px solid var(--ms-line);padding:6px 10px;vertical-align:top;text-align:left}
table.mst th{font-size:.8rem;text-transform:uppercase;letter-spacing:.04em;color:var(--muted)}table.mst td.ql{font-weight:700;white-space:nowrap}table.mst td.mk{font-weight:700;text-align:center}
table.mst .pt{display:flex;gap:6px;cursor:pointer;border-radius:6px;padding:1px 4px}table.mst .pt:hover{background:var(--accent-soft)}table.mst .pt.ticked{background:var(--accent-soft);text-decoration:line-through;text-decoration-color:var(--accent)}
table.mst .pt .tk{color:var(--good);font-weight:700}table.mst .guide{color:var(--muted);font-size:.86rem}table.mst .guide div{margin-bottom:3px}
.anyn{font-weight:700;font-size:.84rem;color:var(--muted)}
.mcq .opts{display:grid;gap:6px;margin:10px 0}.mcq .opt{display:flex;gap:10px;align-items:center;text-align:left;background:var(--soft);border:1.5px solid transparent;border-radius:10px;padding:8px 12px;cursor:pointer;font:inherit;color:inherit}
.mcq .opt:hover{border-color:var(--accent)}.mcq .opt b{font-family:var(--display);min-width:18px}.mcq .opt.right{border-color:var(--good);background:rgba(47,143,78,.12)}.mcq .opt.wrong{border-color:var(--bad);background:rgba(194,65,59,.10)}
.mcq .opt img{background:#fff;border-radius:6px;max-height:110px}
.mcq .fb{display:none;margin-top:6px;padding:8px 12px;border-radius:8px;background:var(--ms);border:1px solid var(--ms-line);font-size:.93rem}.mcq.done .fb{display:block}
.stmts{margin:6px 0 4px 6px}.stmts div{display:grid;grid-template-columns:24px 1fr}
table.optt{border-collapse:collapse;margin:8px 0}table.optt td,table.optt th{border:1px solid var(--line);padding:4px 10px;font-size:.92rem}
.past .crop{background:#fff;border-radius:8px;padding:4px;margin:6px 0;text-align:center}.past .crop img{max-width:100%;height:auto}
.past .acts{display:flex;flex-wrap:wrap;gap:8px;margin-top:8px}.past .msimg{display:none;margin-top:8px}.past.showms .msimg{display:block}
.tagt{display:inline-block;font-size:.76rem;background:var(--soft);border-radius:999px;padding:1px 8px;margin:0 3px 3px 0;color:var(--muted);text-decoration:none}
table.list{border-collapse:collapse;width:100%;background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden;font-size:.94rem}
table.list th,table.list td{padding:9px 12px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}table.list th{background:var(--soft)}table.list tr:last-child td{border-bottom:0}
table.list a{font-weight:600;text-decoration:none}
.note{background:var(--accent-soft);border:1px solid var(--ms-line);border-radius:12px;padding:12px 16px;font-size:.95rem}
.timer{position:sticky;top:64px;z-index:20;display:flex;flex-wrap:wrap;gap:10px;align-items:center;justify-content:space-between;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:8px 14px;box-shadow:var(--shadow)}
.timer .clock{font-family:var(--display);font-size:1.5rem;font-weight:700}.timer .score{font-weight:700}
.markin{display:inline-flex;align-items:center;gap:6px;font-size:.88rem;margin-top:8px}.markin input{width:56px;font:inherit;padding:2px 6px;border:1px solid var(--line);border-radius:6px;background:var(--input);color:var(--ink)}
.sechead{text-align:center;font-family:var(--display);font-weight:700;font-size:1.2rem;margin:26px 0 4px}
input[type=search],select{font:inherit;padding:7px 10px;border:1px solid var(--line);border-radius:8px;background:var(--input);color:var(--ink)}
.part{grid-template-columns:54px 1fr}.part .lab{font-family:var(--display);font-weight:700;color:var(--accent)}
.ext{display:inline-block;background:var(--copper);color:#fff;font-size:.74rem;font-weight:700;border-radius:5px;padding:0 6px;margin-left:6px}
.passage{background:var(--soft);border-radius:10px;padding:10px 16px;margin:8px 0}.passage p{display:grid;grid-template-columns:28px 1fr;margin:6px 0}.passage p b{color:var(--muted);font-size:.85rem}
.notes-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:10px;margin:8px 0 18px}.ncard{display:block;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px 14px;text-decoration:none;color:inherit}.ncard:hover{border-color:var(--accent)}.ncard b{display:block;margin-bottom:4px}.ncard span{font-size:.85rem;color:var(--muted)}h2.nsec{margin:22px 0 6px;font-size:1.15rem}.ntoc{background:var(--soft);border-radius:10px;padding:8px 12px;margin:10px 0;font-size:.92rem}.ntoc a{margin-right:10px}
.notes h3{margin:18px 0 6px;font-size:1.08rem}.notes ul{margin:4px 0 8px;padding-left:22px}.notes li{margin:3px 0}
.keys{display:grid;grid-template-columns:repeat(2,1fr);gap:8px}@media(max-width:700px){.keys{grid-template-columns:1fr}}
.keys div{background:var(--soft);border-radius:10px;padding:8px 12px;font-size:.93rem}.keys b{display:block;color:var(--accent)}
.mist{background:rgba(194,65,59,.07);border:1px solid rgba(194,65,59,.25);border-radius:12px;padding:10px 16px;margin-top:14px}
.mist li{margin:3px 0}
.rp{border-left:5px solid var(--copper)}
.essay{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px 16px;margin:10px 0}.essay h3{margin:0 0 4px;font-size:1.05rem}
.essay .src{font-size:.8rem;color:var(--muted)}.essay details{margin-top:6px}.essay summary{cursor:pointer;color:var(--accent);font-weight:600}
.bands td:first-child{white-space:nowrap;font-weight:700}
.partlist{font-size:.86rem;color:var(--muted);margin:2px 0 6px}
.katex{font-size:1.05em}.mjx-d{display:block;text-align:center;margin:6px 0;overflow-x:auto}
.worked{background:var(--card);border:1px solid var(--line);border-left:5px solid var(--accent);border-radius:12px;padding:10px 16px;margin:12px 0}
.worked summary{cursor:pointer;color:var(--accent);font-weight:600}.worked ol{margin:6px 0;padding-left:22px}.worked li{margin:4px 0}
.keyans{background:var(--ms);border:1px solid var(--ms-line);border-radius:8px;padding:8px 12px}table.frm td:first-child{width:28%}
.hidden{display:none!important}.muted{color:var(--muted)}.small{font-size:.86rem}
footer{border-top:1px solid var(--line);padding:22px 0 30px;color:var(--muted);font-size:.85rem}
/* stanley-theme start */
:root{--tile:#6a3d9a;--sym:"Mu";--num:"22";--display:Playfair Display,Inter,sans-serif;--paper:#efeef6;--line:#e1e4ee;--soft:#eceef5;--hero-bg:#0a0c13;
  --accent:#6a3d9a;--accent-2:#502e73;--accent-soft:#f2eef6;--ms:#f2eef6;--ms-line:#e1d8eb}
[data-theme=dark]{--paper:#0f0d19;--card:#141222;--line:#251939;--soft:#1a1e2b;--input:#0f121b;--accent:#ad94c7;--accent-2:#bdaad3;--accent-soft:#1f1530;--ms:#1f1530;--ms-line:#251939}
body{font-family:Inter,system-ui,-apple-system,'Segoe UI',sans-serif;font-size:16px}
h1,h2,h3,.brand,.num{font-family:var(--display);letter-spacing:-.015em}
header.top{background:rgba(10,12,19,.9);-webkit-backdrop-filter:saturate(160%) blur(12px);backdrop-filter:saturate(160%) blur(12px);border-bottom:1px solid color-mix(in oklab,var(--tile) 40%,transparent)}
header.top .wrap{padding-top:8px;padding-bottom:8px}
.brand{position:relative;gap:12px}.brand svg{display:none}
.brand:before{content:var(--sym);display:grid;place-items:center;width:38px;height:38px;border-radius:10px;padding:3px 0 0 3px;font:700 17px/1 Space Grotesk,sans-serif;letter-spacing:-.02em;color:#fff;text-shadow:0 1px 2px rgba(0,0,0,.28);
  background:linear-gradient(145deg,color-mix(in oklab,var(--tile) 82%,#fff),var(--tile) 55%,color-mix(in oklab,var(--tile) 75%,#000));
  box-shadow:inset 0 1px 0 rgba(255,255,255,.25),inset 0 -2px 0 rgba(0,0,0,.2),0 6px 16px -8px var(--tile);transition:transform .22s}
.brand:after{content:var(--num);position:absolute;left:5px;top:50%;margin-top:-15px;font:500 7px/1 JetBrains Mono,monospace;color:rgba(255,255,255,.85)}
.brand:hover:before{transform:rotate(-6deg) scale(1.06)}
nav.main a{color:#c9cede;border-radius:999px;transition:background-color .15s,color .15s}
nav.main a:hover{background:rgba(255,255,255,.08);color:#fff}
nav.main a.on{background:color-mix(in oklab,var(--tile) 35%,transparent);color:#fff;box-shadow:inset 0 0 0 1px color-mix(in oklab,var(--tile) 60%,transparent)}
.tbtn{border-radius:999px}
.hero{background:radial-gradient(46rem 24rem at 8% -25%,color-mix(in oklab,var(--tile) 70%,transparent),transparent 65%),radial-gradient(40rem 26rem at 95% 110%,color-mix(in oklab,var(--tile) 38%,transparent),transparent 62%),var(--hero-bg);border-bottom:1px solid color-mix(in oklab,var(--tile) 35%,transparent)}
.hero:after{right:0;top:0;width:min(62%,760px);height:100%;transform:none;opacity:.32;background:url("data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 600 300%22 fill=%22none%22 stroke=%22%23fff%22 stroke-width=%222%22 stroke-linecap=%22round%22 stroke-linejoin=%22round%22%3E%3Cg transform=%22rotate(-8 300 150)%22%3E%3Cpath d=%22M0 90 C150 80 450 110 600 95%22/%3E%3Cpath d=%22M0 112 C150 102 450 132 600 117%22/%3E%3Cpath d=%22M0 134 C150 124 450 154 600 139%22/%3E%3Cpath d=%22M0 156 C150 146 450 176 600 161%22/%3E%3Cpath d=%22M0 178 C150 168 450 198 600 183%22/%3E%3Cellipse cx=%2280%22 cy=%22156%22 rx=%2211%22 ry=%228%22 transform=%22rotate(-20 80 156)%22 fill=%22%23fff%22/%3E%3Cpath d=%22M90 154 L90 94%22/%3E%3Cellipse cx=%22150%22 cy=%22134%22 rx=%2211%22 ry=%228%22 transform=%22rotate(-20 150 134)%22 fill=%22%23fff%22/%3E%3Cpath d=%22M160 132 L160 72%22/%3E%3Cellipse cx=%22220%22 cy=%22146%22 rx=%2211%22 ry=%228%22 transform=%22rotate(-20 220 146)%22/%3E%3Cpath d=%22M230 144 L230 84%22/%3E%3Cellipse cx=%22290%22 cy=%22112%22 rx=%2211%22 ry=%228%22 transform=%22rotate(-20 290 112)%22 fill=%22%23fff%22/%3E%3Cpath d=%22M300 110 L300 50%22/%3E%3Cellipse cx=%22360%22 cy=%22128%22 rx=%2211%22 ry=%228%22 transform=%22rotate(-20 360 128)%22/%3E%3Cpath d=%22M370 126 L370 66%22/%3E%3Cellipse cx=%22430%22 cy=%22104%22 rx=%2211%22 ry=%228%22 transform=%22rotate(-20 430 104)%22 fill=%22%23fff%22/%3E%3Cpath d=%22M440 102 L440 42%22/%3E%3Cellipse cx=%22500%22 cy=%22140%22 rx=%2211%22 ry=%228%22 transform=%22rotate(-20 500 140)%22 fill=%22%23fff%22/%3E%3Cpath d=%22M510 138 L510 78%22/%3E%3Cpath d=%22M290 50 L360 50 L360 66 L290 66 Z%22 fill=%22%23fff%22/%3E%3Ctext x=%2210%22 y=%22150%22 font-family=%22Georgia,serif%22 font-size=%22110%22 fill=%22%23fff%22 stroke=%22none%22 fill-opacity=%22.8%22%3E&%23119070;%3C/text%3E%3C/g%3E%3C/svg%3E") right center/auto 118% no-repeat;-webkit-mask:linear-gradient(90deg,transparent 12%,#000 78%);mask:linear-gradient(90deg,transparent 12%,#000 78%)}
.hero.small:after{opacity:.22}
.hero h1{font-size:clamp(1.9rem,4.6vw,2.8rem);line-height:1.05}.hero.small h1{font-size:clamp(1.5rem,3.6vw,2rem)}
.hero p{color:#b9bfd0}.crumbs{color:#9aa1b5}
.pill{font-family:JetBrains Mono,monospace;font-size:.74rem;border-color:color-mix(in oklab,var(--tile) 45%,rgba(255,255,255,.2));background:color-mix(in oklab,var(--tile) 18%,transparent)}
h2.sec:before{content:"";width:10px;height:10px;border-radius:3px;background:var(--tile);flex:none}
.card,a.trow,.q,.filters,table.list,.essay{border-radius:16px}
a.trow{transition:transform .22s cubic-bezier(.2,.8,.2,1),box-shadow .22s,border-color .22s}
a.trow:hover,a.trow:focus-visible{transform:translateY(-2px);border-color:color-mix(in oklab,var(--mc,var(--accent)) 55%,var(--line));box-shadow:0 14px 34px -18px color-mix(in oklab,var(--mc,var(--accent)) 75%,transparent)}
a.trow .code{font-family:JetBrains Mono,ui-monospace,monospace;font-weight:500;font-size:.88rem}
.modhead .tag{border-radius:9px;background:linear-gradient(145deg,color-mix(in oklab,var(--mc) 82%,#fff),var(--mc) 55%,color-mix(in oklab,var(--mc) 75%,#000));box-shadow:inset 0 1px 0 rgba(255,255,255,.22),inset 0 -2px 0 rgba(0,0,0,.18)}
.btn{border-radius:10px;transition:transform .15s,background-color .15s}.btn:hover{transform:translateY(-1px)}
[data-theme=dark] .btn:not(.ghost){color:#0b0d14!important}
a:focus-visible,button:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
@media (max-width:640px){.hero:after{width:100%;opacity:.18}}
@media (prefers-reduced-motion:reduce){a.trow,.btn,.brand:before{transition:none}a.trow:hover,.btn:hover,.brand:hover:before{transform:none}}
.hero h1{letter-spacing:-.04em}
/* stanley-theme end */
@media print{header.top,.hero,.filters,.tabs,.stbtns,footer,.timer,.acts{display:none!important}.panel{display:block!important}details.ms{display:none}body{background:#fff}.q{box-shadow:none;break-inside:avoid}}
"""

JS = r"""
(function(){
const LS={get(k,d){try{const v=localStorage.getItem('edxmus:'+k);return v===null?d:JSON.parse(v)}catch(e){return d}},
          set(k,v){try{localStorage.setItem('edxmus:'+k,JSON.stringify(v))}catch(e){}}};
window.LS=LS;
function renderMath(el){if(window.renderMathInElement){try{renderMathInElement(el||document.body,{delimiters:[{left:'\\[',right:'\\]',display:true},{left:'\\(',right:'\\)',display:false}],throwOnError:false})}catch(e){}}}
window.renderMath=renderMath;
// theme
const th=LS.get('theme',null)||(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light');
document.documentElement.dataset.theme=th;
// dictation: play the melody (tokens "C5/q", "F#4/e.", "r/h", "|") with a soft piano-like tone
let AC=null,playing=[];
function stopMel(){playing.forEach(o=>{try{o.stop()}catch(e){}});playing=[]}
const STEP={C:0,D:2,E:4,F:5,G:7,A:9,B:11},DUR={w:4,h:2,q:1,e:0.5,s:0.25};
function playMel(src,bpm,key){stopMel();AC=AC||new (window.AudioContext||window.webkitAudioContext)();const beat=60/bpm;let t=AC.currentTime+0.15;
  const ks=key>0?['F','C','G','D','A','E','B'].slice(0,key):key<0?['B','E','A','D','G','C','F'].slice(0,-key):[];const barAcc={};
  src.split(/\s+/).forEach(tok=>{if(!tok)return;if(tok==='|'){for(const k in barAcc)delete barAcc[k];return}
    const [p,d]=tok.split('/');const dots=(d.match(/\./g)||[]).length;let len=DUR[d.replace(/\./g,'')]*(dots===1?1.5:dots===2?1.75:1)*beat;
    if(p!=='r'){const m=p.match(/^([A-G])(#|b|n)?(\d)$/);let acc=m[2];if(acc)barAcc[m[1]+m[3]]=acc;else acc=barAcc[m[1]+m[3]]||(ks.includes(m[1])?(key>0?'#':'b'):'');
      const midi=12*(+m[3]+1)+STEP[m[1]]+(acc==='#'?1:acc==='b'?-1:0);const f=440*Math.pow(2,(midi-69)/12);
      [1,2,3].forEach((h,i)=>{const o=AC.createOscillator(),g=AC.createGain();o.type=i?'sine':'triangle';o.frequency.value=f*h;
        const a=[0.32,0.09,0.04][i];g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(a,t+0.012);g.gain.exponentialRampToValueAtTime(a*0.35,t+Math.min(0.5,len*0.6));
        g.gain.exponentialRampToValueAtTime(0.0008,t+len*0.98);o.connect(g).connect(AC.destination);o.start(t);o.stop(t+len);playing.push(o)})}
    t+=len})}
document.addEventListener('click',e=>{const b=e.target.closest('.play,.stop');if(!b)return;
  if(b.classList.contains('stop')){stopMel();return}const box=b.closest('.listen');const sp=+(box.querySelector('.rate')||{value:1}).value;
  playMel(b.dataset.play,(+b.dataset.bpm||80)*sp,+b.dataset.key||0)});
document.addEventListener('DOMContentLoaded',()=>{
  const tb=document.getElementById('themebtn');
  if(tb){tb.onclick=()=>{const t=document.documentElement.dataset.theme==='dark'?'light':'dark';document.documentElement.dataset.theme=t;LS.set('theme',t)}}
  renderMath(document.body);
  bind(document);
  // tabs
  document.querySelectorAll('.tabs').forEach(t=>{const bs=t.querySelectorAll('button');bs.forEach(b=>b.onclick=()=>{bs.forEach(x=>x.classList.toggle('on',x===b));document.querySelectorAll('.panel').forEach(p=>p.classList.toggle('on',p.id===b.dataset.p));LS.set('tab',b.dataset.p)});
    const last=LS.get('tab',null); const want=location.hash&&document.querySelector(location.hash)?document.querySelector(location.hash).closest('.panel'):null;
    const pick=want?want.id:last; const b=[...bs].find(x=>x.dataset.p===pick); if(b)b.click();});
  // filters
  document.querySelectorAll('.filters').forEach(f=>{const run=()=>filt(f);f.querySelectorAll('input,select').forEach(i=>i.addEventListener('input',run));run()});
  bars();
  if(document.querySelector('.exam'))exam();
  if(window.QDATA&&document.getElementById('qf'))quickfire();
  if(window.QDATA&&document.getElementById('srch'))search();
  if(window.QDATA&&document.getElementById('bform'))builder();
});
function bind(root){
  // status buttons
  root.querySelectorAll('.q[data-id]').forEach(q=>{
    const id=q.dataset.id, st=LS.get('st:'+id,0); setSt(q,st);
    q.querySelectorAll('.stbtns button').forEach(b=>b.onclick=()=>{const v=+b.dataset.v; const cur=LS.get('st:'+id,0); const nv=cur===v?0:v; LS.set('st:'+id,nv); setSt(q,nv); bars()});
  });
  // mark-scheme ticks
  root.querySelectorAll('table.mst .pt').forEach(p=>p.onclick=()=>{p.classList.toggle('ticked');const q=p.closest('.q');if(q){const ti=q.querySelectorAll('.pt.ticked').length;const inp=q.querySelector('.markin input');if(inp&&!inp.dataset.touched){inp.value=Math.min(ti,+inp.max);inp.dispatchEvent(new Event('input'))}}});
  // MCQs
  root.querySelectorAll('.mcq').forEach(m=>{
    m.querySelectorAll('.opt').forEach(o=>o.onclick=()=>{
      if(m.classList.contains('done')&&!m.closest('.exam'))return;
      const ok=o.dataset.l===m.dataset.ans;
      if(m.closest('.exam')){m.querySelectorAll('.opt').forEach(x=>x.classList.remove('sel'));o.classList.add('sel');m.dataset.chosen=o.dataset.l;o.style.borderColor='var(--accent)';m.querySelectorAll('.opt').forEach(x=>{if(x!==o)x.style.borderColor=''});examScore();return}
      m.classList.add('done');o.classList.add(ok?'right':'wrong');
      m.querySelector(`.opt[data-l="${m.dataset.ans}"]`).classList.add('right');
      const q=m.closest('.q'); if(q){const id=q.dataset.id; LS.set('st:'+id, ok?2:1); setSt(q, ok?2:1); bars()}
    });
  });
  // past question MS toggles
  root.querySelectorAll('.past .showms-btn').forEach(b=>b.onclick=()=>{const p=b.closest('.past');p.classList.toggle('showms');const im=p.querySelector('.msimg img');if(im&&!im.src)im.src=im.dataset.src;b.textContent=p.classList.contains('showms')?(p.querySelector('.keyans')?'Hide answer':'Hide mark scheme'):(p.querySelector('.keyans')?'Show answer':'Mark scheme')});
}
window.bindQ=bind;
function setSt(q,st){q.dataset.st=st;q.querySelectorAll('.stbtns button').forEach(b=>{b.className=(+b.dataset.v===st)?'on'+st:''})}
function bars(){document.querySelectorAll('[data-ids]').forEach(el=>{const ids=el.dataset.ids.split(' ').filter(Boolean);if(!ids.length)return;const s=ids.filter(i=>LS.get('st:'+i,0)===2).length;const bar=el.querySelector('.bar i');if(bar)bar.style.width=(100*s/ids.length)+'%';const t=el.querySelector('.prog');if(t)t.textContent=s+'/'+ids.length+' secure'})}
function filt(f){const scope=document.getElementById(f.dataset.scope)||document;const ds=[...f.querySelectorAll('input[name=d]:checked')].map(x=>x.value);
  const kw=(f.querySelector('input[type=search]')||{}).value||'';const st=(f.querySelector('select[name=st]')||{}).value||'';const ty=(f.querySelector('select[name=ty]')||{}).value||'';
  let n=0;scope.querySelectorAll('.q').forEach(q=>{let show=ds.includes(q.dataset.d);if(kw&&!q.textContent.toLowerCase().includes(kw.toLowerCase()))show=false;
    if(st!==''){const s=LS.get('st:'+q.dataset.id,0);if(String(s)!==st)show=false}
    if(ty&&!(q.dataset.ty||'').split(' ').includes(ty))show=false;q.classList.toggle('hidden',!show);if(show)n++});
  const c=f.querySelector('.count');if(c)c.textContent=n+' shown'}
// ---------------------------------------------------------------- exam mode
let examState=null;
function exam(){const ex=document.querySelector('.exam');const id=ex.dataset.id;const secs=+ex.dataset.secs;
  examState=LS.get('exam:'+id,{left:secs,run:false});const clk=document.getElementById('clock');const go=document.getElementById('go');let timer=null;
  const draw=()=>{const s=Math.max(0,examState.left);clk.textContent=`${Math.floor(s/3600)}:${String(Math.floor(s%3600/60)).padStart(2,'0')}:${String(s%60).padStart(2,'0')}`;clk.style.color=s<600?'var(--bad)':''};
  const tick=()=>{examState.left--;draw();LS.set('exam:'+id,examState);if(examState.left<=0){stop();alert('Time is up.')}};
  const start=()=>{examState.run=true;timer=setInterval(tick,1000);go.textContent='Pause';LS.set('exam:'+id,examState)};
  const stop=()=>{examState.run=false;clearInterval(timer);go.textContent='Start';LS.set('exam:'+id,examState)};
  go.onclick=()=>examState.run?stop():start();document.getElementById('reset').onclick=()=>{if(!confirm('Reset the timer?'))return;stop();examState.left=secs;draw();LS.set('exam:'+id,examState)};
  draw();if(examState.run)start();
  document.querySelectorAll('.markin input').forEach(i=>{const k='mk:'+id+':'+i.dataset.q;const v=LS.get(k,'');if(v!=='')i.value=v;i.addEventListener('input',()=>{i.dataset.touched=1;let v=Math.max(0,Math.min(+i.max,+i.value||0));LS.set(k,i.value===''?'':v);examScore()})});
  document.getElementById('revealmcq').onclick=()=>{document.querySelectorAll('.exam .mcq').forEach(m=>{m.classList.add('done');m.querySelector(`.opt[data-l="${m.dataset.ans}"]`).classList.add('right');if(m.dataset.chosen&&m.dataset.chosen!==m.dataset.ans)m.querySelector(`.opt[data-l="${m.dataset.chosen}"]`).classList.add('wrong')});examScore()};
  examScore()}
function examScore(){const ex=document.querySelector('.exam');if(!ex)return;let a=0;document.querySelectorAll('.exam .mcq').forEach(m=>{if(m.dataset.chosen===m.dataset.ans)a++});
  let b=0;document.querySelectorAll('.markin input').forEach(i=>b+=(+i.value||0));const tot=+ex.dataset.total;const s=a+b;
  const el=document.getElementById('score');if(el)el.textContent=`Score: ${s} / ${tot}`;LS.set('score:'+ex.dataset.id,s)}
// ---------------------------------------------------------------- quick-fire
function diffHtml(d){const L=['','Foundation','Core','Standard','Hard','Stretch'];let s=`<span class="diff d${d}" title="Difficulty ${d}/5">`;for(let i=1;i<=5;i++)s+=`<i class="${i<=d?'on':''}"></i>`;return s+` ${L[d]}</span>`}
function quickfire(){const D=window.QDATA;const qs=new URLSearchParams(location.search);const sel={paper:document.getElementById('fpaper'),topic:document.getElementById('ftopic'),src:document.getElementById('fsrc'),d:document.getElementById('fdiff')};
  if(qs.get('topic'))sel.topic.value=qs.get('topic');
  const box=document.getElementById('qf');let cur=null;
  function pool(){return D.items.filter(it=>(!sel.paper.value||it.p.includes(+sel.paper.value))&&(!sel.topic.value||it.t.includes(sel.topic.value))&&(!sel.src.value||it.k===sel.src.value)&&(!sel.d.value||String(it.d)===sel.d.value))}
  function next(){const P=pool();document.getElementById('qfn').textContent=P.length+' in pool';if(!P.length){box.innerHTML='<p class="muted">Nothing matches these filters.</p>';return}
    const w=P.map(it=>{const s=LS.get('st:'+it.id,0);return s===1?3:s===2?0.35:1});let r=Math.random()*w.reduce((a,b)=>a+b,0);let i=0;while(r>w[i]){r-=w[i];i++}cur=P[Math.min(i,P.length-1)];
    box.innerHTML=cur.h;box.querySelectorAll('img[data-src]').forEach(im=>im.src=im.dataset.src);renderMath(box);
    bind(box)}
  Object.values(sel).forEach(s=>s.onchange=next);document.getElementById('qfnext').onclick=next;
  document.addEventListener('keydown',e=>{if(e.target.tagName==='INPUT'||e.target.tagName==='SELECT')return;if(e.key==='n'||e.key===' '){e.preventDefault();next()}});next()}
// ---------------------------------------------------------------- search
function search(){const D=window.QDATA;const inp=document.getElementById('srch');const out=document.getElementById('res');
  const run=()=>{const q=inp.value.trim().toLowerCase();if(q.length<2){out.innerHTML='';return}const terms=q.split(/\s+/);
    const hits=D.items.filter(it=>terms.every(t=>it.s.includes(t))).slice(0,80);
    out.innerHTML=`<p class="muted">${hits.length===80?'80+':hits.length} matches</p>`+hits.map(it=>`<a class="trow" href="${it.u}"><div><div class="nm">${it.n}</div><div class="meta">${it.s.slice(0,220).replace(/</g,'&lt;')}…</div></div><div style="margin-left:auto">${diffHtml(it.d)}</div></a>`).join('')};
  inp.addEventListener('input',run);const q0=new URLSearchParams(location.search).get('q');if(q0){inp.value=q0;run()}}
})();
"""

from .builder_js import JS as _BJS, CSS as _BCSS
i = JS.rindex("})();")
JS = JS[:i] + _BJS + JS[i:]
CSS = CSS + _BCSS
