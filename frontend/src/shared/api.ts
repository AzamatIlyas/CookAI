import type {Recipe,RecipeCard,Variant} from './types';

const BASE=import.meta.env.VITE_API_BASE??'http://localhost:8000/api';
async function request<T>(url:string,init?:RequestInit):Promise<T>{
 const r=await fetch(`${BASE}${url}`,{...init,headers:{'Content-Type':'application/json',...init?.headers}});
 if(!r.ok){const d=await r.json().catch(()=>({detail:'Something went wrong.'}));throw new Error(d.detail??'Something went wrong.')}
 return r.json()
}
export function getUserId(){let id=localStorage.getItem('cookai-user-id');if(!id){id=crypto.randomUUID();localStorage.setItem('cookai-user-id',id)}return id}
export const getRecommendations=(ingredients:string[],filters?:{equipment_available?:string[];max_prep_time_minutes?:number;category?:string;max_calories?:number})=>request<RecipeCard[]>('/recommendations',{method:'POST',body:JSON.stringify({ingredients,...filters})});
export const getRecipe=(id:string)=>request<Recipe>(`/recipes/${id}`);
export const searchRecipes=(filters:{q?:string;category?:string;max_prep_time_minutes?:number;max_calories?:number;sort_by?:string;favorites_for?:string})=>{const params=new URLSearchParams();for(const [k,v] of Object.entries(filters))if(v!==undefined&&v!=='')params.set(k,String(v));return request<RecipeCard[]>(`/recipes?${params.toString()}`)};
export const getFavorites=(userId:string)=>request<RecipeCard[]>(`/favorites/${userId}`);
export const saveFavorite=(userId:string,recipeId:string)=>request('/favorites',{method:'POST',body:JSON.stringify({user_id:userId,recipe_id:recipeId})});
export const deleteFavorite=(userId:string,recipeId:string)=>request(`/favorites/${userId}/${recipeId}`,{method:'DELETE'});
export const askAssistant=(data:{message:string;ingredients:string[];max_prep_time_minutes?:number;category?:string})=>request<{reply:string;mode:'ai'|'catalog';recipe_ids:string[]}>('/assistant',{method:'POST',body:JSON.stringify(data)});
export const sendFeedback=(data:{attempt_id:string;recipe_id:string;outcome:'cooked'|'didnt_work';variant:Variant;comment?:string;difficulty?:number})=>request('/feedback',{method:'POST',body:JSON.stringify(data)});
