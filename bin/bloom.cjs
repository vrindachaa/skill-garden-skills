'use strict';
const {plate,species}=require('./plates.cjs');
const canAnimate=(out,env)=>Boolean(out.isTTY&&out.columns>=36&&out.rows>=16&&!env.CI&&env.TERM!=='dumb'&&!/^(off|0|false)$/i.test(env.SK_GARDEN_MOTION||''));
function frames(slug,cols,color){const flower=species(slug)||'Rose';return Array.from({length:18},(_,i)=>['  AFTER RAIN  /  '+flower,...plate({cols,rows:10,color,flower,growth:i/17})].join('\n'))}
// Measuring lines: count code points with CSI sequences stripped. Braille art
// and dingbats are one code point each; ANSI colour codes are zero width.
const ANSI_GLOBAL=/\x1b\[[0-9;?]*[ -/]*[@-~]/g;
function visibleWidth(s){return [...String(s).replace(ANSI_GLOBAL,'')].length}
// Trim to at most `max` visible code points, keeping ANSI sequences intact and
// appending a reset when colour was present so a cut line cannot bleed colour.
function truncateVisible(s,max){
 const str=String(s);
 if(max<=0)return '';
 if(visibleWidth(str)<=max)return str;
 const re=/\x1b\[[0-9;?]*[ -/]*[@-~]/g;
 let out='',seen=0,last=0,m;
 const take=(seg)=>{for(const ch of seg){if(seen>=max)return false;out+=ch;seen++}return true};
 while((m=re.exec(str))!==null){
   if(!take(str.slice(last,m.index)))break;
   out+=m[0];last=re.lastIndex;
   if(seen>=max)break;
 }
 if(seen<max)take(str.slice(last));
 return out+(/\x1b\[/.test(out)?'\x1b[0m':'');
}
// The last animation frame IS the interactive menu; never erase it or rescale the bed.
// Never emit a line as wide as the terminal: at exactly `columns` cells the
// deferred-wrap behaviour differs between terminals (macOS Terminal/iTerm2 vs
// Windows Terminal), so a following newline may or may not wrap first. That
// desyncs the cursor-up redraw (rows drift, animation smears instead of
// playing in place). Trimming to columns-1 makes every line exactly one row
// on every terminal, with no platform special-casing.
async function playMenu(compose,out=process.stdout,env=process.env){
 const cols=out.columns||80;
 const maxLine=Math.max(1,cols-1);
 const fit=lines=>lines.map(l=>truncateVisible(l,maxLine));
 const settled=fit(compose(null));
 const rows=settled.length;
 if(!canAnimate(out,env)||out.rows<rows+2){out.write(settled.join('\r\n')+'\r\n');return}
 out.write('\x1b[?25l');
 try{
  for(let i=0;i<18;i++){
   if(out.columns!==cols||out.rows<rows+2){out.write(settled.join('\r\n')+'\r\n');return}
   out.write((i?'\x1b['+rows+'F':'')+(i===17?settled:fit(compose(i/17))).join('\r\n')+'\r\n');
   if(i!==17)await new Promise(r=>setTimeout(r,54));
  }
 }finally{out.write('\x1b[?25h')}
}
module.exports={frames,canAnimate,playMenu,visibleWidth,truncateVisible};
