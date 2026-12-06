"""CSS, the robot mascot and the small hero script for the Streamlit UI."""

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

:root{
  --bg:#060a09; --panel:#0b1210; --panel-2:#101a17; --line:rgba(167,243,208,.12);
  --text:#e8f1ed; --muted:#8fa39b; --em:#34d399; --em-2:#6ee7b7; --em-deep:#059669;
  --serif:'Instrument Serif',Georgia,'Times New Roman',serif;
  --sans:'Inter',system-ui,-apple-system,'Segoe UI',sans-serif;
  --mono:'JetBrains Mono',ui-monospace,Consolas,monospace;
}

/* ---------- Streamlit shell ---------- */
.stApp{
  background:
    radial-gradient(900px 520px at 78% -8%, rgba(16,185,129,.20), transparent 62%),
    radial-gradient(700px 480px at -6% 30%, rgba(5,150,105,.14), transparent 60%),
    var(--bg);
  color:var(--text); font-family:var(--sans);
}
.stApp::before{
  content:""; position:fixed; inset:0; pointer-events:none; z-index:0;
  background-image:linear-gradient(rgba(167,243,208,.035) 1px,transparent 1px),
                   linear-gradient(90deg,rgba(167,243,208,.035) 1px,transparent 1px);
  background-size:56px 56px;
  mask-image:radial-gradient(ellipse at 50% 0%,#000 30%,transparent 75%);
  -webkit-mask-image:radial-gradient(ellipse at 50% 0%,#000 30%,transparent 75%);
}
[data-testid="stDecoration"],[data-testid="stMainMenu"],[data-testid="stAppDeployButton"],
[data-testid="stStatusWidget"],#MainMenu,footer{display:none !important;}
[data-testid="stHeader"]{background:transparent !important; pointer-events:none;}
[data-testid="stHeader"] button{pointer-events:auto;}
[data-testid="stMainBlockContainer"],.block-container{
  max-width:1200px; padding:1.4rem 1.6rem 3rem; position:relative; z-index:1;
}
html{scroll-behavior:smooth;}
.stApp p,.stApp li,.stApp label{font-family:var(--sans);}
.stApp span[data-testid="stIconMaterial"]{font-family:"Material Symbols Rounded" !important;}

/* buttons */
.stButton > button, .stDownloadButton > button{
  border-radius:999px; border:1px solid var(--line); background:rgba(255,255,255,.03);
  color:var(--text); font-weight:600; font-size:.92rem; padding:.55rem 1.15rem;
  transition:transform .18s cubic-bezier(.34,1.56,.64,1), border-color .18s, background .18s, box-shadow .18s;
}
.stButton > button:hover{border-color:rgba(52,211,153,.55); background:rgba(52,211,153,.08); color:var(--text); transform:translateY(-2px);}
.stButton > button:active{transform:translateY(0) scale(.98);}
.stButton > button[kind="primary"], .stButton > button[data-testid="stBaseButton-primary"]{
  background:linear-gradient(135deg,#6ee7b7,#10b981); color:#03130d; border-color:transparent;
  box-shadow:0 10px 30px -10px rgba(16,185,129,.75), inset 0 1px 0 rgba(255,255,255,.45);
}
.stButton > button[kind="primary"]:hover, .stButton > button[data-testid="stBaseButton-primary"]:hover{
  color:#03130d; background:linear-gradient(135deg,#a7f3d0,#34d399);
  box-shadow:0 16px 36px -10px rgba(16,185,129,.9), inset 0 1px 0 rgba(255,255,255,.5);
}
.stButton > button:focus-visible{outline:2px solid var(--em-2); outline-offset:2px;}

/* ---------- shared bits ---------- */
.ca-brand{display:flex; align-items:center; gap:.6rem; font-weight:700; letter-spacing:-.01em; color:var(--text); white-space:nowrap;}
.ca-logo{width:28px; height:28px; border-radius:9px; display:grid; place-items:center;
  background:linear-gradient(135deg,#6ee7b7,#059669); color:#03130d; font-family:var(--serif); font-size:1.15rem; font-style:italic;
  box-shadow:0 0 22px rgba(52,211,153,.45);}
.ca-dot{width:7px; height:7px; border-radius:50%; background:var(--em); display:inline-block; box-shadow:0 0 0 0 rgba(52,211,153,.7); animation:caPulse 2s infinite;}
.ca-eyebrow{font-family:var(--mono); font-size:.72rem; letter-spacing:.14em; text-transform:uppercase; color:var(--muted);}

@keyframes caPulse{0%{box-shadow:0 0 0 0 rgba(52,211,153,.6);}70%{box-shadow:0 0 0 9px rgba(52,211,153,0);}100%{box-shadow:0 0 0 0 rgba(52,211,153,0);}}
@keyframes caDrop{0%{opacity:0; transform:translateY(-26px) scale(.94);}100%{opacity:1; transform:none;}}
@keyframes caBlurIn{0%{opacity:0; filter:blur(16px); transform:translateY(22px); text-shadow:0 0 40px rgba(52,211,153,.95);}
  60%{text-shadow:0 0 28px rgba(52,211,153,.55);}
  100%{opacity:1; filter:blur(0); transform:none; text-shadow:0 0 0 rgba(52,211,153,0);}}
@keyframes caFade{from{opacity:0; transform:translateY(14px);}to{opacity:1; transform:none;}}
@keyframes caFloat{0%,100%{transform:translateY(0);}50%{transform:translateY(-14px);}}
@keyframes caShadow{0%,100%{transform:scaleX(1); opacity:.38;}50%{transform:scaleX(.8); opacity:.2;}}
@keyframes caBlink{0%,92%,100%{transform:scaleY(1);}95%{transform:scaleY(.1);}}
@keyframes caWave{0%,100%{transform:rotate(0);}50%{transform:rotate(-16deg);}}
@keyframes caMarquee{from{transform:translateX(0);}to{transform:translateX(-50%);}}
@keyframes caTrace{to{stroke-dashoffset:-120;}}

/* ---------- hero ---------- */
.ca-nav{display:flex; align-items:center; gap:1.6rem; width:fit-content; max-width:100%; margin:0 auto 1.2rem; padding:.55rem .7rem .55rem .8rem;
  border-radius:999px; border:1px solid var(--line); background:rgba(11,18,16,.72); backdrop-filter:blur(14px);
  box-shadow:0 18px 50px -22px rgba(0,0,0,.9), inset 0 1px 0 rgba(255,255,255,.05);
  animation:caDrop .8s cubic-bezier(.34,1.56,.64,1) both;}
.ca-nav a{color:var(--muted); text-decoration:none; font-size:.88rem; font-weight:500; transition:color .15s;}
.ca-nav a:hover{color:var(--text);}
.ca-nav .ca-status{display:flex; align-items:center; gap:.45rem; font-family:var(--mono); font-size:.72rem; color:var(--em-2);
  padding:.38rem .75rem; border-radius:999px; background:rgba(52,211,153,.09); border:1px solid rgba(52,211,153,.22);}

.ca-hero{padding:2.2rem 0 .4rem;}
.ca-badge{display:inline-flex; align-items:center; gap:.55rem; padding:.4rem .85rem; border-radius:999px;
  border:1px solid rgba(52,211,153,.25); background:rgba(52,211,153,.07); color:var(--em-2);
  font-family:var(--mono); font-size:.72rem; letter-spacing:.08em; text-transform:uppercase; animation:caFade .7s .1s both;}
.ca-h1{font-family:var(--serif); font-weight:400; font-size:clamp(2.9rem,6.2vw,5.4rem); line-height:.98; letter-spacing:-.025em;
  margin:1.3rem 0 1.2rem; color:var(--text);}
.ca-h1 .w{display:inline-block; margin-right:.22em; animation:caBlurIn .95s cubic-bezier(.2,.7,.2,1) both; animation-delay:calc(var(--i) * 95ms + 200ms);}
.ca-h1 .w.em{font-style:italic; background:linear-gradient(120deg,#a7f3d0 0%,#34d399 55%,#059669 100%);
  -webkit-background-clip:text; background-clip:text; color:transparent; padding-right:.06em;}
.ca-sub{max-width:34rem; color:var(--muted); font-size:1.08rem; line-height:1.65; margin:0 0 .6rem; animation:caFade .8s .95s both;}
.ca-sub b{color:var(--text); font-weight:600;}
.ca-note{color:var(--muted); font-size:.8rem; margin-top:.3rem; animation:caFade .8s 1.3s both;}
.st-key-hero_cta{animation:caFade .8s 1.1s both; margin-top:.5rem;}

/* robot */
.ca-stage{position:relative; height:440px; display:grid; place-items:center; animation:caFade 1s .5s both;}
.ca-stage::before{content:""; position:absolute; width:340px; height:340px; border-radius:50%;
  background:radial-gradient(circle,rgba(52,211,153,.42),rgba(52,211,153,0) 68%); filter:blur(26px);}
.ca-ring{position:absolute; border-radius:50%; border:1px dashed rgba(167,243,208,.16);}
.ca-ring.r1{width:330px; height:330px;} .ca-ring.r2{width:430px; height:430px; border-style:solid; border-color:rgba(167,243,208,.07);}
#ca-robot{--mx:0; --my:0; position:relative; width:320px; height:360px; animation:caFloat 5.5s ease-in-out infinite;
  filter:drop-shadow(0 30px 40px rgba(0,0,0,.55));}
#ca-robot div{position:absolute; box-sizing:border-box;}
#ca-robot .shadow{left:86px; top:338px; width:148px; height:16px; border-radius:50%; background:rgba(0,0,0,.6); filter:blur(5px); animation:caShadow 5.5s ease-in-out infinite;}
#ca-robot .arm{top:214px; width:28px; height:70px; border-radius:14px; background:linear-gradient(180deg,#eef6f2,#84a096);
  box-shadow:inset -4px -6px 10px rgba(40,70,58,.4), inset 3px 3px 6px rgba(255,255,255,.7);}
#ca-robot .arm::after{content:""; position:absolute; left:3px; bottom:-9px; width:22px; height:22px; border-radius:50%; background:#0d1a15; box-shadow:inset 2px 2px 4px rgba(255,255,255,.12);}
#ca-robot .arm.l{left:56px;} #ca-robot .arm.r{left:236px; transform-origin:50% 8%; animation:caWave 2.6s ease-in-out infinite;}
#ca-robot .body{left:92px; top:200px; width:136px; height:108px; border-radius:40px;
  background:linear-gradient(135deg,#ffffff 0%,#d9e8e1 55%,#93aba1 100%);
  box-shadow:inset -10px -14px 24px rgba(40,70,58,.45), inset 6px 8px 14px rgba(255,255,255,.85);}
#ca-robot .chest{left:30px; top:26px; width:76px; height:44px; border-radius:15px; background:linear-gradient(135deg,#12241d,#030806);
  box-shadow:inset 0 2px 6px rgba(0,0,0,.8); display:flex; align-items:center; justify-content:center; gap:5px;}
#ca-robot .chest i{position:static; width:4px; height:8px; border-radius:4px; background:#34d399; box-shadow:0 0 8px rgba(52,211,153,.8); animation:caBars 1.2s ease-in-out infinite;}
#ca-robot .chest i:nth-child(2){animation-delay:.15s;} #ca-robot .chest i:nth-child(3){animation-delay:.3s;}
#ca-robot .chest i:nth-child(4){animation-delay:.45s;} #ca-robot .chest i:nth-child(5){animation-delay:.6s;}
#ca-robot .led{left:64px; top:84px; width:8px; height:8px; border-radius:50%; background:#34d399; box-shadow:0 0 10px rgba(52,211,153,.9);}
#ca-robot .head{left:52px; top:13px; width:216px; height:192px; transform-origin:50% 100%; transition:transform .25s ease-out;
  transform:translate(calc(var(--mx) * 7px), calc(var(--my) * 5px)) rotate(calc(var(--mx) * 5deg));}
#ca-robot .neck{left:88px; top:170px; width:40px; height:22px; border-radius:6px; background:#6f887e;}
#ca-robot .stem{left:105.5px; top:20px; width:5px; height:30px; border-radius:3px; background:#9db3aa;}
#ca-robot .bulb{left:98px; top:3px; width:20px; height:20px; border-radius:50%; background:radial-gradient(circle at 40% 35%,#d1fae5,#34d399 55%,#059669);
  box-shadow:0 0 20px 5px rgba(52,211,153,.65); animation:caBulb 2.2s ease-in-out infinite;}
