'use strict';
/* No external libraries, analytics or AI calls. User text is always escaped. */
const $ = (s, root = document) => root.querySelector(s);
const $$ = (s, root = document) => [...root.querySelectorAll(s)];
const esc = value => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const paths = {
  home:'M3 10 12 3l9 7v10a1 1 0 0 1-1 1h-5v-7H9v7H4a1 1 0 0 1-1-1Z',
  people:'M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2M16 3a4 4 0 0 1 0 8M22 21v-2a4 4 0 0 0-3-3.87M13 7a4 4 0 1 1-8 0 4 4 0 0 1 8 0Z',
  layers:'m12 3 10 5-10 5L2 8Zm-10 9 10 5 10-5M2 16l10 5 10-5',
  spark:'m12 3 2.5 6.5L21 12l-6.5 2.5L12 21l-2.5-6.5L3 12l6.5-2.5ZM20 2v4M18 4h4',
  flag:'M4 22V3m0 1c6-5 10 5 16 0v11c-6 5-10-5-16 0',
  globe:'M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0ZM3 12h18M12 3a18 18 0 0 1 0 18 18 18 0 0 1 0-18Z',
  branch:'M6 3v12a4 4 0 0 0 4 4h7M6 8h9a3 3 0 0 0 3-3M8 3a2 2 0 1 1-4 0 2 2 0 0 1 4 0Zm12 0a2 2 0 1 1-4 0 2 2 0 0 1 4 0Zm0 16a2 2 0 1 1-4 0 2 2 0 0 1 4 0Z',
  swords:'m14 4 6-2-2 6-7 7-4-4Zm-5 9-6 6m0-4 6 6M4 4l3 1 14 14M3 3l2 6m10 10 6-6',
  paw:'M16.5 8c.8-1.6 2.3-2.5 3.4-1.9s1.3 2.3.5 3.9-2.3 2.5-3.4 1.9-1.3-2.3-.5-3.9Zm-13 2c-.8-1.6-.6-3.3.5-3.9S6.6 6.4 7.4 8s.6 3.3-.5 3.9-2.6-.3-3.4-1.9ZM9 5c0-1.7.8-3 1.8-3s1.8 1.3 1.8 3-.8 3-1.8 3S9 6.7 9 5Zm5 0c0-1.7.8-3 1.8-3s1.8 1.3 1.8 3-.8 3-1.8 3S14 6.7 14 5ZM7 15c2-1 2-4 5-4s3 3 5 4c4 3 1 7-2 5-2-1-4-1-6 0-3 2-6-2-2-5Z',
  search:'m21 21-5-5M18 10a8 8 0 1 1-16 0 8 8 0 0 1 16 0Z',
  chevron:'m9 5 7 7-7 7', arrow:'M4 12h16m-6-6 6 6-6 6', plus:'M12 5v14M5 12h14',
  book:'M12 5v16M12 5C9 2 4 3 2 4v16c3-2 7-2 10 1 3-3 7-3 10-1V4c-3-2-7-2-10 1Z',
  check:'m5 12 4 4L19 6', shield:'M12 3 3 7v5c0 6 9 10 9 10s9-4 9-10V7Zm-5 9 3 3 6-6',
  lock:'M6 10V7a6 6 0 0 1 12 0v3M4 10h16v12H4Zm8 5v3',
  save:'M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h12l4 4v12a2 2 0 0 1-2 2ZM7 3v6h10V3M7 21v-8h10v8',
  edit:'m16 3 5 5-12 12-6 1 1-6ZM14 5l5 5',
  clock:'M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0ZM12 7v5l3 2',
  settings:'M9 3h6l1 3 3 1 2 5-2 5-3 1-1 3H9l-1-3-3-1-2-5 2-5 3-1ZM15 12a3 3 0 1 1-6 0 3 3 0 0 1 6 0Z',
  download:'M12 3v12m-5-5 5 5 5-5M4 15v6h16v-6', upload:'M12 16V4m-5 5 5-5 5 5M4 16v5h16v-5',
  close:'m6 6 12 12M6 18 18 6', menu:'M3 6h18M3 12h18M3 18h18',
  info:'M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0ZM12 11v6M12 7v.01',
  refresh:'M20 7V3l-3 3a8 8 0 1 0 3 11M20 3h-5',
  archive:'M3 3h18v5H3Zm2 5v13h14V8M9 12h6',
  link:'m10 13 4-4M8 16l-2 2a4 4 0 0 1-6-6l4-4a4 4 0 0 1 6 0M14 8l2-2a4 4 0 0 1 6 6l-4 4a4 4 0 0 1-6 0',
  eye:'M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12Zm13 0a3 3 0 1 1-6 0 3 3 0 0 1 6 0Z',
};
const icon = name => `<svg class="icon" viewBox="0 0 24 24" aria-hidden="true"><path d="${paths[name] || paths.book}"/></svg>`;
const statusNames = {established:'Story mein established',future:'Author-locked future',approved_plan:'Tumhara approved plan',approved:'Tumhara approved plan',proposal:'Suggestion · not approved',requested:'Requested · details open',undefined:'Abhi undefined',unresolved:'Unresolved reference',draft:'Saved draft · not approved',archived:'Archived'};
const badge = (status, label) => `<span class="badge ${esc(status)}">${status === 'approved' || status === 'approved_plan' ? icon('check') : ''}${esc(label || statusNames[status] || status)}</span>`;
const emptyState = () => ({schema_version:1,revision:0,decisions:{},custom_entities:[],archived:[],history:[]});
let catalog, state = emptyState(), credentials = null, authenticated = false;
let currentTab = 'overview', sectionFilter = '', listQuery = '', categoryFilter = '', statusFilter = '', showArchived = false;
let activeEntity = null, modalContext = null, busy = false, backupCache = null, importFile = null, importSelection = 0;
let navReturnFocus = null;
const buffers = new Map();
const sourceMap = new Map();
const app = $('#app');
const modal = $('#modal');
let bootstrapKey = null;
if (location.hash.startsWith('#author=')) {
  bootstrapKey = new URLSearchParams(location.hash.slice(1)).get('author');
  history.replaceState(null, '', location.pathname + location.search);
}
try { credentials = JSON.parse(sessionStorage.getItem('ananta-author-session') || 'null'); } catch (_) { /* Storage may be unavailable in some private iframes. */ }

