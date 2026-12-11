"""
FlowIT – mockup af afdelingsskærm med patient-PiP og liveflow-tidslinje.

Brug i din Streamlit-app:

    from flowit_mockup import vis_flowit_mockup
    vis_flowit_mockup()

Al data er fiktiv (opdigtede navne/ID'er). Se bunden af filen for, hvordan
tidsestimaterne kan hentes fra jeres rigtige data.
"""

import json
import streamlit.components.v1 as components

NOW = 7 * 60 + 45  # "klokken er 07:45" i mockuppen (minutter siden midnat)


# ---------------------------------------------------------------------
# Fiktive patienter
# ---------------------------------------------------------------------
def _flow(aktiv, elapsed, ests):
    """
    ests   = 5 estimater (min) fra start af trin i til start af trin i+1
    aktiv  = index (0-5) for det trin patienten er i nu
    elapsed= antal minutter patienten har været i det aktive trin
    """
    cum = [0]
    for e in ests:
        cum.append(cum[-1] + e)
    t0 = NOW - elapsed - cum[aktiv]

    steps = []
    for i in range(6):
        est = ests[i] if i < 5 else None
        s = e = None
        if i < aktiv:
            s = t0 + cum[i]
            e = s + max(1, round(ests[i] * 0.6))
        elif i == aktiv:
            s = t0 + cum[i]
        steps.append({"s": s, "e": e, "est": est})
    return steps


# Optimale estimater (min) mellem trinene – PLACEHOLDERS, erstat med jeres måltider
OPT = {
    "SPOS":         [8, 12, 15, 30, 45],
    "Rundebaseret": [8, 12, 30, 30, 45],
}


def _pt(n, navn, alder, seng, diagnose, triage, ews, bp_type, analyser,
        aktiv, elapsed, ests, bestilt_af="Triagesygeplejerske",
        laege="Vagthavende læge", udsk_til="Hjem"):
    return {
        "id": f"AKA-2026-{n:04d}",
        "navn": navn, "alder": alder, "seng": seng,
        "diagnose": diagnose, "triage": triage, "ews": ews,
        "bpType": bp_type, "analyser": analyser,
        "bestiltAf": bestilt_af, "laege": laege, "udskTil": udsk_til,
        "aktiv": aktiv, "nu": NOW, "opt": OPT[bp_type],
        "steps": _flow(aktiv, elapsed, ests),
    }


PATIENTER = [
    _pt(412, "Hans-Christian Møller", 86, "A04", "Dyspnø, mistanke om lungeemboli",
        "yellow", 2, "SPOS", ["D-dimer", "C-reaktivt protein", "Leukocytter"],
        3, 18, [12, 18, 30, 40, 75], udsk_til="Indlæggelse (medicinsk)"),
    _pt(413, "Karen Skov Lund", 72, "A07", "Abdominalsmerter",
        "yellow", 1, "Rundebaseret", ["C-reaktivt protein", "Leukocytter"],
        2, 8, [15, 20, 35, 45, 60]),
    _pt(414, "Poul Erik Nygaard", 79, "A12", "Brystsmerter",
        "red", 3, "SPOS", ["D-dimer", "C-reaktivt protein", "Leukocytter"],
        4, 22, [10, 12, 25, 38, 50], laege="Speciallæge", udsk_til="Indlæggelse (kardiologisk)"),
    _pt(415, "Mette Holm", 45, "B02", "Mistanke om pneumoni",
        "yellow", 0, "Rundebaseret", ["C-reaktivt protein", "Leukocytter"],
        1, 10, [20, 25, 40, 45, 70]),
    _pt(416, "Svend Aage Bruun", 91, "B05", "Fald, hoftesmerter",
        "yellow", 2, "SPOS", ["C-reaktivt protein", "Leukocytter"],
        5, 15, [14, 16, 28, 35, 55], udsk_til="Ortopædkirurgisk afdeling"),
    _pt(417, "Ida Kjær", 33, "B09", "Mavesmerter",
        "green", 0, "Rundebaseret", ["C-reaktivt protein", "Leukocytter"],
        0, 6, [18, 22, 35, 40, 60]),
    _pt(418, "Jens Ole Thygesen", 68, "C01", "Tung i brystet",
        "red", 4, "SPOS", ["D-dimer", "C-reaktivt protein", "Leukocytter"],
        3, 35, [8, 10, 22, 38, 45], laege="Speciallæge", udsk_til="Indlæggelse (kardiologisk)"),
    _pt(419, "Birgit Vestergaard", 81, "C03", "Konfusion, mistanke om UVI",
        "yellow", 2, "Rundebaseret", ["C-reaktivt protein", "Leukocytter"],
        2, 30, [20, 25, 45, 40, 65], udsk_til="Indlæggelse (medicinsk)"),
    _pt(420, "Anders Friis", 54, "C06", "Svimmelhed",
        "green", 1, "SPOS", ["C-reaktivt protein", "Leukocytter"],
        4, 40, [15, 15, 30, 35, 50]),
    _pt(421, "Lone Mortensen", 62, "C10", "Benødem, mistanke om DVT",
        "yellow", 1, "SPOS", ["D-dimer", "C-reaktivt protein"],
        3, 5, [12, 14, 28, 30, 55]),
    _pt(422, "Torben Skaarup", 77, "D02", "KOL-exacerbation",
        "red", 3, "Rundebaseret", ["C-reaktivt protein", "Leukocytter"],
        1, 25, [20, 30, 40, 45, 80], udsk_til="Indlæggelse (lungemedicinsk)"),
    _pt(423, "Susanne Rask", 29, "D04", "Feber",
        "green", 0, "SPOS", ["C-reaktivt protein", "Leukocytter"],
        2, 3, [15, 18, 30, 35, 50]),
]

