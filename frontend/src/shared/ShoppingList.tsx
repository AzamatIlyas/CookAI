import {useState} from 'react';
import {Link} from 'react-router-dom';

type Item={name:string;quantity:string;checked:boolean};
const key='cookai-shopping-list';
function read():Item[]{try{return JSON.parse(localStorage.getItem(key)||'[]')}catch{return []}}

export function addShoppingItems(items:Omit<Item,'checked'>[]){
 const current=read();const names=new Set(current.map(i=>i.name.toLowerCase()));
 for(const item of items)if(!names.has(item.name.toLowerCase())){current.push({...item,checked:false});names.add(item.name.toLowerCase())}
 localStorage.setItem(key,JSON.stringify(current));window.dispatchEvent(new Event('cookai-shopping-updated'));
}

export default function ShoppingList({variant}:{variant:'A'|'B'}){
 const [items,setItems]=useState(read);const base=`/${variant.toLowerCase()}`;
 const save=(next:Item[])=>{setItems(next);localStorage.setItem(key,JSON.stringify(next));window.dispatchEvent(new Event('cookai-shopping-updated'))};
 return <section className="mx-auto max-w-2xl pt-4"><Link to={base} className="inline-flex min-h-11 items-center text-sm font-semibold text-leaf">← Home</Link><h1 className="mt-3 text-3xl font-bold">Shopping list</h1><p className="mt-2 text-slate-600">Missing items you saved from recipes.</p>{items.length?<><ul className="mt-5 space-y-2">{items.map((item,n)=><li key={item.name} className="flex min-h-14 items-center gap-3 rounded-xl bg-white p-3"><input type="checkbox" checked={item.checked} onChange={e=>save(items.map((x,i)=>i===n?{...x,checked:e.target.checked}:x))} aria-label={`Mark ${item.name} as bought`} className="h-5 w-5 accent-leaf"/><span className={`flex-1 ${item.checked?'text-slate-400 line-through':''}`}>{item.name}<span className="ml-2 text-sm text-slate-500">{item.quantity}</span></span><button onClick={()=>save(items.filter((_,i)=>i!==n))} className="min-h-10 px-3 text-sm text-red-700">Remove</button></li>)}</ul><button onClick={()=>save([])} className="mt-4 min-h-11 font-semibold text-red-700">Clear list</button></>:<div className="mt-5 rounded-2xl bg-white p-6 text-center"><p className="font-semibold">Your shopping list is empty.</p><p className="mt-2 text-sm text-slate-600">Open a recipe and save its missing ingredients here.</p><Link to={`${base}/browse`} className="mt-4 inline-flex min-h-11 items-center font-semibold text-leaf">Browse recipes</Link></div>}</section>
}
