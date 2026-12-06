import {useEffect,useState} from 'react';
import type {KeyboardEvent} from 'react';
import {getIngredientSuggestions} from './api';
import {normalizeIngredient} from './normalizeIngredient';
import {localizedFoodWord,useLanguage} from './LanguageContext';

type Props={selectedIngredients:string[];onAdd:(ingredient:string)=>void;placeholder:string};

export default function IngredientEntry({selectedIngredients,onAdd,placeholder}:Props){
 const {language,tr}=useLanguage();
 const [value,setValue]=useState('');
 const [suggestions,setSuggestions]=useState<string[]>([]);
 const [open,setOpen]=useState(false);
 const [active,setActive]=useState(0);

 useEffect(()=>{
  const term=value.trim();
  if(term.length<2){setSuggestions([]);setOpen(false);return}
  let current=true;
  const timer=window.setTimeout(()=>{
   getIngredientSuggestions(term).then(items=>{
    if(!current)return;
    setSuggestions(items.filter(item=>!selectedIngredients.some(selected=>normalizeIngredient(selected)===normalizeIngredient(item))));
    setActive(0);
    setOpen(true);
   }).catch(()=>{if(current){setSuggestions([]);setOpen(false)}});
  },180);
  return()=>{current=false;window.clearTimeout(timer)};
 },[value,selectedIngredients]);

 const add=(ingredient=value)=>{
  const clean=ingredient.trim();
  if(!clean)return;
  onAdd(clean);
  setValue('');setSuggestions([]);setOpen(false);setActive(0);
 };
 const onKeyDown=(event:KeyboardEvent<HTMLInputElement>)=>{
  if(event.key==='ArrowDown'&&suggestions.length){event.preventDefault();setOpen(true);setActive(index=>(index+1)%suggestions.length)}
  else if(event.key==='ArrowUp'&&suggestions.length){event.preventDefault();setOpen(true);setActive(index=>(index-1+suggestions.length)%suggestions.length)}
  else if(event.key==='Enter'){event.preventDefault();add(open&&suggestions[active]?suggestions[active]:value)}
  else if(event.key==='Escape')setOpen(false);
 };

 return <div className="relative grid gap-2 sm:grid-cols-[1fr_auto]">
  <div className="relative">
   <input aria-label={tr('Ingredient','Ингредиент')} aria-autocomplete="list" aria-controls="ingredient-suggestions" aria-activedescendant={open&&suggestions[active]?`ingredient-option-${active}`:undefined} aria-expanded={open&&suggestions.length>0} role="combobox" value={value} onChange={event=>setValue(event.target.value)} onKeyDown={onKeyDown} onFocus={()=>{if(suggestions.length)setOpen(true)}} placeholder={placeholder} className="min-h-14 w-full min-w-0 rounded-xl border border-[#d9ded8] bg-white px-4 text-base outline-none focus:ring-2 focus:ring-leaf"/>
   {open&&suggestions.length>0&&<ul id="ingredient-suggestions" role="listbox" className="absolute z-20 mt-1 max-h-56 w-full overflow-auto rounded-xl border border-[#d9ded8] bg-white p-1 shadow-lg">{suggestions.map((suggestion,index)=><li key={suggestion} id={`ingredient-option-${index}`} role="option" aria-selected={index===active}><button type="button" onMouseDown={event=>event.preventDefault()} onClick={()=>add(suggestion)} className={`min-h-11 w-full rounded-lg px-3 text-left text-sm ${index===active?'bg-[#e8f0e9] text-[#1d6b52]':'hover:bg-[#f7f5ef]'}`}>{localizedFoodWord(suggestion,language)}</button></li>)}</ul>}
  </div>
  <button type="button" onClick={()=>add()} className="min-h-14 rounded-xl bg-[#1d6b52] px-6 font-semibold text-white hover:bg-[#15533f]">{tr('Add','Добавить')}</button>
 </div>;
}
