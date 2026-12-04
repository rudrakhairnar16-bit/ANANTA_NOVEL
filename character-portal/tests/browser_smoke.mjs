/* Optional end-to-end checks. Never point these at the author's real decisions.
 * Normal use and the Python regression suite do not need Node or these packages.
 * README.md documents the environment variables and a separate temporary server.
 */
import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

if(process.env.ANANTA_TEST_CONFIRM!=='TEMPORARY_DATA_ONLY')throw new Error('Set ANANTA_TEST_CONFIRM=TEMPORARY_DATA_ONLY and use a disposable --data-dir. These checks make test decisions.');
const base=process.env.ANANTA_TEST_URL||'http://127.0.0.1:8081';
assert.ok(['127.0.0.1','localhost'].includes(new URL(base).hostname),'Use a separate loopback test server, not the public author preview.');
const modules=process.env.ANANTA_BROWSER_MODULES||'/tmp/ananta-browser/node_modules';
const {chromium:playwright}=await import(pathToFileURL(path.join(modules,'playwright-core/index.mjs')));
let executablePath=process.env.ANANTA_CHROMIUM_PATH,args=['--no-sandbox'];
if(!executablePath){
  const {default:chromium,inflate,setupLambdaEnvironment}=await import(pathToFileURL(path.join(modules,'@sparticuz/chromium/build/index.js')));
  await inflate(path.join(modules,'@sparticuz/chromium/bin/al2023.tar.br'));
  setupLambdaEnvironment('/tmp/al2023/lib');
  executablePath=await chromium.executablePath();
  args=chromium.args.filter(a=>!a.includes('disable-web-security')&&!a.includes('allow-running-insecure-content'));
}
const launch=JSON.parse(await fs.readFile(process.env.ANANTA_TEST_LAUNCH||'/tmp/ananta-portal-qa-launch.json','utf8'));
const output=process.env.ANANTA_TEST_OUTPUT||'/tmp/ananta-portal-browser-results';
await fs.mkdir(output,{recursive:true});
const browser=await playwright.launch({executablePath,args,headless:true});
const context=await browser.newContext({viewport:{width:1440,height:1000},acceptDownloads:true});
const errors=[],external=[],steps=[];
context.on('page',p=>p.on('pageerror',error=>errors.push(error.message)));
context.on('request',req=>{if(!req.url().startsWith(base)&&!req.url().startsWith('blob:'))external.push(req.url());});
if(process.env.ANANTA_TEST_STRIP_AUTHORIZATION==='1'){
  await context.route('**/api/**',async route=>{
    const headers={...route.request().headers()};delete headers.authorization;
    await route.continue({headers});
  });
}
const page=await context.newPage();
page.on('dialog',dialog=>dialog.accept());
const action=(name,root=page)=>name==='close-modal'?root.locator(`[data-action="${name}"]`).first():root.locator(`[data-action="${name}"]`);
const step=name=>{steps.push(name);console.log(`PASS ${name}`);};
async function go(url,p=page){await p.goto(base+url);await p.locator('.content').waitFor();}
async function stored(p=page){return p.evaluate(async()=>{const c=JSON.parse(sessionStorage.getItem('ananta-author-session'));return (await fetch('/api/state',{headers:{'X-Ananta-Session':c.token}})).json();});}
async function mutation(click,url='/api/decisions',p=page){
  const pending=p.waitForResponse(r=>new URL(r.url()).pathname===url&&r.request().method()==='POST');
  await click();const response=await pending;assert.ok(response.ok(),`Mutation ${url} failed (${response.status()})`);
  const data=await response.json();await p.waitForFunction(rev=>state.revision===rev,data.state.revision);
  return data;
}
async function edit(fid,value,p=page){await p.locator(`#answer-${fid}`).fill(value);}
async function save(fid,p=page){return mutation(()=>p.locator(`[data-action="save-draft"][data-field="${fid}"]`).click(),'/api/decisions',p);}
async function noOverflow(p=page){assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1),false,`Horizontal overflow at ${p.viewportSize().width}px: ${p.url()}`);}
async function downloaded(click){const pending=page.waitForEvent('download');await click();const d=await pending;assert.equal(await d.failure(),null);return fs.readFile(await d.path(),'utf8');}
try{
  await go('/');assert.match(await page.title(),/ANANTA/);await noOverflow();
  await page.keyboard.press('Tab');assert.equal(await page.evaluate(()=>document.activeElement.className),'skip-link');
  await page.keyboard.press('Enter');assert.equal(await page.evaluate(()=>document.activeElement.id),'main');
  await page.keyboard.press('/');assert.equal(await page.evaluate(()=>document.activeElement.id),'global-query');
  await page.locator('#global-query').fill('Watcher');await page.locator('#global-query').press('Enter');await page.locator('h1').filter({hasText:'Watcher'}).waitFor();
  assert.ok(await page.locator('.entity-card').count());step('Public browsing, skip link and keyboard search');

  await go('/artifacts/lakshya?tab=decisions');
  assert.equal(await page.locator('#answer-name').inputValue(),'');
  assert.equal(await page.locator('.recommendation.selected').count(),0);
  await page.locator('[data-action="choose"][data-field="name"]').click();
  assert.equal(await page.locator('#answer-name').inputValue(),'Lakshya');
  await action('save-draft').filter({hasText:'Save draft'}).first().click();
  await page.locator('#author-key').waitFor();await page.locator('#author-key').fill(launch.key);await action('unlock-submit').click();
  await page.locator('.author-chip:not(.readonly)').waitFor();
  assert.equal(await page.locator('#answer-name').inputValue(),'Lakshya');
  await save('name');let s=await stored();assert.equal(s.decisions['lakshya::name'].status,'draft');assert.equal(s.decisions['lakshya::name'].approved,null);
  assert.equal(await page.locator('.hero-text .badge').first().textContent(),'Suggestion · not approved');step('Author gate, unselected suggestions and draft-only persistence');

  await edit('name','QA original तलवार');await page.locator('[data-action="finalise"][data-field="name"]').click();
  assert.equal((await stored()).decisions['lakshya::name'].approved,null);
  await mutation(()=>action('confirm-finalise').click());await page.locator('#modal').waitFor({state:'hidden'});
  s=await stored();assert.equal(s.decisions['lakshya::name'].approved,'QA original तलवार');
  await mutation(()=>page.locator('[data-action="reopen"][data-field="name"]').click());
  await edit('name','A later draft');await save('name');
  s=await stored();assert.equal(s.decisions['lakshya::name'].approved,'QA original तलवार');assert.equal(s.decisions['lakshya::name'].draft,'A later draft');
  await page.locator('[data-tab="history"]').click();await page.locator('.journal-entry').first().waitFor();
  assert.ok(await page.locator('.journal-entry').count()>=4);await page.locator('.journal-entry summary').first().click();
  assert.ok(await page.locator('.snapshot-text').count()>0);step('Explicit finalise, reopen and per-page previous/new history');

  const malicious='खुद का idea — <img src=x onerror="window.__anantaXSS=1">\n<script>window.__anantaXSS=2</script>  ';
  await go('/characters/aadhya-sharma?tab=decisions');await page.locator('#section-filter').selectOption('Notes');
  await edit('notes',malicious);const pending=page.waitForResponse(r=>r.url().endsWith('/api/decisions')&&r.request().method()==='POST');
  await page.locator('#answer-notes').press('Control+s');assert.equal((await pending).status(),200);
  await page.waitForFunction(()=>!document.querySelector('#field-notes').classList.contains('dirty-card'));
  assert.equal(await page.locator('#answer-notes').inputValue(),malicious);assert.equal(await page.evaluate(()=>document.activeElement.id),'answer-notes');
  await page.reload();await page.locator('#section-filter').waitFor();await page.locator('#section-filter').selectOption('Notes');
  assert.equal(await page.locator('#answer-notes').inputValue(),malicious);
  await go('/journal');assert.equal(await page.evaluate(()=>window.__anantaXSS),undefined);step('Free Unicode text, Ctrl+S focus, reload survival and safe stored rendering');

  await go('/characters/rudra-vashisht?tab=decisions');
  await edit('goal','QA goal draft');await save('goal');
  await page.locator('[data-action="choose"][data-field="turning-choice"][data-choice="rec"]').click();await save('turning-choice');
  await page.locator('#section-filter').selectOption('Relationships');await edit('relationships','Hidden-section saved draft');await save('relationships');
  await page.locator('#section-filter').selectOption('Character arc');await action('review-drafts').click();
  assert.equal(await page.locator('input[name="review-field"]').count(),2);
  assert.equal(await page.locator('input[name="review-field"][value="relationships"]').count(),0);
  await page.locator('input[name="review-field"][value="goal"]').uncheck();
  await mutation(()=>action('confirm-review').click(),'/api/decisions/bulk-finalise');
  s=await stored();assert.equal(s.decisions['rudra-vashisht::goal'].status,'draft');assert.equal(s.decisions['rudra-vashisht::turning-choice'].status,'approved');assert.equal(s.decisions['rudra-vashisht::relationships'].approved,null);step('Exact-scope visible partial review excludes unchecked and hidden fields');

  await go('/characters');await action('add-entry').click();await page.locator('#entry-name').fill('QA character <script>');
  await page.locator('#entry-summary').fill('A disposable character idea, not canon.');await page.locator('#entry-links').selectOption(['rudra-vashisht']);
  const created=await mutation(()=>action('save-entry').click(),'/api/entities');const customId=created.entity_id;
  await page.locator('h1').filter({hasText:'QA character'}).waitFor();await action('edit-entry').click();await page.locator('#entry-name').fill('QA edited character');
  await mutation(()=>action('save-entry').click(),'/api/entities');
  await action('archive-prompt').click();await mutation(()=>action('confirm-archive').click(),'/api/archive');
  await page.locator('#show-archived').check();assert.ok(await page.locator(`[data-nav="/characters/${customId}"]`).count());
  await page.locator(`.entity-card[data-nav="/characters/${customId}"]`).click();await action('archive-prompt').first().click();await mutation(()=>action('confirm-archive').click(),'/api/archive');
  s=await stored();assert.ok(!s.archived.includes(customId));assert.equal(s.custom_entities.find(e=>e.id===customId).status,'proposal');step('Original draft creation, edit, links, archive and restore');

  await go('/artifacts/lakshya');await action('entity-export').click();
  const entityJSON=JSON.parse(await downloaded(()=>page.locator('#modal [data-action="export"][data-format="json"]').click()));
  assert.equal(entityJSON.scope,'entity');assert.equal(entityJSON.entity_id,'lakshya');
  const entityMD=await downloaded(()=>page.locator('#modal [data-action="export"][data-format="md"]').click());assert.match(entityMD,/DRAFT — not approved: A later draft/);assert.match(entityMD,/Read-only reference/);await action('close-modal').click();
  await go('/settings');const backupText=await downloaded(()=>page.locator('[data-action="export"][data-format="json"]').click());const snapshot=JSON.parse(backupText);
  assert.equal(snapshot.scope,'workspace');assert.ok(!backupText.includes(launch.key));
  await go('/characters/aadhya-sharma?tab=decisions');await page.locator('#section-filter').selectOption('Notes');await edit('notes','A later value to restore over');await save('notes');
  await go('/settings');await page.locator('#import-file').setInputFiles({name:'round-trip.json',mimeType:'application/json',buffer:Buffer.from(backupText)});await page.locator('#import-file-info').filter({hasText:'Selected:'}).waitFor();await page.locator('#import-mode').selectOption('restore');
  const beforeImport=await stored();await action('preview-import').click();await page.locator('.import-summary').waitFor();
  assert.equal(await action('confirm-import').isDisabled(),true);assert.match(await page.locator('.import-summary').textContent(),/decision changes/);
  assert.equal((await stored()).revision,beforeImport.revision);await action('close-modal').click();assert.equal((await stored()).revision,beforeImport.revision);
  await action('preview-import').click();await page.locator('#accept-approvals').check();
  await mutation(()=>action('confirm-import').click(),'/api/import/commit');s=await stored();assert.equal(s.decisions['aadhya-sharma::notes'].draft,malicious);assert.ok(s.history.length>snapshot.state.history.length);step('Entity/full JSON and Markdown downloads, import preview, explicit approval trust and restore round-trip');

  const session=await page.evaluate(()=>sessionStorage.getItem('ananta-author-session'));const page2=await context.newPage();page2.on('dialog',d=>d.accept());
  await page2.addInitScript(session=>sessionStorage.setItem('ananta-author-session',session),session);await go('/characters/aadhya-sharma?tab=decisions',page2);await page2.locator('#section-filter').selectOption('Notes');
  await go('/characters/aadhya-sharma?tab=decisions');await page.locator('#section-filter').selectOption('Notes');await edit('notes','Fresh tab value');await save('notes');
  await edit('notes','My stale-tab text',page2);const conflict=page2.waitForResponse(r=>r.url().endsWith('/api/decisions')&&r.request().method()==='POST');await page2.locator('[data-action="save-draft"]').click();assert.equal((await conflict).status(),409);
  await page2.locator('.toast.error').first().waitFor();assert.equal(await page2.locator('#answer-notes').inputValue(),'My stale-tab text');
  const oldRevision=await page2.evaluate(()=>state.revision);await action('refresh',page2).click();await page2.waitForFunction(rev=>state.revision>rev,oldRevision);assert.equal(await page2.locator('#answer-notes').inputValue(),'My stale-tab text');
  await save('notes',page2);await page2.close();await action('refresh').click();await page.waitForFunction(()=>state.decisions['aadhya-sharma::notes'].draft==='My stale-tab text');step('Stale-tab 409, refresh without text loss and explicit retry');

  await edit('notes','Kept during save failure');await page.route('**/api/decisions',route=>route.fulfill({status:500,contentType:'application/json',body:JSON.stringify({error:'Simulated disk write failure. Previous data retained.'})}));
  await page.locator('[data-action="save-draft"]').click();await page.locator('.toast.error').filter({hasText:'Simulated disk write failure. Previous data retained.'}).waitFor();
  assert.equal(await page.locator('#answer-notes').inputValue(),'Kept during save failure');assert.equal((await stored()).decisions['aadhya-sharma::notes'].draft,'My stale-tab text');
  await page.unroute('**/api/decisions');await save('notes');step('Visible failed-save error, retained local text and successful retry');

  await go('/settings');await page.locator('#import-file').setInputFiles({name:'invalid.json',mimeType:'application/json',buffer:Buffer.from('{broken')});await page.locator('.toast.error').filter({hasText:'This file is not valid JSON. No data was changed.'}).waitFor();
  await page.locator('#import-file').setInputFiles({name:'wrong.json',mimeType:'application/json',buffer:Buffer.from('{"format":"not-ananta"}')});await page.locator('#import-file-info').filter({hasText:'wrong.json'}).waitFor();await action('preview-import').click();await page.locator('.toast.error').filter({hasText:'Choose an ANANTA JSON backup, not an arbitrary JSON file.'}).waitFor();step('Invalid import files visibly rejected without a write');

  await go('/characters/rudra-vashisht');await page.locator('[data-tab="sources"]').click();await action('source').first().click();await page.locator('.source-pre').waitFor();
  await page.keyboard.press('Escape');assert.equal(await page.locator('#modal').isVisible(),false);
  const catalog=await (await context.request.get(base+'/api/catalog')).json();
  for(const kind of catalog.kind_ids){await go('/'+kind);assert.ok(await page.locator('.entity-card').count()>0);}
  for(const e of catalog.entities){await go(`/${e.kind}/${e.id}`);assert.equal(await page.locator('.hero-text h1').textContent(),e.name);}
  step(`All ${catalog.entities.length} deep-linked entry pages and all ${catalog.kind_ids.length} modules render`);

  const pages=['/','/characters','/characters/rudra-vashisht','/characters/ira-mishra?tab=decisions','/artifacts/lakshya?tab=decisions','/settings'];
  for(const width of [320,390,768,1024,1440]){
    await page.setViewportSize({width,height:900});for(const url of pages){await go(url);await noOverflow();}
  }
  await page.setViewportSize({width:390,height:844});await go('/');assert.equal(await page.locator('.sidebar').evaluate(n=>n.inert),true);
  await action('menu').click();assert.equal(await page.locator('.sidebar').evaluate(n=>n.inert),false);
  await page.keyboard.press('Escape');assert.equal(await page.locator('.sidebar').evaluate(n=>n.inert),true);assert.equal(await page.evaluate(()=>document.activeElement.dataset.action),'menu');
  await page.screenshot({path:path.join(output,'mobile.png'),fullPage:true});await page.setViewportSize({width:1440,height:1000});await go('/');await page.screenshot({path:path.join(output,'desktop.png'),fullPage:true});step('Five responsive widths, no horizontal overflow, mobile inert navigation and Escape focus return');

  const axeSource=await fs.readFile(path.join(modules,'axe-core/axe.min.js'),'utf8');const accessibility=[];
  for(const url of ['/','/characters/rudra-vashisht','/characters/ira-mishra?tab=decisions','/settings']){
    await go(url);await page.evaluate(axeSource);const result=await page.evaluate(async()=>axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21aa']}}));
    accessibility.push({url,violations:result.violations.map(v=>({id:v.id,impact:v.impact,help:v.help,nodes:v.nodes.map(n=>n.target)}))});
  }
  await fs.writeFile(path.join(output,'accessibility.json'),JSON.stringify(accessibility,null,2));
  const violations=accessibility.flatMap(r=>r.violations.map(v=>`${r.url}: ${v.id} (${v.impact})`));
  assert.deepEqual(violations,[],'Accessibility checks: '+violations.join('; '));step('WCAG A/AA automated scans on four representative pages');
  assert.deepEqual(errors,[],'Uncaught browser errors');assert.deepEqual(external,[],'Unexpected external network dependency');
  const final=await stored();await fs.writeFile(path.join(output,'before-restart.json'),JSON.stringify(final,null,2));
  await fs.writeFile(path.join(output,'result.json'),JSON.stringify({passed:true,steps,entity_pages:catalog.entities.length,widths:[320,390,768,1024,1440],page_errors:errors,external_requests:external,revision:final.revision},null,2));
  console.log(`Browser acceptance complete: ${steps.length} groups. Report in ${output}`);
}catch(error){await page.screenshot({path:path.join(output,'failure.png'),fullPage:true}).catch(()=>{});await fs.writeFile(path.join(output,'failure.txt'),String(error));throw error;}finally{await browser.close();}
