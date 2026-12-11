import {useEffect,useRef,useState} from 'react';
import {Link} from 'react-router-dom';
import type {RecipeCard} from './types';
import {deleteFavorite,getCategories,getFavorites,saveFavorite,searchRecipes} from './api';
import FoodPreferences from './FoodPreferences';
import RecipeImage from './RecipeImage';
import {localizedFoodWord,localizedRecipeName,localizeMessage,useLanguage} from './LanguageContext';

const PAGE_SIZE=12;
const inputClass='min-h-12 rounded-xl border border-slate-300 bg-white px-3';

export default function Discover({variant,favoritesOnly=false,canSaveFavorites=false}:{variant:'A'|'B';favoritesOnly?:boolean;canSaveFavorites?:boolean}){
 const {language,tr}=useLanguage();
 const base=`/${variant.toLowerCase()}`;
 const [recipes,setRecipes]=useState<RecipeCard[]>([]);
 const [categories,setCategories]=useState<string[]>([]);
 const [query,setQuery]=useState('');
 const [category,setCategory]=useState('');
 const [time,setTime]=useState('');
 const [calories,setCalories]=useState('');
 const [sort,setSort]=useState('time');
 const [allergensToAvoid,setAllergensToAvoid]=useState<string[]>([]);
 const [dietaryPreferences,setDietaryPreferences]=useState<string[]>([]);
 const [busy,setBusy]=useState(true);
 const [loadingMore,setLoadingMore]=useState(false);
 const [hasMore,setHasMore]=useState(false);
 const [error,setError]=useState('');
 const [reload,setReload]=useState(0);
 const requestKey=JSON.stringify({favoritesOnly,query,category,time,calories,sort,reload,allergensToAvoid,dietaryPreferences});
 const activeRequestKey=useRef(requestKey);
 activeRequestKey.current=requestKey;
 useEffect(()=>{getCategories().then(setCategories).catch(()=>setCategories([]))},[]);
 useEffect(()=>{
  let active=true;setBusy(true);setError('');
  const timer=window.setTimeout(()=>{
   const call=favoritesOnly?getFavorites():searchRecipes({q:query,category,max_prep_time_minutes:time?Number(time):undefined,max_calories:calories?Number(calories):undefined,sort_by:sort,offset:0,limit:PAGE_SIZE+1,allergens_to_avoid:allergensToAvoid,dietary_preferences:dietaryPreferences});
   call.then(items=>{if(active){setRecipes(items.slice(0,PAGE_SIZE));setHasMore(!favoritesOnly&&items.length>PAGE_SIZE)}}).catch(e=>{if(active)setError((e as Error).message)}).finally(()=>{if(active)setBusy(false)});
  },query?250:0);
  return()=>{active=false;window.clearTimeout(timer)}
 },[favoritesOnly,query,category,time,calories,sort,reload,allergensToAvoid,dietaryPreferences]);
 const loadMore=async()=>{
  const requestedKey=activeRequestKey.current;
  setLoadingMore(true);setError('');
  try{const items=await searchRecipes({q:query,category,max_prep_time_minutes:time?Number(time):undefined,max_calories:calories?Number(calories):undefined,sort_by:sort,offset:recipes.length,limit:PAGE_SIZE+1,allergens_to_avoid:allergensToAvoid,dietary_preferences:dietaryPreferences});if(activeRequestKey.current===requestedKey){setRecipes(current=>[...current,...items.slice(0,PAGE_SIZE)]);setHasMore(items.length>PAGE_SIZE)}}catch(e){if(activeRequestKey.current===requestedKey)setError((e as Error).message)}finally{setLoadingMore(false)}
 };
 const toggle=async(item:RecipeCard)=>{
  try{if(item.is_favorite){await deleteFavorite(item.id);setRecipes(r=>r.filter(x=>x.id!==item.id))}else{await saveFavorite(item.id);setRecipes(r=>r.map(x=>x.id===item.id?{...x,is_favorite:true}:x))}}catch(e){setError((e as Error).message)}
 };
 return <section className="pt-4">
   <Link to={base} className="inline-flex min-h-11 items-center text-sm font-semibold text-leaf">{tr('← Home','← На главную')}</Link>
   <h1 className="mt-3 text-3xl font-bold">{favoritesOnly?tr('Your favorites','Избранное'):tr('Recipe discovery','Каталог рецептов')}</h1>
   <p className="mt-2 text-slate-600">{favoritesOnly?tr("Recipes you've saved are ready to cook here.",'Здесь собраны рецепты, которые вы сохранили.'):tr('Find ideas by meal, cooking time, calories or recipe name.','Находите идеи по приёму пищи, времени приготовления, калорийности или названию.')}</p>
  {!favoritesOnly&&<FoodPreferences allergensToAvoid={allergensToAvoid} dietaryPreferences={dietaryPreferences} onAllergensChange={setAllergensToAvoid} onDietaryChange={setDietaryPreferences}/>}
  {!favoritesOnly&&<div className="mt-5 grid gap-3 rounded-2xl bg-white p-4 shadow-sm sm:grid-cols-2 lg:grid-cols-4">
    <input aria-label={tr('Search recipes','Поиск рецептов')} className={`${inputClass} sm:col-span-2`} value={query} onChange={e=>setQuery(e.target.value)} placeholder={tr('Search a dish or category…','Найти блюдо или категорию…')}/>
    <select aria-label={tr('Category','Категория')} className={inputClass} value={category} onChange={e=>setCategory(e.target.value)}><option value="">{tr('All categories','Все категории')}</option>{categories.map(x=><option key={x} value={x}>{localizedFoodWord(x,language)}</option>)}</select>
    <select aria-label={tr('Maximum cooking time','Максимальное время приготовления')} className={inputClass} value={time} onChange={e=>setTime(e.target.value)}><option value="">{tr('Any cooking time','Любое время')}</option><option value="15">{tr('Up to 15 min','До 15 мин')}</option><option value="30">{tr('Up to 30 min','До 30 мин')}</option><option value="45">{tr('Up to 45 min','До 45 мин')}</option></select>
    <select aria-label={tr('Maximum calories','Максимум калорий')} className={inputClass} value={calories} onChange={e=>setCalories(e.target.value)}><option value="">{tr('Any calories','Любая калорийность')}</option><option value="300">{tr('Up to 300 kcal','До 300 ккал')}</option><option value="400">{tr('Up to 400 kcal','До 400 ккал')}</option><option value="500">{tr('Up to 500 kcal','До 500 ккал')}</option><option value="700">{tr('Up to 700 kcal','До 700 ккал')}</option></select>
    <select aria-label={tr('Sort recipes','Сортировка рецептов')} className={inputClass} value={sort} onChange={e=>setSort(e.target.value)}><option value="time">{tr('Quickest first','Сначала быстрые')}</option><option value="calories">{tr('Lowest calories first','Сначала менее калорийные')}</option><option value="name">{tr('Name A–Z','По названию А–Я')}</option></select>
  </div>}
   {error&&<p role="alert" className="mt-4 rounded-xl bg-red-50 p-3 text-red-800">{localizeMessage(error,language)} {error.toLowerCase().includes('sign in')&&<Link to="/login" className="font-bold underline">{tr('Sign in','Войти')}</Link>} {error.includes('Create an account')&&<Link to="/register" className="font-bold underline">{tr('Create account','Создать аккаунт')}</Link>}</p>}
  {busy?<p className="mt-6 text-slate-600">{tr('Loading recipes…','Загружаем рецепты…')}</p>:favoritesOnly&&error.toLowerCase().includes('sign in')?<div className="mt-8 rounded-2xl bg-white p-6 text-center"><p className="font-semibold">{tr('Sign in to see your saved recipes.','Войдите, чтобы увидеть сохранённые рецепты.')}</p><Link to="/login" className="mt-4 inline-flex min-h-11 items-center rounded-xl bg-leaf px-5 font-semibold text-white">{tr('Sign in','Войти')}</Link></div>:recipes.length?<div className="mt-5 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">{recipes.map(r=><article key={r.id} className="overflow-hidden rounded-2xl bg-white shadow-soft">
   <div className="relative"><RecipeImage src={r.image_url} alt={localizedRecipeName(r.id,r.name,language)} loading="lazy" className="h-44 w-full object-cover"/>{canSaveFavorites&&<button onClick={()=>toggle(r)} aria-label={r.is_favorite?tr('Remove from favorites','Убрать из избранного'):tr('Save to favorites','Сохранить в избранное')} className="absolute right-3 top-3 flex h-11 w-11 items-center justify-center rounded-full bg-white text-2xl shadow">{r.is_favorite?'♥':'♡'}</button>}</div>
    <div className="p-5"><div className="flex items-center justify-between gap-2"><h2 className="font-bold">{localizedRecipeName(r.id,r.name,language)}</h2><span className="rounded-full bg-cream px-3 py-1 text-xs">{localizedFoodWord(r.category,language)}</span></div>
     <p className="mt-3 text-sm text-slate-600">⏱ {r.prep_time_minutes==null?tr('Time not provided','Время не указано'):`${r.prep_time_minutes} ${tr('min','мин')}`} · {r.calories_per_serving==null?tr('Nutrition not provided','Калорийность не указана'):`${tr('about','около')} ${r.calories_per_serving} ${tr('kcal/serving','ккал на порцию')}`} · {tr('serves','порций')}: {r.servings}{r.servings_is_estimated?` (${tr('estimated','примерно')})`:''}</p>
     <Link to={`${base}/recipe/${r.id}`} className="mt-4 flex min-h-12 items-center justify-center rounded-xl border border-leaf font-semibold text-leaf">{tr('Open recipe','Открыть рецепт')}</Link>
     {r.source_url&&<p className="mt-3 text-xs text-slate-500">{tr('Recipe data:','Источник рецепта:')} <a className="underline" href={r.source_url} target="_blank" rel="noreferrer">{r.source_name||tr('source','источник')}</a></p>}
  </div></article>)}</div>:<div className="mt-8 rounded-2xl bg-white p-6 text-center"><p className="font-semibold">{favoritesOnly?tr('No saved recipes yet.','Пока нет сохранённых рецептов.'):tr('No recipes match these filters.','Нет рецептов по выбранным фильтрам.')}</p><p className="mt-2 text-sm text-slate-600">{favoritesOnly?tr('Tap the heart on any recipe to keep it here.','Нажмите на сердечко у рецепта, чтобы сохранить его здесь.'):tr('Try another category or widen your time and calorie limits.','Выберите другую категорию или увеличьте лимит времени и калорий.')}</p>{favoritesOnly&&<Link to={`${base}/browse`} className="mt-4 inline-flex min-h-11 items-center font-semibold text-leaf">{tr('Explore recipes','Посмотреть рецепты')}</Link>}</div>}
  {!favoritesOnly&&<div className="mt-6 flex flex-wrap items-center gap-4"><button onClick={loadMore} disabled={!hasMore||busy||loadingMore} className="min-h-11 rounded-xl bg-leaf px-5 font-semibold text-white disabled:opacity-40">{loadingMore?tr('Loading…','Загрузка…'):hasMore?tr('Load more recipes','Загрузить ещё рецепты'):tr('All recipes loaded','Все рецепты загружены')}</button><button onClick={()=>setReload(x=>x+1)} className="min-h-11 text-sm font-semibold text-leaf">{tr('Refresh recipes','Обновить рецепты')}</button></div>}
  {!favoritesOnly&&<p className="mt-4 text-xs text-slate-500">{tr('Recipe data and images are credited to their linked sources. Cooking time and nutrition are shown only when provided.','Данные и изображения рецептов указаны со ссылками на источники. Время и калорийность показываются только при наличии таких данных.')}</p>}
 </section>
}
