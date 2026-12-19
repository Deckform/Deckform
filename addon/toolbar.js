// SPDX-License-Identifier: AGPL-3.0-or-later
(() => {
  const left = document.querySelector(".header .left-tray");
  if (left && !left.childElementCount) {
    left.insertAdjacentHTML("afterbegin", `
      <div class="dvl-brand" dir="ltr">
        <svg viewBox="0 0 34 36" aria-hidden="true">
          <rect x="2" y="6" width="23" height="28" rx="5" fill="currentColor" opacity=".32" transform="rotate(-10 13 18)"/>
          <rect x="8" y="2" width="23" height="29" rx="5" fill="currentColor" transform="rotate(9 20 16)"/>
          <path d="M20 6q.2 9 8.5 11Q20 17 18 26q0-9-8-11 9 .3 10-9" fill="var(--dvl-paper)"/>
        </svg>
        <span>Anki</span> <span class="dvl-wordmark">Deckform</span>
      </div>`);
  }

  const tray = document.querySelector(".header .right-tray");
  if (!tray) return;
  const root = document.documentElement;
  const names = ["Classic", "Studio", "Folio Index", "Folio"];
  const picker = document.createElement("div");
  picker.className = "dvl-picker";
  picker.dir = "ltr";
  picker.innerHTML = `<button type="button" class="df-wheel-open" title="Theme and color" aria-label="Choose theme and color"><span class="dvl-caption"></span></button>
    <span class="dvl-track" aria-hidden="true"><i></i><i></i><i></i><i></i><b></b></span>
    <input type="range" class="dvl-slider" min="0" max="3" step="1" aria-label="Theme">`;
  const slider = picker.querySelector("input");
  const caption = picker.querySelector(".dvl-caption");
  slider.value = root.dataset.look;
  picker.title = "Theme · Click or drag to choose Classic, Studio, Folio Index or Folio";
  picker.querySelector(".df-wheel-open").onclick=()=>pycmd("df:wheel");
  window.deckformSyncPicker=()=>{slider.value=root.dataset.look;preview();};
  // Free movement while held. Only commit the nearest layout on release.
  const thumb = picker.querySelector(".dvl-track b");
  let drag;
  function preview(position = slider.valueAsNumber) {
    thumb.style.transform = "translate3d(" + (position * 20) + "px,0,0)";
    const label = names[slider.valueAsNumber];
    if (caption.textContent !== label) {
      caption.textContent = label;
      slider.setAttribute("aria-valuetext", label);
    }
  }
  function commit() {
    preview();
    if (slider.value !== root.dataset.look) {
      root.dataset.look = slider.value;
      pycmd("dvl:theme:" + slider.value);
    }
  }
  function follow(e) {
    if (!drag || drag.id !== e.pointerId) return;
    const position = Math.max(0, Math.min(3, (e.clientX - drag.x) / drag.unit));
    slider.value = Math.round(position);
    preview(position);
  }
  slider.addEventListener("pointerdown", e => {
    if (e.button || drag) return;
    e.preventDefault();
    slider.focus({preventScroll:true});
    const r = thumb.parentElement.getBoundingClientRect();
    const offset = e.clientX - r.left - slider.valueAsNumber * r.width / 3;
    drag = {id:e.pointerId, x:r.left + (Math.abs(offset)<7 ? offset : 0), unit:r.width/3};
    slider.setPointerCapture(e.pointerId);
    picker.classList.add("dvl-held");
    follow(e);
  });
  slider.addEventListener("pointermove", follow);
  slider.addEventListener("pointerup", e => {
    if (!drag || drag.id !== e.pointerId) return;
    follow(e);
    drag = null;
    picker.classList.remove("dvl-held");
    commit();
  });
  function cancel() {
    if (!drag) return;
    drag = null;
    picker.classList.remove("dvl-held");
    slider.value = root.dataset.look;
    preview();
  }
  slider.addEventListener("lostpointercapture", cancel);
  slider.addEventListener("pointercancel", cancel);
  slider.addEventListener("keydown", e=>{ if(e.key==="Escape") cancel(); });
  slider.addEventListener("input", () => { if (!drag) preview(); });
  slider.addEventListener("change", () => { if (!drag) commit(); });
  preview();
  tray.append(picker);
})();
(() => {
  const tray=document.querySelector(".right-tray");
  if(!tray) return;
  const sync=document.createElement("span");
  sync.id="df-sync";
  sync.hidden=true;
  sync.textContent="Syncing…";
  const timer=document.createElement("button");
  timer.id="df-timer";
  timer.hidden=true;
  timer.title="Pomodoro";
  timer.onclick=()=>pycmd("df:timer");
  tray.prepend(sync,timer);
  let ticker;
  window.dfStatus=(busy,phase,seconds,running)=>{
    sync.hidden=!busy;
    clearInterval(ticker);
    timer.hidden=!phase;
    if(!phase) return;
    const end=Date.now()+seconds*1000;
    function tick(){
      const left=Math.max(0,Math.ceil((end-Date.now())/1000));
      timer.textContent=(running?"":"Ⅱ ")+Math.floor(left/60)+":"+String(left%60).padStart(2,"0");
      timer.title=phase+" · Pomodoro";
      if (!left) clearInterval(ticker);
    }
    tick();
    if(running) ticker=setInterval(tick,1000);
  };
})();