class APIError extends Error { constructor(message, status) { super(message); this.status = status; } }
async function api(url, {method='GET', body, raw=false} = {}) {
  const headers = {};
  // Do not depend on Authorization surviving the Arena preview gateway.
  if (credentials) headers['X-Ananta-Session'] = credentials.token;
  if (method !== 'GET') {
    headers['Content-Type'] = 'application/json';
    if (credentials) headers['X-Ananta-CSRF'] = credentials.csrf;
  }
  let response;
  try { response = await fetch(url, {method, headers, body:body === undefined ? undefined : JSON.stringify(body), cache:'no-store'}); }
  catch (_) { throw new APIError('Local server se connection nahi hua. Unsaved text yahin hai; server restart karke refresh saved data karo.', 0); }
  if (!response.ok) {
    let message = `Request failed (${response.status}).`;
    try { message = (await response.json()).error || message; } catch (_) {}
    if (response.status === 401 && !url.endsWith('/unlock')) {
      authenticated = false; credentials = null;
      try { sessionStorage.removeItem('ananta-author-session'); } catch (_) {}
    }
    throw new APIError(message, response.status);
  }
  return raw ? response : response.json();
}
function rememberSession(data) {
  credentials = data; authenticated = true;
  try { sessionStorage.setItem('ananta-author-session', JSON.stringify(data)); } catch (_) { toast('Author mode unlocked for this tab. This browser blocked session storage; keep the tab open.'); }
}
function toast(message, error=false) {
  const node = document.createElement('div'); node.className = `toast${error ? ' error' : ''}`;
  const close = document.createElement('button'); close.textContent = '×'; close.setAttribute('aria-label','Dismiss notification'); close.onclick = () => node.remove();
  node.append(close, document.createTextNode(message)); $('#toast-region').append(node);
  setTimeout(() => node.remove(), error ? 14000 : 6000);
}
function allEntities() { return [...catalog.entities, ...state.custom_entities]; }
function entityById(id) { return allEntities().find(e => e.id === id); }
function kindInfo(kind) { return catalog.kinds.find(k => k.id === kind); }
function route() {
  const parts = location.pathname.split('/').filter(Boolean);
  return {kind:parts[0] || 'overview', id:parts[1] || null};
}
function urlFor(e) { return `/${e.kind}/${e.id}`; }
function initials(e) {
  if (e.kind !== 'characters') return '';
  return e.name.split(/\s|\//).filter(w => /^[a-z]/i.test(w) && !['of','the','role','reference','unnamed','unresolved','office','counterpart'].includes(w.toLowerCase())).slice(0,2).map(w=>w[0]).join('').toUpperCase() || 'A';
}
function keyFor(e, f) { return f.mirror_of || `${e.id}::${f.id}`; }
function originalField(e, f) {
  if (!f.mirror_of) return {entity:e,field:f};
  const [eid,fid] = f.mirror_of.split('::');
  const entity = entityById(eid); return {entity,field:entity.fields.find(v=>v.id===fid)};
}
function recordFor(e, f) { return state.decisions[keyFor(e,f)]; }
function approvedValue(e, f) {
  const {field} = originalField(e,f), rec = recordFor(e,f);
  return rec?.approved ?? (field.baseline?.status === 'approved_plan' ? field.baseline.value : null);
}
function editorValue(e, f) {
  const key = keyFor(e,f), rec = recordFor(e,f);
  if (buffers.has(key)) return buffers.get(key).value;
  return rec?.status === 'draft' ? rec.draft : approvedValue(e,f) ?? '';
}
function editorMode(e, f) { return buffers.get(keyFor(e,f))?.mode || recordFor(e,f)?.input_mode || 'custom'; }
function fieldState(e, f) { return recordFor(e,f)?.status || (approvedValue(e,f) !== null ? 'approved' : 'undefined'); }
function entityProgress(e) {
  const fields = e.fields.filter(f=>!f.mirror_of);
  return {approved:fields.filter(f=>approvedValue(e,f)!==null).length,drafts:fields.filter(f=>recordFor(e,f)?.status==='draft').length,total:fields.length};
}
function totals() {
  const fields = allEntities().flatMap(e=>e.fields.filter(f=>!f.mirror_of).map(f=>({e,f})));
  return {approved:fields.filter(({e,f})=>approvedValue(e,f)!==null).length,drafts:fields.filter(({e,f})=>recordFor(e,f)?.status==='draft').length};
}
function searchable(e) {
  return `${e.name} ${e.summary} ${e.category} ${e.tags.join(' ')} ${e.facts.map(f=>`${f.label} ${f.value}`).join(' ')} ${e.fields.map(f=>{const rec=recordFor(e,f);return `${f.label} ${f.baseline?.value||''} ${rec?.draft||''} ${rec?.approved||''}`;}).join(' ')}`.toLowerCase();
}
function sourceButtons(ids) {
  return [...new Set(ids || [])].map(id=>{const s=sourceMap.get(id);return s?`<button class="source-button" data-action="source" data-source="${esc(id)}">${icon('book')}${esc(s.label)}</button>`:'';}).join(' ');
}
function go(path, {keepScroll=false, reset=true} = {}) {
  if (location.pathname + location.search !== path) history.pushState(null,'',path);
  if (reset) { currentTab = new URLSearchParams(location.search).get('tab') || 'overview'; sectionFilter=''; listQuery='';categoryFilter='';statusFilter='';showArchived=false; }
  render(keepScroll);
  $('#main')?.focus({preventScroll:true});
}
function card(e) {
  const p=entityProgress(e), archived=state.archived.includes(e.id);
  return `<a class="entity-card tone-${esc(e.tone)}" href="${urlFor(e)}" data-nav="${urlFor(e)}">
    <div class="card-art">${badge(archived?'archived':e.status,e.status==='unresolved'?'Unresolved / role slot':undefined)}${e.kind==='characters'?`<span class="card-initials" aria-hidden="true">${esc(initials(e))}</span>`:icon(kindInfo(e.kind)?.icon)}</div>
    <div class="card-body"><div class="card-category">${esc(e.category)}</div><h3>${esc(e.name)}</h3><p>${esc(e.summary)}</p>
      <div class="card-footer"><span>${p.approved ? `${p.approved} approved` : 'Open for your ideas'}${p.drafts ? ` · ${p.drafts} draft` : ''}</span>${icon('arrow')}</div></div></a>`;
}
function linkedCard(e) {
  return `<a class="linked-card tone-${esc(e.tone)}" href="${urlFor(e)}" data-nav="${urlFor(e)}"><div class="linked-avatar">${e.kind==='characters'?esc(initials(e)):icon(kindInfo(e.kind)?.icon)}</div><div><h3>${esc(e.name)}</h3><p>${esc(kindInfo(e.kind)?.singular)} · ${esc(statusNames[e.status]||e.status)}</p></div>${icon('chevron')}</a>`;
}
function shell(content) {
  const r=route(), current=catalog.kinds.find(k=>k.id===r.kind);
  const label=current?.label || ({overview:'Overview',journal:'Decision journal',settings:'Local workspace',search:'Search'}[r.kind] || 'Your studio');
  const counts=Object.fromEntries(catalog.kind_ids.map(k=>[k,allEntities().filter(e=>e.kind===k && !state.archived.includes(e.id)).length]));
  return `<div class="layout"><div class="mobile-overlay" data-action="close-nav"></div><aside id="studio-nav" class="sidebar" aria-label="Studio navigation"><button class="mobile-nav-close icon-button" data-action="close-nav" aria-label="Close navigation">${icon('close')}</button>
    <a class="brand" href="/" data-nav="/"><div class="brand-mark">A</div><div><div class="brand-name">ANANTA</div><div class="brand-caption">STORY STUDIO</div></div></a>
    <div class="project-chip">${icon('book')}<div><strong>The Gods Remember.</strong><small>Your private worldbuilding space</small></div></div>
    <div class="nav-label">YOUR UNIVERSE</div><nav class="navigation"><a class="nav-item ${r.kind==='overview'?'active':''}" href="/" data-nav="/">${icon('home')}Overview</a>
    ${catalog.kinds.map(k=>`<a class="nav-item ${r.kind===k.id?'active':''}" href="/${k.id}" data-nav="/${k.id}">${icon(k.icon)}${esc(k.label)}<span class="nav-count">${counts[k.id]}</span></a>`).join('')}</nav>
    <div class="side-bottom"><div class="nav-label">WORKSPACE</div><a class="nav-item ${r.kind==='journal'?'active':''}" href="/journal" data-nav="/journal">${icon('clock')}Decision journal</a><a class="nav-item ${r.kind==='settings'?'active':''}" href="/settings" data-nav="/settings">${icon('settings')}Backups & settings</a>
    <div class="local-card"><strong><span class="dot"></span>LOCAL-FIRST WORKSPACE</strong><p>Saved to files. No cloud dependency.<br>Your story stays yours.</p></div><div class="sidebar-footer"><div class="side-avatar">YOU</div><span>Author workspace · v1.0</span></div></div></aside>
    <header class="topbar"><button class="mobile-menu" data-action="menu" aria-label="Open navigation" aria-controls="studio-nav" aria-expanded="false">${icon('menu')}</button><div class="breadcrumb"><span class="desktop-only">Workspace</span><span class="desktop-only">/</span><span>${esc(label)}</span></div>
    <div class="top-tools"><form class="global-search" id="global-search" role="search">${icon('search')}<input id="global-query" aria-label="Search all entries" placeholder="Search your universe…" autocomplete="off" maxlength="150"><span class="keycap">/</span></form><div class="top-divider"></div>${authenticated?`<button class="icon-button" data-action="refresh" aria-label="Refresh saved data; revision ${state.revision}" title="Refresh saved data · revision ${state.revision}">${icon('refresh')}</button>`:''}<button class="author-chip ${authenticated?'':'readonly'}" aria-label="${authenticated?'Author session details':'Unlock author mode'}" data-action="${authenticated?'session-info':'unlock'}">${icon(authenticated?'shield':'lock')}<span class="author-word">${authenticated?'Author mode':'Unlock author'}</span>${authenticated?'ON':''}</button></div></header>
    <main id="main" class="content" tabindex="-1">${content}<div class="footer-note">${icon('shield')}Author planning only · Manuscripts untouched · Reference through Chapter 140</div></main></div>`;
}
function header(eyebrow,title,description,actions='') {
  return `<div class="page-head"><div><div class="eyebrow">${esc(eyebrow)}</div><h1>${esc(title)}</h1><p>${esc(description)}</p></div>${actions?`<div class="page-actions">${actions}</div>`:''}</div>`;
}
function dashboard() {
  const t=totals(), entries=allEntities(), chars=entries.filter(e=>e.kind==='characters'&&!state.archived.includes(e.id));
  const featured=['rudra-vashisht','aadhya-sharma','veer-dikshit','ira-mishra'].map(entityById).filter(e=>e&&!state.archived.includes(e.id));
  const stats=[['people',chars.length,'Profiles & role slots','THE ENSEMBLE'],['layers',entries.filter(e=>e.kind==='themes').length,'Narrative themes','THE MEANING'],['spark',entries.filter(e=>e.kind==='artifacts').length,'Artifacts & concepts','THE POSSIBILITIES'],['check',t.approved,'Your approved decisions','YOUR AUTHORITY']];
  return header('A WORLD WORTH BUILDING','Your story. Your decisions.','A little less scattered. A little more ANANTA. Everything important, in one thoughtful workspace.',`<button class="btn" data-action="export" data-format="json" aria-label="Download workspace JSON backup">${icon('download')}<span>Back up workspace</span></button>`)+
    `<div class="stats">${stats.map(([i,v,l,f])=>`<div class="stat"><div class="stat-icon">${icon(i)}</div><div><div class="stat-value">${v}</div><div class="stat-label">${l}</div></div><span class="stat-foot">${f}</span></div>`).join('')}</div>
    <div class="dashboard-main"><section class="focus-card"><div class="focus-copy"><div class="eyebrow">START WHERE THE STORY BEGINS</div><h2>Power is only<br>part of his story.</h2><p>Rudra's goal, fears and flaw are already here. Shape the person behind Unbound—on your terms.</p><a class="btn" href="/characters/rudra-vashisht" data-nav="/characters/rudra-vashisht">Open Rudra's page ${icon('arrow')}</a></div><div class="focus-art" aria-hidden="true"><div class="sigil">${icon('spark')}</div></div></section>
    <section class="review-card"><div><div class="eyebrow">NOT EVERYTHING IS SET IN STONE</div><h3>Ideas aren't decisions.</h3><p>Canon, future plans, suggestions and your choices are labelled separately. Nothing is approved just because it's recommended.</p></div><div><div class="mini-progress"><i class="filled"></i><i class="filled"></i><i></i><i></i><i></i><i></i><i></i></div><div class="review-foot"><span>${t.approved} approved · ${t.drafts} saved drafts</span><a href="/journal" data-nav="/journal">View journal →</a></div></div></section></div>
    <div class="section-heading"><h2>Meet your main cast</h2><a href="/characters" data-nav="/characters">Explore all profiles ${icon('arrow')}</a></div><div class="entity-grid">${featured.map(card).join('')}</div>
    <div class="bottom-panels"><section class="panel"><div class="panel-title">${icon('edit')}<h3>A simpler way to build</h3></div><div class="guide-steps"><div class="guide-step"><span class="step-num">1</span><div><strong>Open a page. Get the whole picture.</strong><p>Details, relationships, forms and sources—together.</p></div></div><div class="guide-step"><span class="step-num">2</span><div><strong>Select a suggestion. Or write your own.</strong><p>Apni language mein likho. No questionnaire to decode.</p></div></div><div class="guide-step"><span class="step-num">3</span><div><strong>Save a draft. Finalise when you're ready.</strong><p>Only your explicit decision becomes an approved plan.</p></div></div></div></section>
    <section class="panel"><div class="panel-title">${icon('layers')}<h3>The questions underneath</h3></div><div class="insight"><p>“Does having the strength to act mean every decision should be yours?”</p><small>POWER VS RESPONSIBILITY · NARRATIVE THEME</small></div><a class="btn ghost sm" href="/themes/power-responsibility" data-nav="/themes/power-responsibility">Explore this theme ${icon('arrow')}</a></section></div>`;
}
function listPage(kind) {
  const k=kindInfo(kind), entities=allEntities().filter(e=>e.kind===kind), categories=[...new Set(entities.map(e=>e.category))].sort();
  return header('THE WORLD BUILDING ATLAS',k.label,k.headline,`<button class="btn primary" data-action="add-entry" data-kind="${kind}" aria-label="Add ${esc(k.singular.toLowerCase())}">${icon('plus')}<span>Add ${esc(k.singular.toLowerCase())}</span></button>`)+
    `<div class="filters"><label class="filter-search">${icon('search')}<input id="list-query" placeholder="Find within ${esc(k.label.toLowerCase())}…" aria-label="Filter entries" value="${esc(listQuery)}"></label>
      <select id="category-filter" aria-label="Filter category"><option value="">All categories</option>${categories.map(c=>`<option ${categoryFilter===c?'selected':''} value="${esc(c)}">${esc(c)}</option>`).join('')}</select>
      <select id="status-filter" aria-label="Filter status"><option value="">All reference states</option>${['established','future','proposal','requested','unresolved'].map(s=>`<option value="${s}" ${statusFilter===s?'selected':''}>${esc(statusNames[s])}</option>`).join('')}</select>
      <label class="muted"><input type="checkbox" id="show-archived" ${showArchived?'checked':''}> <small>Archived</small></label><span id="result-count" class="result-count"></span></div>
    ${kind==='characters'?'<div class="callout spaced">'+icon('info')+'Profiles include people, future counterparts and explicitly unresolved office/mention slots. A slot is not a newly confirmed character.</div><br>':''}
    <div id="entity-list" class="entity-grid grid-list"></div>`;
}
function updateList() {
  const container=$('#entity-list');if(!container)return;
  const k=route().kind;
  let entities=allEntities().filter(e=>e.kind===k && (showArchived?state.archived.includes(e.id):!state.archived.includes(e.id)));
  if(categoryFilter)entities=entities.filter(e=>e.category===categoryFilter);
  if(statusFilter)entities=entities.filter(e=>e.status===statusFilter);
  const q=listQuery.toLowerCase().trim();
  if(q)entities=entities.filter(e=>searchable(e).includes(q));
  container.innerHTML=entities.length?entities.map(card).join(''):`<div class="empty">${icon('search')}<h3>No matching entries</h3><p>Try another search or category. You can also add your own idea.</p></div>`;
  $('#result-count').textContent=`${entities.length} ${entities.length===1?'entry':'entries'}`;
}
function entityPage(e) {
  if(currentTab==='decisions'&&!sectionFilter){
    const requested=e.fields.find(f=>f.id===new URLSearchParams(location.search).get('field'));
    sectionFilter=requested?.section||e.fields[0]?.section||'all';
  }
  const p=entityProgress(e), archived=state.archived.includes(e.id), savedDrafts=e.fields.filter(f=>!f.mirror_of&&recordFor(e,f)?.status==='draft').length;
  const tabs=[['overview','Overview'],['decisions','Your decisions'],...(e.forms.length?[['forms','Powers & forms']]:[]),['links','Connections'],['sources','Sources'],['history','History']];
  return `<section class="entity-hero tone-${esc(e.tone)}"><div class="hero-avatar" aria-hidden="true">${e.kind==='characters'?esc(initials(e)):icon(kindInfo(e.kind)?.icon)}</div><div class="hero-text"><div class="subtitle">${esc(e.subtitle||kindInfo(e.kind).singular)}</div><h1>${esc(e.name)}</h1><div class="badges">${badge(e.status)}${e.time_state==='historical'?badge('undefined','Historical'):e.time_state==='inactive'?badge('undefined','Currently inactive'):''}${archived?badge('archived'):''}${e.custom?badge('draft','Your new entry'):''}</div><p class="summary"><span class="summary-label">PROFILE LENS · NOT NEW CANON</span>${esc(e.summary)}</p></div>
      <div class="hero-actions"><button class="btn sm" data-action="entity-export" data-entity="${e.id}" aria-label="Export ${esc(e.name)}">${icon('download')}<span>Export page</span></button>${e.custom?`<button class="btn sm" data-action="edit-entry" data-entity="${e.id}">${icon('edit')}<span>Edit entry</span></button>`:''}<button class="icon-button" data-action="archive-prompt" data-entity="${e.id}" aria-label="${archived?'Restore':'Archive'} entry" title="${archived?'Restore':'Archive'} entry">${icon(archived?'refresh':'archive')}</button></div></section>
    ${archived?`<div class="callout archive-note">${icon('archive')}This entry is archived, not deleted. Its sources and history are retained. <button class="btn sm" data-action="archive-prompt" data-entity="${e.id}">Restore entry</button></div>`:''}
    <nav class="tabs" aria-label="Page sections">${tabs.map(([id,label])=>`<button class="tab ${currentTab===id?'active':''}" data-action="tab" data-tab="${id}" aria-current="${currentTab===id?'page':'false'}">${label}${id==='decisions'?`<span class="tab-count">${p.approved}/${p.total}</span>`:''}</button>`).join('')}</nav>
    ${currentTab==='decisions'?decisionsView(e,savedDrafts):currentTab==='forms'?formsView(e):currentTab==='links'?linksView(e):currentTab==='sources'?sourcesView(e):currentTab==='history'?historyView(e):overviewView(e)}`;
}
function overviewView(e) {
  const p=entityProgress(e), recent=e.fields.filter(f=>!f.mirror_of&&approvedValue(e,f)!==null).slice(0,5);
  return `<div class="overview-columns"><section class="panel facts-panel"><h2>The whole picture</h2><p class="muted">Reference information. Your proposed changes live separately.</p>
    ${e.facts.length?e.facts.map(f=>`<div class="fact-row"><div class="fact-label">${esc(f.label)}${badge(f.status)}</div><div class="fact-value">${esc(f.value)}</div>${sourceButtons(f.sources)}</div>`).join(''):`<div class="callout">${icon('edit')}Your original draft entry has no established-story facts. Start with your design; it will stay labelled as a proposal.</div>`}
    ${e.fields.some(f=>f.recommendation)?`<details class="profile-direction"><summary>Possible direction · suggestions, not decisions</summary>${e.fields.filter(f=>f.recommendation).slice(0,3).map(f=>`<div class="fact-row"><strong>${esc(f.label)}</strong><p>${esc(f.recommendation.value)}</p></div>`).join('')}</details>`:''}
    <div class="spaced"><button class="btn primary" data-action="tab" data-tab="decisions">${icon('edit')}Shape your decisions</button></div></section>
    <aside class="overview-side"><section class="mini-card"><div class="eyebrow">THE AUTHOR'S DESK</div><h3 class="spaced">Your decisions, separately.</h3><div class="mini-row"><span>Author-approved plans</span><strong>${p.approved}</strong></div><div class="mini-row"><span>Saved drafts</span><strong>${p.drafts}</strong></div><div class="mini-row"><span>Fields still open</span><strong>${p.total-p.approved}</strong></div><p class="spaced">Choose a recommendation or write something entirely your own. Nothing changes the manuscript.</p><button class="btn wide" data-action="tab" data-tab="decisions">Open decision cards ${icon('arrow')}</button></section>
    <section class="mini-card"><h3>${recent.length?'Already chosen by you':'A little room for possibility'}</h3>${recent.length?recent.map(f=>`<div class="fact-row"><div class="eyebrow">${esc(f.label)}</div><p>${esc(approvedValue(e,f))}</p></div>`).join(''):`<p>No author decisions have been finalised for this entry yet. Missing details are not invented to make a page look complete.</p>`}</section>
    <div class="callout green">${icon('shield')}Sources, suggestions and your approvals stay separate. Your story remains yours.</div></aside></div>`;
}
function decisionCard(e,f) {
  const key=keyFor(e,f), value=editorValue(e,f), approved=approvedValue(e,f), saved=recordFor(e,f), dirty=buffers.has(key), status=fieldState(e,f);
  if(f.mirror_of){const [eid]=f.mirror_of.split('::');return `<section class="decision-card"><div class="decision-head"><h3>${esc(f.label)}</h3>${badge(status)}</div><div class="decision-body"><div class="reference-line">${esc(approved??f.baseline?.value??'Still open')}</div><p class="decision-help">Shared reference—edit the original decision to avoid conflicting copies.</p><a class="btn sm" href="/characters/${eid}?tab=decisions" data-nav="/characters/${eid}?tab=decisions">Open original decision ${icon('arrow')}</a></div></section>`;}
  return `<section class="decision-card ${dirty?'dirty-card':''}" id="field-${f.id}" data-field="${f.id}"><div class="decision-head"><div><div class="eyebrow">${esc(f.section)}</div><h3>${esc(f.label)}</h3></div><div class="badges">${badge(status)}<span class="badge proposal dirty-pill">Unsaved text</span></div></div><div class="decision-body">
    ${f.baseline?.value?`<div class="reference-line"><span class="eyebrow">${f.baseline.status==='approved_plan'?'YOUR EARLIER APPROVED PLAN':`READ-ONLY · ${statusNames[f.baseline.status]||f.baseline.status}`}</span>${esc(f.baseline.value)}</div>`:''}
    ${approved!==null && (saved||f.baseline?.status!=='approved_plan')?`<div class="approved-line">✓ Last approved plan: ${esc(approved)}</div>`:''}
    ${f.help?`<p class="decision-help">${esc(f.help)}</p>`:''}
    ${f.recommendation?`<div class="recommendation ${value===f.recommendation.value?'selected':''}">${icon('spark')}<div><div class="eyebrow">MY RECOMMENDATION · NOT APPROVAL</div><p>${esc(f.recommendation.value)}</p><p class="reason">${esc(f.recommendation.reason)}</p></div><button class="btn sm" data-action="choose" data-field="${f.id}" data-choice="rec">Use suggestion</button></div>`:''}
    ${f.options.length?`<div class="option-list">${f.options.map((o,i)=>`<button class="option-button ${value===o.value?'selected':''}" data-action="choose" data-field="${f.id}" data-choice="${i}">${esc(o.label)}</button>`).join('')}</div>`:''}
    ${f.caution?`<p class="caution">${esc(f.caution)}</p>`:''}
    <label class="answer-label" for="answer-${f.id}">YOUR ANSWER <span class="input-hint">Select above, edit it, or write freely</span></label><textarea class="answer" id="answer-${f.id}" data-field="${f.id}" maxlength="20000" placeholder="${esc(f.placeholder)}">${esc(value)}</textarea>
    <div class="decision-actions"><button class="btn sm" data-action="save-draft" data-field="${f.id}">${icon('save')}Save draft</button><button class="btn primary sm" data-action="finalise" data-field="${f.id}">${icon('check')}Finalise decision</button>${approved!==null&&saved?.status!=='draft'?`<button class="btn ghost sm" data-action="reopen" data-field="${f.id}">${icon('edit')}Reopen</button>`:''}<button class="btn ghost sm discard-buffer" data-action="discard-buffer" data-field="${f.id}">Undo unsaved text</button>${sourceButtons(f.sources)}</div></div></section>`;
}
function decisionsView(e,savedDrafts) {
  const sections=[...new Set(e.fields.map(f=>f.section))], fields=sectionFilter&&sectionFilter!=='all'?e.fields.filter(f=>f.section===sectionFilter):e.fields;
  savedDrafts=fields.filter(f=>!f.mirror_of&&recordFor(e,f)?.status==='draft'&&recordFor(e,f).draft.trim()).length;
  return `${!authenticated?`<div class="callout readonly-banner">${icon('lock')}Reference mode. You can explore ideas; unlock author mode to save or finalise. Unsaved text will stay in this tab.<button class="btn sm" data-action="unlock">Unlock</button></div>`:''}
    <div class="decision-toolbar"><div><select class="form-select" id="section-filter" aria-label="Filter decision section"><option value="all" ${sectionFilter==='all'?'selected':''}>All sections</option>${sections.map(s=>`<option value="${esc(s)}" ${sectionFilter===s?'selected':''}>${esc(s)}</option>`).join('')}</select></div><button class="btn sm" data-action="review-drafts">${icon('check')}Review visible drafts (${savedDrafts})</button></div>
    <div class="callout lilac">${icon('info')}One topic at a time. Save Draft ≠ approval. Finalise records an author plan—not a chapter/Bible update.</div><br>${fields.map(f=>decisionCard(e,f)).join('')}`;
}
function formsView(e) {
  return `<div class="callout">${icon('info')}Attained forms and future author plans are different. A proposed weapon does not unlock a form or erase current injuries.</div><br><div class="form-ladder">${e.forms.map((f,i)=>`<section class="form-card"><div class="form-number">${i+1}</div><div><h3>${esc(f.name)}</h3><p>${esc(f.tier)} · ${esc(f.state)}</p></div>${badge(f.status)}</section>`).join('')}</div><div class="section-heading"><h2>Related weapon & companion plans</h2></div><div class="linked-grid">${e.links.map(entityById).filter(v=>v&&['artifacts','companions'].includes(v.kind)).map(linkedCard).join('')||'<p class="muted">No named weapon roster has been established for this profile.</p>'}</div>`;
}
function linksView(e) {
  const links=e.links.map(entityById).filter(Boolean), groups=[...new Set(links.map(x=>x.kind))];
  return groups.length?groups.map(kind=>`<div class="section-heading"><h2>${esc(kindInfo(kind).label)}</h2></div><div class="linked-grid">${links.filter(x=>x.kind===kind).map(linkedCard).join('')}</div>`).join(''):`<div class="empty">${icon('branch')}<h3>No confirmed links yet</h3><p>Undefined relationships stay open instead of being invented.</p></div>`;
}
function sourcesView(e) {
  const ids=[...new Set([...e.sources,...e.fields.flatMap(f=>f.sources)])];
  return `<div class="callout">${icon('book')}Read-only references. Older shorthand does not override later explicit amendments; unclear identities stay unresolved.</div><br>${ids.map(id=>{const s=sourceMap.get(id);return `<section class="mini-card"><div class="eyebrow">SOURCE REFERENCE</div><h3 class="spaced">${esc(s.label)}</h3><p>${esc(s.section)}</p><p class="source-path">${esc(s.path)}</p><button class="btn sm" data-action="source" data-source="${esc(id)}">${icon('book')}Open reference</button></section>`;}).join('')}`;
}
function journalPage() {
  const baseline=catalog.entities.flatMap(e=>e.fields.filter(f=>!f.mirror_of&&f.baseline?.status==='approved_plan').map(f=>({e,f})));
  const events=[...state.history].reverse();
  return header('A CLEAR RECORD','Your decision journal','What you chose, what is still a draft, and how your thinking evolved.',`<button class="btn" data-action="refresh">${icon('refresh')}Refresh saved data</button>`)+
    (!authenticated?`<div class="callout">${icon('lock')}Unlock author mode to see private saved drafts and history. Earlier discussion approvals remain visible as references.</div><br>`:'')+
    `<div class="section-heading"><h2>Saved in this workspace</h2><span class="muted">${events.length} events</span></div>${events.length?events.slice(0,200).map(ev=>`<article class="journal-entry"><div class="journal-mark">${icon(ev.action==='finalise'?'check':ev.action==='draft'?'save':'clock')}</div><div class="journal-content"><h3>${esc(ev.label)}</h3><p>${esc(({finalise:'Finalised author plan',draft:'Saved draft — not approved',reopen:'Reopened for editing',entity_created:'Added original draft entry',entity_updated:'Edited original entry',archive:'Archived, not deleted',restore:'Restored entry',import:'Confirmed backup import'})[ev.action])}</p>${ev.after?.approved&&ev.action==='finalise'?`<p>${esc(ev.after.approved)}</p>`:ev.after?.draft?`<details><summary>Read saved draft</summary><p>${esc(ev.after.draft)}</p></details>`:''}${ev.entity_id&&entityById(ev.entity_id)?`<a class="source-button" href="${urlFor(entityById(ev.entity_id))}?tab=decisions" data-nav="${urlFor(entityById(ev.entity_id))}?tab=decisions">Open entry →</a>`:''}</div><time datetime="${esc(ev.at)}">${esc(formatDate(ev.at))}</time></article>`).join(''):`<div class="empty">${icon('clock')}<h3>A clean page, ready for your decisions</h3><p>New drafts and approvals will appear here. Nothing has been decided for you.</p></div>`}
    ${events.length>200?'<p class="muted">Showing the latest 200 events. Full history is preserved in your JSON backup.</p>':''}<div class="section-heading"><h2>Recorded before the portal</h2><span class="badge approved">5 original decisions</span></div>${baseline.map(({e,f})=>`<article class="journal-entry"><div class="journal-mark">${icon('check')}</div><div class="journal-content"><h3>${esc(f.label)} · ${esc(e.name)}</h3><p>${esc(f.baseline.value)}</p>${sourceButtons(f.sources)}</div></article>`).join('')}`;
}
function settingsPage() {
  return header('LOCAL BY DESIGN','Your workspace. Your files.','Back up your thinking, carry it with you, and keep a clear line between planning and the manuscript.')+
    `<div class="settings-grid"><section class="panel settings-card"><h2>A backup you can keep</h2><p>JSON includes your drafts, approvals, original entries and complete history. Markdown is a readable planning export. Neither edits the novel.</p><button class="btn primary" data-action="export" data-format="json">${icon('download')}Download JSON backup</button><button class="btn" data-action="export" data-format="md">${icon('book')}Export Markdown</button></section>
    <section class="panel settings-card"><h2>Local, not browser-only</h2><p>Author decisions are saved on the local server in <code>character-portal/data/decisions.json</code>. This is the default path; a custom --data-dir changes it. Browser session storage only remembers your temporary author session—not your story data.</p><div class="callout green">${icon('shield')}${authenticated?`Author session active · saved revision ${state.revision}`:'Reference mode · unlock to access your saved work.'}</div></section>
    <section class="panel settings-card wide"><h2>Bring back a backup</h2><p>Select an ANANTA JSON backup. Preview the exact scope before importing. Imported approval labels require your explicit confirmation; no file is applied automatically.</p><input class="file-input" id="import-file" type="file" accept="application/json,.json" aria-label="Choose ANANTA JSON backup"><div class="toolbar-row spaced"><select class="form-select" id="import-mode" aria-label="Import mode"><option value="merge">Merge with current workspace</option><option value="restore">Restore snapshot (replace current decisions)</option></select><button class="btn" data-action="preview-import">${icon('eye')}Preview import</button></div><div id="import-file-info" class="muted"></div></section>
    <section class="panel settings-card wide"><h2>Recovery copies</h2><p>The last ten successful previous versions are kept locally. Download one and use the import preview above. A corrupt primary store is never silently reset.</p><div id="backup-list">${authenticated?'<p class="loading-inline">Reading local recovery copies…</p>':'<button class="btn" data-action="unlock">Unlock to view backups</button>'}</div></section>
    <section class="panel settings-card"><h2>Author access</h2><p>The private one-use launch key starts an author session. Public reference browsing cannot save, export private work, import, or access the decision journal. Keep your author link private.</p><button class="btn" data-action="${authenticated?'logout':'unlock'}">${icon('lock')}${authenticated?'Lock this author session':'Unlock author mode'}</button></section><section class="panel settings-card"><h2>Source files stay untouched</h2><p>Approved plans never rewrite chapters, the Bible or publication records. Those remain read-only sources. Creative decisions and manuscript implementation are separate permissions.</p><button class="btn" data-action="source" data-source="plan">${icon('book')}Read the approved build plan</button></section></div>`;
}
async function loadBackups() {
  if(!authenticated||!$('#backup-list'))return;
  try{backupCache=await api('/api/backups');const box=$('#backup-list');if(!box)return;box.innerHTML=backupCache.backups.length?backupCache.backups.map(b=>`<div class="backup-row"><span>${esc(b.name)}<br><small>${esc(formatDate(b.modified))} · ${(b.bytes/1024).toFixed(1)} KB</small></span><button class="btn sm" data-action="download-backup" data-name="${esc(b.name)}">${icon('download')}Download</button></div>`).join(''):'<p>No recovery copies yet. The first successful edit creates one. Your current data is saved locally.</p>';}
  catch(error){const box=$('#backup-list');if(box)box.textContent=error.message;}
}
function searchPage() {
  const q=(new URLSearchParams(location.search).get('q')||'').trim(), lower=q.toLowerCase();
  const results=lower?allEntities().filter(e=>!state.archived.includes(e.id)&&searchable(e).includes(lower)):[];
  return header('FIND YOUR WAY',q?`Results for “${q}”`:'Search your universe',`${results.length} matching entries. Search names, categories or story ideas.`)+`<div class="entity-grid grid-list">${results.length?results.map(card).join(''):'<div class="empty"><h3>No matching entries</h3><p>Try a name or idea like Rudra, Watcher, balance or companion.</p></div>'}</div>`;
}
function formatDate(value) { const date=new Date(value); return Number.isNaN(date.getTime())?String(value):date.toLocaleString(undefined,{month:'short',day:'numeric',hour:'2-digit',minute:'2-digit'}); }
function render(keepScroll=false) {
  const scroll=window.scrollY,r=route(),oldFocus=document.activeElement;
  const focusId=oldFocus?.id,focusAction=oldFocus?.dataset?.action,focusField=oldFocus?.dataset?.field;
  const selection=oldFocus?.tagName==='TEXTAREA'?[oldFocus.selectionStart,oldFocus.selectionEnd]:null;
  activeEntity=null;let content;
  if(r.kind==='overview')content=dashboard();
  else if(r.kind==='journal')content=journalPage();
  else if(r.kind==='settings')content=settingsPage();
  else if(r.kind==='search')content=searchPage();
  else if(catalog.kind_ids.includes(r.kind)&&r.id){const e=entityById(r.id);if(e&&e.kind===r.kind){activeEntity=e;content=entityPage(e);}else content='<div class="empty"><h1>This page is still unwritten.</h1><p>That entry does not exist. No data was changed.</p><a class="btn spaced" href="/" data-nav="/">Back to your studio</a></div>';}
  else if(catalog.kind_ids.includes(r.kind))content=listPage(r.kind);
  else content='<div class="empty"><h1>Page not found</h1><a class="btn spaced" href="/" data-nav="/">Back to the studio</a></div>';
  app.innerHTML=shell(content);document.title=`${activeEntity?.name||kindInfo(r.kind)?.label||({journal:'Decision journal',settings:'Local workspace',search:'Search'}[r.kind])||'Overview'} — ANANTA`;
  if(!r.id&&catalog.kind_ids.includes(r.kind))updateList();
  if(r.kind==='settings')loadBackups();
  setNav(false,false);
  if(keepScroll){
    const target=(focusId&&document.getElementById(focusId))||(focusAction&&$$('[data-action]',app).find(n=>n.dataset.action===focusAction&&n.dataset.field===focusField));
    if(target&&!modal.open){target.focus({preventScroll:true});if(selection&&target.tagName==='TEXTAREA')target.setSelectionRange(...selection);}
    window.scrollTo(0,scroll);
  }else window.scrollTo(0,0);
}
function openModal(title, subtitle, content, buttons, context={}) {
  modalContext=context;
  modal.innerHTML=`<div class="modal-head"><div><h2 id="modal-title">${esc(title)}</h2>${subtitle?`<p>${esc(subtitle)}</p>`:''}</div><button class="icon-button" data-action="close-modal" aria-label="Close dialog">${icon('close')}</button></div><div class="modal-body">${content}<p id="modal-error" class="modal-error" role="alert"></p></div><div class="modal-foot">${buttons||'<button class="btn" data-action="close-modal">Close</button>'}</div>`;
  if(!modal.open)modal.showModal();
  requestAnimationFrame(()=>{const focus=$('[autofocus]',modal)||$('button',modal);focus?.focus();});
}
function closeModal(){modal.close();modalContext=null;}
function showModalError(error){const node=$('#modal-error');if(node)node.textContent=error.message||String(error);else toast(error.message||String(error),true);}
function needAuthor() { if(authenticated)return true;unlockModal();return false; }
function unlockModal() {
  openModal('Your author seat is ready.','One private key. Full editorial control.',`<p>Paste the one-use author key or private launch link from your local server. References are available without a key; writing and private saved work require this session.</p><div class="form-group"><label for="author-key">AUTHOR KEY OR PRIVATE LAUNCH LINK</label><input class="form-input" id="author-key" type="password" autocomplete="off" placeholder="Paste your author key…" autofocus></div><div class="callout">${icon('shield')}Your key is exchanged for a temporary session. It is not saved in the story data, exports or Git.</div>`,`<button class="btn" data-action="close-modal">Keep browsing</button><button class="btn primary" data-action="unlock-submit">${icon('lock')}Unlock author mode</button>`,{type:'unlock'});
}
async function doUnlock() {
  let key=$('#author-key').value.trim();
  if(key.includes('#author=')){try{key=new URL(key).hash.slice(8);}catch(_){throw new Error('Paste the key or a complete author link.');}}
  if(!key)throw new Error('Please enter the author key.');
  const data=await api('/api/session/unlock',{method:'POST',body:{key}});rememberSession(data);state=await api('/api/state');closeModal();render(true);toast('Author mode unlocked. Your choices stay in local files.');
}
async function sourceModal(id) {
  const source=sourceMap.get(id);if(!source)return;
  openModal(source.label,'READ-ONLY SOURCE · Author view, including future spoilers',`<p class="source-path">${esc(source.path)}</p><div id="source-content" class="loading-inline">Opening local reference…</div>`,null,{type:'source',id});
  try{const data=await api(`/api/source?path=${encodeURIComponent(source.path)}`);if(modalContext?.type==='source'&&modalContext.id===id)$('#source-content',modal).outerHTML=`<pre class="source-pre">${esc(data.content)}</pre>`;}
  catch(error){showModalError(error);}
}
function setChoice(fid,choice) {
  if(!activeEntity)return;const f=activeEntity.fields.find(f=>f.id===fid);if(!f||f.mirror_of)return;
  const value=choice==='rec'?f.recommendation?.value:f.options[Number(choice)]?.value;if(value===undefined)return;
  buffers.set(keyFor(activeEntity,f),{value,mode:'option'});
  const old=$(`#field-${fid}`);if(old)old.outerHTML=decisionCard(activeEntity,f);
  $(`#answer-${fid}`)?.focus();
}
function syncBuffer(fid) {
  const f=activeEntity?.fields.find(f=>f.id===fid);if(!f)return;
  const node=$(`#answer-${fid}`);if(node)buffers.set(keyFor(activeEntity,f),{value:node.value,mode:buffers.get(keyFor(activeEntity,f))?.mode||'custom'});
}
async function saveField(e,f,action,confirmed=false,valueOverride=null) {
  if(!needAuthor())return;
  const value=valueOverride??editorValue(e,f),mode=editorMode(e,f);
  const payload={entity_id:e.id,field_id:f.id,action,expected_revision:state.revision,value,input_mode:mode==='option'?'option':'custom',confirm:confirmed};
  const result=await api('/api/decisions',{method:'POST',body:payload});state=result.state;
  const key=keyFor(e,f);if(!buffers.has(key)||buffers.get(key).value===value)buffers.delete(key);
  backupCache=null;render(true);toast(action==='finalise'?'Decision finalised as your author plan. Manuscript unchanged.':action==='reopen'?'Reopened as a draft. The previous approval is retained.':'Draft saved to local files. Not approved.');
}
function finalisePrompt(fid) {
  if(!needAuthor())return;const e=activeEntity,f=e.fields.find(f=>f.id===fid);syncBuffer(fid);const value=editorValue(e,f);
  if(!value.trim()){toast('Write an answer or select a suggestion first. Empty fields cannot be approved.',true);$(`#answer-${fid}`)?.focus();return;}
  openModal('Make this your decision?',`${e.name} · ${f.label}`,`<p>This exact text will be recorded as an <strong>author-approved plan</strong>. It will not rewrite a chapter, unlock a form, or approve other fields.</p><div class="modal-value">${esc(value)}</div>${f.baseline&&f.baseline.status!=='approved_plan'?'<div class="callout">'+icon('info')+'An existing reference is present. This records your proposed revision separately; the reference stays unchanged.</div>':''}`,`<button class="btn" data-action="close-modal">Keep editing</button><button class="btn primary" data-action="confirm-finalise">${icon('check')}Yes, finalise this decision</button>`,{type:'finalise',e,f,value});
}
function addEntryModal(kind,e=null) {
  if(!needAuthor())return;
  openModal(e?'Edit your original entry':'A new part of your world','New entries start as proposals. Nothing becomes canon automatically.',`<div class="form-group"><label for="entry-kind">ENTRY TYPE</label><select id="entry-kind" class="form-select" ${e?'disabled':''}>${catalog.kinds.map(k=>`<option value="${k.id}" ${k.id===(e?.kind||kind)?'selected':''}>${esc(k.singular)}</option>`).join('')}</select></div><div class="form-group"><label for="entry-name">NAME / WORKING TITLE</label><input id="entry-name" class="form-input" value="${esc(e?.name||'')}" maxlength="150" placeholder="A character, a dilemma, an object…" autofocus></div><div class="form-group"><label for="entry-category">CATEGORY</label><input id="entry-category" class="form-input" value="${esc(e?.category||'Your ideas')}" maxlength="120"></div><div class="form-group"><label for="entry-summary">THE IDEA IN A FEW WORDS</label><textarea id="entry-summary" class="form-input" maxlength="4000" placeholder="Apni language mein batao…">${esc(e?.summary||'')}</textarea></div><div class="form-group"><label for="entry-links">RELATED ENTRIES (OPTIONAL · Ctrl/Cmd to select several)</label><select class="form-select" id="entry-links" multiple size="4">${allEntities().filter(x=>x.id!==e?.id).map(x=>`<option value="${x.id}" ${e?.links.includes(x.id)?'selected':''}>${esc(x.name)} · ${esc(kindInfo(x.kind).singular)}</option>`).join('')}</select></div>`,`<button class="btn" data-action="close-modal">Cancel</button><button class="btn primary" data-action="save-entry">${icon('plus')}${e?'Save changes':'Create draft page'}</button>`,{type:'entity',e});
}
async function saveEntry() {
  const ctx=modalContext;const payload={id:ctx.e?.id,kind:$('#entry-kind').value,name:$('#entry-name').value,category:$('#entry-category').value,summary:$('#entry-summary').value,links:[...$('#entry-links').selectedOptions].map(o=>o.value),expected_revision:state.revision};
  const result=await api('/api/entities',{method:'POST',body:payload});state=result.state;closeModal();go(`/${payload.kind}/${result.entity_id}`);toast(ctx.e?'Original draft entry updated.':'Your draft page is ready. No new canon was declared.');
}
function archivePrompt(eid) {
  if(!needAuthor())return;const e=entityById(eid),archived=state.archived.includes(eid);
  openModal(archived?'Bring this entry back?':'Archive, not delete.',e.name,`<p>${archived?'The entry will return to normal lists.':'This hides the entry from normal lists. Decisions, source references and history stay safe. Use the Archived filter to restore it.'}</p>`,`<button class="btn" data-action="close-modal">Cancel</button><button class="btn ${archived?'primary':'danger'}" data-action="confirm-archive">${archived?'Restore entry':'Archive entry'}</button>`,{type:'archive',e,archived:!archived});
}
async function download(url, fallback) {
  if(!needAuthor())return;
  const response=await api(url,{raw:true}),blob=await response.blob(),urlObject=URL.createObjectURL(blob);
  const filename=/filename="([^"]+)"/.exec(response.headers.get('Content-Disposition')||'')?.[1]||fallback;
  const link=document.createElement('a');link.href=urlObject;link.download=filename;document.body.append(link);link.click();link.remove();setTimeout(()=>URL.revokeObjectURL(urlObject),2000);toast('Download ready. Keep a copy on your own device.');
}
function decisionSnapshot(d) {
  if(!d)return '<p class="muted">No local override. Earlier reference, if any, still applies.</p>';
  return `${badge(d.status)}${d.approved!==null?`<div class="snapshot-text"><strong>Last author-approved plan</strong><p>${esc(d.approved)}</p></div>`:''}${d.status==='draft'?`<div class="snapshot-text"><strong>Draft · not approval</strong><p>${esc(d.draft||'(empty draft)')}</p></div>`:''}`;
}
function entrySnapshot(e) {
  if(!e)return '<p class="muted">Entry absent from this snapshot. Earlier history is retained.</p>';
  return `<strong>${esc(e.name)}</strong><p>${esc(e.kind)} · ${esc(e.category)}</p><p>${esc(e.summary||'(no summary)')}</p><p>Related IDs: ${esc(e.links.join(', ')||'none')}</p>`;
}
async function previewImport() {
  if(!needAuthor())return;if(!importFile)throw new Error('Choose an ANANTA JSON backup first.');
  const mode=$('#import-mode').value;
  const data=await api('/api/import/preview',{method:'POST',body:{backup:importFile,mode}});
  const s=data.summary;
  openModal('Review this import first.',`${s.mode==='restore'?'Restore snapshot':'Merge with current work'} · ${s.scope} backup`,
    `<p>No data has changed. ${s.mode==='restore'?'Restore can remove current decisions/entries that are absent from the backup.':'Imported decisions and original-entry definitions replace matching IDs; unmatched current work stays.'} Read the complete changes below.</p>
    <div class="import-summary"><strong>${s.changed_decisions.length} decision changes · ${s.entity_changes.length} entry changes · ${s.archive_changes.length} archive changes</strong><br>${s.custom_entries_after} original entries afterwards · ${s.history_added} history events added<br>Both journals are retained. Imported history is a backup record, not a new approval in this session.</div>
    ${buffers.size?'<p class="caution spaced">Unsaved text in this tab is NOT part of this import. It will remain unsaved until you save or undo it.</p>':''}
    ${s.decision_changes.map(c=>`<details class="import-diff" ${s.decision_changes.length<5?'open':''}><summary>${esc(c.entry)} · ${esc(c.field)}</summary><p class="source-path">${esc(c.key)}</p><div class="diff-columns"><div><h3>Current saved value</h3>${decisionSnapshot(c.before)}</div><div><h3>After this import</h3>${decisionSnapshot(c.after)}</div></div></details>`).join('')}
    ${s.entity_changes.map(c=>`<details class="import-diff"><summary>Original entry · ${esc(c.after?.name||c.before?.name)}</summary><div class="diff-columns"><div><h3>Current entry</h3>${entrySnapshot(c.before)}</div><div><h3>After this import</h3>${entrySnapshot(c.after)}</div></div></details>`).join('')}
    ${s.archive_changes.length?`<section class="import-diff"><h3>Archive changes</h3>${s.archive_changes.map(c=>`<p>${esc(c.name)} → ${c.archived?'archived':'active'}</p>`).join('')}</section>`:''}
    ${s.approvals.length?`<details class="import-diff"><summary>Review all ${s.approvals.length} imported approval labels</summary>${s.approvals.map(a=>`<div class="fact-row"><strong>${esc(a.entry)} · ${esc(a.field)}</strong><p>${esc(a.value)}</p></div>`).join('')}</details><label class="accept-approvals"><input type="checkbox" id="accept-approvals"> I have reviewed these approval labels and explicitly accept them from this backup. Nothing becomes story canon.</label>`:''}
    <div class="callout spaced">${icon('shield')}A previous-good recovery copy is written before the confirmed import.</div>`,
    `<button class="btn" data-action="close-modal">Cancel import</button><button class="btn primary" data-action="confirm-import" ${s.approvals.length?'disabled':''}>Yes, import this reviewed backup</button>`,
    {type:'import',preview_id:data.preview_id,expected_revision:s.expected_revision,approvals:s.approvals.length});
}
function historyEntries(events) {
  return events.slice().reverse().map(ev=>`<article class="journal-entry"><div class="journal-mark">${icon(ev.action==='finalise'?'check':'clock')}</div><div class="journal-content"><h3>${esc(ev.label)}</h3><p>${esc(ev.action)} · ${esc(formatDate(ev.at))}</p>${['draft','finalise','reopen'].includes(ev.action)?`<details><summary>Read previous and new saved values</summary><div class="diff-columns"><div><h3>Before</h3>${decisionSnapshot(ev.before)}</div><div><h3>After</h3>${decisionSnapshot(ev.after)}</div></div></details>`:''}${['entity_created','entity_updated'].includes(ev.action)?`<details><summary>Read entry changes</summary><div class="diff-columns"><div>${entrySnapshot(ev.before)}</div><div>${entrySnapshot(ev.after)}</div></div></details>`:''}</div></article>`).join('');
}
function historyView(e) {
  const events=state.history.filter(ev=>ev.entity_id===e.id);
  return `${!authenticated?'<div class="callout">'+icon('lock')+'Unlock author mode to read your private saved history.</div>':''}
    <div class="section-heading"><h2>How this page evolved</h2><a href="/journal" data-nav="/journal">Full decision journal →</a></div>
    <p class="muted">Earlier approvals remain in the history, even after editing or a restore. Imported records are retained as backup history.</p><br>
    ${events.length?historyEntries(events):'<div class="empty"><h3>No new edits on this page yet</h3><p>Original discussion decisions remain as labelled references. Your new edits will be recorded here.</p></div>'}`;
}
function exportEntityPrompt(id) {
  if(!needAuthor())return;
  const e=entityById(id);
  openModal('Keep a copy of this page.',e.name,'<p>JSON is a portable, editable backup of this entry and required original-entry definitions. Markdown is a readable reference with facts, forms, decisions, suggestions and links. Neither changes the manuscript.</p>',
    `<button class="btn" data-action="export" data-format="md" data-entity="${id}">${icon('book')}Markdown</button><button class="btn primary" data-action="export" data-format="json" data-entity="${id}">${icon('download')}JSON backup</button>`,{type:'export'});
}
function setNav(open,focus=true) {
  const side=$('.sidebar');if(!side)return;
  const mobile=matchMedia('(max-width:760px)').matches;
  side.classList.toggle('open',open&&mobile);$('.mobile-overlay').classList.toggle('open',open&&mobile);
  side.inert=mobile&&!open;
  $('.mobile-menu').setAttribute('aria-expanded',String(open&&mobile));
  $('#main').inert=!!(open&&mobile);$('.topbar').inert=!!(open&&mobile);
  if(open&&mobile){navReturnFocus=$('.mobile-menu');if(focus)$('.mobile-nav-close').focus();}
  else if(focus&&navReturnFocus?.isConnected){navReturnFocus.focus({preventScroll:true});navReturnFocus=null;}
}

