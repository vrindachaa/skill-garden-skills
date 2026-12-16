const test=require('node:test'),a=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),os=require('node:os'),{spawnSync}=require('node:child_process');const root=path.join(__dirname,'..'),cli=path.join(root,'bin','skill-garden.cjs');const run=(args,cwd=root)=>spawnSync(process.execPath,[cli,...args],{cwd,encoding:'utf8'});
test('research and brainstorming keep the user in charge and summarize in chat',()=>{
  const skill=name=>fs.readFileSync(path.join(root,'skills',name,'SKILL.md'),'utf8');
  const brain=skill('brainstorm'),research=skill('prior-artsy');
  for(const text of [brain,research]){
    a.match(text,/The user always decides\./);
    a.match(text,/Always summarize .* in the response/);
  }
  a.doesNotMatch(brain,/If a choice is reserved|^## Decision$/m);
  a.match(research,/Never recommend/);
  a.doesNotMatch(research,/which merits a trial|(?:^|\. )rank by fit|Ranking \+ recommendation|\*\*Rank for this decision/im);
});
test('prior-artsy installs a coverage map and a blank preferences file',()=>{
  const d=fs.mkdtempSync(path.join(os.tmpdir(),'garden-'));
  try{
    const r=run(['add','prior-artsy','--agent','codex'],d);a.equal(r.status,0,r.stderr);
    const dir=path.join(d,'.agents/skills/prior-artsy');
    const read=file=>fs.readFileSync(path.join(dir,file),'utf8');
    a.deepEqual(fs.readdirSync(dir).sort(),['SKILL.md','templates','user.md']);
    a.deepEqual(read('user.md').split(/\r?\n/).filter(Boolean),[
      '# Prior Artsy preferences','## Research scope','## Sources','## Presentation','## Saving results'
    ]);
    a.match(read('SKILL.md'),/templates\/coverage-map\.md/);
    for(const file of ['SKILL.md','templates/coverage-map.md']){
      for(const state of ['full','partial','demo','claimed','none','unknown'])a.ok(read(file).includes('`'+state+'`'),state);
    }
  }finally{fs.rmSync(d,{recursive:true,force:true})}
});
test('brainstorm installs only a blank preference template and preserves local edits',()=>{
  const d=fs.mkdtempSync(path.join(os.tmpdir(),'garden-'));
  try{
    const args=['add','brainstorm','--agent','hermes'];
    const r=run(args,d);a.equal(r.status,0,r.stderr);
    const skill=path.join(d,'.hermes/skills/brainstorm');
    a.deepEqual(fs.readdirSync(skill).sort(),['SKILL.md','user.md']);
    a.match(fs.readFileSync(path.join(skill,'SKILL.md'),'utf8'),/`user\.md`/);
    const prefs=path.join(skill,'user.md');
    a.deepEqual(fs.readFileSync(prefs,'utf8').split(/\r?\n/).filter(Boolean),[
      '# Brainstorm preferences','## Goals and audiences','## Must-haves and trade-offs',
      '## Growth and risk','## Decisions and approvals','## Communication','## Saving results'
    ]);
    fs.writeFileSync(prefs,'Prefer reversible pilots.');
    a.notEqual(run(args,d).status,0);a.equal(fs.readFileSync(prefs,'utf8'),'Prefer reversible pilots.');
  }finally{fs.rmSync(d,{recursive:true,force:true})}
});
for(const [agent,folder] of Object.entries({'claude-code':'.claude',codex:'.agents',hermes:'.hermes'}))test('installs gradebook and refuses overwrite: '+agent,()=>{const d=fs.mkdtempSync(path.join(os.tmpdir(),'garden-'));try{const args=['add','gradebook','--agent',agent];let r=run(args,d);a.equal(r.status,0,r.stderr);const f=path.join(d,folder,'skills/gradebook/scripts/gradebook.py');a.deepEqual(fs.readFileSync(f),fs.readFileSync(path.join(root,'skills/gradebook/scripts/gradebook.py')));fs.writeFileSync(f,'mine');a.notEqual(run(args,d).status,0);a.equal(fs.readFileSync(f,'utf8'),'mine')}finally{fs.rmSync(d,{recursive:true,force:true})}});
test('rejects unknown agents and paths without writing',()=>{const d=fs.mkdtempSync(path.join(os.tmpdir(),'garden-'));try{for(const args of [['add','../brainstorm','--agent','codex'],['add','brainstorm','--agent','other']])a.notEqual(run(args,d).status,0);a.deepEqual(fs.readdirSync(d),[])}finally{fs.rmSync(d,{recursive:true,force:true})}});
const browse=(input,cwd)=>spawnSync(process.execPath,[cli,'browse'],{input,cwd,encoding:'utf8',timeout:4000});
test('browse filters, inspects, and plants a selected skill only after confirmation',()=>{const d=fs.mkdtempSync(path.join(os.tmpdir(),'garden-'));try{const r=browse('/brainstorm\n1\n2\ny\n',d);a.equal(r.status,0,r.stderr);a.match(r.stdout,/Take a cutting/);a.match(r.stdout,/brainstorm/);a.ok(fs.existsSync(path.join(d,'.agents/skills/brainstorm/SKILL.md')))}finally{fs.rmSync(d,{recursive:true,force:true})}});
test('empty confirmation, quit, and EOF never install',()=>{for(const input of ['/gradebook\n1\n1\n\nq\n','/gradebook\n1\n1\n','q\n']){const d=fs.mkdtempSync(path.join(os.tmpdir(),'garden-'));try{a.equal(browse(input,d).status,0);a.deepEqual(fs.readdirSync(d),[])}finally{fs.rmSync(d,{recursive:true,force:true})}}});
test('illustrates a garden on entry and a botanical specimen on selection',()=>{const r=browse('/brainstorm\n1\nq\n',root);a.equal(r.status,0);a.match(r.stdout,/AFTER RAIN/);a.match(r.stdout,/Cosmos/);a.match(r.stdout,/[▀⠁-⣿]/u);a.doesNotMatch(r.stdout,/\x1b\[/)});
test('a planted specimen grows through distinct frames and motion can be disabled',()=>{const {frames,canAnimate}=require('../bin/bloom.cjs');const f=frames('brainstorm',35,false);a.ok(f.length>5);a.notEqual(f[0],f.at(-1));a.match(f.at(-1),/Cosmos/);a.equal(canAnimate({isTTY:true,columns:80,rows:24},{SK_GARDEN_MOTION:'off'}),false);a.equal(canAnimate({isTTY:false},{}),false);a.equal(canAnimate({isTTY:true,columns:80,rows:24},{}),true)});
test('all four species share a bloom phase and settle exactly into the menu art at every size',()=>{const {plate}=require('../bin/plates.cjs');for(const [cols,rows] of [[30,10],[44,17],[64,17],[94,17]]){const draw=growth=>plate({cols,rows,color:true,growth}).join('\n');for(const c of ['232;108;132','248;163;183','250;172;99','175;151;224']){a.ok(!draw(0).includes(c));a.ok(draw(.75).includes(c),'missing concurrent flower '+c)}a.equal(draw(1),draw(null))}});
test('search uses launch directory, searches names and descriptions, and keeps local-only skills read-only',()=>{const d=fs.mkdtempSync(path.join(os.tmpdir(),'garden-search-'));try{const one=path.join(d,'one'),two=path.join(d,'two');fs.mkdirSync(two);for(const [base,slug] of [['.claude','local-leaf'],['.hermes','local-leaf'],['.agents','brainstorm']]){const here=path.join(one,base,'skills','category',slug);fs.mkdirSync(here,{recursive:true});fs.writeFileSync(path.join(here,'SKILL.md'),`---\nname: ${slug}\ndescription: >-\n  Examine a moonlit\n  canopy.\n---\nPrivate body, not indexed.`)}let r=run(['search','moonlit','canopy'],one);a.equal(r.status,0,r.stderr);a.equal(r.stdout.match(/local-leaf/g)?.length,1);a.match(r.stdout,/brainstorm/);a.match(r.stdout,/claude-code/);a.match(r.stdout,/hermes/);a.doesNotMatch(run(['search','moonlit'],two).stdout,/local-leaf/);a.doesNotMatch(run(['search','Private body'],one).stdout,/local-leaf/);a.match(run(['search','prompt-optimizer'],one).stdout,/published/);r=browse('/moonlit canopy\nlocal-leaf\nq\n',one);a.match(r.stdout,/Project skill · local-leaf/);a.doesNotMatch(r.stdout,/Choose agent/);a.notEqual(run(['add','local-leaf','--agent','codex'],one).status,0)}finally{fs.rmSync(d,{recursive:true,force:true})}});
test('folder suggestions use the selected directory, filter on typing, and descend on tab',()=>{const {suggest}=require('../bin/folders.cjs');const d=fs.mkdtempSync(path.join(os.tmpdir(),'garden-folders-'));try{for(const n of ['Design Lab','Desk','Other','Design Lab/Notes'])fs.mkdirSync(path.join(d,n));fs.writeFileSync(path.join(d,'Desktop.txt'),'');a.deepEqual(suggest(d,'des').map(x=>x.name),['Design Lab','Desk']);a.deepEqual(suggest(d,'Design Lab/n').map(x=>x.name),['Notes']);a.deepEqual(suggest(d,'missing/'),[])}finally{fs.rmSync(d,{recursive:true,force:true})}});
test('lists only the reviewed release editions',()=>{const r=run(['list']);a.equal(r.status,0,r.stderr);a.deepEqual(r.stdout.trim().split(/\r?\n/),fs.readdirSync(path.join(root,'skills')).sort());a.doesNotMatch(r.stdout,/blender/)});
test('browse menu lines never reach full terminal width (deferred wrap differs on macOS)',()=>{const r=browse('/'+'x'.repeat(200)+'\nq\n',root);a.equal(r.status,0,r.stderr);a.match(r.stdout,/No matches/);const lines=r.stdout.split(/\r?\n/).filter(l=>!l.startsWith('/xxx')&&!l.includes('›'));for(const line of lines)a.ok([...line].length<=89,'line too wide');a.ok(lines.some(l=>l.includes('cuttings')&&[...l].length===89))});
test('opening animation trims full-width lines and restores the cursor',async()=>{const {playMenu,visibleWidth}=require('../bin/bloom.cjs');const writes=[];const out={isTTY:true,columns:40,rows:30,write:s=>writes.push(s)};const settled=['x'.repeat(60),'short'];await playMenu(g=>g===null?settled:['y'.repeat(60),'grow '+g],out,{});const joined=writes.join('');a.match(joined,/\x1b\[\?25l/);a.match(joined,/\x1b\[\?25h/);a.ok(joined.includes('\x1b[2F'));a.ok(joined.includes('x'.repeat(39)));a.ok(!joined.includes('x'.repeat(40)));for(const chunk of writes)for(const line of chunk.split('\r\n'))a.ok(visibleWidth(line)<=39,JSON.stringify(line))});
test('opening animation falls back to a single static frame on a short terminal',async()=>{const {playMenu}=require('../bin/bloom.cjs');const writes=[];const out={isTTY:true,columns:80,rows:5,write:s=>writes.push(s)};await playMenu(()=>['a','b','c'],out,{});a.equal(writes.length,1);a.match(writes[0],/^a\r\nb\r\nc\r\n$/)});
