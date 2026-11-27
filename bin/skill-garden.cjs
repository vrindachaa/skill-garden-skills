#!/usr/bin/env node
'use strict';
const fs=require('node:fs'),path=require('node:path');
const manifest=require('../package.json');
const slugs=[...new Set(manifest.files.filter(s=>/^skills\/[a-z0-9-]+\/SKILL\.md$/.test(s)).map(s=>s.split('/')[1]))].sort();
const argv=process.argv.slice(2);let project=process.cwd();const pi=argv.indexOf('--project');
if(pi>=0){const value=argv[pi+1];if(!value||value.startsWith('--')){console.error('--project requires a directory');process.exit(1)}project=path.resolve(project,value);argv.splice(pi,2)}
const [action,...args]=argv;
const destinations=new Map([['claude-code','.claude'],['codex','.agents'],['hermes','.hermes']]);
const usage='sk-garden browse   (interactive field guide)\nsk-garden search [terms] [--project <directory>]\nsk-garden browse --pick-dir\nsk-garden list\nsk-garden add <skill> --agent <claude-code|codex|hermes>';
async function add(options) {
  const [slug,flag,agent]=options;
  if(options.length!==3 || flag!=='--agent' || !destinations.has(agent) || !slugs.includes(slug)) throw Error(usage);
  let base=fs.realpathSync(project);
  for(const part of [destinations.get(agent),'skills']) {
    base=path.join(base,part);
    try{fs.mkdirSync(base)}catch(e){if(e.code!=='EEXIST')throw e}
    const stat=fs.lstatSync(base);if(stat.isSymbolicLink()||!stat.isDirectory())throw Error('Not a real directory: '+base);
  }
  const dest=path.join(base,slug),prefix=`skills/${slug}/`;
  fs.mkdirSync(dest); // Exclusive: never touch a pre-existing directory.
  try{for(const file of manifest.files.filter(f=>f.startsWith(prefix))) {
    const to=path.join(dest,file.slice(prefix.length));fs.mkdirSync(path.dirname(to),{recursive:true});
    fs.copyFileSync(path.join(__dirname,'..',file),to,fs.constants.COPYFILE_EXCL);
  }}catch(e){fs.rmSync(dest,{recursive:true,force:true});throw e}
  console.log('Installed '+slug+' in '+dest);
  if(agent==='hermes')console.log('Hermes project skills require a Git checkout. Review the skill, then run hermes skills trust from that project if needed.');
}
async function main(){
 const {discover,search,origin}=require('./catalog.cjs');const options={slugs,destinations,files:manifest.files};
 if(action==='search'){if(!fs.statSync(project).isDirectory())throw Error('Not a directory');const matches=search(discover(options,project),args.join(' '));console.log(matches.length?matches.map(i=>`${i.name}  [${origin(i)}]  ${i.desc}`).join('\n'):'No matching skills.');return}
 if((!action&&process.stdin.isTTY&&process.stdout.isTTY)||(action==='browse'&&(args.length===0||(args.length===1&&args[0]==='--pick-dir')))){
   if(!fs.statSync(project).isDirectory())throw Error('Not a directory');let pick=args.includes('--pick-dir'),opening=true;
   do{if(pick){const next=await require('./folders.cjs').pickFolder(project);if(next)project=next;else if(opening)return}const result=await require('./browse.cjs')({...options,skills:discover(options,project),project,install:add,version:manifest.version,opening});opening=false;pick=result==='pick-directory'}while(pick);return
 }
 if(action==='list'&&!args.length)console.log(slugs.join('\n'));else if(action==='add')return add(args);else if(!action||action==='--help')console.log(usage);else throw Error(usage)
}
main().catch(e=>{console.error(e.code==='EEXIST'?'Already exists; no files overwritten.':e.message);process.exitCode=1});
