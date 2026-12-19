// SPDX-License-Identifier: AGPL-3.0-or-later
(() => {
  "use strict";
  const main = document.querySelector(".dvl-main");
  if (!main) return;
  const cfg = window.deckformPreferences;
  const labels = {summary:"Today", search:"Find deck", greeting:"Greeting", clock:"Clock",
                  timer:"Pomodoro", notes:"Deck notes", amboss:"AMBOSS Qbank", guide:"Quick tour"};
  const paths = {
    summary:"M5 4h14q2 0 2 2v13q0 2-2 2H5q-2 0-2-2V6q0-2 2-2M7 2v4m10-4v4M3 9h18M8 15l3 3 5-6",
    clock:"M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M12 6v6l4 2",
    greeting:"M2 17h20M5 21h14M6 17a6 6 0 0 1 12 0M12 3v4M3 8l3 2m15-2-3 2",
    progress:"M3 17h18v3H3zM3 17h10v3M4 9l4 4L18 3",
    feedback:"M4 3h16v14H9l-5 4zM8 10l3 3 5-6",
    notices:"M3 17h18l-2-4V9a7 7 0 1 0-14 0v4ZM10 21h4",
    drafts:"M2 4h15v10H2zM5 18h7m7-6v10m-5-5h10",
    focus:"M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0M17 12a5 5 0 1 1-10 0 5 5 0 0 1 10 0M12 12h.1",
    rest:"M3 8h14v6q0 5-5 5H8q-5 0-5-5ZM17 9h2a3 3 0 0 1 0 6h-2M7 2v2m5-2v2M2 22h17",
    browse:"M3 4h18v16H3zM3 9h18M9 9v11",
    sync:"M3 4v6h6m12 10v-6h-6M3 10a9 9 0 0 1 17-2M4 16a9 9 0 0 0 17-2",
    intro:"M10 3q1 9 9 10-8 1-9 9-1-8-9-9 8-1 9-10M19 2v6m-3-3h6",
    ambient:"M2 7q5-5 10 0t10 0M2 12q5-5 10 0t10 0M2 17q5-5 10 0t10 0",
    schedule:"M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M12 2a12 12 0 0 0 0 20Z",
    light:"M17 12a5 5 0 1 1-10 0 5 5 0 0 1 10 0M12 1v2m0 18v2M1 12h2m18 0h2M4 4l2 2m12 12 2 2M4 20l2-2M18 6l2-2",
    dark:"M21 13A9 9 0 0 1 11 3a9.5 9.5 0 1 0 10 10",
    name:"M17 7a5 5 0 1 1-10 0 5 5 0 0 1 10 0M3 21q1-6 9-6t9 6",

    search:"M17 10a7 7 0 1 1-14 0 7 7 0 0 1 14 0Zm-2 5 6 6",
    launch:"M4 4h6v6H4zM14 4h6v6h-6zM4 14h6v6H4zM14 14h6v6h-6z",
    edit:"M3 7h3m4 0h11M3 17h11m4 0h3M6 4h4v6H6zM14 14h4v6h-4z",
    timer:"M20 13a8 8 0 1 1-16 0 8 8 0 0 1 16 0ZM10 2h4m-2 7v5l3 1",
    notes:"M5 3h14v14l-4 4H5zM9 8h6m-6 4h4m1 9v-5h5",
    amboss:"M12 7v5h5m-5 0v5m0-5H7m5-10 9 4v6q0 6-9 10-9-4-9-10V6z",
    guide:"M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0ZM9 9a3 3 0 1 1 4 3q-1 .5-1 2m0 3h.01",
    close:"M6 6l12 12M6 18 18 6"
  };
  function el(tag, cls, text) {
    const node = document.createElement(tag);
    node.className = "df-"+cls;
    if (text != null) node.textContent = text;
    return node;
  }
  function glyph(icon) {
    const wrap=el("span","glyph");
    wrap.setAttribute("aria-hidden","true");
    wrap.innerHTML='<svg viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round" fill="none"><path d="'+paths[icon]+'"/></svg>';
    return wrap;
  }
  function button(title, fn, icon, compact=false) {
    const b = el("button","button",compact ? "" : title);
    b.type="button";
    b.title=title;
    b.setAttribute("aria-label",title);
    if (icon) b.prepend(glyph(icon));
    b.onclick=fn;
    return b;
  }
  const heading = main.querySelector(".dvl-heading");
  const actions = el("div","actions");
  const row = el("div","widgets");
  heading.append(actions);
  heading.after(row);
  const popup=el("dialog","popup");
  main.append(popup);
  function show(title, small=false) {
    if (popup.open) popup.close();
    popup.dataset.view="";
    const head=el("div","head");
    head.append(el("h2","title",title),button("Close",()=>popup.close(),"close",true));
    popup.replaceChildren(head);
    popup.classList.toggle("df-small",small);
    popup.showModal();
    popup.scrollTop=0;
  }
  popup.addEventListener("click", e=>{
    if (e.target!==popup) return;
    const bounds=popup.getBoundingClientRect();
    if(e.clientX<bounds.left||e.clientX>bounds.right||e.clientY<bounds.top||e.clientY>bounds.bottom) popup.close();
  });
  const local = new Date();
  const nativeStats=document.getElementById("studiedToday");
  if(nativeStats && cfg.dashboard.includes("summary")) nativeStats.hidden=true;
  const totals=main.deckformTotals;
  // Reuse the scheduler's top-level counts. A parent already includes its children.
  function summary() {
    const box=el("button","today");
    box.type="button";
    box.setAttribute("aria-label","Today’s study summary");
    box.onclick=()=>{
      show("Today",true);
      const counts=el("div","breakdown");
      ["New","Learning","Due"].forEach((label,i)=>{
        const group=el("div","metric");
        const number=el("strong","number",totals[i].toLocaleString());
        number.style.color=["var(--new)","var(--learn)","var(--due)"][i];
        group.append(number,el("span","hint",label));
        counts.append(group);
      });
      const streak=el("div","hint","Checking study streak…");
      popup.append(counts,el("p","copy",document.getElementById("studiedToday")?.textContent),streak);
      window.dfStreak=n=>{
        streak.textContent=n===null?"Study streak unavailable":n===0?"Study today to begin a streak":n+" day"+(n===1?"":"s")+" in a row";
      };
      pycmd("df:streak");
    };
    const count=totals.reduce((n,x)=>n+x,0);
    box.append(el("strong","count",count.toLocaleString()+" to study"));
    box.title="New "+totals[0]+"  ·  Learning "+totals[1]+"  ·  Due "+totals[2];
    const native=document.getElementById("studiedToday");
    if (native) {
      const text=native.textContent.replace(/[\u2066-\u2069]/g,"").replace(/\s+/g," ").trim();
      const match=text.match(/^Studied ([\d,]+) cards? (in .*?) today/i);
      box.append(el("span","done",match ? match[1]+" studied today" : text));
      box.lastChild.title=text;
    }
    return box;
  }
  function clock() {
    const face=el("div","clock");
    face.setAttribute("role","img");
    for(let n=1;n<=12;n++) {
      const label=el("span","digit",n);
      const angle=n*Math.PI/6;
      label.style.left=(50+39*Math.sin(angle))+"%";
      label.style.top=(50-39*Math.cos(angle))+"%";
      face.append(label);
    }
    const hour=el("i","hour"), min=el("i","minute");
    face.append(hour,min);
    function tick() {
      if(!face.isConnected && face.title) return;
      const d=new Date();
      hour.style.transform="rotate("+((d.getHours()%12)*30+d.getMinutes()/2)+"deg)";
      min.style.transform="rotate("+d.getMinutes()*6+"deg)";
      face.title=d.toLocaleTimeString([], {hour:"numeric",minute:"2-digit"});
      face.setAttribute("aria-label",face.title);
      setTimeout(tick,60010-d.getSeconds()*1000-d.getMilliseconds());
    }
    tick();
    return face;
  }
  let index;
  function search() {
    show("Find deck",true);
    const input=el("input","query");
    input.type="search"; input.placeholder="Deck or subdeck";
    input.setAttribute("aria-label","Search all decks");
    const list=el("div","results");
    popup.append(input,list);
    let selected=0;
    const render=()=>{
      const words=input.value.trim().toLocaleLowerCase().split(/\s+/);
      const results=[];
      selected=0;
      for (const [id,title,key] of index||[]) {
        if (!words.every(s=>key.includes(s))) continue;
        const item=button(title,()=>{popup.close();pycmd("open:"+id);});
        results.push(item);
        if (results.length===50) break;
      }
      list.replaceChildren(...results);
      if (!results.length) list.append(el("p","hint","No matching decks"));
      else results[0].classList.add("df-selected");
      list.scrollTop=0;
    };
    input.oninput=render;
    input.onkeydown=e=>{
      const items=list.querySelectorAll("button");
      if (!items.length) return;
      if (e.key==="Enter") {e.preventDefault();items[selected].click();}
      if (e.key==="ArrowDown"||e.key==="ArrowUp") {
        e.preventDefault();
        items[selected].classList.remove("df-selected");
        selected=(selected+(e.key==="ArrowDown"?1:-1)+items.length)%items.length;
        items[selected].classList.add("df-selected");
        items[selected].scrollIntoView({block:"nearest"});
      }
    };
    input.focus();
    if (index) render();
    else pycmd("df:index", data=>{
      index=data.map(([id,t])=>[id,t,t.toLocaleLowerCase()]);
      render();
    });
  }
  function tour() {
    const pages=[
      ["Choose a layout","Click the color circle to choose a theme and accent, or drag the slider at the top right. Classic keeps the deck list familiar. Studio previews one deck. Folio Index and Folio add illustrated covers."],
      ["Find and study","Search by any part of a deck name, including folded subdecks. Press Enter to open the first result. In Studio, select a deck and choose Study Now or Overview."],
      ["Keep only what you use","Open Launchpad with "+launchKey+" or the grid. Select Customize to put tools on the dashboard, in Launchpad or in both. Clear both boxes to hide a tool. Drag a tool on Decks to position it, move it to Launchpad or hide it."],
    ];
    function page(i) {
      show(pages[i][0],true);
      const foot=el("div","foot");
      foot.append(el("span","hint",(i+1)+" of 3"));
      if(i) foot.append(button("Back",()=>page(i-1)));
      const next=button(i===2?"Done":"Next",()=>i===2?popup.close():page(i+1));
      next.classList.add("df-primary");
      foot.append(next);
      popup.append(el("p","copy",pages[i][1]),foot);
      next.focus();
    }
    page(0);
  }
  function run(id) {
    if (id==="search") return search();
    if (id==="guide") return tour();
    popup.close();
    const selected=document.querySelector(".dvl-selected")||document.querySelector("tr.deck.current");
    pycmd("df:"+id+(id==="notes"?":"+ (selected?.id||"0"):""));
  }
  function tool(id,compact=false) {
    if(id==="summary") return summary();
    if(id==="clock") return clock();
    if(id==="greeting") {
      const h=local.getHours();
      return el("strong","greet","Good "+(h<12?"morning":h<18?"afternoon":"evening")+(cfg.name?", "+cfg.name:""));
    }
    const b=button(labels[id],()=>run(id),id,compact);
    if (!popup.open) b.dataset.home=id;
    if (id==="amboss") b.title="Open AMBOSS Qbank in your browser";
    if (id==="search") b.title="Find deck · Ctrl/⌘ F";
    return b;
  }
  const launchKey = navigator.platform.startsWith("Mac") ? "⌘⇧L" : "Ctrl+Shift+L";
  function wheel() {
    show("Theme & color",true);
    popup.dataset.view="wheel";
    const names=["Classic","Studio","Folio Index","Folio"];
    const original=names.indexOf(cfg.style);
    let layout=original,hue=cfg.hue;
    const surface=el("div","dial");
    const marker=el("i","dot");
    const preview=el("div","theme-names");
    const hint=el("div","help","Turn for color. Move inward to switch layouts.");
    const foot=el("div","foot");
    surface.tabIndex=0;
    surface.setAttribute("role","slider");
    surface.setAttribute("aria-label","Color angle. Use left and right for color, up and down for layout.");
    surface.setAttribute("aria-valuemin","0");
    surface.setAttribute("aria-valuemax","359");
    surface.append(marker);
    const radius=[.88,.63,.39,.145];
    function update(r=radius[layout]){
      popup.style.setProperty("--auto-color",["light-dark(#235fce,#a2c4ff)","light-dark(#006956,#84dfc2)","light-dark(#924722,#e7b87e)","light-dark(#924722,#e7b87e)"][layout]);
      const angle=hue===-1?[218,166,24,24][layout]:hue;
      const a=Math.PI*angle/180;
      marker.style.left=(50+50*r*Math.sin(a))+"%";
      marker.style.top=(50-50*r*Math.cos(a))+"%";
      surface.setAttribute("aria-valuenow",angle);
      surface.setAttribute("aria-valuetext",names[layout]+" · "+(hue<0?"Original":hue+"°"));
      for(const [i,b] of Array.from(preview.children).entries()) b.setAttribute("aria-pressed",layout===i);
      popup.style.setProperty("--hot",hue<0?"var(--auto-color)": "light-dark(hsl("+hue+" 64% 29%),hsl("+hue+" 64% 76%))");
      popup.style.setProperty("--wash","color-mix(in srgb,var(--hot) 13%,var(--sheet))");
    }
    const paint=e=>{
      const rect=surface.getBoundingClientRect();
      const x=2*(e.clientX-rect.left)/rect.width-1,y=2*(e.clientY-rect.top)/rect.height-1;
      const r=Math.min(.96,Math.hypot(x,y));
      layout=r>.75?0:r>.50?1:r>.25?2:3;
      if (r>.075) hue=(Math.round(Math.atan2(x,-y)*180/Math.PI)+360)%360;
      update(r);
    };
    surface.onpointerdown=e=>{
      if(e.button||!e.isPrimary)return;
      surface.focus();
      surface.setPointerCapture(e.pointerId);
      paint(e);
    };
    surface.onpointermove=e=>{if(surface.hasPointerCapture(e.pointerId))paint(e);};
    surface.onpointerup=e=>{
      if(surface.hasPointerCapture(e.pointerId)){paint(e);update();}
    };
    for(const [i,name] of names.entries()) preview.append(button(name,()=>{layout=i;update();}));
    const apply=button("Apply",()=>{
      popup.close();
      if(layout!==original||hue!==cfg.hue) pycmd("df:wheel:"+layout+":"+hue);
    });
    apply.classList.add("df-primary");
    surface.onkeydown=e=>{
      if(e.key==="Enter"){apply.click();return;}
      if(!e.key.startsWith("Arrow"))return;
      e.preventDefault();
      if(e.key==="ArrowUp"||e.key==="ArrowDown")layout=Math.min(3,Math.max(0,layout+(e.key==="ArrowUp"?-1:1)));
      else hue=(Number(surface.getAttribute("aria-valuenow"))+(e.key==="ArrowLeft"?-5:5)+360)%360;
      update();
    };
    foot.append(button("Original color",()=>{hue=-1;update();}),apply);
    popup.append(surface,preview,hint,foot);
    update();
    surface.focus();
  }
  function launch() {
    show("Launchpad",true);
    popup.dataset.view="launch";
    popup.querySelector(".df-title").after(el("kbd","shortcut",launchKey));
    const grid=el("div","grid");
    for (const id of cfg.launchpad) {
      const item=tool(id);
      if (id==="clock" || id==="greeting" || id==="summary") item.classList.add("df-wide");
      grid.append(item);
    }
    if (!cfg.launchpad.length) grid.append(button("Customize",customize,"edit"));
    popup.append(grid);
  }
  const has = id=>cfg.dashboard.includes(id);
  const identity=el("div","identity");
  const title=heading.firstChild;
  heading.prepend(identity);
  identity.append(title);
  if (has("greeting")) {
    title.textContent=tool("greeting").textContent;
    title.classList.add("df-greet");
  }
  if (has("summary")) identity.append(summary());
  const shape=has("clock")||has("greeting") ? cfg.header : "Inline";
  heading.dataset.header=shape;
  if (has("clock")) heading.prepend(clock());
  if (has("search")) actions.append(tool("search",true));
  if (cfg.showLaunchpad) {
    const launcher=button("Launchpad",launch,"launch",true);
    launcher.title+=" · "+launchKey;
    actions.append(launcher);
  }
  actions.append(button("Customize",customize,"edit",true));
  for(const id of cfg.dashboard) {
    if (["timer","notes","amboss","guide"].includes(id)) row.append(tool(id));
  }
  if (row.childElementCount===1 && shape!=="Centered") {
    actions.before(row);
    row.classList.add("df-pinned");
  }
  // Attach only to Deckform tools. Anki owns every native deck drag.
  const items=new Map();
  for(const id of cfg.dashboard) {
    const node=id==="greeting"?title:id==="clock"?heading.querySelector(".df-clock"):
      id==="summary"?heading.querySelector(".df-today"):main.querySelector('[data-home="'+id+'"]');
    if (!node) continue;
    node.dataset.home=id;
    node.draggable=true;
    if(id!=="clock")node.title=(node.title||labels[id])+" · Drag to arrange";
    items.set(id,node);
  }
  const toolstrip=el("div","arranged");
  for (const side of ["left","center","right"]) {
    const group=el("div","bucket");
    for (const [id,node] of items) if(cfg.positions[id]===side) group.append(node);
    if (group.children.length) {
      group.dataset.side=side;
      toolstrip.append(group);
    }
  }
  if(toolstrip.childElementCount) {
    if (!identity.firstElementChild) {
      identity.remove();
      if(!heading.querySelector(".df-clock"))heading.dataset.header="Inline";
    }
    heading.after(toolstrip);
  }
  let moving,targets;
  function cleanup(){
    targets?.remove();
    targets=null;
    for(const node of items.values())node.classList.remove("df-dragging","df-target");
    moving=null;
  }
  function drop(e,dest,other) {
    if (!moving) return;
    e.preventDefault();
    const id=moving;
    cleanup();
    if(other===id)return;
    const draft=structuredClone(cfg);
    const ids=draft.dashboard;
    const old=ids.indexOf(id);
    ids.splice(old,1);
    if(dest==="hide"||dest==="launchpad"){
      delete draft.positions[id];
      if(dest==="launchpad"&&!draft.launchpad.includes(id))draft.launchpad.push(id);
    } else {
      if(other){
        const region=key=>{
          if(draft.positions[key])return draft.positions[key];
          const r=items.get(key).getBoundingClientRect();
          const area=main.getBoundingClientRect();
          const x=(r.x+r.width/2-area.x)/area.width;
          return x<.34?"left":x>.66?"right":"center";
        };
        const target=region(other);
        const side=region(id);
        draft.positions[other]=side;
        draft.positions[id]=target;
        const at=ids.indexOf(other);
        ids.splice(at,1,id);
        ids.splice(old,0,other);
      } else {
        draft.positions[id]=dest;
        ids.push(id);
      }
    }
    pycmd("df:save:"+JSON.stringify(draft));
  }
  function target(node,key,other){
    node.ondragover=e=>{
      if(!moving||other===moving)return;
      e.preventDefault();e.dataTransfer.dropEffect="move";
      node.classList.add("df-target");
    };
    node.ondragleave=e=>{if(!node.contains(e.relatedTarget))node.classList.remove("df-target");};
    node.ondrop=e=>drop(e,key,other);
  }
  for(const [id,node] of items){
    target(node,null,id);
    node.ondragstart=e=>{
      moving=id;
      e.dataTransfer.setData("text/plain",labels[id]);
      e.dataTransfer.effectAllowed="move";
      targets=el("div","drops");
      for(const [key,label] of Object.entries({left:"Left",center:"Center",right:"Right",launchpad:"Launchpad",hide:"Hide"})){
        const zone=el("div","drop",label);
        zone.dataset.side=key;
        target(zone,key);
        targets.append(zone);
      }
      main.append(targets);
      node.classList.add("df-dragging");
    };
    node.ondragend=cleanup;
  }
  window.deckformOpen=key=>{
    if(popup.open) {
      if(key==="launch" && popup.dataset.view==="launch") popup.close();
      return;
    }
    if(key==="search" && (has(key)||cfg.launchpad.includes(key))) search();
    if(key==="wheel") wheel();
    if(key==="launch") launch();
    if(key==="tour") tour();
    if(key==="customize") customize();
  };
  function customize() {
    show("Customize");
    const draft=structuredClone(cfg);
    popup.dataset.view="customize";
    const tabs=el("div","tabs"), body=el("div","settings"), foot=el("div","foot");
    const save=button("Save",()=>{
      if (body.querySelector(":invalid")) {body.querySelector(":invalid").reportValidity();return;}
      popup.close();
      pycmd("df:save:"+JSON.stringify(draft));
    });
    save.classList.add("df-primary");
    foot.append(button("Cancel",()=>popup.close()),save);
    popup.append(tabs,body,foot);
    function option(label,key,kind="checkbox",min=1,max=90) {
      const line=el("label","option",label);
      const field=el("input","field");
      line.prepend(glyph(key==="showLaunchpad"?"launch":key==="ambossWidget"?"amboss":key));
      field.type=kind;
      field.dataset.setting=key;
      if (kind==="checkbox") field.checked=draft[key];
      else {
        field.value=draft[key];
        if(kind==="number"){field.min=min;field.max=max;}
        if(kind==="text"){field.maxLength=32;field.placeholder="Optional";}
      }
      field.oninput=()=>{
        if (kind==="checkbox") draft[key]=field.checked;
        else if(kind==="number") draft[key]=Math.max(min,Math.min(max,Math.round(Number(field.value))));
        else if(kind!=="time"||field.value) draft[key]=field.value;
      };
      line.append(field);
      body.append(line);
    }
    function placement(id, key) {
      const check=el("input","check");
      check.type="checkbox";
      check.checked=draft[key].includes(id);
      check.setAttribute("aria-label",labels[id]+" on "+(key==="dashboard"?"Dashboard":"Launchpad"));
      check.dataset.place=key;
      check.onchange=()=>{
        if(check.checked) draft[key].push(id);
        else draft[key]=draft[key].filter(x=>x!==id);
      };
      return check;
    }
    const hint=el("span","footer-hint","Select either, both or neither.");
    function tools() {
      foot.prepend(hint);
      const top=el("div","places");
      top.append(el("span","micro","Show in"),el("span","micro","Dashboard"),el("span","micro","Launchpad"));
      body.append(top);
      const order=Array.from(new Set([...draft.dashboard,...draft.launchpad,...Object.keys(labels)]));
      const list=el("div","list");
      const fixed=["summary","greeting","clock","search"];
      const movable=order.filter(id=>!fixed.includes(id));
      let source;
      function reorder(from, to) {
        if(from===to || !movable.includes(from) || !movable.includes(to)) return;
        const at=movable.indexOf(to);
        movable.splice(movable.indexOf(from),1);
        movable.splice(at,0,from);
        for (const key of ["dashboard","launchpad"]) {
          let i=0;
          const sorted=movable.filter(id=>draft[key].includes(id));
          draft[key]=draft[key].map(id=>movable.includes(id)?sorted[i++]:id);
        }
        for(const id of movable) list.append(list.querySelector('[data-tool="'+id+'"]'));
      }
      for(const id of fixed.concat(movable)) {
        const line=el("div","places");
        line.dataset.tool=id;
        const caption=el("span","tool-label");
        caption.append(glyph(id),el("span","tool-text",labels[id]));
        if (movable.includes(id)) {
          line.draggable=true;
          const grip=el("span","grip","⠿");
          grip.tabIndex=0;
          grip.title="Drag to reorder or use the up and down arrow keys";
          grip.setAttribute("aria-label","Reorder "+labels[id]);
          grip.onkeydown=e=>{
            if(!["ArrowUp","ArrowDown"].includes(e.key)) return;
            e.preventDefault();
            reorder(id,movable[movable.indexOf(id)+(e.key==="ArrowUp"?-1:1)]);
            grip.focus();
          };
          caption.append(grip);
          line.ondragstart=e=>{source=id;e.dataTransfer.setData("text/plain",id);e.dataTransfer.effectAllowed="move";};
          line.ondragend=()=>{source=null;list.querySelectorAll(".df-over").forEach(x=>x.classList.remove("df-over"));};
          line.ondragover=e=>{if(source){e.preventDefault();line.classList.add("df-over");}};
          line.ondragleave=e=>{if(!line.contains(e.relatedTarget)) line.classList.remove("df-over");};
          line.ondrop=e=>{e.preventDefault();line.classList.remove("df-over");reorder(source,id);source=null;};
        }
        line.append(caption);
        for (const key of ["dashboard","launchpad"]) {
          const cell=el("label","place");
          cell.append(placement(id,key));
          line.append(cell);
        }
        list.append(line);
      }
      body.append(list);
    }
    function layout() {
      const layouts=el("div","layouts");
      body.append(layouts);
      if(Object.keys(draft.positions).length)body.append(el("p","help","Choose a layout to reset your dragged positions."));
      for(const id of ["Split","Inline","Centered"]) {
        const choice=button(id,()=>{
          draft.header=id;draft.positions={};
          for(const b of layouts.children) b.setAttribute("aria-pressed",b===choice);
        });
        choice.dataset.layout=id;
        choice.setAttribute("aria-pressed",draft.header===id&&!Object.keys(draft.positions).length);
        const sample=el("div","sample");
        sample.setAttribute("aria-hidden","true");
        sample.innerHTML='<i></i><b></b><em></em><span></span>';
        choice.prepend(sample);
        layouts.append(choice);
      }
      for(const key of ["greeting","clock"]) {
        const label=el("label","option",labels[key]);
        label.prepend(glyph(key));
        label.append(placement(key,"dashboard"));
        body.append(label);
      }
      option("Greeting name","name","text");
      option("Launchpad button","showLaunchpad");
      body.append(el("div","help","Open Launchpad on Decks with "+launchKey+", even when its button is hidden."));
    }
    function study() {
      option("Session progress","progress");
      option("Answer feedback","feedback");
      option("Timer and sync notifications","notices");
      option("Card drafts from notes","drafts");
      option("Focus minutes","focus","number",1,120);
      option("Break minutes","rest","number",1,60);
    }
    function look() {
      option("Match Browse to theme","browse");
      option("Show sync status","sync");
      option("AMBOSS home widget","ambossWidget");
      option("Startup animation","intro");
      option("Background motion","ambient");
      option("Schedule appearance","schedule");
      option("Light mode starts","light","time");
      option("Night mode starts","dark","time");
      body.append(el("p","hint","The schedule affects Deckform surfaces only. Card content follows Anki."));
    }
    for(const [name,fn] of [["Tools",tools],["Layout",layout],["Study",study],["Appearance",look]]) {
      const tab=button(name,()=>{
        body.replaceChildren();hint.remove();fn();body.scrollTop=0;
        for(const t of tabs.children)t.setAttribute("aria-pressed",t===tab);
      });
      tabs.append(tab);
    }
    tabs.firstChild.click();
  }
})();