function reviewDrafts() {
  if(!needAuthor())return;const e=activeEntity,fields=e.fields.filter(f=>!f.mirror_of&&(sectionFilter==='all'||f.section===sectionFilter)&&recordFor(e,f)?.status==='draft'&&recordFor(e,f).draft.trim());
  if(!fields.length){toast('No non-empty saved drafts to review. Save a draft first.');return;}
  openModal('Your saved drafts, together.',`${e.name} · this visible section only`,`<p>Only checked, visible saved drafts will become approved author plans. Unsaved text, blank fields and untouched suggestions are not included. Manuscripts stay unchanged.</p>${fields.map(f=>`<label class="form-group"><span><input type="checkbox" name="review-field" value="${f.id}" checked> <strong>${esc(f.label)}</strong></span><span class="modal-value">${esc(recordFor(e,f).draft)}</span></label>`).join('')}`,`<button class="btn" data-action="close-modal">Keep as drafts</button><button class="btn primary" data-action="confirm-review">${icon('check')}Finalise checked drafts</button>`,{type:'review',e});
}
async function refreshState() {
  if(!needAuthor())return;state=await api('/api/state');render(true);toast('Saved data refreshed. Your unsaved text is retained in this tab.');
}
function sessionInfo() {
  openModal('You have the author seat.','Your authority is editorial—not an automatic manuscript change.',`<p>Choose, type, save drafts, finalise and reopen decisions. Your local files are the source of truth. This temporary browser session expires if the server restarts.</p><div class="callout green">${icon('shield')}Saved revision ${state.revision} · ${buffers.size} unsaved field${buffers.size===1?'':'s'} in this tab</div>`,`<button class="btn" data-action="close-modal">Continue writing</button><button class="btn" data-action="navigate-settings">Backups & settings</button>`,{type:'session'});
}

