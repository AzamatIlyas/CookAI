import {useLanguage} from './LanguageContext';

export const allergenOptions=[
 {value:'milk',label:'Milk'},
 {value:'egg',label:'Egg'},
 {value:'fish',label:'Fish'},
 {value:'crustacean_shellfish',label:'Crustacean shellfish'},
 {value:'tree_nuts',label:'Tree nuts'},
 {value:'peanuts',label:'Peanuts'},
 {value:'wheat',label:'Wheat'},
 {value:'soy',label:'Soy'},
 {value:'sesame',label:'Sesame'},
] as const;

export const dietaryOptions=[
 {value:'vegetarian',label:'Vegetarian'},
 {value:'vegan',label:'Vegan'},
 {value:'gluten_free',label:'Gluten-free'},
 {value:'dairy_free',label:'Dairy-free'},
] as const;

type Props={allergensToAvoid:string[];dietaryPreferences:string[];onAllergensChange:(items:string[])=>void;onDietaryChange:(items:string[])=>void};

function PreferenceChoices({title,options,selected,onChange}:{title:string;options:readonly {value:string;label:string}[];selected:string[];onChange:(items:string[])=>void}){
 const toggle=(value:string)=>onChange(selected.includes(value)?selected.filter(item=>item!==value):[...selected,value]);
 return <fieldset className="mt-4">
  <legend className="text-sm font-semibold">{title}</legend>
  <div className="mt-2 grid gap-2 sm:grid-cols-2">
   {options.map(option=><label key={option.value} className="flex min-h-10 items-center gap-2 rounded-lg bg-cream px-3 text-sm">
    <input type="checkbox" aria-label={option.label} checked={selected.includes(option.value)} onChange={()=>toggle(option.value)} className="h-4 w-4 accent-leaf"/>
    {option.label}
   </label>)}
  </div>
 </fieldset>;
}

export default function FoodPreferences({allergensToAvoid,dietaryPreferences,onAllergensChange,onDietaryChange}:Props){
 const {tr}=useLanguage();
 const selectedCount=allergensToAvoid.length+dietaryPreferences.length;
 return <details className="mt-5 rounded-2xl bg-white p-4 shadow-sm">
  <summary className="cursor-pointer font-semibold">{tr('Allergies and food preferences','Аллергии и предпочтения в еде')}{selectedCount?` · ${selectedCount} ${tr('selected','выбрано')}`:''}</summary>
  <p className="mt-2 text-xs leading-5 text-slate-600">{tr('Recipes are filtered by the ingredient names in our catalog. This cannot detect cross-contact or ingredients missing from a source, so check labels and recipe sources for severe allergies.','Рецепты фильтруются по ингредиентам из нашего каталога. Фильтр не выявляет следы аллергенов и ингредиенты, не указанные в источнике. При сильной аллергии проверяйте упаковки и оригинальные рецепты.')}</p>
  <PreferenceChoices title={tr('Avoid these allergens','Исключить аллергены')} options={allergenOptions.map(option=>({...option,label:tr(option.label,({Milk:'Молоко',Egg:'Яйца',Fish:'Рыба','Crustacean shellfish':'Ракообразные','Tree nuts':'Орехи',Peanuts:'Арахис',Wheat:'Пшеница',Soy:'Соя',Sesame:'Кунжут'} as Record<string,string>)[option.label])}))} selected={allergensToAvoid} onChange={onAllergensChange}/>
  <PreferenceChoices title={tr('Dietary preferences','Тип питания')} options={dietaryOptions.map(option=>({...option,label:tr(option.label,({Vegetarian:'Вегетарианское',Vegan:'Веганское','Gluten-free':'Без глютена','Dairy-free':'Без молочных продуктов'} as Record<string,string>)[option.label])}))} selected={dietaryPreferences} onChange={onDietaryChange}/>
 </details>;
}
