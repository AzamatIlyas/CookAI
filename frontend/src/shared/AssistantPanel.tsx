import {useEffect,useRef,useState} from 'react';
import {Link} from 'react-router-dom';
import {askAssistant} from './api';
import {localizedFoodWord,localizeMessage,useLanguage} from './LanguageContext';
import RichText from './RichText';

type Message={role:'assistant'|'user';text:string;mode?:'ai'|'catalog';ids?:string[]};

export default function AssistantPanel({variant,ingredients,onTrialUsage,allergensToAvoid=[],dietaryPreferences=[]}:{variant:'A'|'B';ingredients:string[];onTrialUsage?:(remaining:number|null)=>void;allergensToAvoid?:string[];dietaryPreferences?:string[]}){
 const {language,tr}=useLanguage();
 const [text,setText]=useState('');
 const [maxTime,setMaxTime]=useState('');
 const [category,setCategory]=useState('');
 const [messages,setMessages]=useState<Message[]>([{role:'assistant',text:tr('Hi! Tell me what ingredients you have, how much time you have, or what you would like to cook.','Здравствуйте! Напишите, какие продукты у вас есть, сколько времени на готовку или что вы хотите приготовить.')}]);
 const [busy,setBusy]=useState(false);
 const [error,setError]=useState('');
 const messagesContainer=useRef<HTMLDivElement>(null);
 useEffect(()=>{setMessages(current=>current.length===1&&current[0].role==='assistant'&&!current[0].mode?[{...current[0],text:tr('Hi! Tell me what ingredients you have, how much time you have, or what you would like to cook.','Здравствуйте! Напишите, какие продукты у вас есть, сколько времени на готовку или что вы хотите приготовить.')}]:current)},[language]);
 useEffect(()=>{const container=messagesContainer.current;if(container)container.scrollTo({top:container.scrollHeight,behavior:'smooth'})},[messages,busy]);
 const send=async(question=text)=>{
  const q=question.trim();if(!q||busy)return;
  setMessages(m=>[...m,{role:'user',text:q}]);setText('');setBusy(true);setError('');
  try{const result=await askAssistant({message:q,language,ingredients,...(maxTime?{max_prep_time_minutes:Number(maxTime)}:{}),...(category?{category}:{}),allergens_to_avoid:allergensToAvoid,dietary_preferences:dietaryPreferences});onTrialUsage?.(result.trial_remaining);setMessages(m=>[...m,{role:'assistant',text:result.reply,mode:result.mode,ids:result.recipe_ids}])}
  catch(e){setError((e as Error).message)}finally{setBusy(false)}
 };
 return <section className="mt-7 rounded-3xl bg-[#eaf1e6] p-5 sm:p-6"><div className="flex items-center justify-between gap-2"><h2 className="text-xl font-bold">{tr('CookAI assistant','Помощник CookAI')}</h2><span className="rounded-full bg-white px-3 py-1 text-xs font-semibold text-leaf">AI + {tr('recipes','рецепты')}</span></div>
  <p className="mt-1 text-sm text-slate-600">{tr('Ask about dishes, cooking time, or calories.','Спросите о блюдах, времени приготовления или калорийности.')}</p>
  <div ref={messagesContainer} aria-live="polite" className="mt-4 max-h-72 space-y-3 overflow-y-auto">{messages.map((m,i)=><div key={i} className={`max-w-[95%] rounded-2xl p-3 text-sm ${m.role==='user'?'ml-auto bg-leaf text-white':'bg-white'}`}>{m.role==='assistant'?<RichText text={m.text}/>:<p>{m.text}</p>}{m.mode&&<p className="mt-2 text-xs opacity-70">{m.mode==='ai'?tr('AI response','Ответ ИИ'):tr('Catalog response','Ответ по каталогу')}</p>}{m.ids&&m.ids.length>0&&<div className="mt-2 flex flex-wrap gap-2">{m.ids.map(id=><Link key={id} to={`/${variant.toLowerCase()}/recipe/${id}`} className="underline">{tr('Open recipe','Открыть рецепт')}</Link>)}</div>}</div>)}{busy&&<p role="status" className="rounded-2xl bg-white p-3 text-sm text-slate-600">{tr('CookAI is thinking…','CookAI обдумывает ответ…')}</p>}</div>
  {error&&<p role="alert" className="mt-3 text-sm text-red-800">{localizeMessage(error,language)} {error.includes('Create an account')&&<Link to="/register" className="font-bold underline">{tr('Create account','Создать аккаунт')}</Link>}</p>}
  <div className="mt-4 grid gap-2 sm:grid-cols-[1fr_1fr_2fr_auto]"><select aria-label={tr('Assistant meal category','Категория блюда для помощника')} value={category} onChange={e=>setCategory(e.target.value)} className="min-h-11 rounded-xl border border-slate-300 bg-white px-3"><option value="">{tr('Any meal','Любой приём пищи')}</option><option value="breakfast">{localizedFoodWord('breakfast',language)}</option><option value="lunch">{localizedFoodWord('lunch',language)}</option><option value="dinner">{localizedFoodWord('dinner',language)}</option><option value="snack">{localizedFoodWord('snack',language)}</option></select><select aria-label={tr('Assistant time limit','Ограничение времени для помощника')} value={maxTime} onChange={e=>setMaxTime(e.target.value)} className="min-h-11 rounded-xl border border-slate-300 bg-white px-3"><option value="">{tr('Any time','Любое время')}</option><option value="15">{tr('Up to 15 min','До 15 мин')}</option><option value="30">{tr('Up to 30 min','До 30 мин')}</option><option value="45">{tr('Up to 45 min','До 45 мин')}</option></select><input aria-label={tr('Question for CookAI','Вопрос для CookAI')} value={text} onChange={e=>setText(e.target.value)} onKeyDown={e=>e.key==='Enter'&&send()} placeholder={tr('e.g. What can I cook quickly?','Например: что приготовить быстро?')} className="min-h-12 min-w-0 rounded-xl border border-slate-300 bg-white px-3"/><button disabled={busy} onClick={()=>send()} className="min-h-12 rounded-xl bg-leaf px-4 font-semibold text-white disabled:opacity-50">{busy?'…':tr('Ask','Спросить')}</button></div>
  </section>
}
