import {useEffect,useRef,useState} from 'react';
import {Link} from 'react-router-dom';
import type {RecipeCard} from './types';
import {deleteFavorite,getCategories,getFavorites,saveFavorite,searchRecipes} from './api';
import FoodPreferences from './FoodPreferences';
import RecipeImage from './RecipeImage';

const PAGE_SIZE=12;
const inputClass='min-h-12 rounded-xl border border-slate-300 bg-white px-3';

export default function Discover({variant,favoritesOnly=false,canSaveFavorites=false}:{variant:'A'|'B';favoritesOnly?:boolean;canSaveFavorites?:boolean}){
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
  <Link to={base} className="inline-flex min-h-11 items-center text-sm font-semibold text-leaf">← Home</Link>
  <h1 className="mt-3 text-3xl font-bold">{favoritesOnly?'Your favorites':'Recipe discovery'}</h1>
  <p className="mt-2 text-slate-600">Find ideas by meal, cooking time, calories or recipe name.</p>
  {!favoritesOnly&&<FoodPreferences allergensToAvoid={allergensToAvoid} dietaryPreferences={dietaryPreferences} onAllergensChange={setAllergensToAvoid} onDietaryChange={setDietaryPreferences}/>}
  {!favoritesOnly&&<div className="mt-5 grid gap-3 rounded-2xl bg-white p-4 shadow-sm sm:grid-cols-2 lg:grid-cols-4">
   <input aria-label="Search recipes" className={`${inputClass} sm:col-span-2`} value={query} onChange={e=>setQuery(e.target.value)} placeholder="Search a dish or category…"/>
   <select aria-label="Category" className={inputClass} value={category} onChange={e=>setCategory(e.target.value)}><option value="">All categories</option>{categories.map(x=><option key={x} value={x}>{x}</option>)}</select>
   <select aria-label="Maximum cooking time" className={inputClass} value={time} onChange={e=>setTime(e.target.value)}><option value="">Any cooking time</option><option value="15">Up to 15 min</option><option value="30">Up to 30 min</option><option value="45">Up to 45 min</option></select>
   <select aria-label="Maximum calories" className={inputClass} value={calories} onChange={e=>setCalories(e.target.value)}><option value="">Any calories</option><option value="300">Up to 300 kcal</option><option value="400">Up to 400 kcal</option><option value="500">Up to 500 kcal</option><option value="700">Up to 700 kcal</option></select>
   <select aria-label="Sort recipes" className={inputClass} value={sort} onChange={e=>setSort(e.target.value)}><option value="time">Quickest first</option><option value="calories">Lowest calories first</option><option value="name">Name A–Z</option></select>
  </div>}
  {error&&<p role="alert" className="mt-4 rounded-xl bg-red-50 p-3 text-red-800">{error} {error.toLowerCase().includes('sign in')&&<Link to="/login" className="font-bold underline">Sign in</Link>} {error.includes('Create an account')&&<Link to="/register" className="font-bold underline">Create account</Link>}</p>}
  {busy?<p className="mt-6 text-slate-600">Loading recipes…</p>:favoritesOnly&&error.toLowerCase().includes('sign in')?<div className="mt-8 rounded-2xl bg-white p-6 text-center"><p className="font-semibold">Sign in to see your saved recipes.</p><Link to="/login" className="mt-4 inline-flex min-h-11 items-center rounded-xl bg-leaf px-5 font-semibold text-white">Sign in</Link></div>:recipes.length?<div className="mt-5 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">{recipes.map(r=><article key={r.id} className="overflow-hidden rounded-2xl bg-white shadow-soft">
   <div className="relative"><RecipeImage src={r.image_url} alt={r.name} loading="lazy" className="h-44 w-full object-cover"/>{canSaveFavorites&&<button onClick={()=>toggle(r)} aria-label={r.is_favorite?'Remove from favorites':'Save to favorites'} className="absolute right-3 top-3 flex h-11 w-11 items-center justify-center rounded-full bg-white text-2xl shadow">{r.is_favorite?'♥':'♡'}</button>}</div>
   <div className="p-5"><div className="flex items-center justify-between gap-2"><h2 className="font-bold">{r.name}</h2><span className="rounded-full bg-cream px-3 py-1 text-xs">{r.category}</span></div>
    <p className="mt-3 text-sm text-slate-600">⏱ {r.prep_time_minutes==null?'Time not provided':`${r.prep_time_minutes} min`} · {r.calories_per_serving==null?'Nutrition not provided':`about ${r.calories_per_serving} kcal/serving`} · serves {r.servings}{r.servings_is_estimated?' (estimated)':''}</p>
    <Link to={`${base}/recipe/${r.id}`} className="mt-4 flex min-h-12 items-center justify-center rounded-xl border border-leaf font-semibold text-leaf">Open recipe</Link>
    {r.source_url&&<p className="mt-3 text-xs text-slate-500">Recipe data: <a className="underline" href={r.source_url} target="_blank" rel="noreferrer">{r.source_name||'source'}</a></p>}
   </div></article>)}</div>:<div className="mt-8 rounded-2xl bg-white p-6 text-center"><p className="font-semibold">{favoritesOnly?'No saved recipes yet.':'No recipes match these filters.'}</p><p className="mt-2 text-sm text-slate-600">{favoritesOnly?'Tap the heart on any recipe to keep it here.':'Try another category or widen your time and calorie limits.'}</p>{favoritesOnly&&<Link to={`${base}/browse`} className="mt-4 inline-flex min-h-11 items-center font-semibold text-leaf">Explore recipes</Link>}</div>}
  {!favoritesOnly&&<div className="mt-6 flex flex-wrap items-center gap-4"><button onClick={loadMore} disabled={!hasMore||busy||loadingMore} className="min-h-11 rounded-xl bg-leaf px-5 font-semibold text-white disabled:opacity-40">{loadingMore?'Loading…':hasMore?'Load more recipes':'All recipes loaded'}</button><button onClick={()=>setReload(x=>x+1)} className="min-h-11 text-sm font-semibold text-leaf">Refresh recipes</button></div>}
  {!favoritesOnly&&<p className="mt-4 text-xs text-slate-500">Recipe data and images are credited to their linked sources. Cooking time and nutrition are shown only when provided.</p>}
 </section>
}
