import {useState} from 'react';
import {Link} from 'react-router-dom';
import {askAssistant} from './api';

type Message={role:'assistant'|'user';text:string;mode?:'ai'|'catalog';ids?:string[]};
const starterIngredients=()=>{try{const saved=JSON.parse(sessionStorage.getItem('cookai-progress')||'{}');return Array.isArray(saved.ingredients)?saved.ingredients as string[]:[]}catch{return []}};

export default function AssistantPanel({variant}:{variant:'A'|'B'}){
 const [ingredients]=useState(starterIngredients);
 const [text,setText]=useState('');
 const [maxTime,setMaxTime]=useState('');
 const [category,setCategory]=useState('');
 const [messages,setMessages]=useState<Message[]>([{role:'assistant',text:'Привет! Напишите, что есть в холодильнике, сколько времени есть или какой рецепт хотите найти.'}]);
 const [busy,setBusy]=useState(false);
 const [error,setError]=useState('');
 const send=async(question=text)=>{
  const q=question.trim();if(!q||busy)return;
  setMessages(m=>[...m,{role:'user',text:q}]);setText('');setBusy(true);setError('');
  try{const result=await askAssistant({message:q,ingredients,...(maxTime?{max_prep_time_minutes:Number(maxTime)}:{}),...(category?{category}:{})});setMessages(m=>[...m,{role:'assistant',text:result.reply,mode:result.mode,ids:result.recipe_ids}])}
  catch(e){setError((e as Error).message)}finally{setBusy(false)}
 };
 return <section className="mt-7 rounded-3xl bg-[#eaf1e6] p-5 sm:p-6"><div className="flex items-center justify-between gap-2"><h2 className="text-xl font-bold">CookAI помощник</h2><span className="rounded-full bg-white px-3 py-1 text-xs font-semibold text-leaf">AI + каталог</span></div>
  <p className="mt-1 text-sm text-slate-600">Спросите о блюдах, времени приготовления или калориях.</p>
  <div aria-live="polite" className="mt-4 max-h-72 space-y-3 overflow-y-auto">{messages.map((m,i)=><div key={i} className={`max-w-[95%] rounded-2xl p-3 text-sm ${m.role==='user'?'ml-auto bg-leaf text-white':'bg-white'}`}><p>{m.text}</p>{m.mode&&<p className="mt-2 text-xs opacity-70">{m.mode==='ai'?'Ответ AI':'Ответ по каталогу'}</p>}{m.ids&&m.ids.length>0&&<div className="mt-2 flex flex-wrap gap-2">{m.ids.map(id=><Link key={id} to={`/${variant.toLowerCase()}/recipe/${id}`} className="underline">Открыть рецепт</Link>)}</div>}</div>)}</div>
  {error&&<p role="alert" className="mt-3 text-sm text-red-800">{error}</p>}
  <div className="mt-4 grid gap-2 sm:grid-cols-[1fr_1fr_2fr_auto]"><select aria-label="Assistant meal category" value={category} onChange={e=>setCategory(e.target.value)} className="min-h-11 rounded-xl border border-slate-300 bg-white px-3"><option value="">Any meal</option><option value="breakfast">Breakfast</option><option value="lunch">Lunch</option><option value="dinner">Dinner</option><option value="snack">Snack</option></select><select aria-label="Assistant time limit" value={maxTime} onChange={e=>setMaxTime(e.target.value)} className="min-h-11 rounded-xl border border-slate-300 bg-white px-3"><option value="">Any time</option><option value="15">Up to 15 min</option><option value="30">Up to 30 min</option><option value="45">Up to 45 min</option></select><input aria-label="Question for CookAI" value={text} onChange={e=>setText(e.target.value)} onKeyDown={e=>e.key==='Enter'&&send()} placeholder="Например: что быстро приготовить?" className="min-h-12 min-w-0 rounded-xl border border-slate-300 bg-white px-3"/><button disabled={busy} onClick={()=>send()} className="min-h-12 rounded-xl bg-leaf px-4 font-semibold text-white disabled:opacity-50">{busy?'…':'Спросить'}</button></div>
  </section>
}
