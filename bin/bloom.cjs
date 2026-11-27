'use strict';
const {plate,species}=require('./plates.cjs');
const canAnimate=(out,env)=>Boolean(out.isTTY&&out.columns>=36&&out.rows>=16&&!env.CI&&env.TERM!=='dumb'&&!/^(off|0|false)$/i.test(env.SK_GARDEN_MOTION||''));
function frames(slug,cols,color){const flower=species(slug)||'Rose';return Array.from({length:18},(_,i)=>['  AFTER RAIN  /  '+flower,...plate({cols,rows:10,color,flower,growth:i/17})].join('\n'))}
// The last animation frame IS the interactive menu; never erase it or rescale the bed.
async function playMenu(compose,out=process.stdout,env=process.env){
 const settled=compose(null);const rows=settled.length,cols=out.columns;
 if(!canAnimate(out,env)||out.rows<rows+2){out.write(settled.join('\n')+'\n');return}
 for(let i=0;i<18;i++){
   if(out.columns!==cols||out.rows<rows+2){out.write(settled.join('\n')+'\n');return}
   out.write((i?'\x1b['+rows+'F':'')+(i===17?settled:compose(i/17)).join('\n')+'\n');
   if(i!==17)await new Promise(r=>setTimeout(r,54));
 }
}
module.exports={frames,canAnimate,playMenu};