#ca-robot .ear{top:91px; width:20px; height:40px; border-radius:10px; background:linear-gradient(180deg,#eef6f2,#84a096);}
#ca-robot .ear.l{left:0;} #ca-robot .ear.r{left:196px;}
#ca-robot .shell{left:16px; top:45px; width:184px; height:134px; border-radius:46px;
  background:linear-gradient(135deg,#ffffff 0%,#d9e8e1 55%,#93aba1 100%);
  box-shadow:inset -12px -16px 28px rgba(40,70,58,.45), inset 7px 9px 16px rgba(255,255,255,.9);}
#ca-robot .shell::before{content:""; position:absolute; left:22px; top:9px; width:68px; height:16px; border-radius:50%; background:rgba(255,255,255,.75); filter:blur(2px);}
#ca-robot .visor{left:22px; top:28px; width:140px; height:78px; border-radius:32px; background:linear-gradient(135deg,#12241d,#030806);
  box-shadow:inset 0 3px 10px rgba(0,0,0,.9), 0 1px 0 rgba(255,255,255,.6); overflow:hidden;}
#ca-robot .eyes{inset:0; transition:transform .18s ease-out; transform:translate(calc(var(--mx) * 9px), calc(var(--my) * 6px));}
#ca-robot .eye{top:20px; width:22px; height:32px; border-radius:11px; background:radial-gradient(circle at 50% 35%,#d1fae5,#34d399 50%,#059669);
  box-shadow:0 0 18px 3px rgba(52,211,153,.75); animation:caBlink 4.6s infinite;}
