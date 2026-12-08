'use strict';
const fs=require('node:fs'), path=require('node:path'), readline=require('node:readline');
// A line-based interface works in a small terminal, with a screen reader, or via stdin.
module.exports=async function browse({skills,destinations,project,install,version,opening}) {
 const color=Boolean(process.stdout.isTTY)&&!('NO_COLOR' in process.env)&&process.env.TERM!=='dumb';
 const {plate,species}=require('./plates.cjs');
 const {truncateVisible}=require('./bloom.cjs');
 const width=()=>Math.max(18,Math.min(130,process.stdout.columns||90));
 const green=s=>color?`\x1b[38;5;115m${s}\x1b[0m`:s;
 const {search,origin,clean}=require('./catalog.cjs');
 const io=readline.createInterface({input:process.stdin,output:process.stdout,crlfDelay:Infinity});const lines=io[Symbol.asyncIterator]();io.on('SIGINT',()=>io.close());
 async function ask(prompt){process.stdout.write(green(prompt+' › '));const r=await lines.next();return r.done?null:r.value.trim();}
 const quit=v=>v===null||v.toLowerCase()==='q';let query='';

 console.log('\n'+green('  ❧  SKILL GARDEN')+`   /   field guide v${version}`);
 try{while(true){let choices=search(skills,query);const wide=width()>=72, col=wide?width()-36:width()-4;const kind=choices.length===1?species(choices[0].name):null;const draw=growth=>plate({cols:col,rows:wide?17:10,color,flower:kind,growth});const labels=['AFTER RAIN  /  '+(kind||'NOCTURNE I'),`${choices.length} of ${skills.length} cuttings${query?' · '+query:''}`,'',...choices.map((s,i)=>String(i+1).padStart(2,' ')+'  '+(s.local.length?'• ':'')+s.name)];
 const compose=growth=>{const art=draw(growth);const lines=wide?Array.from({length:Math.max(art.length,labels.length)},(_,i)=>' '+(art[i]||' '.repeat(col))+'  '+(i===0?green(labels[i]):labels[i]||'')):art.map(row=>' '+row);return lines.map(l=>truncateVisible(l,width()-1))};
 if(opening){opening=false;await require('./bloom.cjs').playMenu(compose)}else console.log(compose(null).join('\n'));if(!wide)console.log(labels.join('\n'));if(!choices.length)console.log('  No matches. Type / to clear the filter.');let pick=await ask('\n  Number or name · /search · :cd folder picker · q quit');if(quit(pick))return;if(pick===':cd')return 'pick-directory';if(pick.startsWith('/')){query=pick.slice(1).toLowerCase();continue}let s=/^\d+$/.test(pick)?choices[Number(pick)-1]:choices.find(s=>s.name===pick);if(!s){console.log('  Choose a listed flower or type / followed by a search.');continue}
 if(s.local.length){console.log('\n  Project skill · '+s.name+'  ['+origin(s)+']');for(const l of s.local)console.log('  '+l.file+(l.desc?' — '+l.desc:''));if(!s.published){const back=await ask('  Enter back · q quit');if(quit(back))return;continue}}
 const specimen=species(s.name);console.log('\n  SPECIMEN  /  '+specimen);for(const row of plate({cols:Math.min(width()-4,50),rows:12,flower:specimen,color}))console.log('  '+row);
 console.log('\n'+green('  Take a cutting · '+s.name)+'\n  '+s.desc+'\n  '+s.count+' packaged file'+(s.count===1?'':'s')+'\n');const agents=[...destinations.keys()];agents.forEach((a,i)=>console.log(`  ${i+1}   ${a}`));let choice=await ask('  Choose agent · Enter back · q quit');if(quit(choice))return;if(!choice)continue;let agent=agents.find(a=>a===choice)||(/^\d+$/.test(choice)?agents[Number(choice)-1]:null);if(!agent){console.log('  Unknown agent. Nothing installed.');continue}
 let target=path.join(project,destinations.get(agent),'skills',s.name);console.log('\n  '+clean(target));if(fs.existsSync(target)){console.log('  Already planted here. Nothing overwritten.');continue}let ok=await ask('  Install into this project? [y/N]');if(quit(ok))return;if(!/^(y|yes)$/i.test(ok)){console.log('  No changes.');continue}await install([s.name,'--agent',agent]);return;
 }}finally{io.close()}
};
