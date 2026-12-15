import {englishText} from './displayLanguage';
import {renderMarkdown} from './renderMarkdown';
import React, { useEffect, useRef, useState } from "react";
import CopilotMeetingForm from "./CopilotMeetingForm";
import PortfolioPanel from "./PortfolioPanel";
import CalendarPage from "./CalendarPage";
import EmailPage from "./EmailPage";
import MeetingPrepWorkspace from "./MeetingPrepWorkspace";
import MeetingReadyDialog from "./MeetingReadyDialog";
import EvalDashboard from "./EvalDashboard";
import { CalendarSymbol } from "./calendarFormat";
import { eventJob } from "./calendarWorkflow";

const COLORS = ["#3563e9","#7c3aed","#16a34a","#ca8a04","#dc2626","#db2777","#0284c7","#ea580c"];
const TICKER_C = {VTSAX:"#3563e9",VTIAX:"#7c3aed",BND:"#16a34a",AAPL:"#dc2626",QQQ:"#ca8a04",ARKK:"#db2777",TSLA:"#0284c7",MUB:"#ea580c",VYM:"#6d28d9",VTIP:"#0d9488",
  VTI:"#1d4ed8",VXUS:"#9333ea",VGT:"#be123c",VGIT:"#15803d",VNQ:"#b45309",MSFT:"#0891b2",VGSTX:"#4f46e5",VMFXX:"#64748b"};
const EXTRA_C = ["#2563eb","#c026d3","#059669","#d97706","#e11d48","#0e7490","#7c2d12","#4338ca"];
function tickerColor(t){if(TICKER_C[t])return TICKER_C[t];let h=0;for(const ch of t)h=(h*31+ch.charCodeAt(0))>>>0;return EXTRA_C[h%EXTRA_C.length]}
const RISK_CHIP = {conservative:"chip-green",moderate:"chip-accent",aggressive:"chip-red"};
const INTENT_CHIP = {portfolio_projection:"chip-accent",meeting_briefing:"chip-violet",tax_estimation:"chip-amber",risk_analysis:"chip-green",income_planning:"chip-accent",compliance_check:"chip-red",general:"chip-teal"};
const AGENT_DOT = {request_orchestrator:"#3563e9",portfolio_estimation_agent:"#16a34a",meeting_briefing_agent:"#7c3aed"};

function fmt$(n){const v=Number(n)||0,a=Math.abs(v),s=v<0?"-":"";return a>=1e6?`${s}$${(a/1e6).toFixed(1)}M`:a>=1e3?`${s}$${(a/1e3).toFixed(0)}K`:`${s}$${Math.round(a)}`}
function pct(v,t){return t?((v/t)*100).toFixed(1):0}

