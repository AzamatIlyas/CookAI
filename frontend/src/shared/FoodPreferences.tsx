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
    <input type="checkbox" checked={selected.includes(option.value)} onChange={()=>toggle(option.value)} className="h-4 w-4 accent-leaf"/>
    {option.label}
   </label>)}
  </div>
 </fieldset>;
}

export default function FoodPreferences({allergensToAvoid,dietaryPreferences,onAllergensChange,onDietaryChange}:Props){
 const selectedCount=allergensToAvoid.length+dietaryPreferences.length;
 return <details className="mt-5 rounded-2xl bg-white p-4 shadow-sm">
  <summary className="cursor-pointer font-semibold">Allergies and food preferences{selectedCount?` · ${selectedCount} selected`:''}</summary>
  <p className="mt-2 text-xs leading-5 text-slate-600">Recipes are filtered by the ingredient names in our catalog. This cannot detect cross-contact or ingredients missing from a source, so check labels and recipe sources for severe allergies.</p>
  <PreferenceChoices title="Avoid these allergens" options={allergenOptions} selected={allergensToAvoid} onChange={onAllergensChange}/>
  <PreferenceChoices title="Dietary preferences" options={dietaryOptions} selected={dietaryPreferences} onChange={onDietaryChange}/>
 </details>;
}
