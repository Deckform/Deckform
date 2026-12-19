// SPDX-License-Identifier: AGPL-3.0-or-later
(() => {
  "use strict";
  const style = Number(document.documentElement.dataset.look);
  const studio = style === 1, grid = style === 3;
  const el = (tag, cls, text) => {
    const item = document.createElement(tag);
    item.className = "dvl-" + cls;
    if (text !== undefined) item.textContent = text;
    return item;
  };
  const paths = {
    folder: "M2 6q0-2 2-2h5l3 3h8q2 0 2 2v9q0 2-2 2H4q-2 0-2-2Z",
    card: "M3 6h18v14H3zM6 3h12M7 11h6m-6 4h9",
    next: "m9 5 7 7-7 7",
  };
  const icons = new Map();
  function icon(key) {
    if (icons.has(key)) return icons.get(key).cloneNode(true);
    const holder = el("span", "icon");
    holder.innerHTML = '<svg aria-hidden="true" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" fill="none"><path d="' + paths[key] + '"/></svg>';
    icons.set(key, holder);
    return holder;
  }

  // Keep Anki's table, links, actual string IDs, jQuery drag targets and menus.
  const table = document.querySelector("tr.deck .decktd")?.closest("table");
  if (!table || !table.querySelector("th.count")) return;
  const rows = Array.from(table.querySelectorAll("tr.deck"));
  const main = el("main", "main");
  const heading = el("header", "heading");
  heading.append(el("h1", "title", ["Decks","Decks","Collection","Your library"][style]));
  table.before(main);
  const columns = el("div", "columns");
  main.append(heading, columns);
  columns.append(table);
  table.classList.add("dvl-tree");
  table.querySelector("th.count").parentNode.classList.add("dvl-header");
  const totals=main.deckformTotals=[0,0,0];
  // Chromium can skip rendering offscreen chunks while preserving the native
  // row nodes, full text search, keyboard order and jQuery drop targets.
  if (!grid && rows.length>60 && table.tBodies.length===1 &&
      table.tBodies[0].lastElementChild===rows.at(-1) &&
      rows.every((r,i)=>!i||r.previousElementSibling===rows[i-1])) {
    for(let start=0;start<rows.length;start+=20){
      const batch=document.createElement("tbody");
      const chunk=rows.slice(start,start+20);
      if (start>=40) batch.className="dvl-chunk";
      batch.style.containIntrinsicBlockSize="auto "+(chunk.length*46)+"px";
      batch.append(...chunk);
      table.append(batch);
    }
  }
  const panel = el("aside", "panel");
  if (studio) columns.append(panel);
  const colors = ["var(--new)", "var(--learn)", "var(--due)"];
  const labels = Array.from(table.querySelectorAll("th.count"), th => th.textContent.trim());
  let active;
  function select(deck) {
    active?.classList.remove("dvl-selected");
    active = deck.row;
    active.classList.add("dvl-selected");
    const {counts, title, row, link} = deck;
    const total = counts.reduce((a,b) => a+b, 0);
    const ring = el("div", "ring");
    const first = counts[0] / (total || 1) * 100;
    const second = (counts[0]+counts[1]) / (total || 1) * 100;
    if (total) ring.style.background = 'conic-gradient(var(--new) '+first+'%, var(--learn) 0 '+second+'%, var(--due) 0)';
    const center = el("div","center");
    center.append(el("strong","total",total.toLocaleString()), el("span","caption",total===1?"card":"cards"));
    ring.append(center);
    const details = el("div", "details");
    counts.forEach((n,i) => {
      const value = el("b","value",n.toLocaleString());
      value.style.color = colors[i];
      details.append(el("span","label",labels[i]),value);
    });
    const open = el("button","open","Overview");
    open.onclick = () => pycmd("open:"+row.id);
    const study = el("button","study","Study Now");
    study.onclick = () => { study.disabled = true; pycmd("dvl:study:"+row.id); };
    const titleNode = el("h2","name",title);
    titleNode.title = link.title;
    panel.replaceChildren(titleNode,ring,details);
    if (total) panel.append(study);
    else open.classList.add("dvl-study");
    panel.append(open);
  }

  const parents = [];
  const decks = [];
  // Match the most specific branch first. Never open a card or query a server.
  const subjects = [
    [7,/\b(cardio\w*|heart|ecg|ekg|arrhythmias?|vascular|hypertension|cvs|cv)\b/],
    [8,/\b(neur\w*|brain|cns|spinal|nervous)\b/],
    [9,/\b(pulm\w*|respir\w*|lungs?|asthma|copd)\b/],
    [10,/\b(pharm\w*|drugs?|antibiotics?|medications?|therapeutics)\b/],
    [17,/\b(psych\w*|mental|cognitive|behavioral|behavioural)\b/],
    [16,/\b(bio\w*|dna|rna|gen\w*tics|genome|microbio\w*|evolution|immun\w*|cells?|histology|molecular)\b/],
    [11,/\b(chem\w*|organic|inorganic|ochem|molecules?|elements?)\b/],
    [6,/\b(med\w*|usmle|anki?king|mcat|step [123]|nbme|uworld|nclex|path\w*|physiol\w*|anatom\w*|nurs\w*|surg\w*|clinical|disease\w*|health|pedi\w*|paedi\w*|gi|gastro\w*|renal|nephro\w*|heme|hemato\w*|endocr\w*|ortho\w*|obgyn|dermat\w*|msk|dental|dentistry|infectious|oncology|rheum\w*|radiology)\b/],
    [3,/\b(music\w*|piano|guitar|chords?|jazz|violin|harmony|melody|solfege)\b/],
    [0,/\b(architect\w*|buildings?|urban|cities|italian|italiano|rome)\b/],
    [5,/\b(histor\w*|ancient|civilizations?|classics|latin|greek|archaeology|renaissance|medieval|antiquity)\b/],
    [4,/\b(arts?|painting|artists?|colors?|design|photography|drawing|sculpture)\b/],
    [15,/\b(geograph\w*|geolog\w*|climate|environment|ecology|mountains?|earth|travel|nature|outdoors)\b/],
    [2,/\b(plants?|flowers?|botany|botanical|gardening|horticulture)\b/],
    [13,/\b(coding|code|program\w*|computer\w*|software|cs|python|javascript|java|html|css|linux|sql|algorithms?|data structures|engineering|developer|machine learning)\b/],
    [12,/\b(math\w*|algebra|geometry|calculus|statistics|stats|econom\w*|financ\w*|accounting|probability|trigonometry|numbers?)\b/],
    [18,/\b(sciences?|physics|astronom\w*|space|planets?|mechanics|electricity|quantum|astrophysics)\b/],
    [19,/\b(law|legal|ethics|politics|justice|government|political|civics|contracts?|courts?|constitution\w*)\b/],
    [14,/\b(literature|writing|essays?|books?|poetry|reading|philosophy|novels?|authors?|stories|quotes?|fiction|poems?)\b/],
    [1,/\b(languages?|vocab\w*|grammar|linguistics|english|french|francais|german|deutsch|arabic|spanish|espanol|portuguese|turkish|chinese|cantonese|mandarin|hsk|japanese|jlpt|kanji|hiragana|russian|dutch|korean|hindi|swedish|translation|verbs?|words?|countries|capitals)\b|[\u0600-\u06ff\u3040-\u30ff\u4e00-\u9fff\uac00-\ud7af]/],
  ];
  function artwork(path, id) {
    for (let n=path.length-1;n>=0;n--) {
      const title=path[n].normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase().replace(/_/g," ");
      const match=subjects.find(([,re])=>re.test(title));
      if(match) return match[0];
    }
    // Neutral jacket for opaque names. Stable across folds, sorts and renames.
    let code=0;
    for(const digit of id) code=(code*31+Number(digit))%6;
    return [0,1,2,4,12,15][code];
  }
  for (const row of rows) {
    const cell = row.querySelector("td.decktd");
    const link = cell?.querySelector("a.deck");
    const fold = cell?.querySelector(".collapse");
    if (!link || !fold || !/^\d+$/.test(row.id)) continue;
    const counts = [1,2,3].map(i=>parseInt(row.cells[i]?.textContent,10)||0);
    const title = link.textContent.trim();
    // Anki indents a child by six nonbreaking spaces per level.
    let spaces = 0;
    for (const node of Array.from(cell.childNodes)) {
      if (node === link) break;
      if (node.nodeType === Node.TEXT_NODE && !node.textContent.trim()) {
        spaces += node.textContent.split("\u00a0").length - 1;
        node.remove();
      }
    }
    const level = Math.floor(spaces/6);
    if (level) row.style.setProperty("--depth",Math.min(level,7));
    else for(let i=0;i<3;i++) totals[i]+=counts[i];
    parents.length = level;
    const path = parents.join(" › ");
    parents.push(title);
    link.title = parents.join(" › ");
    const group = fold.matches("a");
    if (group) {
      const expanded = fold.textContent.trim() !== "+";
      row.classList.add("dvl-folder");
      fold.title = (expanded ? "Collapse " : "Expand ") + title;
      fold.setAttribute("aria-label", fold.title);
      fold.setAttribute("aria-expanded",expanded);
      fold.replaceChildren(icon("next"));
    }
    const gear = row.querySelector(".opts a");
    if (gear) {
      gear.title = "Options for " + title;
      gear.setAttribute("aria-label",gear.title);
      gear.setAttribute("role","button");
      gear.tabIndex = 0;
      gear.addEventListener("keydown", e => {
        if (e.key === "Enter" || e.key === " ") { e.preventDefault(); gear.click(); }
      });
    }
    if (grid || (style === 2 && !group)) {
      const cover = el("span","cover");
      const img = el("img","art");
      img.alt = "";
      img.loading = "lazy";
      img.draggable = false;
      img.src = "@ART@/" + artwork(parents,row.id) + ".svg";
      cover.append(img);
      link.prepend(cover);
      if (grid) {
        if (path) cover.after(el("small","path",path));
        const total = counts.reduce((a,b)=>a+b,0);
        const info = el("span","info",total ? total.toLocaleString()+(total===1?" card":" cards")+" to study" : "0 due");
        info.title = labels.map((label,i)=>label+" "+counts[i]).join(" · ");
        link.append(info);
      }
    } else link.prepend(icon(group ? "folder" : "card"));
    if (studio) {
      const deck = {row,link,title,counts};
      decks.push(deck);
      link.addEventListener("click", e => {
        if (e.shiftKey) return;
        e.preventDefault();
        e.stopImmediatePropagation();
        select(deck);
      },true);
    }
  }
  if (studio && decks.length) select(decks.find(d=>d.row.classList.contains("current")) || decks[0]);
})();
