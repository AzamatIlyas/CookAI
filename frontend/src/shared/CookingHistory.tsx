import {useEffect,useState} from 'react';
import {Link} from 'react-router-dom';
import {getCookingHistory,type CookingHistoryItem} from './api';
import RecipeImage from './RecipeImage';
import {localizedFoodWord,localizedRecipeName,localizeMessage,useLanguage} from './LanguageContext';

export default function CookingHistory({variant}:{variant:'A'|'B'}){
 const {language,tr}=useLanguage();
 const [items,setItems]=useState<CookingHistoryItem[]>([]);
 const [busy,setBusy]=useState(true);
 const [error,setError]=useState('');
 const base=`/${variant.toLowerCase()}`;
 useEffect(()=>{getCookingHistory().then(setItems).catch(e=>setError((e as Error).message)).finally(()=>setBusy(false))},[]);
 return <section className="mx-auto max-w-4xl pt-4">
  <Link to={base} className="inline-flex min-h-11 items-center text-sm font-semibold text-leaf">{tr('← Home','← На главную')}</Link>
  <h1 className="mt-3 text-3xl font-bold">{tr('Cooking history','История готовки')}</h1>
  <p className="mt-2 text-slate-600">{tr('Recipes you marked “I Cooked It” are saved here.','Здесь сохраняются рецепты, отмеченные кнопкой «Я приготовил(а)».')}</p>
  {error&&<p role="alert" className="mt-4 rounded-xl bg-red-50 p-3 text-red-800">{localizeMessage(error,language)} {error.toLowerCase().includes('sign in')&&<Link to="/login" className="font-bold underline">{tr('Sign in','Войти')}</Link>}</p>}
  {busy?<p className="mt-6 text-slate-600">{tr('Loading history…','Загружаем историю…')}</p>:items.length?<div className="mt-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">{items.map(item=><article key={item.id} className="overflow-hidden rounded-2xl bg-white shadow-soft">
   <RecipeImage src={item.image_url} alt={item.recipe_name} loading="lazy" className="h-44 w-full object-cover"/>
   <div className="p-5"><p className="text-xs text-slate-500">{tr('Cooked','Приготовлено')} {new Date(item.cooked_at).toLocaleDateString(language==='ru'?'ru-RU':'en-US')}</p><div className="mt-2 flex items-start justify-between gap-2"><h2 className="font-bold">{localizedRecipeName(item.recipe_id,item.recipe_name,language)}</h2><span className="rounded-full bg-cream px-3 py-1 text-xs">{localizedFoodWord(item.category,language)}</span></div>
    <p className="mt-3 text-sm text-slate-600">{item.prep_time_minutes==null?tr('Time not provided','Время не указано'):`${item.prep_time_minutes} ${tr('min','мин')}`} · {item.calories_per_serving==null?tr('Nutrition not provided','Калорийность не указана'):`${tr('about','около')} ${item.calories_per_serving} ${tr('kcal/serving','ккал на порцию')}`}</p>
    <Link to={`${base}/recipe/${item.recipe_id}`} className="mt-4 flex min-h-11 items-center justify-center rounded-xl border border-leaf font-semibold text-leaf">{tr('Open recipe','Открыть рецепт')}</Link>
    {item.youtube_url&&<a href={item.youtube_url} target="_blank" rel="noreferrer" className="mt-3 inline-flex min-h-10 items-center text-sm font-semibold text-leaf underline">{tr('Watch YouTube instructions ↗','Смотреть видеоинструкцию на YouTube ↗')}</a>}
  </div></article>)}</div>:!error&&<div className="mt-6 rounded-2xl bg-white p-7 text-center"><p className="font-semibold">{tr('Nothing cooked yet.','Пока ничего не приготовлено.')}</p><p className="mt-2 text-sm text-slate-600">{tr('After you finish a recipe, choose “I Cooked It” to save it here.','После приготовления отметьте «Я приготовил(а)», чтобы сохранить рецепт здесь.')}</p><Link to={`${base}/browse`} className="mt-4 inline-flex min-h-11 items-center font-semibold text-leaf">{tr('Browse recipes','Смотреть рецепты')}</Link></div>}
 </section>;
}