#ca-robot .eye.l{left:32px;} #ca-robot .eye.r{left:86px;}
#ca-robot .smile{left:60px; top:57px; width:20px; height:9px; border:2.6px solid #34d399; border-top:0; border-radius:0 0 20px 20px;}
@keyframes caBars{0%,100%{height:8px;}50%{height:24px;}}
@keyframes caBulb{0%,100%{box-shadow:0 0 14px 3px rgba(52,211,153,.5);}50%{box-shadow:0 0 26px 8px rgba(52,211,153,.85);}}
.ca-bubble{position:absolute; max-width:230px; padding:.7rem .9rem; border-radius:16px; font-size:.84rem; line-height:1.45;
  border:1px solid var(--line); background:rgba(13,21,19,.86); backdrop-filter:blur(10px);
  box-shadow:0 18px 40px -18px rgba(0,0,0,.9);}
.ca-bubble.q{top:6px; left:-34px; border-bottom-left-radius:4px; animation:caFade .7s 1.5s both;}
.ca-bubble.a{bottom:30px; right:-14px; border-bottom-right-radius:4px; border-color:rgba(52,211,153,.3); animation:caFade .7s 2.1s both;}
.ca-bubble small{display:block; font-family:var(--mono); font-size:.64rem; letter-spacing:.1em; text-transform:uppercase; color:var(--muted); margin-bottom:.25rem;}
.ca-bubble.a small{color:var(--em-2);}

