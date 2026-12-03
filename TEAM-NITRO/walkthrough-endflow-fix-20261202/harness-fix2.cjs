/* TEAM3 FIX2 harness — runs the ACTUAL patched saveWalkToVault extracted
   from portal.html, citizen simulated from stored state only. */
const fs = require('fs');
const portal = fs.readFileSync(__dirname + '/../portal.html', 'utf8');
function extractFunc(src, marker){ const i=src.indexOf(marker); if(i<0) throw new Error('nf '+marker);
  const open=src.indexOf('{',i); let d=0,j=open;
  for(;j<src.length;j++){ if(src[j]==='{')d++; else if(src[j]==='}'){d--; if(!d){j++;break;}} }
  return src.slice(i,j); }
function extractBalanced(src, marker, oc, cc){ const i=src.indexOf(marker); if(i<0) throw new Error('nf '+marker);
  const open=src.indexOf(oc,i); let d=0,j=open;
  for(;j<src.length;j++){ if(src[j]===oc)d++; else if(src[j]===cc){d--; if(!d){j++;break;}} }
  return src.slice(i,j); }
const QUESTIONS = eval(extractBalanced(portal,'var QUESTIONS = [','[',']').replace(/^var QUESTIONS = /,''));
const saveSrc = extractFunc(portal,'function saveWalkToVault(){');
const results=[]; const check=(n,c,d)=>{results.push(c);console.log((c?'PASS':'FAIL')+'  '+n+(d?'  — '+d:''));};
const posts=[];
const fetchStub=(url,opts)=>{ if(String(url).includes('/identity.html')) return Promise.resolve({ok:true,text:()=>Promise.resolve("var SB_ANON_KEY = 'harness-key';")});
  posts.push(JSON.parse(opts.body)); return Promise.resolve({ok:true}); };
const store={nayanet_smart_name:'Endflow Check One', nayanet_smart_alias:'endflowchk20261202x1'};
const ls={getItem:k=>(k in store?store[k]:null), setItem:(k,v)=>{store[k]=String(v);}, removeItem:k=>{delete store[k];}};
const S={alias:'endflowchk20261202x1', topics:[], reveal:null, answers:{
  live:'Country: Canada\nProvince or state: Ontario\nCity: Toronto', country:'Canada', province:'Ontario', city:'Toronto',
  skills:'ENDFLOW-Skill-Picker', industry:'Community',
  skillselse:'ENDFLOW-Skill-One, ENDFLOW-Skill-Two, ENDFLOW-Skill-Three, ENDFLOW-Skill-Four, ENDFLOW-Skill-Five',
  sports:'Favorite sport — the type: ENDFLOW-Sport\nFavorite sports team: ENDFLOW-Team', sport:'ENDFLOW-Sport', team:'ENDFLOW-Team',
  describe:'Female', gender:'Female', ethnicity:'ENDFLOW-Ethnicity',
  motto:'ENDFLOW-MOTTO-1202', benefit:'ENDFLOW-BENEFIT-1202' }};
const windowStub={location:{search:'?walk=1'}};
const fn=new Function('S','QUESTIONS','window','localStorage','fetch','URLSearchParams', saveSrc+'\nreturn saveWalkToVault;');
fn(S,QUESTIONS,windowStub,ls,fetchStub,URLSearchParams)();
(async()=>{ for(let i=0;i<30;i++) await new Promise(r=>setImmediate(r));
  const byId={}; posts.forEach(p=>byId[p.ib_id]=p);
  const A='IB-VAULT-endflowchk20261202x1-F-';
  check('F-province row', byId[A+'province'] && byId[A+'province'].nutshell==='Ontario', JSON.stringify(byId[A+'province']||null));
  check('F-city row', byId[A+'city'] && byId[A+'city'].nutshell==='Toronto');
  check('F-industry row', byId[A+'industry'] && byId[A+'industry'].nutshell==='Community');
  check('F-skills (picker) row', byId[A+'skills'] && byId[A+'skills'].nutshell==='ENDFLOW-Skill-Picker');
  ['One','Two','Three','Four','Five'].forEach((w,i)=> check('F-skill'+(i+1)+' from skillselse', byId[A+'skill'+(i+1)] && byId[A+'skill'+(i+1)].nutshell==='ENDFLOW-Skill-'+w, JSON.stringify(byId[A+'skill'+(i+1)]||null)));
  check('F-sport / F-team rows', byId[A+'sport'] && byId[A+'sport'].nutshell==='ENDFLOW-Sport' && byId[A+'team'] && byId[A+'team'].nutshell==='ENDFLOW-Team');
  check('F-gender / F-ethnicity rows', byId[A+'gender'] && byId[A+'gender'].nutshell==='Female' && byId[A+'ethnicity'] && byId[A+'ethnicity'].nutshell==='ENDFLOW-Ethnicity');
  check('F-identity row (fix18 shape)', byId[A+'identity'] && JSON.parse(byId[A+'identity'].nutshell).name==='Endflow Check One');
  check('summary rows still written (motto)', posts.some(p=>p.title==="What's your motto?" && p.nutshell==='ENDFLOW-MOTTO-1202'));
  check('all rows citizen-save pattern', posts.every(p=>p.author==='endflowchk20261202x1' && p.source==='vault-citizen-save'), posts.length+' posts');
  console.log('\nFIX2 HARNESS: '+results.filter(Boolean).length+'/'+results.length+' PASS');
  process.exit(results.every(Boolean)?0:1);
})();