// Delegated controls: no inline event handlers, and no user text is inserted as HTML.
document.addEventListener('click', async event => {
  const nav=event.target.closest('[data-nav]');
  if(nav&&!event.ctrlKey&&!event.metaKey&&!event.shiftKey&&event.button===0){event.preventDefault();go(nav.dataset.nav);return;}
  const button=event.target.closest('[data-action]');if(!button||button.disabled)return;
  const {action}=button.dataset;
  if(busy&&!['close-modal','close-nav','menu'].includes(action))return;
  try {
    switch(action){
      case 'menu':setNav(true);break;
      case 'close-nav':setNav(false);break;
      case 'close-modal':closeModal();break;
      case 'unlock':unlockModal();break;
      case 'unlock-submit':busy=true;button.disabled=true;await doUnlock();break;
      case 'session-info':sessionInfo();break;
      case 'tab':currentTab=button.dataset.tab;history.replaceState(null,'',urlFor(activeEntity)+(currentTab==='overview'?'':`?tab=${currentTab}`));render(true);$(`[data-tab="${currentTab}"]`)?.focus({preventScroll:true});break;
      case 'source':await sourceModal(button.dataset.source);break;
      case 'choose':setChoice(button.dataset.field,button.dataset.choice);break;
      case 'discard-buffer':{const f=activeEntity.fields.find(f=>f.id===button.dataset.field);buffers.delete(keyFor(activeEntity,f));$(`#field-${f.id}`).outerHTML=decisionCard(activeEntity,f);$(`#answer-${f.id}`).focus();break;}
      case 'entity-export':exportEntityPrompt(button.dataset.entity);break;
      case 'save-draft':{const e=activeEntity,f=e.fields.find(f=>f.id===button.dataset.field);syncBuffer(f.id);busy=true;button.disabled=true;await saveField(e,f,'draft');break;}
      case 'finalise':finalisePrompt(button.dataset.field);break;
      case 'confirm-finalise':{const c=modalContext;busy=true;button.disabled=true;await saveField(c.e,c.f,'finalise',true,c.value);closeModal();break;}
      case 'reopen':{const e=activeEntity,f=e.fields.find(f=>f.id===button.dataset.field);if(buffers.has(keyFor(e,f))&&!confirm('Replace unsaved text with the previous approved value?'))break;busy=true;button.disabled=true;await saveField(e,f,'reopen');break;}
      case 'add-entry':addEntryModal(button.dataset.kind);break;
      case 'edit-entry':{const e=entityById(button.dataset.entity);addEntryModal(e.kind,e);break;}
      case 'save-entry':busy=true;button.disabled=true;await saveEntry();break;
      case 'archive-prompt':archivePrompt(button.dataset.entity);break;
      case 'confirm-archive':{const c=modalContext;busy=true;button.disabled=true;const result=await api('/api/archive',{method:'POST',body:{entity_id:c.e.id,archived:c.archived,expected_revision:state.revision}});state=result.state;closeModal();go(`/${c.e.kind}`);toast(c.archived?'Archived safely. Use the Archived filter to restore.':'Entry restored.');break;}
      case 'export':await download(`/api/export?format=${button.dataset.format||'json'}${button.dataset.entity?`&entity=${encodeURIComponent(button.dataset.entity)}`:''}`,'ananta-backup.json');break;
      case 'download-backup':await download(`/api/backups/${encodeURIComponent(button.dataset.name)}`,button.dataset.name);break;
      case 'preview-import':busy=true;button.disabled=true;await previewImport();break;
      case 'confirm-import':{const c=modalContext;busy=true;button.disabled=true;const result=await api('/api/import/commit',{method:'POST',body:{preview_id:c.preview_id,expected_revision:c.expected_revision,confirm:true,accept_approvals:c.approvals?$('#accept-approvals').checked:false}});state=result.state;closeModal();render(true);toast('Reviewed backup imported. History retained; manuscripts untouched.');break;}
      case 'review-drafts':reviewDrafts();break;
      case 'confirm-review':{const c=modalContext,fields=$$('input[name="review-field"]:checked',modal).map(x=>x.value);if(!fields.length)throw new Error('Check at least one saved draft.');busy=true;button.disabled=true;const result=await api('/api/decisions/bulk-finalise',{method:'POST',body:{entity_id:c.e.id,fields,expected_revision:state.revision,confirm:true}});state=result.state;for(const fid of fields){const key=`${c.e.id}::${fid}`,buffer=buffers.get(key);if(buffer&&buffer.value===state.decisions[key].approved)buffers.delete(key);}closeModal();render(true);toast(`${fields.length} visible saved drafts finalised. Other fields remain untouched.`);break;}
      case 'refresh':busy=true;button.disabled=true;await refreshState();break;
      case 'navigate-settings':closeModal();go('/settings');break;
      case 'logout':if(confirm(`Lock this author session? Saved files are safe. ${buffers.size?'Unsaved text in this tab will be discarded. ':''}A new one-use key will be needed to unlock again.`)){await api('/api/session/logout',{method:'POST',body:{}});credentials=null;authenticated=false;state=emptyState();buffers.clear();try{sessionStorage.removeItem('ananta-author-session');}catch(_){}render(true);toast('Author session locked. Saved data was not deleted.');}break;
    }
  } catch(error) {
    if(modal.open)showModalError(error);else toast(error.message,true);
    if(error.status===409)toast('Use “Refresh saved data” in the journal. Unsaved text is retained.',true);
  } finally {busy=false;button.disabled=false;}
});
document.addEventListener('input',event=>{
  if(event.target.matches('textarea.answer')){
    const f=activeEntity.fields.find(f=>f.id===event.target.dataset.field),key=keyFor(activeEntity,f);
    buffers.set(key,{value:event.target.value,mode:'custom'});const cardNode=event.target.closest('.decision-card');cardNode.classList.add('dirty-card');
    $$('.option-button.selected, .recommendation.selected',cardNode).forEach(n=>n.classList.remove('selected'));
  } else if(event.target.id==='list-query'){listQuery=event.target.value;updateList();}
});
document.addEventListener('change',event=>{
  if(event.target.id==='category-filter'){categoryFilter=event.target.value;updateList();}
  if(event.target.id==='status-filter'){statusFilter=event.target.value;updateList();}
  if(event.target.id==='show-archived'){showArchived=event.target.checked;updateList();}
  if(event.target.id==='section-filter'){sectionFilter=event.target.value;render(true);}
  if(event.target.id==='accept-approvals')$('[data-action="confirm-import"]').disabled=!event.target.checked;
  if(event.target.id==='import-file'){
    const file=event.target.files[0],selection=++importSelection;importFile=null;
    if(!file)return;if(file.size>40*1024*1024){toast('Backup is too large (maximum request 40 MB).',true);return;}
    file.text().then(raw=>{if(selection!==importSelection)return;try{importFile=JSON.parse(raw);const info=$('#import-file-info');if(info)info.textContent=`Selected: ${file.name} · ${(file.size/1024).toFixed(1)} KB. Nothing imported yet.`;}catch(_){toast('This file is not valid JSON. No data was changed.',true);}}).catch(()=>toast('Could not read this local file.',true));
  }
});
document.addEventListener('submit',event=>{if(event.target.id==='global-search'){event.preventDefault();const q=$('#global-query').value.trim();go(`/search?q=${encodeURIComponent(q)}`);}});
document.addEventListener('keydown',event=>{
  const typing=/INPUT|TEXTAREA|SELECT/.test(document.activeElement?.tagName);
  if($('.sidebar.open')){
    if(event.key==='Escape'){event.preventDefault();setNav(false);return;}
    if(event.key==='Tab'){const controls=$$('a,button', $('.sidebar.open')).filter(n=>!n.disabled&&n.getClientRects().length);const first=controls[0],last=controls.at(-1);if(event.shiftKey&&document.activeElement===first){event.preventDefault();last.focus();}else if(!event.shiftKey&&document.activeElement===last){event.preventDefault();first.focus();}}
  }
  if(event.key==='/'&&!typing&&!modal.open){event.preventDefault();$('#global-query')?.focus();}
  if((event.ctrlKey||event.metaKey)&&event.key==='s'&&document.activeElement?.matches('textarea.answer')){event.preventDefault();document.activeElement.closest('.decision-card').querySelector('[data-action="save-draft"]').click();}
  if(event.key==='Enter'&&modalContext?.type==='unlock'&&document.activeElement?.id==='author-key'){$('[data-action="unlock-submit"]',modal)?.click();}
});
matchMedia('(max-width:760px)').addEventListener('change',()=>setNav(false,false));
window.addEventListener('popstate',()=>{currentTab=new URLSearchParams(location.search).get('tab')||'overview';sectionFilter='';listQuery='';categoryFilter='';statusFilter='';showArchived=false;render();});
window.addEventListener('beforeunload',event=>{if(buffers.size){event.preventDefault();event.returnValue='';}});
modal.addEventListener('click',event=>{if(event.target===modal){const rect=modal.getBoundingClientRect();if(event.clientX<rect.left||event.clientX>rect.right||event.clientY<rect.top||event.clientY>rect.bottom)closeModal();}});
modal.addEventListener('close',()=>{modalContext=null;});

(async function start(){
  try{
    catalog=await api('/api/catalog');catalog.sources.forEach(s=>sourceMap.set(s.id,s));
    if(credentials){try{await api('/api/session');authenticated=true;state=await api('/api/state');}catch(error){if(error.status!==401)toast(error.message,true);}}
    if(bootstrapKey&&!authenticated){try{rememberSession(await api('/api/session/unlock',{method:'POST',body:{key:bootstrapKey}}));state=await api('/api/state');toast('Your author seat is ready. All five earlier decisions are preserved.');}catch(error){toast(error.message,true);}finally{bootstrapKey=null;}}
    bootstrapKey=null;currentTab=new URLSearchParams(location.search).get('tab')||'overview';render();
  }catch(error){app.innerHTML=`<main class="error-screen"><div class="brand-mark">A</div><h1 class="spaced">Your files are still safe.</h1><p>${esc(error.message)}</p><p>Start the local server, then reload this page. A catalog or storage error is never fixed by silently resetting your data.</p><button class="btn" id="retry-start">Reload workspace</button></main>`;$('#retry-start').addEventListener('click',()=>location.reload());}
})();