DATA = {
    "afd": "AKA – Akutafdelingen (mockup)",
    "nu": NOW,
    "patienter": PATIENTER,
}


# ---------------------------------------------------------------------
# HTML / JS (selvstændig komponent)
# ---------------------------------------------------------------------
HTML = r"""<!doctype html>
<html lang="da"><head><meta charset="utf-8">
<style>
  *{box-sizing:border-box}
  body{margin:0;background:#0b1220;color:#e6edf7;font:13px system-ui,"Segoe UI",Arial,sans-serif}
  .top{display:flex;justify-content:space-between;align-items:center;padding:9px 12px;background:#121c30;border-bottom:1px solid #26334d}
  .top .t{font-weight:700;font-size:14px;letter-spacing:.2px}
  .top .k{color:#8aa0c0;font-size:12px}
  .hint{padding:6px 12px;color:#8aa0c0;font-size:12px}
  table{width:100%;border-collapse:collapse}
  th{text-align:left;color:#8aa0c0;font-weight:600;padding:6px 8px;font-size:11px;border-bottom:1px solid #26334d;white-space:nowrap}
  td{padding:7px 8px;border-bottom:1px solid #1b2740;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:230px}
  tr:hover td{background:#16233b}
  .navn{cursor:pointer;font-weight:600;color:#fff;border-bottom:1px dotted #6f8fc2}
  .navn:hover{color:#8cc0ff}
  .dot{display:inline-block;width:12px;height:12px;border-radius:50%}
  .ews{display:inline-block;min-width:22px;text-align:center;padding:1px 6px;border-radius:9px;background:#1f2d49;font-weight:600}
  .ews.h{background:#7a2530}
  .cur{display:inline-block;padding:1px 8px;border-radius:9px;background:#1d3a6b;color:#cfe3ff;font-size:12px}

  #pip{position:fixed;display:none;width:384px;background:#0f1a2e;border:1px solid #3b5a8c;
       border-radius:10px;box-shadow:0 12px 34px rgba(0,0,0,.65);padding:10px 12px;z-index:50;pointer-events:none}
  #pip .pt{font-size:10px;letter-spacing:.8px;text-transform:uppercase;color:#7ea4de;font-weight:700}
  #pip .nm{font-size:17px;font-weight:700;margin-top:2px}
  #pip .al{color:#9fb3d1;margin-bottom:4px}
  #pip .ft{margin-top:4px;color:#7d8fae;font-size:11px}

  #modal{position:fixed;inset:0;background:rgba(0,0,0,.65);display:none;z-index:99;padding:16px}
  #modal .box{background:#0b1220;border:1px solid #3b5a8c;border-radius:10px;height:100%;display:flex;flex-direction:column}
  #modal .bar{display:flex;justify-content:space-between;padding:6px 10px;color:#8aa0c0;font-size:12px}
  #modal button{background:#1d3a6b;color:#fff;border:0;border-radius:6px;padding:3px 10px;cursor:pointer}
  #modal iframe{flex:1;border:0;width:100%}
</style></head>
<body>
<div class="top"><div class="t" id="titel"></div><div class="k" id="klok"></div></div>
<div class="hint">Hold musen over et navn for patientbekræftelse · klik på navnet for fuld liveflow i nyt vindue</div>
<table>
  <thead><tr><th>Seng</th><th>Triage</th><th>Navn</th><th>A-diagnose</th><th>EWS</th><th>Aktuelt trin</th></tr></thead>
  <tbody id="rows"></tbody>
</table>

<div id="pip"></div>
<div id="modal"><div class="box"><div class="bar"><span>Liveflow (pop-up blev blokeret – vises her)</span><button id="mclose">Luk</button></div><iframe id="mframe"></iframe></div></div>

<!-- Fælles bibliotek: bruges både her og i det nye vindue -->
<script type="text/plain" id="lib">
var STEPS=[
 {k:'bp_best',n:'BP Bestilling',c:'BP best.',l:['BP','Bestilling']},
 {k:'lkon',n:'L. kon',c:'L. kon',l:['L. kon']},
 {k:'bp',n:'BP',c:'BP',l:['BP']},
 {k:'ana',n:'ANA',c:'ANA',l:['ANA']},
 {k:'vurd',n:'Lægefaglig vurdering',c:'Vurd.',l:['Lægefaglig','vurdering']},
 {k:'udsk',n:'Udskrivelse',c:'Udskr.',l:['Udskrivelse']}
];
var COL={done:'#2fbf71',active:'#3b82f6',pending:'#55637d'};

function pad2(n){return (n<10?'0':'')+n}
function fmt(m){
  if(m==null) return '–';
  m=((m%1440)+1440)%1440;
  return pad2(Math.floor(m/60))+':'+pad2(Math.floor(m%60));
}

// Udregner start/slut for alle trin (faktisk eller forventet)
function resolve(p){
  var out=[];
  p.steps.forEach(function(st,i){
    var status=i<p.aktiv?'done':(i===p.aktiv?'active':'pending');
    var s=st.s,e=st.e,expS=false,expE=false;
    if(s==null){ s=out[i-1].s+(p.steps[i-1].est||0); expS=true; }
    if(e==null && st.est!=null){ e=s+st.est; expE=true; }
    out.push({k:STEPS[i].k,n:STEPS[i].n,c:STEPS[i].c,s:s,e:e,est:st.est,
              status:status,expS:expS,expE:expE});
  });
  return out;
}

// Tidslinje som pil. Afstand mellem cirkler afgøres af estimeret tid til næste trin.
function renderFlow(p,W,compact,sel){
  var r=resolve(p);
  var R=compact?14:24, padX=compact?26:56, y=compact?36:84, H=compact?96:190;
  var minGap=2*R+(compact?16:34);
  var avail=W-2*padX-(compact?14:24);
  var ests=[0,1,2,3,4].map(function(i){return Math.max(1,p.steps[i].est||1)});
  var sum=ests.reduce(function(a,b){return a+b},0);
  var extra=Math.max(0,avail-5*minGap);
  var xs=[padX];
  for(var i=0;i<5;i++) xs.push(xs[i]+minGap+extra*ests[i]/sum);

  var id='ah'+(compact?'c':'f');
  var svg='<svg xmlns="http://www.w3.org/2000/svg" width="'+W+'" height="'+H+'" viewBox="0 0 '+W+' '+H+
          '" style="display:block;max-width:100%;font-family:system-ui,Segoe UI,Arial,sans-serif">';
  svg+='<defs><marker id="'+id+'" markerWidth="10" markerHeight="10" refX="7" refY="5" orient="auto">'+
       '<path d="M0,0 L10,5 L0,10 z" fill="'+COL.pending+'"/></marker></defs>';

  var xa=xs[p.aktiv];
  svg+='<line x1="6" y1="'+y+'" x2="'+xa+'" y2="'+y+'" stroke="'+COL.done+'" stroke-width="4" stroke-linecap="round"/>';
  svg+='<line x1="'+xa+'" y1="'+y+'" x2="'+(W-8)+'" y2="'+y+'" stroke="'+COL.pending+
       '" stroke-width="4" stroke-dasharray="10 6" marker-end="url(#'+id+')"/>';

  if(!compact){
    for(var g=0;g<5;g++){
      var mid=(xs[g]+xs[g+1])/2;
      svg+='<text x="'+mid+'" y="'+(y-R+2)+'" text-anchor="middle" font-size="12" fill="#8aa0c0">~'+
           Math.round(p.steps[g].est)+' min</text>';
    }
  }

  r.forEach(function(s,i){
    var col=COL[s.status], x=xs[i];
    svg+='<g class="node" data-i="'+i+'" style="cursor:pointer">';
    if(s.status==='active'){
      svg+='<circle cx="'+x+'" cy="'+y+'" r="'+R+'" fill="'+col+'" opacity=".4">'+
           '<animate attributeName="r" values="'+R+';'+(R+10)+';'+R+'" dur="1.6s" repeatCount="indefinite"/>'+
           '<animate attributeName="opacity" values=".45;0;.45" dur="1.6s" repeatCount="indefinite"/></circle>';
    }
    if(sel===i){
      svg+='<circle cx="'+x+'" cy="'+y+'" r="'+(R+6)+'" fill="none" stroke="#ffffff" stroke-width="2"/>';
    }
    svg+='<circle cx="'+x+'" cy="'+y+'" r="'+R+'" fill="'+(s.status==='pending'?'#0f1a2e':col)+
         '" stroke="'+col+'" stroke-width="3"/>';
    svg+='<text x="'+x+'" y="'+(y+(compact?4:6))+'" text-anchor="middle" font-size="'+(compact?11:16)+
         '" font-weight="700" fill="#fff">'+(s.status==='done'?'✓':(i+1))+'</text>';

    var lines=compact?[s.c]:STEPS[i].l;
    lines.forEach(function(t,j){
      svg+='<text x="'+x+'" y="'+(y+R+(compact?15:22)+j*15)+'" text-anchor="middle" font-size="'+
           (compact?10:13)+'" font-weight="600" fill="#e6edf7">'+t+'</text>';
    });
    var ty=compact?(y+R+28):(y+R+22+lines.length*15+4);
    svg+='<text x="'+x+'" y="'+ty+'" text-anchor="middle" font-size="'+(compact?10:12)+'" fill="#8aa0c0">'+
         (s.expS?'~':'')+fmt(s.s)+'</text>';
    svg+='</g>';
  });
  return svg+'</svg>';
}

// Tekst der vises, når man trykker på en cirkel
function info(p,r,i){
  var s=r[i];
  var T=function(m,exp){return m==null?'–':(exp?'forventet ca. ':'')+fmt(m)};
  var status={done:'Afsluttet',active:'I gang',pending:'Afventer'}[s.status];
  var rows=[['Status',status]];
  switch(s.k){
    case 'bp_best':
      rows.push(['Bestilt kl.',T(s.s,s.expS)],['Bestilt af',p.bestiltAf],['Bestilte analyser',p.analyser.join(', ')]);
      break;
    case 'lkon':
      rows.push(['Start',T(s.s,s.expS)],['Slut',T(s.e,s.expE)],['Læge',p.laege]);
      break;
    case 'bp':
      rows.push(['Tidspunkt for prøvetagning',T(s.s,s.expS)],
                ['Type',p.bpType==='SPOS'?'SPOS':'Rundebaseret'],
                ['Sluttidspunkt',T(s.e,s.expE)]);
      break;
    case 'ana':
      var tot=s.status==='done'?(s.e-s.s)+' min':
              (s.status==='active'?(p.nu-s.s)+' min indtil nu (i gang)':'ca. '+s.est+' min (estimat)');
      rows.push(['Starttidspunkt',T(s.s,s.expS)],['Analyseres for',p.analyser.join(', ')],
                ['Sluttidspunkt',T(s.e,s.expE)],['Samlet tid for analysen',tot]);
      break;
    case 'vurd':
      rows.push(['Start',T(s.s,s.expS)],['Slut',T(s.e,s.expE)],['Ansvarlig',p.laege]);
      break;
    case 'udsk':
      rows.push([s.status==='done'?'Udskrevet kl.':'Forventet udskrivelse',T(s.s,false)],['Udskrives til',p.udskTil]);
      break;
  }
  return rows;
}

function infoHTML(p,r,i){
  var rows=info(p,r,i), h='<div class="ttl">'+(i+1)+'. '+r[i].n+'</div><dl>';
  rows.forEach(function(x){h+='<dt>'+x[0]+'</dt><dd>'+x[1]+'</dd>'});
  return h+'</dl>';
}

// ---------- Optimalt flow ----------
function optTimes(p){
  var t=[p.steps[0].s];
  for(var i=0;i<5;i++) t.push(t[i]+p.opt[i]);
  return t;
}
function renderOpt(p,W){
  var r=resolve(p), ot=optTimes(p), TEAL='#14b8a6';
  var R=24, padX=56, y=84, H=204, minGap=2*R+34, avail=W-2*padX-24;
  var ests=p.opt.map(function(e){return Math.max(1,e)});
  var sum=ests.reduce(function(a,b){return a+b},0);
  var extra=Math.max(0,avail-5*minGap);
  var xs=[padX];
  for(var i=0;i<5;i++) xs.push(xs[i]+minGap+extra*ests[i]/sum);

  var svg='<svg xmlns="http://www.w3.org/2000/svg" width="'+W+'" height="'+H+'" viewBox="0 0 '+W+' '+H+
          '" style="display:block;max-width:100%;font-family:system-ui,Segoe UI,Arial,sans-serif">';
  svg+='<defs><marker id="aho" markerWidth="10" markerHeight="10" refX="7" refY="5" orient="auto">'+
       '<path d="M0,0 L10,5 L0,10 z" fill="'+TEAL+'"/></marker></defs>';
  svg+='<line x1="6" y1="'+y+'" x2="'+(W-8)+'" y2="'+y+'" stroke="'+TEAL+'" stroke-width="4" marker-end="url(#aho)"/>';
  for(var g=0;g<5;g++){
    svg+='<text x="'+((xs[g]+xs[g+1])/2)+'" y="'+(y-R+2)+'" text-anchor="middle" font-size="12" fill="#8aa0c0">~'+p.opt[g]+' min</text>';
  }
  r.forEach(function(s,i){
    var x=xs[i], lines=STEPS[i].l;
    svg+='<circle cx="'+x+'" cy="'+y+'" r="'+R+'" fill="#0f1a2e" stroke="'+TEAL+'" stroke-width="3"/>';
    svg+='<text x="'+x+'" y="'+(y+6)+'" text-anchor="middle" font-size="16" font-weight="700" fill="#5eead4">'+(i+1)+'</text>';
    lines.forEach(function(t,j){
      svg+='<text x="'+x+'" y="'+(y+R+22+j*15)+'" text-anchor="middle" font-size="13" font-weight="600" fill="#e6edf7">'+t+'</text>';
    });
    var ty=y+R+22+lines.length*15+4;
    svg+='<text x="'+x+'" y="'+ty+'" text-anchor="middle" font-size="12" fill="#8aa0c0">'+fmt(ot[i])+'</text>';
    var d=Math.round(s.s-ot[i]);
    var txt=d===0?'til tiden':((d>0?'+':'−')+Math.abs(d)+' min');
    svg+='<text x="'+x+'" y="'+(ty+16)+'" text-anchor="middle" font-size="12" font-weight="700" fill="'+
         (d>0?'#ef6b73':'#2fbf71')+'">'+(s.expS&&d!==0?'~':'')+txt+'</text>';
  });
  return svg+'</svg>';
}
function optSummary(p){
  var r=resolve(p), o=optTimes(p)[5], a=r[5].s, d=Math.round(a-o);
  var c=d>0?'#ef6b73':'#2fbf71';
  return 'Optimal udskrivelse kl. <b>'+fmt(o)+'</b> · aktuelt forløb forventes kl. <b>'+fmt(a)+'</b> ('+
         '<b style="color:'+c+'">'+(d>0?'+':(d<0?'−':'±'))+Math.abs(d)+' min</b>). '+
         'Afvigelserne under hvert trin viser aktuelt tidspunkt i forhold til optimalt.';
}
</script>

<script>
var DATA=__DATA__;

// Indlæs biblioteket i denne side
(function(){
  var s=document.createElement('script');
  s.textContent=document.getElementById('lib').textContent;
  document.head.appendChild(s);
})();

var TRI={red:'#e5484d',yellow:'#f2d94e',green:'#3fb950'};
function esc(t){return String(t).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}

// ---------- Tavle ----------
document.getElementById('titel').textContent=DATA.afd+' ('+DATA.patienter.length+' patienter)';
document.getElementById('klok').textContent=fmt(DATA.nu);

var rows='';
DATA.patienter.forEach(function(p,idx){
  var cur=resolve(p)[p.aktiv];
  rows+='<tr><td>'+p.seng+'</td>'+
    '<td><span class="dot" style="background:'+TRI[p.triage]+'"></span></td>'+
    '<td><span class="navn" data-idx="'+idx+'">'+esc(p.navn)+' ('+p.alder+' år)</span></td>'+
    '<td>'+esc(p.diagnose)+'</td>'+
    '<td><span class="ews'+(p.ews>=3?' h':'')+'">'+p.ews+'</span></td>'+
    '<td><span class="cur">'+cur.n+'</span></td></tr>';
});
document.getElementById('rows').innerHTML=rows;

// ---------- Picture-in-picture ved hover ----------
var pip=document.getElementById('pip');
function placePip(ev){
  var pw=pip.offsetWidth, ph=pip.offsetHeight;
  var x=ev.clientX+18, y=ev.clientY+18;
  if(x+pw>window.innerWidth-8) x=window.innerWidth-pw-8;
  if(y+ph>window.innerHeight-8) y=ev.clientY-ph-14;
  pip.style.left=Math.max(8,x)+'px';
  pip.style.top=Math.max(8,y)+'px';
}
function showPip(p,ev){
  pip.innerHTML='<div class="pt">Patientbekræftelse</div>'+
    '<div class="nm">'+esc(p.navn)+'</div>'+
    '<div class="al">'+p.alder+' år · '+p.id+'</div>'+
    renderFlow(p,358,true,null)+
    '<div class="ft">Klik på navnet for fuld liveflow</div>';
  pip.style.display='block';
  placePip(ev);
}
var tb=document.getElementById('rows');
tb.addEventListener('mouseover',function(ev){
  var el=ev.target.closest('.navn'); if(!el) return;
  showPip(DATA.patienter[+el.dataset.idx],ev);
});
tb.addEventListener('mousemove',function(ev){
  if(ev.target.closest('.navn')) placePip(ev);
});
tb.addEventListener('mouseout',function(ev){
  if(ev.target.closest('.navn')) pip.style.display='none';
});

// ---------- Nyt vindue med fuld liveflow ----------
var POPCSS='body{margin:0;padding:22px 26px;background:#0b1220;color:#e6edf7;font:14px system-ui,Segoe UI,Arial,sans-serif}'+
 '.hd{display:flex;justify-content:space-between;align-items:flex-start;border-bottom:1px solid #26334d;padding-bottom:12px;margin-bottom:10px}'+
 '.id{color:#7ea4de;font-size:12px;letter-spacing:.6px;text-transform:uppercase;font-weight:700}'+
 'h1{margin:2px 0 0;font-size:24px}.meta{color:#9fb3d1;text-align:right}'+
 '.cap{color:#7d8fae;font-size:12px;margin:2px 0 6px}'+
 '#flow{overflow-x:auto;padding-top:6px}'+
 '.info{display:none;margin-top:14px;background:#111c31;border:1px solid #2b3d62;border-radius:10px;padding:14px 18px}'+
 '.osec{margin-top:18px;border-top:1px solid #26334d;padding-top:12px}'+
 '.ohd{display:flex;justify-content:space-between;align-items:center;margin-bottom:4px}'+
 '.otl{font-weight:700;color:#5eead4;font-size:15px}'+
 '.optbtn{display:inline-flex;align-items:center;gap:8px;background:#111c31;color:#e6edf7;border:1px solid #2b3d62;border-radius:8px;padding:6px 12px;cursor:pointer;font:inherit}'+
 '.optbtn:hover{border-color:#5eead4}'+
 '.optbtn .ck{width:18px;height:18px;border-radius:4px;border:2px solid #5eead4;color:transparent;display:inline-flex;align-items:center;justify-content:center;font-size:13px;font-weight:700}'+
 '.optbtn.on .ck{background:#14b8a6;color:#04201c}'+
 '#optbox{overflow-x:auto}.osum{margin-top:6px;color:#9fb3d1}'+
 '.ttl{font-size:16px;font-weight:700;margin-bottom:8px}'+
 'dl{display:grid;grid-template-columns:230px 1fr;gap:6px 14px;margin:0}'+
 'dt{color:#8aa0c0}dd{margin:0;font-weight:600}';

function initPopup(){
  var sel=null, optOn=false;
  var W=Math.min(980,document.documentElement.clientWidth-52);
  var flow=document.getElementById('flow'), box=document.getElementById('info');
  var optBox=document.getElementById('optbox'), btn=document.getElementById('optbtn');
  var lbl=document.getElementById('optlbl');

  function show(){
    if(sel==null){ box.style.display='none'; box.innerHTML=''; return; }
    box.style.display='block';
    box.innerHTML=infoHTML(P,resolve(P),sel);
  }
  function draw(){
    flow.innerHTML=renderFlow(P,W,false,sel);
    flow.querySelectorAll('.node').forEach(function(g){
      g.addEventListener('click',function(){
        var i=+g.getAttribute('data-i');
        sel=(sel===i)?null:i;
        draw(); show();
      });
    });
  }
  function drawOpt(){
    lbl.textContent=optOn?'Skjul optimalt flow':'Vis optimalt flow';
    btn.classList.toggle('on',optOn);
    btn.setAttribute('aria-pressed',optOn?'true':'false');
    if(!optOn){ optBox.innerHTML=''; return; }
    optBox.innerHTML=renderOpt(P,W)+'<div class="osum">'+optSummary(P)+'</div>';
  }
  btn.addEventListener('click',function(){ optOn=!optOn; drawOpt(); });
  draw(); show(); drawOpt();
}

function buildDoc(p){
  return '<!doctype html><html lang="da"><head><meta charset="utf-8"><title>Liveflow – '+esc(p.navn)+'</title>'+
    '<style>'+POPCSS+'</style></head><body>'+
    '<div class="hd"><div><div class="id">Patient-ID: '+p.id+'</div>'+
    '<h1>'+esc(p.navn)+', '+p.alder+' år</h1></div>'+
    '<div class="meta">'+esc(p.diagnose)+'<br>Seng '+p.seng+'</div></div>'+
    '<div class="cap">Liveflow – afstanden mellem trinene afspejler estimeret tid til næste trin. Klik på et trin for information (klik igen for at skjule).</div>'+
    '<div id="flow"></div><div id="info" class="info"></div>'+
    '<div class="osec"><div class="ohd"><span class="otl">Optimalt flow</span>'+
    '<button id="optbtn" class="optbtn" aria-pressed="false"><span class="ck">✓</span><span id="optlbl">Vis optimalt flow</span></button></div>'+
    '<div id="optbox"></div></div>'+
    '<script>'+document.getElementById('lib').textContent+
    '\nvar P='+JSON.stringify(p)+';\n('+initPopup.toString()+')();<\/script>'+
    '</body></html>';
}

function openFull(p){
  var doc=buildDoc(p);
  var w=null;
  try{ w=window.open('','flowit_'+p.id,'width=1060,height=620'); }catch(e){ w=null; }
  if(w && w.document){
    w.document.open(); w.document.write(doc); w.document.close(); w.focus();
  }else{
    document.getElementById('mframe').srcdoc=doc;
    document.getElementById('modal').style.display='block';
  }
}
document.getElementById('mclose').onclick=function(){document.getElementById('modal').style.display='none'};
tb.addEventListener('click',function(ev){
  var el=ev.target.closest('.navn'); if(!el) return;
  pip.style.display='none';
  openFull(DATA.patienter[+el.dataset.idx]);
});
</script>
</body></html>
"""


def vis_flowit_mockup(height: int = 640):
    """Viser mockup af afdelingsskærmen med hover-PiP og klik-for-liveflow."""
    html = HTML.replace("__DATA__", json.dumps(DATA, ensure_ascii=False))
    components.html(html, height=height, scrolling=True)


# ---------------------------------------------------------------------
# Senere: brug jeres rigtige data til tidsestimaterne
# ---------------------------------------------------------------------
# De 5 estimater i _flow(...) kan i stedet være medianer fra df_nt, fx:
#
#   est_bp_best_til_lkon = ...                    # (ikke i datasættet endnu)
#   est_lkon_til_bp      = df_nt["Planlagt til prøvetagning"].median()
#   est_bp_til_ana       = (df_nt["Prøvetagning til modtagelse"]
#                           + df_nt["Modtagelse til analyse"]).median()
#   est_ana_til_vurd     = df_nt["Analyse til godkendelse"].median()
#
# Vælg df_nt pr. analyse (Kvnt.navn) og pr. SPOS/runde (Prvt.stedgeo), så
# estimaterne passer til den enkelte patient.