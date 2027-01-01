/* Isolated, synthetic PostgreSQL authorization regression. No DB URLs or keys.
 * Run with NAYA_PGLITE_MODULE pointing to @electric-sql/pglite@0.5.16 dist/index.js.
 * This is a direct role/privilege test, not Supabase Auth/API or independent review. */
import {readFileSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
import assert from 'node:assert/strict';
const modulePath=process.env.NAYA_PGLITE_MODULE;
if(!modulePath) throw new Error('Set NAYA_PGLITE_MODULE to the isolated PGlite module');
const {PGlite}=await import(pathToFileURL(modulePath).href);
const sql=readFileSync(new URL('../supabase/review/gt039_pi_direct_write_containment.sql',import.meta.url),'utf8');
const names=['work_items','project_intel_items'];
let count=0;
function check(name,actual,expected){assert.deepEqual(actual,expected,name);console.log('PASS',name);count++;}
async function fixture(){
 const db=await PGlite.create();
 await db.exec('CREATE ROLE anon; CREATE ROLE authenticated; CREATE ROLE service_role BYPASSRLS;');
 for(const t of names){
  await db.exec(`CREATE TABLE public.${t}(id integer PRIMARY KEY,project_id uuid NOT NULL,item_key text NOT NULL,title text NOT NULL,state text NOT NULL);
  ALTER TABLE public.${t} ENABLE ROW LEVEL SECURITY;
  GRANT ALL ON public.${t} TO anon,authenticated,service_role;
  INSERT INTO public.${t} VALUES(1,'11111111-1111-4111-8111-111111111111','synthetic','original','queued');`);
  for(const r of ['anon','authenticated']) await db.exec(`CREATE POLICY ${t}_sel_${r} ON public.${t} FOR SELECT TO ${r} USING(true);
  CREATE POLICY ${t}_ins_${r} ON public.${t} FOR INSERT TO ${r} WITH CHECK(true);
  CREATE POLICY ${t}_upd_${r} ON public.${t} FOR UPDATE TO ${r} USING(true) WITH CHECK(true);
  CREATE POLICY ${t}_del_${r} ON public.${t} FOR DELETE TO ${r} USING(true);`);
 }
 return db;
}
async function as(db,role,q){await db.exec(`SET ROLE ${role}`);try{return await db.query(q)}finally{await db.exec('RESET ROLE')}}
async function denied(db,role,q){try{await as(db,role,q);return false}catch(e){if(e.code!=='42501')throw e;return true}}
async function verify(db){
 for(const t of names){
  for(const r of ['anon','authenticated']){
   check(`${t} ${r} preserved read`,(await as(db,r,`SELECT title FROM public.${t} ORDER BY id`)).rows,[{title:'original'}]);
   for(const [verb,q] of [
    ['INSERT',`INSERT INTO public.${t} VALUES(2,'22222222-2222-4222-8222-222222222222','other','fake','done_proven')`],
    ['UPDATE',`UPDATE public.${t} SET state='done_proven' WHERE id=1`],
    ['DELETE',`DELETE FROM public.${t} WHERE id=1`],
    ['TRUNCATE',`TRUNCATE public.${t}`],
   ]) check(`${t} ${r} ${verb} refused`,await denied(db,r,q),true);
  }
  check(`${t} service update`,(await as(db,'service_role',`UPDATE public.${t} SET state='verifying' WHERE id=1 RETURNING state`)).rows,[{state:'verifying'}]);
  check(`${t} service create`,(await as(db,'service_role',`INSERT INTO public.${t} VALUES(2,'22222222-2222-4222-8222-222222222222','other','second','queued') RETURNING id`)).rows,[{id:2}]);
  check(`${t} service delete`,(await as(db,'service_role',`DELETE FROM public.${t} WHERE id=2 RETURNING id`)).rows,[{id:2}]);
  check(`${t} service original remains`,(await as(db,'service_role',`SELECT state FROM public.${t}`)).rows,[{state:'verifying'}]);
 }
}
const db=await fixture();
try{
 for(const t of names){
  check(`RED CONTROL ${t} anonymous baseline mutation succeeds`,(await as(db,'anon',`UPDATE public.${t} SET title='baseline' RETURNING title`)).rows,[{title:'baseline'}]);
  await as(db,'service_role',`UPDATE public.${t} SET title='original'`);
 }
 await db.exec(sql);await verify(db);
 await db.exec(sql);await verify(db); // reapply safely
}finally{await db.close()}
for(const [label,inject,expected] of [
 ['inherited column grant','CREATE ROLE column_writer; GRANT UPDATE (title) ON public.work_items TO column_writer; GRANT column_writer TO authenticated','residual column privilege'],
 ['unknown write policy','CREATE POLICY unexpected ON public.work_items FOR ALL TO authenticated USING(true) WITH CHECK(true)','unexpected client mutation policy'],
 ['inherited grant','CREATE ROLE unexpected; GRANT UPDATE ON public.work_items TO unexpected; GRANT unexpected TO anon','residual table privilege'],
]){
 const d=await fixture();try{await d.exec(inject);let msg='';try{await d.exec(sql)}catch(e){msg=e.message;await d.exec('ROLLBACK')};check(`DRIFT CONTROL ${label} aborts`,msg.includes(expected),true);check(`DRIFT CONTROL ${label} transaction rolled back`,(await as(d,'anon','UPDATE public.project_intel_items SET title=\'still-baseline\' RETURNING title')).rows,[{title:'still-baseline'}]);}finally{await d.close()}
}
console.log(`SUMMARY ${count} assertions PASS; local synthetic PGlite; no production or Supabase API tests`);
