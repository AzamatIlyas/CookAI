import {useEffect,useState} from 'react';
import {Link} from 'react-router-dom';
import {addShoppingListItems,getShoppingList,replaceShoppingList,type ShoppingListItem,type ShoppingListItemInput} from './api';
import {localizedFoodWord,localizedQuantity,localizeMessage,useLanguage} from './LanguageContext';

const legacyKey='cookai-shopping-list';

function readLegacyList():ShoppingListItemInput[]{
 try{
  const value=JSON.parse(localStorage.getItem(legacyKey)||'[]');
  if(!Array.isArray(value))return [];
  return value.filter(item=>item&&typeof item.name==='string'&&item.name.trim())
   .map(item=>({name:item.name.trim().slice(0,160),quantity:typeof item.quantity==='string'?item.quantity.slice(0,80):'',checked:item.checked===true}));
 }catch{return []}
}

export default function ShoppingList({variant,userId}:{variant:'A'|'B';userId:string}){
 const {language,tr}=useLanguage();
 const [items,setItems]=useState<ShoppingListItem[]>([]);
 const [loading,setLoading]=useState(true);
 const [saving,setSaving]=useState(false);
 const [error,setError]=useState('');
 const base=`/${variant.toLowerCase()}`;

 useEffect(()=>{
  let active=true;
  const load=async()=>{
   setLoading(true);setError('');
   try{
    let current=await getShoppingList();
    const migrationKey=`${legacyKey}-migrated-${userId}`;
    if(localStorage.getItem(migrationKey)!=='true'){
     const legacy=readLegacyList().slice(0,200);
     for(let offset=0;offset<legacy.length;offset+=100)current=await addShoppingListItems(legacy.slice(offset,offset+100));
     localStorage.setItem(migrationKey,'true');
     localStorage.removeItem(legacyKey);
    }
    if(active)setItems(current);
   }catch(e){if(active)setError((e as Error).message)}
   finally{if(active)setLoading(false)}
  };
  void load();
  return()=>{active=false};
 },[userId]);

 const save=async(next:ShoppingListItem[])=>{
  const previous=items;
  setItems(next);setSaving(true);setError('');
  try{setItems(await replaceShoppingList(next.map(({name,quantity,checked})=>({name,quantity,checked}))))}
  catch(e){setItems(previous);setError((e as Error).message)}
  finally{setSaving(false)}
 };

  return <section className="mx-auto max-w-2xl pt-4"><Link to={base} className="inline-flex min-h-11 items-center text-sm font-semibold text-leaf">{tr('← Home','← На главную')}</Link><h1 className="mt-3 text-3xl font-bold">{tr('Shopping list','Список покупок')}</h1><p className="mt-2 text-slate-600">{tr('Your list is saved to your CookAI account and available on your other devices.','Список сохранён в аккаунте CookAI и доступен на других устройствах.')}</p>
  {error&&<p role="alert" className="mt-4 rounded-xl bg-red-50 p-3 text-sm text-red-800">{localizeMessage(error,language)}</p>}
  {loading?<p className="mt-5 text-slate-600">{tr('Loading your shopping list…','Загружаем список покупок…')}</p>:items.length?<><ul className="mt-5 space-y-2">{items.map(item=><li key={item.id} className="flex min-h-14 items-center gap-3 rounded-xl bg-white p-3"><input type="checkbox" checked={item.checked} disabled={saving} onChange={e=>void save(items.map(x=>x.id===item.id?{...x,checked:e.target.checked}:x))} aria-label={tr(`Mark ${item.name} as bought`,`Отметить ${localizedFoodWord(item.name,language)} как купленное`)} className="h-5 w-5 accent-leaf"/><span className={`flex-1 ${item.checked?'text-slate-400 line-through':''}`}>{localizedFoodWord(item.name,language)}{item.quantity&&<span className="ml-2 text-sm text-slate-500">{localizedQuantity(item.quantity,language)}</span>}</span><button disabled={saving} onClick={()=>void save(items.filter(x=>x.id!==item.id))} className="min-h-10 px-3 text-sm text-red-700 disabled:opacity-50">{tr('Remove','Удалить')}</button></li>)}</ul><button disabled={saving} onClick={()=>void save([])} className="mt-4 min-h-11 font-semibold text-red-700 disabled:opacity-50">{saving?tr('Saving…','Сохраняем…'):tr('Clear list','Очистить список')}</button></>:<div className="mt-5 rounded-2xl bg-white p-6 text-center"><p className="font-semibold">{tr('Your shopping list is empty.','Список покупок пуст.')}</p><p className="mt-2 text-sm text-slate-600">{tr('Open a recipe and add its missing ingredients here.','Откройте рецепт и добавьте сюда недостающие ингредиенты.')}</p><Link to={`${base}/browse`} className="mt-4 inline-flex min-h-11 items-center font-semibold text-leaf">{tr('Browse recipes','Смотреть рецепты')}</Link></div>}
 </section>;
}