/* metrics + marquee + steps */
.ca-metrics{display:grid; grid-template-columns:repeat(4,1fr); border:1px solid var(--line); border-radius:22px; overflow:hidden;
  background:rgba(11,18,16,.6); margin-top:1.4rem; animation:caFade .9s 1.2s both;}
.ca-metric{padding:1.4rem 1.5rem; border-right:1px solid var(--line);}
.ca-metric:last-child{border-right:0;}
.ca-metric .n{font-family:var(--serif); font-size:3rem; line-height:1; color:var(--text); font-variant-numeric:tabular-nums;}
.ca-metric .n sup{font-size:1.1rem; color:var(--em); margin-left:.15rem; font-family:var(--mono);}
.ca-metric .l{margin-top:.5rem; color:var(--muted); font-size:.84rem;}

.ca-marquee{margin:1.6rem 0 0; overflow:hidden; border-block:1px solid var(--line); padding:.85rem 0;
  mask-image:linear-gradient(90deg,transparent,#000 9%,#000 91%,transparent);
  -webkit-mask-image:linear-gradient(90deg,transparent,#000 9%,#000 91%,transparent);}
.ca-track{display:flex; width:max-content; animation:caMarquee 36s linear infinite;}
.ca-marquee:hover .ca-track{animation-play-state:paused;}
.ca-tele{display:flex; align-items:center; gap:.6rem; padding:0 1.6rem; font-family:var(--mono); font-size:.76rem; white-space:nowrap; color:var(--text);}
.ca-tele span{color:var(--muted); letter-spacing:.12em; text-transform:uppercase; font-size:.68rem; font-family:var(--mono);}
.ca-tele i{width:5px; height:5px; border-radius:50%; background:var(--em); display:inline-block;}

.ca-section{margin-top:3.4rem; scroll-margin-top:1.5rem;}
.ca-h2{font-family:var(--serif); font-weight:400; font-size:clamp(1.9rem,3.4vw,2.7rem); letter-spacing:-.02em; margin:.5rem 0 1.4rem; color:var(--text);}
.ca-h2 em{color:var(--em);}
.ca-steps{display:grid; grid-template-columns:repeat(3,1fr); gap:1rem;}
.ca-step{padding:1.5rem; border-radius:20px; border:1px solid var(--line); background:linear-gradient(180deg,rgba(16,26,23,.85),rgba(11,18,16,.6));
  transition:transform .25s cubic-bezier(.34,1.56,.64,1), border-color .25s;}
.ca-step:hover{transform:translateY(-5px); border-color:rgba(52,211,153,.4);}
.ca-step .k{font-family:var(--mono); font-size:.72rem; color:var(--em);}
.ca-step h3{font-family:var(--sans); font-size:1.08rem; font-weight:600; margin:.7rem 0 .45rem; padding:0; color:var(--text);}
.ca-step p{color:var(--muted); font-size:.92rem; line-height:1.6; margin:0;}
.ca-step code{font-family:var(--mono); font-size:.8rem; color:var(--em-2); background:rgba(52,211,153,.08); padding:.1rem .35rem; border-radius:6px;}
.ca-foot{margin-top:3rem; padding-top:1.2rem; border-top:1px solid var(--line); color:var(--muted); font-size:.8rem; display:flex; justify-content:space-between; gap:1rem; flex-wrap:wrap;}

/* ---------- dashboard ---------- */
.st-key-topbar{padding:.5rem .7rem .5rem 1rem; border-radius:999px; border:1px solid var(--line); background:rgba(11,18,16,.72);
  backdrop-filter:blur(14px); box-shadow:0 18px 50px -22px rgba(0,0,0,.9); animation:caDrop .7s cubic-bezier(.34,1.56,.64,1) both;}
.st-key-topbar .stButton > button{padding:.4rem 1rem; font-size:.86rem;}
.ca-dash-head{display:flex; align-items:flex-end; justify-content:space-between; gap:1rem; flex-wrap:wrap; margin:1.5rem 0 1rem;}
.ca-dash-head h1{font-family:var(--serif); font-weight:400; font-size:clamp(2rem,3.6vw,2.9rem); letter-spacing:-.02em; margin:.3rem 0 0; padding:0; color:var(--text);}
.ca-dash-head h1 em{color:var(--em);}
.ca-kpis{display:grid; grid-template-columns:repeat(4,1fr); gap:.9rem; margin-bottom:.6rem;}
.ca-kpi{padding:1.05rem 1.2rem; border-radius:18px; border:1px solid var(--line); background:linear-gradient(180deg,rgba(16,26,23,.9),rgba(11,18,16,.65));}
.ca-kpi .l{color:var(--muted); font-size:.8rem;}
.ca-kpi .n{font-family:var(--serif); font-size:2.2rem; line-height:1.1; margin-top:.3rem; color:var(--text); font-variant-numeric:tabular-nums;}
.ca-kpi .n small{font-family:var(--mono); font-size:.8rem; color:var(--muted); margin-left:.25rem;}
.ca-kpi .s{font-family:var(--mono); font-size:.68rem; color:var(--em-2); margin-top:.25rem; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;}

.st-key-chat_card,.st-key-side_card{border-radius:22px; border:1px solid var(--line); background:rgba(11,18,16,.7); padding:1.1rem 1.2rem 1.2rem;}
.ca-card-title{display:flex; align-items:center; justify-content:space-between; gap:.6rem; font-weight:600; font-size:.98rem; color:var(--text);}
.ca-card-title span{font-family:var(--mono); font-size:.7rem; color:var(--muted); font-weight:400;}
.st-key-chat_scroll{border:0 !important; background:transparent !important;}
[data-testid="stChatMessage"]{background:rgba(255,255,255,.025); border:1px solid rgba(167,243,208,.08); border-radius:16px; padding:.85rem 1rem;}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]){background:rgba(52,211,153,.07); border-color:rgba(52,211,153,.2);}
[data-testid="stChatInput"]{border-radius:18px; border:1px solid var(--line); background:rgba(6,10,9,.8);}
[data-testid="stChatInput"]:focus-within{border-color:rgba(52,211,153,.6); box-shadow:0 0 0 3px rgba(52,211,153,.12);}
.ca-empty{text-align:center; padding:2.2rem 1rem 1rem;}
.ca-empty h3{font-family:var(--serif); font-weight:400; font-size:1.8rem; margin:0 0 .35rem; padding:0; color:var(--text);}
.ca-empty p{color:var(--muted); font-size:.92rem; margin:0;}
.st-key-suggestions .stButton > button{font-weight:500; font-size:.84rem; padding:.45rem .9rem; color:var(--muted);}

.ca-src{padding:.85rem .95rem; border-radius:14px; border:1px solid rgba(167,243,208,.1); background:rgba(255,255,255,.02); margin-bottom:.65rem;}
.ca-src-top{display:flex; align-items:baseline; gap:.5rem;}
.ca-src-top .ca-src-name{flex:0 1 auto; min-width:0;} .ca-src-top .ca-src-num{font-family:var(--mono); font-size:.7rem; color:var(--muted); white-space:nowrap; flex:1;}
.ca-src-name{font-family:var(--mono); font-size:.7rem; color:var(--muted); overflow:hidden; text-overflow:ellipsis; white-space:nowrap;}
.ca-src-score{font-family:var(--mono); font-size:.78rem; color:var(--em-2); white-space:nowrap;}
.ca-bar{height:4px; border-radius:99px; background:rgba(167,243,208,.1); margin:.5rem 0 .6rem; overflow:hidden;}
.ca-bar i{display:block; height:100%; border-radius:99px; background:linear-gradient(90deg,#059669,#6ee7b7);}
.ca-src p{color:#c4d3cc; font-size:.82rem; line-height:1.55; margin:0; white-space:pre-wrap; max-height:8.6em; overflow:auto;}
.ca-hint{color:var(--muted); font-size:.86rem; line-height:1.6; padding:.6rem 0;}
.ca-doc{display:flex; justify-content:space-between; gap:.8rem; padding:.7rem 0; border-bottom:1px solid rgba(167,243,208,.08); font-size:.86rem;}
.ca-doc b{font-weight:500; color:var(--text); word-break:break-word;}
.ca-doc span{font-family:var(--mono); font-size:.7rem; color:var(--muted); white-space:nowrap;}
.stTabs [data-baseweb="tab-list"]{gap:.3rem;}
.stTabs [data-baseweb="tab"]{font-size:.86rem;}


/* ---------- form buttons + inputs ---------- */
.stFormSubmitButton > button{border-radius:14px; font-weight:600; padding:.65rem 1.15rem; border:0;
  background:linear-gradient(135deg,#6ee7b7,#10b981); color:#03130d;
  box-shadow:0 10px 30px -12px rgba(16,185,129,.75), inset 0 1px 0 rgba(255,255,255,.45); transition:transform .18s, box-shadow .18s;}
.stFormSubmitButton > button:hover{color:#03130d; background:linear-gradient(135deg,#a7f3d0,#34d399); transform:translateY(-1px);}
.stTextInput [data-baseweb="input"], .stTextInput [data-baseweb="base-input"]{border-radius:12px;}
.stButton > button[kind="tertiary"], .stButton > button[data-testid="stBaseButton-tertiary"]{border:0; background:transparent; color:var(--muted); padding:.3rem .5rem; font-weight:500;}
.stButton > button[kind="tertiary"]:hover, .stButton > button[data-testid="stBaseButton-tertiary"]:hover{background:transparent; color:var(--em-2); transform:none;}

/* ---------- sign in ---------- */
.st-key-auth_card{margin-top:2vh; padding:2rem 2rem 1.2rem; border-radius:26px; border:1px solid var(--line);
  background:rgba(11,18,16,.8); backdrop-filter:blur(14px);
  box-shadow:0 40px 90px -40px rgba(0,0,0,.9), 0 0 90px -30px rgba(52,211,153,.28); animation:caFade .6s both;}
.ca-auth-head h1{font-family:var(--serif); font-weight:400; font-size:2.1rem; line-height:1.1; letter-spacing:-.02em; margin:1.2rem 0 .5rem; padding:0; color:var(--text);}
.ca-auth-head h1 em{color:var(--em);}
.ca-auth-head p{color:var(--muted); font-size:.92rem; margin:0 0 .4rem;}
.ca-or{display:flex; align-items:center; gap:.8rem; color:var(--muted); font-size:.76rem; margin:.2rem 0;}
.ca-or::before,.ca-or::after{content:""; flex:1; height:1px; background:var(--line);}
.st-key-auth_back{display:flex; justify-content:center;}

/* ---------- sidebar ---------- */
[data-testid="stSidebar"]{background:#080d0c; border-right:1px solid var(--line);}
[data-testid="stSidebarUserContent"] [data-testid="stVerticalBlock"]{gap:.3rem;}
[data-testid="stSidebar"] .ca-brand{padding:.1rem .2rem .7rem;}
[data-testid="stSidebar"] .stButton > button{justify-content:flex-start; border-radius:12px; border-color:transparent; background:transparent;
  font-weight:500; font-size:.9rem; padding:.46rem .7rem; color:#c9d6d0; box-shadow:none;}
[data-testid="stSidebar"] .stButton > button:hover{transform:none; background:rgba(255,255,255,.05); border-color:transparent; color:var(--text);}
[data-testid="stSidebar"] [class*="_on"] .stButton > button{background:rgba(52,211,153,.11); color:var(--em-2);}
[data-testid="stSidebar"] .st-key-new_chat{margin-bottom:.6rem;}
[data-testid="stSidebar"] .st-key-new_chat .stButton > button{justify-content:center; font-weight:600; color:#03130d;
  background:linear-gradient(135deg,#6ee7b7,#10b981); box-shadow:0 10px 26px -12px rgba(16,185,129,.8), inset 0 1px 0 rgba(255,255,255,.45);}
[data-testid="stSidebar"] .st-key-new_chat .stButton > button:hover{color:#03130d; background:linear-gradient(135deg,#a7f3d0,#34d399);}
[data-testid="stSidebar"] .stButton > button > div{width:100%; justify-content:flex-start; text-align:left;}
[data-testid="stSidebar"] .st-key-new_chat .stButton > button > div{justify-content:center;}
.ca-side-label{margin:1.1rem 0 .2rem .7rem;}
.ca-user{display:flex; align-items:center; gap:.7rem; margin-top:1.2rem; padding:1rem .3rem .3rem; border-top:1px solid var(--line);}
.ca-user b{display:block; font-size:.88rem; font-weight:600; color:var(--text);}
.ca-user span{display:block; font-size:.72rem; color:var(--muted); word-break:break-all; font-family:var(--sans);}
.ca-avatar{width:34px; height:34px; flex:none; border-radius:50%; display:grid; place-items:center; font-weight:700; color:#03130d;
  background:linear-gradient(135deg,#6ee7b7,#059669);}

/* ---------- chat page ---------- */
[data-testid="stChatMessage"]{background:transparent; border:0; padding:.2rem 0;}
.ca-umsg{display:flex; justify-content:flex-end; margin:.4rem 0;}
.ca-umsg > div{max-width:80%; padding:.7rem 1rem; border-radius:18px 18px 4px 18px; background:rgba(52,211,153,.12);
  border:1px solid rgba(52,211,153,.22); white-space:pre-wrap; line-height:1.55; color:var(--text);}
.ca-greet{text-align:center; padding:13vh 0 1.2rem;}
.ca-greet .ca-logo{width:44px; height:44px; border-radius:14px; font-size:1.7rem; margin:0 auto 1.2rem;}
.ca-greet h1{font-family:var(--serif); font-weight:400; font-size:clamp(2.2rem,4.6vw,3.4rem); letter-spacing:-.02em; margin:0 0 .5rem; padding:0; color:var(--text);}
.ca-greet h1 em{color:var(--em);}
.ca-greet p{color:var(--muted); margin:0;}
.st-key-suggestions{margin:.2rem 0 1rem;}
.st-key-chat_head{border-bottom:1px solid var(--line); padding-bottom:.4rem; margin-bottom:.6rem;}
.ca-chat-title{font-weight:600; font-size:.95rem; color:var(--text);}
[data-testid="stBottom"] > div{background:linear-gradient(180deg,rgba(6,10,9,0),var(--bg) 35%) !important;}
[data-testid="stExpander"] details{border-radius:14px; border-color:rgba(167,243,208,.12);}

/* ---------- documents page ---------- */
.ca-page-sub{color:var(--muted); margin:-.4rem 0 1.2rem; font-size:.95rem;}
.st-key-upload_card,.st-key-docs_card,.st-key-settings_card{border-radius:22px; border:1px solid var(--line); background:rgba(11,18,16,.7);
  padding:1.2rem 1.3rem 1.3rem; margin-top:.5rem;}
.st-key-docs_card .ca-doc{border-bottom:0; padding:.35rem 0; flex-direction:column; gap:.15rem;}
.ca-tag{font-family:var(--mono); font-size:.68rem; color:var(--em-2); padding:.2rem .55rem; border-radius:99px; border:1px solid rgba(52,211,153,.25); background:rgba(52,211,153,.07);}

@media (max-width:900px){
  .ca-metrics,.ca-kpis{grid-template-columns:repeat(2,1fr);}
  .ca-metric:nth-child(2){border-right:0;} .ca-metric:nth-child(-n+2){border-bottom:1px solid var(--line);}
  .ca-steps{grid-template-columns:1fr;}
  .ca-stage{height:380px;} .ca-nav a{display:none;}
}
@media (prefers-reduced-motion:reduce){
  *,*::before,*::after{animation-duration:.01ms !important; animation-iteration-count:1 !important; transition-duration:.01ms !important;}
}
</style>
"""

ROBOT = """
<div class="ca-stage">
  <div class="ca-ring r2"></div><div class="ca-ring r1"></div>
  <div id="ca-robot" role="img" aria-label="Assistant robot mascot">
    <div class="shadow"></div>
    <div class="arm l"></div><div class="arm r"></div>
    <div class="body"><div class="chest"><i></i><i></i><i></i><i></i><i></i></div><div class="led"></div></div>
    <div class="head">
      <div class="neck"></div><div class="stem"></div><div class="bulb"></div>
      <div class="ear l"></div><div class="ear r"></div>
      <div class="shell"><div class="visor"><div class="eyes">
        <div class="eye l"></div><div class="eye r"></div><div class="smile"></div>
      </div></div></div>
    </div>
  </div>
  <div class="ca-bubble q"><small>Student</small>What is the minimum attendance required?</div>
  <div class="ca-bubble a"><small>Assistant · from the PDF</small>A minimum of 75% in each semester.</div>
</div>
"""

# Count-up for [data-count] numbers and the cursor-reactive robot. Without it the
# page still shows the final numbers and the robot still floats.
HERO_SCRIPT = """
<script>
(function(){
  function countUp(){
    document.querySelectorAll('[data-count]').forEach(function(el){
      if(el.dataset.done) return; el.dataset.done = '1';
      var target = parseFloat(el.dataset.count) || 0, t0 = performance.now(), dur = 1500;
      function tick(now){
        var p = Math.min(1, (now - t0) / dur), e = 1 - Math.pow(1 - p, 3);
        el.textContent = Math.round(target * e);
        if(p < 1) requestAnimationFrame(tick);
      }
      el.textContent = '0'; requestAnimationFrame(tick);
    });
  }
  setTimeout(countUp, 1200);
  if(!window.__caMouse){
    window.__caMouse = true;
    window.addEventListener('mousemove', function(ev){
      var r = document.getElementById('ca-robot'); if(!r) return;
      var b = r.getBoundingClientRect();
      var x = (ev.clientX - (b.left + b.width / 2)) / (window.innerWidth / 2);
      var y = (ev.clientY - (b.top + b.height / 2)) / (window.innerHeight / 2);
      r.style.setProperty('--mx', Math.max(-1, Math.min(1, x)).toFixed(3));
      r.style.setProperty('--my', Math.max(-1, Math.min(1, y)).toFixed(3));
    }, {passive:true});
  }
})();
</script>
"""