function Ic({d,s=16}){return <svg width={s} height={s} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" dangerouslySetInnerHTML={{__html:d}}/>}

const ic={
  copilot:'<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>',
  dash:'<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/>',
  people:'<path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
  inbox:'<polyline points="22 12 16 12 14 15 10 15 8 12 2 12"/><path d="M5.45 5.11L2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.45-6.89A2 2 0 0 0 16.76 4H7.24a2 2 0 0 0-1.79 1.11z"/>',
  wrench:'<path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/>',
  news:'<path d="M4 22h16a2 2 0 0 0 2-2V4a2 2 0 0 0-2-2H8a2 2 0 0 0-2 2v16a2 2 0 0 1-2 2zm0 0a2 2 0 0 1-2-2v-9c0-1.1.9-2 2-2h2"/><line x1="10" y1="6" x2="18" y2="6"/><line x1="10" y1="10" x2="18" y2="10"/><line x1="10" y1="14" x2="14" y2="14"/>',
  bot:'<rect x="4" y="4" width="16" height="16" rx="2"/><circle cx="9" cy="10" r="1.5"/><circle cx="15" cy="10" r="1.5"/><path d="M9 15h6"/>',
  back:'<line x1="19" y1="12" x2="5" y2="12"/><polyline points="12 19 5 12 12 5"/>',
  send:'<line x1="22" y1="2" x2="11" y2="13"/><polygon points="22 2 15 22 11 13 2 9 22 2"/>',
  calendar:'<rect x="3" y="4" width="18" height="18" rx="2" ry="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/>',
  mail:'<path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/><polyline points="22,6 12,13 2,6"/>',
  doc:'<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="8" y1="13" x2="16" y2="13"/><line x1="8" y1="17" x2="13" y2="17"/>',
  network:'<circle cx="12" cy="5" r="2.5"/><circle cx="5" cy="19" r="2.5"/><circle cx="19" cy="19" r="2.5"/><line x1="12" y1="7.5" x2="5" y2="16.5"/><line x1="12" y1="7.5" x2="19" y2="16.5"/>',
};

const PAGE_TITLE={calendar:"Calendar",email:"Inbox",portfolio:"Portfolio Analysis",copilot:"Penny",meeting:"Meeting Prep",dashboard:"Overview",clients:"Clients",eval:"Evaluation"};

/* ════ Copilot ════ */
function Copilot({clients,allMessages,setAllMessages,busySessions,setBusySessions,onOpenBrief,sessions,setSessions,activeSessionId,setActiveSessionId}){
  const [input,setInput]=useState("");
  const [cid,setCid]=useState("");
  const [renamingId,setRenamingId]=useState(null);
  const [renameText,setRenameText]=useState("");
  const [sessionsLoading,setSessionsLoading]=useState(false);
  const [unreadSessions,setUnreadSessions]=useState(new Set());
  const activeRef=useRef(activeSessionId);
  useEffect(()=>{activeRef.current=activeSessionId;},[activeSessionId]);
  const conversationEnd=useRef(null);
  const msgs=allMessages.get(activeSessionId)||[];
  const setMsgs=fn=>{setAllMessages(prev=>{const next=new Map(prev);const cur=prev.get(activeSessionId)||[];next.set(activeSessionId,typeof fn==="function"?fn(cur):fn);return next;});};
  const busy=busySessions.has(activeSessionId);
  useEffect(()=>{conversationEnd.current?.scrollIntoView({behavior:"smooth",block:"end"})},[msgs,busy]);
  useEffect(()=>{setUnreadSessions(prev=>{if(!prev.has(activeSessionId))return prev;const next=new Set(prev);next.delete(activeSessionId);return next;});},[activeSessionId]);

  useEffect(()=>{
    setSessionsLoading(true);
    fetch("/api/sessions").then(r=>r.json()).then(d=>{setSessions(d);setSessionsLoading(false);}).catch(()=>setSessionsLoading(false));
  },[]);

  async function loadSession(sid){
    if(sid===activeSessionId)return;
    setActiveSessionId(sid);
    if(allMessages.has(sid))return;
    try{
      const r=await fetch(`/api/sessions/${sid}`);
      const d=await r.json();
      setAllMessages(prev=>{const next=new Map(prev);next.set(sid,(d.messages||[]).map(m=>({...m,time:m.time||""})));return next;});
    }catch{setAllMessages(prev=>{const next=new Map(prev);next.set(sid,[]);return next;});}
  }

  async function newChat(){
    try{
      const r=await fetch("/api/sessions",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({})});
      const d=await r.json();
      setActiveSessionId(d.session_id);
      setAllMessages(prev=>{const next=new Map(prev);next.set(d.session_id,[]);return next;});
      setSessions(p=>[d,...p]);
    }catch{}
  }

  async function deleteSession(sid,e){
    e.stopPropagation();
    if(!confirm("Delete this conversation?"))return;
    await fetch(`/api/sessions/${sid}`,{method:"DELETE"});
    setSessions(p=>p.filter(s=>s.session_id!==sid));
    setBusySessions(prev=>{const next=new Set(prev);next.delete(sid);return next;});
    setAllMessages(prev=>{const next=new Map(prev);next.delete(sid);return next;});
    if(activeSessionId===sid){setActiveSessionId(null);}
  }

  async function renameSession(sid){
    if(!renameText.trim())return;
    await fetch(`/api/sessions/${sid}`,{method:"PATCH",headers:{"Content-Type":"application/json"},body:JSON.stringify({title:renameText})});
    setSessions(p=>p.map(s=>s.session_id===sid?{...s,title:renameText}:s));
    setRenamingId(null);
  }

  const hints=[
    "Get me ready for my 2pm with the Garcias",
    "How much tax if we sold all AAPL for the Garcias?",
    "Sustainable monthly withdrawal for Priya Patel?",
    "Meeting briefing for Wei Chen: ARKK tax-loss harvesting",
    "Is the Garcia portfolio properly diversified?",
    "Quick summary of the Thompson Trust",
  ];

  async function send(txt,meeting=null,sourceIndex=null,clientOverride=null){
    const t=txt||input;
    if(!t.trim())return;
    const sid=activeSessionId;
    const updateMsgs=(sid,fn)=>{setAllMessages(prev=>{const next=new Map(prev);const cur=prev.get(sid)||[];next.set(sid,typeof fn==="function"?fn(cur):fn);return next;});};
    setInput("");
    updateMsgs(sid,p=>[...p,{role:"user",text:t,time:ts()}]);
    setBusySessions(prev=>new Set([...prev,sid]));
    try{
      const r=await fetch("/api/chat",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({message:t,client_id:clientOverride||cid||null,meeting,session_id:sid})});
      const d=await r.json();
      if(!r.ok)throw new Error(typeof d.detail==="string"?d.detail:"Check the meeting details and try again.");
      const targetSid=d.session_id||sid;
      if(d.session_id&&d.session_id!==sid){
        setActiveSessionId(d.session_id);
        fetch("/api/sessions").then(r=>r.json()).then(setSessions).catch(()=>{});
      }else{
        setSessions(p=>p.map(s=>s.session_id===targetSid?{...s,title:s.message_count===0?t.slice(0,60):s.title,last_message_preview:(d.response||"").slice(0,100),message_count:(s.message_count||0)+1}:s));
      }
      updateMsgs(targetSid,p=>[...p.map((m,index)=>index===sourceIndex&&(d.brief||d.meeting_details)?{...m,meetingCompleted:true}:m),{role:"ai",text:d.response,intent:d.intent,agents:d.agents_used,steps:d.steps,client_id:d.client_id,mode:d.mode,brief:d.brief,meetingDetails:d.meeting_details,meetingResolution:d.meeting_resolution,meetingChoices:d.meeting_choices,time:ts()}]);
      if(activeRef.current!==targetSid)setUnreadSessions(prev=>new Set([...prev,targetSid]));
    }catch(error){
      updateMsgs(sid,p=>[...p,{role:"err",text:error.message==="Failed to fetch"?"Could not reach the server. Please try again.":error.message,time:ts()}]);
    }
    setBusySessions(prev=>{const next=new Set(prev);next.delete(sid);return next;});
  }

  function onKey(e){if(e.key==="Enter"&&!e.shiftKey){e.preventDefault();send()}}

  return(
    <div className="copilot copilot-with-sidebar">
      <div className="co-sidebar">
        <button className="co-new-chat" onClick={newChat}><Ic d={ic.copilot} s={14}/> New Chat</button>
        <div className="co-session-list">
          {sessionsLoading&&<div className="co-session-loading">Loading...</div>}
          {sessions.map(s=>(
            <div key={s.session_id} className={`co-session-item ${activeSessionId===s.session_id?"active":""}`} onClick={()=>loadSession(s.session_id)}>
              {renamingId===s.session_id?(
                <input className="co-rename-input" value={renameText} onChange={e=>setRenameText(e.target.value)} onBlur={()=>renameSession(s.session_id)} onKeyDown={e=>{if(e.key==="Enter")renameSession(s.session_id);if(e.key==="Escape")setRenamingId(null);}} autoFocus onClick={e=>e.stopPropagation()}/>
              ):(
                <>
                  <div className="co-session-title">{busySessions.has(s.session_id)&&<span className="co-session-busy" title="Processing...">●</span>}{unreadSessions.has(s.session_id)&&<span className="co-session-unread" title="New response"/>}{s.title||"New conversation"}</div>
                  <div className="co-session-preview">{s.last_message_preview||""}</div>
                </>
              )}
              <div className="co-session-actions">
                <button title="Rename" onClick={e=>{e.stopPropagation();setRenamingId(s.session_id);setRenameText(s.title||"");}}>✎</button>
                <button title="Delete" onClick={e=>deleteSession(s.session_id,e)}>✕</button>
              </div>
            </div>
          ))}
        </div>
      </div>
      <div className="co-main">
        <div className="copilot-scroll" role="log" aria-label="Conversation" aria-live="polite" aria-relevant="additions">
          <div className="copilot-inner">
            {msgs.length===0&&(
              <div className="co-empty">
                <div className="co-empty-icon"><Ic d={ic.copilot} s={24}/></div>
                <h3>Penny — Your Wealth Management Copilot</h3>
                <p>Ask about any client: portfolio projections, meeting prep, tax analysis or risk reviews. I'll route your request through the right agents.</p>
                <div className="co-chips">
                  {hints.map((h,i)=><button key={i} className="co-chip" disabled={busy} onClick={()=>send(h)}>{h}</button>)}
                </div>
              </div>
            )}

            {msgs.map((m,i)=>(
              <div key={i} className={`msg msg-${m.role}`}>
                {m.role==="user"&&<div className="bubble bubble-user"><div className="bubble-text">{englishText(m.text)}</div><div className="bubble-time">{m.time}</div></div>}
                {m.role==="ai"&&(
                  <div className="bubble bubble-ai">
                    {m.steps?.length>0&&(
                      <div className="trace">
                        {m.steps.map((s,j)=>(
                          <div key={j} className="trace-step">
                            <div className="trace-dot" style={{background:AGENT_DOT[s.agent]||"#666"}}/>
                            <div>
                              <span className="trace-agent">{humanAgent(s.agent)}</span>{" "}
                              <span className="trace-detail">{s.detail}</span>
                              {s.tools_called?.length>0&&<div className="trace-tools">{s.tools_called.map(t=><span key={t} className="chip chip-accent">{t}</span>)}</div>}
                            </div>
                          </div>
                        ))}
                      </div>
                    )}
                    <div className="bubble-text" dangerouslySetInnerHTML={{__html:renderMarkdown(englishText(m.text, "The model did not return an English answer. Please try again."))}}/>
                    {m.meetingDetails&&!m.meetingCompleted&&<CopilotMeetingForm details={m.meetingDetails} clients={clients} busy={busy} resolution={m.meetingResolution} choices={m.meetingChoices} onLookup={clientId=>send("Prepare my next client meeting",null,i,clientId)} onGenerate={details=>send(`Prepare the meeting brief for ${clients.find(client=>client.client_id===details.client_id)?.profile.name||details.client_id} on ${details.meeting_date} at ${details.meeting_time}. Focus: ${details.focus}`,details,i)}/>}
                    {m.meetingCompleted&&<p className="co-meeting-confirmed">Meeting request updated.</p>}
                    {m.brief&&<button className="meeting-btn primary co-open-brief" onClick={()=>onOpenBrief(m.brief)}>Open Meeting Brief</button>}
                    <div className="bubble-foot">
                      {m.intent&&<span className={`chip ${INTENT_CHIP[m.intent]||"chip-accent"}`}>{m.intent.replace(/_/g," ")}</span>}
                      <span className="bubble-time" style={{marginTop:0}}>{m.time}</span>
                    </div>
                  </div>
                )}
                {m.role==="err"&&<div className="bubble bubble-err">{englishText(m.text)}</div>}
              </div>
            ))}

            {busy&&<div className="msg msg-ai"><div className="bubble bubble-ai"><div className="dots"><div className="dot"/><div className="dot"/><div className="dot"/></div></div></div>}
            <div ref={conversationEnd}/>
          </div>
        </div>

        <div className="co-input-area">
          <div className="co-input-inner">
            <select className="co-select" value={cid} onChange={e=>setCid(e.target.value)}>
              <option value="">Auto-detect client</option>
              {(clients||[]).map(c=><option key={c.client_id} value={c.client_id}>{c.profile?.name}</option>)}
            </select>
            <div className="co-row">
              <textarea className="co-textarea" value={input} onChange={e=>setInput(e.target.value)} onKeyDown={onKey} placeholder="Ask about a client..." rows={1} disabled={busy}/>
              <button className="co-send" onClick={()=>send()} disabled={!input.trim()||busy}><Ic d={ic.send} s={16}/></button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

/* ════ Animated counter hook ════ */
function useCountUp(end,duration=1200){
  const [val,setVal]=useState(0);
  const prev=useRef(0);
  useEffect(()=>{
    if(!end)return;
    const start=prev.current;
    const diff=end-start;
    const t0=performance.now();
    let raf;
    const step=(now)=>{
      const p=Math.min((now-t0)/duration,1);
      const ease=1-Math.pow(1-p,3);
      setVal(Math.round(start+diff*ease));
      if(p<1)raf=requestAnimationFrame(step);
      else prev.current=end;
    };
    raf=requestAnimationFrame(step);
    return()=>cancelAnimationFrame(raf);
  },[end,duration]);
  return val;
}

function greeting(){
  const h=new Date().getHours();
  if(h<12)return"Good morning";
  if(h<17)return"Good afternoon";
  return"Good evening";
}

/* ════ Dashboard ════ */
function Dashboard({stats,clients,requests}){
  const allH={};
  (clients||[]).forEach(c=>c.accounts?.forEach(a=>a.holdings?.forEach(h=>{allH[h.ticker]=(allH[h.ticker]||0)+h.market_value})));
  const tot=Object.values(allH).reduce((s,v)=>s+v,0)||1;
  const sorted=Object.entries(allH).sort((a,b)=>b[1]-a[1]);
  const [mounted,setMounted]=useState(false);
  useEffect(()=>{requestAnimationFrame(()=>setMounted(true))},[]);

  const aumVal=useCountUp(stats?.total_aum||0);
  const clientVal=useCountUp(stats?.total_clients||0,800);
  const reqVal=useCountUp(stats?.total_requests||0,800);
  const toolVal=useCountUp(stats?.total_tools||0,800);

  const maxIntent=Math.max(...Object.values(stats?.intent_breakdown||{1:1}));

  return(<>
    <div className="dash-greeting" style={{opacity:mounted?1:0,transform:mounted?"translateY(0)":"translateY(-8px)",transition:"opacity 0.5s, transform 0.5s"}}>
      <span style={{fontSize:15,color:"var(--text-3)"}}>{greeting()} — here's your practice at a glance</span>
    </div>
    <div className="kpi-row">
      {[
        {label:"Total AUM",value:fmt$(aumVal),hint:`${stats?.total_accounts||0} accounts`,color:"c-accent",delay:0},
        {label:"Clients",value:clientVal,hint:"active households",color:"c-green",delay:80},
        {label:"Requests",value:reqVal,hint:`${Object.keys(stats?.intent_breakdown||{}).length} intent types`,color:"c-amber",delay:160},
        {label:"Tools",value:toolVal,hint:"across 3 agents",color:"c-violet",delay:240},
      ].map((k,i)=>(
        <div key={i} className="kpi kpi-animated" style={{opacity:mounted?1:0,transform:mounted?"translateY(0)":"translateY(16px)",transition:`opacity 0.5s ${k.delay}ms, transform 0.5s ${k.delay}ms`}}>
          <div className="kpi-label">{k.label}</div>
          <div className={`kpi-num ${k.color}`}>{k.value}</div>
          <div className="kpi-hint">{k.hint}</div>
        </div>
      ))}
    </div>

    <div className="row-2" style={{opacity:mounted?1:0,transform:mounted?"translateY(0)":"translateY(12px)",transition:"opacity 0.6s 0.3s, transform 0.6s 0.3s"}}>
      <div className="card">
        <div className="card-head"><span>Portfolio Allocation</span><span style={{fontSize:12,color:"var(--text-4)"}}>{fmt$(tot)}</span></div>
        <div className="card-body">
          <div className="alloc-bar" style={{overflow:"hidden"}}>
            {sorted.map(([t,v],i)=><div key={t} className="alloc-seg" style={{flex:mounted?v/tot:0,background:tickerColor(t),transition:`flex 0.8s cubic-bezier(0.22,1,0.36,1) ${i*30}ms`}}>{v/tot>0.06?t:""}</div>)}
          </div>
          <div className="alloc-legend">
            {sorted.map(([t,v])=><div key={t} className="alloc-legend-item"><div className="alloc-swatch" style={{background:tickerColor(t)}}/>{t} {pct(v,tot)}%</div>)}
          </div>
        </div>
      </div>
      <div className="card">
        <div className="card-head"><span>Intent Breakdown</span><span style={{fontSize:12,color:"var(--text-4)"}}>{stats?.total_requests||0} total</span></div>
        <div className="card-body">
          {Object.entries(stats?.intent_breakdown||{}).map(([k,v],i)=>(
            <div key={k} style={{marginBottom:10}}>
              <div style={{display:"flex",justifyContent:"space-between",marginBottom:3}}>
                <span style={{fontSize:12.5}}>{k.replace(/_/g," ")}</span>
                <span style={{fontSize:12.5,color:"var(--text-4)",fontVariantNumeric:"tabular-nums"}}>{v}</span>
              </div>
              <div className="bar-track"><div className="bar-fill" style={{width:mounted?`${(v/maxIntent)*100}%`:"0%",background:`hsl(${220+i*25}, 65%, 55%)`,transition:`width 0.7s cubic-bezier(0.22,1,0.36,1) ${0.4+i*0.08}s`}}/></div>
            </div>
          ))}
        </div>
      </div>
    </div>

    <div className="row-2" style={{marginTop:12,opacity:mounted?1:0,transform:mounted?"translateY(0)":"translateY(12px)",transition:"opacity 0.6s 0.5s, transform 0.6s 0.5s"}}>
      <div className="card">
        <div className="card-head"><span>Recent Requests</span><span style={{fontSize:12,color:"var(--text-4)"}}>{(requests||[]).length} logged</span></div>
        <div className="card-body flush">
          <table><thead><tr><th>ID</th><th>Request</th><th>Intent</th></tr></thead>
          <tbody>{(requests||[]).slice(0,5).map((r,i)=>(
            <tr key={r.id} style={{opacity:mounted?1:0,transform:mounted?"translateX(0)":"translateX(-8px)",transition:`opacity 0.4s ${0.55+i*0.07}s, transform 0.4s ${0.55+i*0.07}s`}}><td className="mono">{r.id}</td><td style={{maxWidth:260,overflow:"hidden",textOverflow:"ellipsis",whiteSpace:"nowrap"}}>{r.request_text}</td><td><span className={`chip ${INTENT_CHIP[r.intent]||"chip-accent"}`}>{r.intent?.replace(/_/g," ")}</span></td></tr>
          ))}</tbody></table>
        </div>
      </div>
    </div>
  </>);
}

/* ════ Clients ════ */
function Clients({clients,onSelect}){
  return(
    <div className="client-grid">
      {(clients||[]).map((c,i)=>{
        const aum=c.accounts?.reduce((s,a)=>s+a.holdings?.reduce((s2,h)=>s2+h.market_value,0),0)||0;
        const ini=c.profile?.name?.split(" ").map(w=>w[0]).join("").slice(0,2);
        return(
          <div key={c.client_id} className="client-card" onClick={()=>onSelect(c)}>
            <div className="cc-top">
              <div className="cc-avatar" style={{background:COLORS[i%COLORS.length]}}>{ini}</div>
              <div><div className="cc-name">{c.profile?.name}</div><div className="cc-sub">{c.profile?.primary_contact}</div></div>
            </div>
            <div className="cc-stats">
              <div><div className="cc-stat-label">AUM</div><div className="cc-stat-val">{fmt$(aum)}</div></div>
              <div><div className="cc-stat-label">Risk</div><div className="cc-stat-val"><span className={`chip ${RISK_CHIP[c.profile?.risk_tolerance]||""}`}>{c.profile?.risk_tolerance}</span></div></div>
              <div><div className="cc-stat-label">Accounts</div><div className="cc-stat-val">{c.accounts?.length||0}</div></div>
            </div>
          </div>
        );
      })}
    </div>
  );
}

/* ════ Client Detail ════ */
function ClientDetail({client,onBack,onPrepare}){
  const p=client.profile||{};
  const allH={};
  client.accounts?.forEach(a=>a.holdings?.forEach(h=>{allH[h.ticker]=(allH[h.ticker]||0)+h.market_value}));
  const tot=Object.values(allH).reduce((s,v)=>s+v,0)||1;
  const sorted=Object.entries(allH).sort((a,b)=>b[1]-a[1]);

  return(
    <div className="detail">
      <div className="detail-top">
        <div>
          <button className="detail-back" onClick={onBack}><Ic d={ic.back} s={14}/> Clients</button>
          <div className="detail-name">{p.name}</div>
          <div className="detail-id">{client.client_id} &middot; {p.primary_contact}</div>
        </div>
        <div className="meeting-actions"><span className={`chip ${RISK_CHIP[p.risk_tolerance]||""}`} style={{fontSize:12,padding:"5px 12px"}}>{p.risk_tolerance} risk</span><button className="meeting-btn primary" onClick={()=>onPrepare(client)}>View meeting prep</button></div>
      </div>

      <div className="detail-grid">
        <div><div className="dg-label">Annual Income</div><div className="dg-val">{fmt$(p.annual_income||0)}</div></div>
        <div><div className="dg-label">Tax Bracket</div><div className="dg-val">{p.tax_bracket||"N/A"}</div></div>
        <div><div className="dg-label">Horizon</div><div className="dg-val">{p.investment_horizon||"N/A"}</div></div>
        <div><div className="dg-label">State</div><div className="dg-val">{p.state||"N/A"}</div></div>
        <div><div className="dg-label">Goals</div><div className="dg-val">{p.goals?.map(g=>g.replace(/_/g," ")).join(", ")||"N/A"}</div></div>
        {p.notes&&<div><div className="dg-label">Notes</div><div className="dg-val">{p.notes}</div></div>}
      </div>

      <div className="card">
        <div className="card-head"><span>Allocation</span><span style={{fontSize:12,color:"var(--text-3)"}}>{fmt$(tot)}</span></div>
        <div className="card-body">
          <div className="alloc-bar">{sorted.map(([t,v])=><div key={t} className="alloc-seg" style={{flex:v/tot,background:tickerColor(t)}}>{v/tot>0.08?t:""}</div>)}</div>
          <div className="alloc-legend">{sorted.map(([t,v])=><div key={t} className="alloc-legend-item"><div className="alloc-swatch" style={{background:tickerColor(t)}}/>{t} {fmt$(v)} ({pct(v,tot)}%)</div>)}</div>
        </div>
      </div>

      <div className="row-2" style={{marginTop:12}}>
        <div className="card">
          <div className="card-head"><span>Holdings</span></div>
          <div className="card-body flush">
            {client.accounts?.map(acct=>(
              <div key={acct.account_id}>
                <div className="acct-header"><span>{acct.account_id}</span><span className="chip chip-accent">{acct.type?.replace(/_/g," ")}</span></div>
                <table><thead><tr><th>Ticker</th><th>Shares</th><th>Value</th><th>Basis</th><th>P/L</th></tr></thead>
                <tbody>{acct.holdings?.map(h=>{const gl=h.market_value-h.cost_basis;return(
                  <tr key={h.ticker}><td style={{fontWeight:600}}>{h.ticker}</td><td>{h.shares}</td><td>{fmt$(h.market_value)}</td><td className="mono">{fmt$(h.cost_basis)}</td><td className={gl>=0?"gain":"loss"}>{gl>0?"+":""}{fmt$(gl)}</td></tr>
                )})}</tbody></table>
              </div>
            ))}
          </div>
        </div>
        <div className="card">
          <div className="card-head"><span>CRM Notes</span></div>
          <div className="card-body">
            <div className="note-list">
              {(client.crm_notes||[]).map((n,i)=>(
                <div key={i} className="note-item">
                  <div className="note-head"><span className="note-date">{n.date}</span><span className="note-author">{n.author}</span></div>
                  <div className="note-body">{n.text}</div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

/* ════ Requests ════ */
function Requests({requests}){
  return(
    <div className="card">
      <div className="card-head"><span>Advisor Requests</span><span className="chip chip-accent">{requests?.length||0}</span></div>
      <div className="card-body flush">
        <table><thead><tr><th>ID</th><th>Request</th><th>Client</th><th>Intent</th><th>Routed To</th></tr></thead>
        <tbody>{(requests||[]).map(r=>(
          <tr key={r.id}>
            <td className="mono">{r.id}</td>
            <td>{r.request_text}</td>
            <td className="mono">{r.client_id}</td>
            <td><span className={`chip ${INTENT_CHIP[r.intent]||"chip-accent"}`}>{r.intent?.replace(/_/g," ")}</span></td>
            <td>{r.expected_agents?.map(a=><span key={a} className="chip chip-violet" style={{marginRight:3}}>{humanAgent(a)}</span>)}</td>
          </tr>
        ))}</tbody></table>
      </div>
    </div>
  );
}


/* ════ Agents ════ */
function Agents({stats}){
  const agents=stats?.agents||[];
  return(<>
    <div className="agent-grid">
      {agents.map(a=>(
        <div key={a.id} className="agent-card">
          <div className="agent-head"><div><div className="agent-name">{a.name}</div><div className="agent-id">{a.id}</div></div><span className="chip chip-green">{a.status}</span></div>
          <div className="agent-chips"><span className="chip chip-accent">{a.model}</span><span className="chip chip-violet">{a.tools} tools</span></div>
        </div>
      ))}
    </div>

    <div className="card" style={{marginTop:14}}>
      <div className="card-head"><span>Request Routing</span></div>
      <div className="card-body">
        {Object.entries(stats?.agent_usage||{}).map(([a,c])=>(
          <div key={a} style={{marginBottom:10}}>
            <div style={{display:"flex",justifyContent:"space-between",marginBottom:3}}>
              <span style={{fontSize:12.5}}>{humanAgent(a)}</span>
              <span style={{fontSize:12.5,color:"var(--text-4)"}}>{c} requests</span>
            </div>
            <div className="bar-track"><div className="bar-fill" style={{width:`${(c/(stats?.total_requests||1))*100}%`,background:"var(--violet)"}}/></div>
          </div>
        ))}
      </div>
    </div>

    <div className="card" style={{marginTop:14}}>
      <div className="card-head"><span>Architecture</span></div>
      <div className="card-body">
        <div className="arch">
          <div className="arch-box" style={{background:"var(--accent-soft)",border:"1.5px solid var(--accent)"}}>Orchestrator<small>Intent parsing &middot; Agent routing</small></div>
          <div style={{display:"flex",gap:40}}><div className="arch-line"/><div className="arch-line"/></div>
          <div className="arch-row">
            <div className="arch-box" style={{background:"var(--green-soft)",border:"1.5px solid var(--green)"}}>Portfolio Agent<small>Holdings &middot; Projections &middot; Tax</small></div>
            <div className="arch-box" style={{background:"var(--violet-soft)",border:"1.5px solid var(--violet)"}}>Briefing Agent<small>CRM &middot; News &middot; Compliance</small></div>
          </div>
        </div>
      </div>
    </div>
  </>);
}

/* ════ Helpers ════ */
function humanAgent(id){return({request_orchestrator:"Orchestrator",portfolio_estimation_agent:"Portfolio",meeting_briefing_agent:"Briefing"})[id]||id.replace(/_/g," ")}
function ts(){return new Date().toLocaleTimeString("en-US",{hour:"2-digit",minute:"2-digit"})}

/* ════ App ════ */
export default function App(){
  const [page,setPage]=useState("email");
  const [theme,setTheme]=useState(()=>document.documentElement.dataset.theme==="dark"?"dark":"light");
  useEffect(()=>{
    document.documentElement.dataset.theme=theme;
    try{localStorage.setItem("sia-theme",theme);}catch{}
  },[theme]);
  const [health,setHealth]=useState(null);
  const [stats,setStats]=useState(null);
  const [clients,setClients]=useState([]);
  const [requests,setRequests]=useState([]);
  const [selClient,setSelClient]=useState(null);
  const [meetingClient,setMeetingClient]=useState(null);
  const [incomingBrief,setIncomingBrief]=useState(null);
  const [allChatMessages,setAllChatMessages]=useState(new Map());
  const [busySessions,setBusySessions]=useState(new Set());
  const [chatSessions,setChatSessions]=useState([]);
  const [activeSessionId,setActiveSessionId]=useState(null);
  const [calendarMeeting,setCalendarMeeting]=useState(null);
  const autoNoticeShown=useRef(false);
  const [calendarEvents,setCalendarEvents]=useState([]);
  const [activePreparation,setActivePreparation]=useState(null);
  const [readyPreparations,setReadyPreparations]=useState([]);
  const [seenPreparations,setSeenPreparations]=useState(()=>{
    try { return new Set(JSON.parse(localStorage.getItem("sia-seen-preparations")||"[]")); }
    catch { return new Set(); }
  });

  useEffect(()=>{
    const controller=new AbortController();
    const load=()=>fetch("/api/meeting-preparations",{signal:controller.signal}).then(r=>r.ok?r.json():null)
      .then(state=>{if(state&&!controller.signal.aborted){setCalendarEvents(state.events);setReadyPreparations(state.events.filter(event=>new Date(event.starts_at)>new Date(state.now)).map(event=>eventJob(state,event)).filter(job=>job?.status==="ready").sort((a,b)=>new Date(state.events.find(event=>event.id===a.event_id).starts_at)-new Date(state.events.find(event=>event.id===b.event_id).starts_at)));}}).catch(()=>{});
    // Check often on pages that show prep state, rarely elsewhere, never while the tab is hidden.
    const fast=page==="calendar"||page==="meeting";
    const tick=()=>{if(!document.hidden)load();};
    load(); const timer=setInterval(tick,fast?1500:15000);
    document.addEventListener("visibilitychange",tick);
    return()=>{controller.abort();clearInterval(timer);document.removeEventListener("visibilitychange",tick);};
  },[page]);

  function acknowledgePreparations(briefId=null){
    setSeenPreparations(current=>{
      const next=new Set(current);
      readyPreparations.filter(job=>!briefId||job.brief_id===briefId).forEach(job=>next.add(job.id));
      return next;
    });
  }
  const unseenPreparations=readyPreparations.filter(job=>!seenPreparations.has(job.id));
  const firstUnseenId=unseenPreparations[0]?.id;
  const activeEvent=activePreparation&&calendarEvents.find(event=>event.id===activePreparation.event_id&&event.version===activePreparation.version);
  useEffect(()=>{
    if(page!=="calendar"||activePreparation||!firstUnseenId||autoNoticeShown.current)return;
    const timer=setTimeout(()=>{if(autoNoticeShown.current)return;if(document.querySelector('dialog[open], [role="dialog"]'))return;autoNoticeShown.current=true;setActivePreparation(unseenPreparations[0]);},1200);
    return()=>clearTimeout(timer);
  },[page,activePreparation,firstUnseenId]);
  function markPreparationSeen(id){setSeenPreparations(current=>new Set([...current,id]));}
  function dismissPreparation(){if(activePreparation)markPreparationSeen(activePreparation.id);setActivePreparation(null);}
  useEffect(()=>{
    try {localStorage.setItem("sia-seen-preparations",JSON.stringify([...seenPreparations]));}catch{}
  },[seenPreparations]);

  useEffect(()=>{
    const f=(u,s)=>fetch(u).then(r=>r.json()).then(s).catch(()=>{});
    f("/api/health",setHealth);
    f("/api/stats",setStats);
    f("/api/clients",setClients);
    f("/api/requests",setRequests);
  },[]);

  const nav=(p)=>{setPage(p);setSelClient(null);setMeetingClient(null);setIncomingBrief(null);if(p!=="calendar")setCalendarMeeting(null)};
  const prepareMeeting=(client)=>{setCalendarMeeting(null);setMeetingClient(client);setIncomingBrief(null);setPage("meeting");setSelClient(null)};
  const openMeetingBrief=(brief)=>{setCalendarMeeting(null);acknowledgePreparations(brief.id);setIncomingBrief(brief);setMeetingClient(null);setSelClient(null);setPage("meeting")};
  const openCalendarMeeting=(event)=>{autoNoticeShown.current=true;readyPreparations.filter(job=>job.event_id===event.id).forEach(job=>markPreparationSeen(job.id));setActivePreparation(null);setCalendarMeeting(event);setIncomingBrief(null);setMeetingClient(null);setSelClient(null);setPage("meeting")};

  const menu=[
    {id:"email",ic:ic.mail,label:"Inbox"},
    {id:"calendar",ic:ic.calendar,label:"Calendar"},
    {id:"dashboard",ic:ic.dash,label:"Overview"},
    {id:"clients",ic:ic.people,label:"Clients"},
    {id:"copilot",ic:ic.copilot,label:"Penny"},
    {id:"meeting",ic:ic.doc,label:"Meeting Prep"},
    {id:"portfolio",ic:ic.wrench,label:"Portfolio Analysis"},
    {id:"eval",ic:ic.bot,label:"Evaluation"},
  ];

  return(
    <div className="app">
      <aside className="sidebar">
        <div className="sidebar-brand">
          <h1>Self-Improving AI</h1>
          <div className="brand-sub">Wealth Management</div>
        </div>
        <nav className="sidebar-nav">
          <div className="nav-group-label">Personal</div>
          {menu.slice(0,2).map(m=><button key={m.id} className={`nav-btn ${page===m.id?"active":""}`} onClick={()=>nav(m.id)}><Ic d={m.ic}/>{m.label}</button>)}
          <div className="nav-group-label">Data</div>
          {menu.slice(2,4).map(m=><button key={m.id} className={`nav-btn ${page===m.id?"active":""}`} onClick={()=>nav(m.id)}><Ic d={m.ic}/>{m.label}</button>)}
          <div className="nav-group-label">Advisor</div>
          {menu.slice(4).map(m=><button key={m.id} className={`nav-btn ${page===m.id?"active":""}`} onClick={()=>nav(m.id)}><Ic d={m.ic}/>{m.label}</button>)}
        </nav>
        <div className="sidebar-bottom">
          <div className={`pulse-dot ${health?.status==="ok"?"":"off"}`}/>
          {health?.status==="ok"?"Online":"Offline"}
        </div>
      </aside>

      <div className="main">
        <div className="topbar">
          <div className="topbar-title">{PAGE_TITLE[page]}</div>
          <div className="topbar-controls">
            {unseenPreparations.length>0&&<button className="prep-alert-button" aria-label={`Meeting prep ready (${unseenPreparations.length})`} onClick={()=>setActivePreparation(unseenPreparations[0])}><CalendarSymbol name="document" size={16}/><span className="prep-alert-text">Meeting prep</span><span className="prep-alert-count">{unseenPreparations.length}</span></button>}
            <button type="button" className="theme-toggle" aria-label={theme==="dark"?"Switch to light mode":"Switch to dark mode"} title={theme==="dark"?"Light mode":"Dark mode"} onClick={()=>setTheme(t=>t==="dark"?"light":"dark")}>
              {theme==="dark"
                ?<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>
                :<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>}
            </button>
            <select className="mobile-page-select" aria-label="Navigate to page" value={page} onChange={event=>nav(event.target.value)}>{menu.map(item=><option value={item.id} key={item.id}>{item.label}</option>)}</select>
          </div>
        </div>
        <div className={page==="copilot"?"page-flush":"page"}>
          {page==="copilot"&&<Copilot clients={clients} allMessages={allChatMessages} setAllMessages={setAllChatMessages} busySessions={busySessions} setBusySessions={setBusySessions} onOpenBrief={openMeetingBrief} sessions={chatSessions} setSessions={setChatSessions} activeSessionId={activeSessionId} setActiveSessionId={setActiveSessionId}/>}
          {page==="meeting"&&<MeetingPrepWorkspace key={incomingBrief?.id||meetingClient?.client_id||calendarMeeting?.id||"meeting-hub"} clients={clients} initialEvent={calendarMeeting} incomingBrief={incomingBrief} selectedClient={meetingClient} onBackToCalendar={event=>{if(event)setCalendarMeeting(event);setPage("calendar")}} onOpened={markPreparationSeen}/>}
          {page==="calendar"&&<CalendarPage clients={clients} onEditing={()=>{autoNoticeShown.current=true;}} onOpenEvent={openCalendarMeeting} onReplay={setActivePreparation} preferredDate={calendarMeeting?.starts_at} onOpenPreparations={()=>nav("meeting")}/>}
          {page==="email"&&<EmailPage clients={clients}/> }
          {page==="dashboard"&&<Dashboard stats={stats} clients={clients} requests={requests}/>}
          {page==="clients"&&!selClient&&<Clients clients={clients} onSelect={setSelClient}/>}
          {page==="clients"&&selClient&&<ClientDetail client={selClient} onBack={()=>setSelClient(null)} onPrepare={prepareMeeting}/>}

          {page==="portfolio"&&<PortfolioPanel clients={clients}/>}
          {page==="eval"&&<EvalDashboard/>}
        </div>
      </div>
      {activeEvent&&<MeetingReadyDialog key={activePreparation.id} event={activeEvent} onView={openCalendarMeeting} onDismiss={dismissPreparation}/>}
    </div>
  );
}
