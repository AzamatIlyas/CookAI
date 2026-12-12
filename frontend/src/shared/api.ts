import {activity} from './Audience';
import type {Recipe,RecipeCard,Variant} from './types';

const BASE=import.meta.env.PROD?'/api':(import.meta.env.VITE_API_BASE??'http://localhost:8000/api');
async function request<T>(url:string,init?:RequestInit):Promise<T>{
 const r=await fetch(`${BASE}${url}`,{credentials:'include',...init,headers:{'Content-Type':'application/json',...init?.headers}});
 if(!r.ok){const d=await r.json().catch(()=>({detail:'Something went wrong.'}));throw new Error(d.detail??'Something went wrong.')}
 if(url==='/recommendations') activity('search')
 if(url==='/assistant'||url.endsWith('/cooking-help')) activity('ai')
 return r.json()
}
export type AuthUser={id:string;email:string};
export const registerAccount=(email:string,password:string)=>request<{message:string;user?:AuthUser|null}>('/auth/register',{method:'POST',body:JSON.stringify({email,password})});
export const loginAccount=(email:string,password:string)=>request<AuthUser>('/auth/login',{method:'POST',body:JSON.stringify({email,password})});
export const verifyEmail=(token:string)=>request<AuthUser>('/auth/verify-email',{method:'POST',body:JSON.stringify({token})});
export const resendVerification=(email:string)=>request<{message:string}>('/auth/resend-verification',{method:'POST',body:JSON.stringify({email})});
export const getCurrentUser=()=>request<AuthUser>('/auth/me');
export const logoutAccount=()=>request<{message:string}>('/auth/logout',{method:'POST'});
export type RecipeSearchResult={recipes:RecipeCard[];ai_used:boolean;trial_remaining:number|null;trial_help_remaining:number|null;corrected_ingredients:{entered:string;matched:string}[]};
export type TrialStatus={trial_limit:number;searches_remaining:number|null;ai_help_remaining:number|null;requires_account:boolean};
export const getTrialStatus=()=>request<TrialStatus>('/trial/status');
export const getRecommendations=(ingredients:string[],filters?:{equipment_available?:string[];max_prep_time_minutes?:number;category?:string;max_calories?:number;allergens_to_avoid?:string[];dietary_preferences?:string[]})=>request<RecipeSearchResult>('/recommendations',{method:'POST',body:JSON.stringify({ingredients,...filters})});
export const getCookingHelp=(recipeId:string,data:{language:'ru'|'en';step_number:number;question:string;available_ingredients:string[]})=>request<{answer:string;ai_used:boolean;trial_help_remaining:number|null}>(`/recipes/${recipeId}/cooking-help`,{method:'POST',body:JSON.stringify(data)});
export const getRecipe=(id:string)=>request<Recipe>(`/recipes/${id}`);
export const searchRecipes=(filters:{q?:string;category?:string;max_prep_time_minutes?:number;max_calories?:number;sort_by?:string;offset?:number;limit?:number;allergens_to_avoid?:string[];dietary_preferences?:string[]})=>{const params=new URLSearchParams();for(const [k,v] of Object.entries(filters))if(v!==undefined&&v!==''){if(Array.isArray(v))for(const item of v)params.append(k,item);else params.set(k,String(v))}return request<RecipeCard[]>(`/recipes?${params.toString()}`)};
export const getCategories=()=>request<string[]>('/categories');
export const getIngredientSuggestions=(q:string)=>request<string[]>(`/ingredients?q=${encodeURIComponent(q)}&limit=8`);
export const getFavorites=()=>request<RecipeCard[]>('/favorites');
export type CookingHistoryItem={id:number;recipe_id:string;recipe_name:string;category:string;image_url:string;youtube_url:string|null;source_url:string|null;prep_time_minutes:number|null;calories_per_serving:number|null;cooked_at:string};
export const getCookingHistory=()=>request<CookingHistoryItem[]>('/history');
export type ShoppingListItem={id:number;name:string;quantity:string;checked:boolean};
export type ShoppingListItemInput={name:string;quantity:string;checked?:boolean};
export const getShoppingList=()=>request<ShoppingListItem[]>('/shopping-list');
export const replaceShoppingList=(items:ShoppingListItemInput[])=>request<ShoppingListItem[]>('/shopping-list',{method:'PUT',body:JSON.stringify({items})});
export const addShoppingListItems=(items:ShoppingListItemInput[])=>request<ShoppingListItem[]>('/shopping-list/items',{method:'POST',body:JSON.stringify({items})});
export const saveFavorite=(recipeId:string)=>request('/favorites',{method:'POST',body:JSON.stringify({recipe_id:recipeId})});
export const deleteFavorite=(recipeId:string)=>request(`/favorites/${recipeId}`,{method:'DELETE'});
export const askAssistant=(data:{message:string;language:'ru'|'en';ingredients:string[];max_prep_time_minutes?:number;category?:string;allergens_to_avoid?:string[];dietary_preferences?:string[]})=>request<{reply:string;mode:'ai'|'catalog';recipe_ids:string[];trial_remaining:number|null}>('/assistant',{method:'POST',body:JSON.stringify(data)});
export const sendFeedback=(data:{attempt_id:string;recipe_id:string;outcome:'cooked'|'didnt_work';variant:Variant;comment?:string;difficulty?:number})=>request('/feedback',{method:'POST',body:JSON.stringify(data)});
