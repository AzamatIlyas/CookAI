import {createContext,useContext,useEffect,useMemo,useState,type ReactNode} from 'react';
import {scaleQuantity} from './scaleQuantity';

export type Language='ru'|'en';
const storageKey='cookai-language';
type LanguageContextValue={language:Language;setLanguage:(language:Language)=>void;tr:(english:string,russian:string)=>string};
const LanguageContext=createContext<LanguageContextValue|null>(null);

function initialLanguage():Language{
 try{
  const saved=localStorage.getItem(storageKey);
  if(saved==='ru'||saved==='en')return saved;
 }catch{}
 return 'ru';
}

export function LanguageProvider({children}:{children:ReactNode}){
 const [language,setLanguage]=useState<Language>(initialLanguage);
 useEffect(()=>{
  document.documentElement.lang=language;
  try{localStorage.setItem(storageKey,language)}catch{}
 },[language]);
 const value=useMemo(()=>({language,setLanguage,tr:(english:string,russian:string)=>language==='ru'?russian:english}),[language]);
 return <LanguageContext.Provider value={value}>{children}</LanguageContext.Provider>;
}

export function useLanguage(){
 const context=useContext(LanguageContext);
 if(!context)throw new Error('useLanguage must be used within LanguageProvider');
 return context;
}

export function LanguageToggle({compact=false}:{compact?:boolean}){
 const {language,setLanguage}=useLanguage();
 return <div aria-label={language==='ru'?'Язык сайта':'Website language'} className="inline-flex items-center rounded-full border border-[#d9e2da] bg-white p-1 text-xs font-bold">
  {(['ru','en'] as const).map(option=><button key={option} type="button" lang={option} aria-pressed={language===option} onClick={()=>setLanguage(option)} className={`min-h-8 rounded-full px-2.5 transition ${language===option?'bg-[#1d6b52] text-white':'text-[#496657] hover:bg-[#eef3ef]'}`}>
   {compact?option.toUpperCase():(option==='ru'?'Русский':'English')}
  </button>)}
 </div>;
}

const recipeNames:Record<string,string>={
 'chicken-rice':'Курица с рисом',
 'tomato-chicken-rice':'Рис с курицей и томатами',
 'chicken-veg-stir-fry':'Курица с овощами на сковороде',
 'cheesy-scramble':'Яичница-скрэмбл с томатами и сыром',
 'potato-egg-hash':'Картофель с яйцом',
 'garlic-cheese-pasta':'Сливочная паста с чесноком и сыром',
 'tomato-egg-rice':'Рис с томатами и яйцом',
 'potato-cheese-bake':'Картофельная запеканка с сыром',
 'chicken-pasta':'Паста с курицей в одной сковороде',
 'garlic-fried-rice':'Жареный рис с чесноком и яйцом',
 'cheese-potato-patties':'Картофельные котлеты с сыром',
 'tomato-cheese-pasta':'Паста с томатами и сыром',
};

const importedRecipeNames:Record<string,string>={
 'fasoliyyeh bi z-zayt':'Фасоль с оливковым маслом',
 'adana kebab':'Адана-кебаб',
};

const foodWords:Record<string,string>={
 chicken:'курица',rice:'рис',onion:'лук',garlic:'чеснок','chicken broth':'куриный бульон',salt:'соль',pepper:'чёрный перец','vegetable oil':'растительное масло',tomato:'помидор',tomatoes:'помидоры',water:'вода',carrot:'морковь','bell pepper':'сладкий перец','soy sauce':'соевый соус',egg:'яйцо',eggs:'яйца',cheese:'сыр',milk:'молоко',butter:'сливочное масло',potato:'картофель',potatoes:'картофель',pasta:'паста',flour:'мука',chickpeas:'нут',spinach:'шпинат',
 'green beans':'стручковая фасоль',cilantro:'кинза',coriander:'кинза','olive oil':'оливковое масло',beans:'фасоль',seafood:'морепродукты',vegan:'веганское',vegetarian:'вегетарианское',beef:'говядина',pork:'свинина',side:'гарнир',starter:'закуска',miscellaneous:'другое',
 'green bean':'стручковая фасоль','black beans':'чёрная фасоль','kidney beans':'красная фасоль','white beans':'белая фасоль','spring onion':'зелёный лук','spring onions':'зелёный лук','red onion':'красный лук','yellow onion':'репчатый лук','bell peppers':'сладкий перец','red pepper':'красный перец','chilli':'перец чили','chili':'перец чили','lemon juice':'лимонный сок','lime juice':'сок лайма','coconut milk':'кокосовое молоко','cream cheese':'сливочный сыр','parmesan':'пармезан','cumin':'зира','paprika':'паприка','coriander seeds':'семена кориандра','parsley':'петрушка','basil':'базилик','thyme':'тимьян','oregano':'орегано','mushroom':'гриб','mushrooms':'грибы','spinach':'шпинат','courgette':'кабачок','zucchini':'кабачок','aubergine':'баклажан','eggplant':'баклажан','sweet potato':'батат','prawns':'креветки','shrimp':'креветка','salmon':'лосось','tuna':'тунец','chicken breast':'куриная грудка','beef mince':'говяжий фарш','minced beef':'говяжий фарш','rice vinegar':'рисовый уксус','soybean oil':'соевое масло',
 stove:'плита',pot:'кастрюля','frying pan':'сковорода',oven:'духовка',microwave:'микроволновка','air fryer':'аэрогриль','medium heat':'средний огонь',
 breakfast:'Завтрак',lunch:'Обед',dinner:'Ужин',snack:'Перекус',
};

export function localizedRecipeName(id:string,name:string,language:Language){return language==='ru'?(recipeNames[id]??importedRecipeNames[name.trim().toLowerCase()]??name):name;}
export function localizedFoodWord(word:string,language:Language){
 if(language!=='ru')return word;
 const key=word.toLowerCase();
 return foodWords[key]??word;
}

export function localizedQuantity(quantity:string,language:Language){
 if(!quantity)return quantity;
 if(language==='en')return quantity.replace(/\b1 eggs?\b/gi,'1 egg').replace(/\b1 cloves?\b/gi,'1 clove').replace(/\b1 tomatoes\b/gi,'1 tomato').replace(/\b(\d+)\.(25|5|75)\b/g,(_,n:string,part:string)=>{const fraction=part==='25'?'¼':part==='5'?'½':'¾';return n==='0'?fraction:`${n} ${fraction}`});
 let value=quantity.trim();
 value=value.replace(/\b0\.25\b/g,'¼').replace(/\b0\.5\b/g,'½').replace(/\b0\.75\b/g,'¾');
 value=value.replace(/\b(\d+(?:\.\d+)?)\s*(?:ounces?|oz)\b/gi,(_,amount:string)=>`${Math.round(Number(amount)*28.35)} г`);
 const fractionValues:Record<string,number>={'¼':0.25,'½':0.5,'¾':0.75,'⅓':1/3,'⅔':2/3};
 value=value.replace(/(^|\s)(\d+(?:\.\d+)?|[¼½¾⅓⅔])\s*cups?\b/gi,(_,space:string,amount:string)=>`${space}${Math.round((fractionValues[amount]??Number(amount))*240)} мл`);
 const replacements:[RegExp,string][]=[
  [/not specified by source/gi,'не указано в источнике'],[/\ba pinch of\s+/gi,'щепотка '],[/\ba pinch\b/gi,'щепотка'],[/\bpinch\b/gi,'щепотка'],[/\ba dash of\s+/gi,'немного '],[/\ba dash\b/gi,'немного'],[/\bdash\b/gi,'немного'],[/\bto taste\b/gi,'по вкусу'],[/\ba clove of\s+/gi,'зубчик '],[/\bone clove\b/gi,'1 зубчик'],[/\bcloves?\b/gi,'зубчик'],[/\bcups?\b/gi,'стакан'],[/\bounces?\b|\boz\b/gi,'унц.'],[/\btablespoons?\b|\btbsp\b/gi,'ст. л.'],[/\bteaspoons?\b|\btsp\b/gi,'ч. л.'],[/\bgrams?\b|\bg\b/gi,'г'],[/\bkilograms?\b|\bkg\b/gi,'кг'],[/\bmilliliters?\b|\bml\b/gi,'мл'],[/\bliters?\b|\bl\b/gi,'л'],[/\bdry\b/gi,'сухого'],[/\bcooked\b/gi,'готового'],[/\bgrated\b/gi,'тёртого'],
 ];
 for(const [pattern,replacement] of replacements)value=value.replace(pattern,replacement);
 value=value.replace(/\b(\d+(?:\.\d+)?) eggs?\b/gi,(_,n:string)=>`${n} ${Number(n)===1?'яйцо':Number(n)>=2&&Number(n)<=4?'яйца':'яиц'}`);
 value=value.replace(/\b(\d+(?:\.\d+)?) зубчик\b/gi,(_,n:string)=>`${n} ${Number(n)===1?'зубчик':Number(n)>=2&&Number(n)<=4?'зубчика':'зубчиков'}`);
 value=value.replace(/\b(\d+(?:\.\d+)?) tomatoes\b/gi,(_,n:string)=>`${n} ${Number(n)===1?'помидор':Number(n)>=2&&Number(n)<=4?'помидора':'помидоров'}`).replace(/\b(\d+(?:\.\d+)?|[¼½¾⅓⅔])\s+small\b/gi,(_,n:string)=>`${n} шт.`).replace(/\bmedium\b/gi,'среднего размера');
 return value;
}

export function localizedServingPhrase(count:number,language:Language,forCooking=false){
 if(language==='en')return `${count} ${count===1?'serving':'servings'}`;
 if(forCooking)return `${count} ${count===1?'порцию':count<5?'порции':'порций'}`;
 return `${count} ${count===1?'порция':count<5?'порции':'порций'}`;
}

const recipeSteps:Record<string,string[]>={
 'chicken-rice':[
  'На две порции подготовьте 300 г курицы, 150 г сухого риса, небольшую луковицу, 2 зубчика чеснока, 400 мл куриного бульона, соль, перец и 1 ст. л. растительного масла. Промойте рис. Нарежьте курицу и лук кубиками, измельчите чеснок. Отмерьте бульон и приправы.',
  'Разогрейте растительное масло в кастрюле на среднем огне. Добавьте курицу и лук и готовьте около 5 минут, пока курица не перестанет быть розовой снаружи.',
  'Добавьте чеснок, рис, соль и перец. Перемешивайте 1 минуту.',
  'Влейте куриный бульон. Доведите до слабого кипения, накройте крышкой и варите на медленном огне 18 минут.',
  'Выключите огонь и оставьте курицу с рисом под крышкой на 5 минут. Разрыхлите рис вилкой и подавайте.'
 ],
 'tomato-chicken-rice':[
  'На две порции подготовьте 300 г курицы, 150 г сухого риса, 2 помидора, небольшую луковицу, 2 зубчика чеснока, 350 мл воды, соль, перец и 1 ст. л. растительного масла. Промойте рис. Нарежьте курицу, помидоры и лук, измельчите чеснок. Отмерьте воду и приправы.',
  'Разогрейте растительное масло в глубокой сковороде. Добавьте курицу и лук и помешивайте около 5 минут, пока курица слегка не подрумянится.',
  'Добавьте помидоры и чеснок. Готовьте около 3 минут, пока помидоры не размягчатся.',
  'Добавьте рис, воду, соль и перец. Доведите до кипения, накройте крышкой и варите на медленном огне 20 минут.',
  'Оставьте под крышкой на 5 минут, затем разрыхлите рис вилкой и подавайте.'
 ],
 'chicken-veg-stir-fry':[
  'На две порции подготовьте 300 г курицы, по одной моркови, сладкому перцу и небольшой луковице, 2 ст. л. соевого соуса, 150 г сухого риса, 2 зубчика чеснока, 1 ст. л. растительного масла и 350 мл воды. Сварите рис по инструкции на упаковке. Нарежьте курицу и овощи, измельчите чеснок. Смешайте соевый соус с водой.',
  'Разогрейте растительное масло в большой сковороде на сильном огне.',
  'Добавьте курицу и готовьте, помешивая, около 6 минут до полной готовности.',
  'Добавьте морковь, сладкий перец, лук и чеснок. Обжаривайте 4 минуты, чтобы овощи стали мягкими, но сохранили хрусткость.',
  'Влейте соевый соус с водой. Перемешивайте 1 минуту и подавайте курицу с овощами поверх риса.'
 ],
 'cheesy-scramble':[
  'На две порции подготовьте 2 яйца, 60 г сыра, 2 помидора, 60 мл молока, соль, перец и 1 ст. л. сливочного масла. Нарежьте помидоры кубиками и натрите сыр.',
  'Смажьте небольшую форму для микроволновки сливочным маслом. Добавьте помидоры и готовьте 1 минуту, пока они не размягчатся.',
  'В отдельной миске взбейте яйца с молоком, солью и перцем. Вылейте смесь на помидоры.',
  'Готовьте 45 секунд, осторожно перемешайте, затем продолжайте готовить короткими интервалами по 30 секунд, пока яйца полностью не схватятся.',
  'Добавьте сыр и оставшееся сливочное масло. Дайте постоять 1 минуту и подавайте.'
 ],
 'potato-egg-hash':[
  'На две порции подготовьте 400 г картофеля, 2 яйца, небольшую луковицу, 1 ст. л. растительного масла, соль, перец и 3 ст. л. воды. Нарежьте картофель и лук мелкими кубиками.',
  'Положите картофель, лук, воду, соль, перец и масло в накрытую посуду для микроволновки. Оставьте небольшое отверстие для выхода пара.',
  'Готовьте 6 минут, осторожно перемешайте и продолжайте готовить интервалами по 1 минуте, пока картофель не станет мягким.',
  'Взбейте яйца, вылейте на картофель, неплотно накройте и готовьте интервалами по 30 секунд, перемешивая между ними, пока яйца не схватятся.',
  'Оставьте блюдо на 1 минуту, проверьте мягкость картофеля и подавайте тёплым.'
 ],
 'garlic-cheese-pasta':[
  'На две порции отмерьте 160 г пасты, 60 г сыра, 120 мл молока, 2 зубчика чеснока, 1 ст. л. сливочного масла, соль, перец и 700 мл воды. Натрите сыр и измельчите чеснок.',
  'Положите пасту и воду в глубокую посуду для микроволновки. Готовьте без крышки интервалами по 3 минуты, каждый раз перемешивая, пока паста не станет мягкой.',
  'Осторожно слейте воду, сохранив 60 мл отвара. Верните пасту в посуду.',
  'Добавьте молоко, сыр, чеснок, сливочное масло, соль и перец. Готовьте 1 минуту, перемешайте, затем продолжайте короткими интервалами по 20 секунд, пока соус не станет кремовым.',
  'Если соус слишком густой, добавьте немного сохранённого отвара. Дайте постоять 1 минуту и подавайте.'
 ],
 'tomato-egg-rice':[
  'Подготовьте 150 г готового риса, 2 яйца, 2 помидора, небольшую луковицу, соль, перец и 1 ст. л. растительного масла. Нарежьте помидоры и лук кубиками.',
  'Разогрейте масло на сковороде на среднем огне. Добавьте лук и готовьте около 3 минут до мягкости.',
  'Добавьте помидоры, соль и перец. Готовьте около 4 минут, пока помидоры не станут мягкими и сочными.',
  'Сделайте в рисе два небольших углубления и разбейте в каждое по яйцу. Готовьте при 160 °C 5–7 минут, пока белки полностью не схватятся.',
  'Осторожно достаньте горячую форму, проверьте готовность яиц и подавайте.'
 ],
 'potato-cheese-bake':[
  'Разогрейте духовку до 200 °C. Подготовьте 400 г картофеля, 60 г сыра, 120 мл молока, 2 зубчика чеснока, соль, перец, 1 ст. л. сливочного масла и 2 ст. л. воды. Вымойте и тонко нарежьте картофель, натрите сыр и измельчите чеснок.',
  'Смажьте небольшую форму для духовки маслом. Выложите ломтики картофеля слоями и влейте воду.',
  'Смешайте молоко с чесноком, солью и перцем. Залейте картофель, плотно накройте фольгой и запекайте 30 минут.',
  'Осторожно снимите фольгу, посыпьте картофель сыром и запекайте без крышки ещё 12–15 минут до мягкости и золотистой корочки.',
  'Проверьте, что картофель в центре мягкий. Дайте запеканке постоять 5 минут перед подачей.'
 ],
 'chicken-pasta':[
  'Разогрейте духовку до 200 °C. Подготовьте 300 г курицы, 160 г пасты, 2 помидора, небольшую луковицу, 2 зубчика чеснока, 500 мл воды, соль, перец, 1 ст. л. растительного масла и 60 г сыра. Нарежьте курицу, помидоры и лук, измельчите чеснок.',
  'Положите сырую пасту, курицу, помидоры, лук, чеснок, воду, масло, соль и перец в глубокую форму для духовки. Перемешайте.',
  'Плотно накройте форму фольгой и запекайте 25 минут. Не снимайте фольгу, чтобы паста приготовилась в жидкости.',
  'Осторожно снимите фольгу, перемешайте и проверьте готовность самого толстого куска курицы. Если паста ещё твёрдая, добавьте немного воды.',
  'Посыпьте сыром и запекайте без фольги ещё 5–8 минут, пока сыр не расплавится. Оставьте на 5 минут и подавайте.'
 ],
 'garlic-fried-rice':[
  'Подготовьте 300 г готового риса, 2 яйца, 1 морковь, 2 зубчика чеснока, 2 ст. л. соевого соуса, 1 ст. л. растительного масла, соль и перец. Нарежьте морковь кубиками и измельчите чеснок.',
  'Разогрейте масло в сковороде. Добавьте морковь и готовьте около 3 минут, затем добавьте чеснок и перемешивайте ещё 30 секунд.',
  'Сдвиньте овощи к краю сковороды и приготовьте яйцо в свободной части до полной готовности.',
  'Добавьте рис, соевый соус, соль и перец. Обжаривайте около 4 минут, пока рис не прогреется.',
  'Попробуйте блюдо, при необходимости добавьте соль и перец. Подавайте сразу.'
 ],
 'cheese-potato-patties':[
  'Подготовьте 400 г картофеля, 60 г сыра, 1 яйцо, 60 г муки, соль, перец, 1 ст. л. растительного масла и 2 ст. л. воды. Вымойте картофель и натрите сыр.',
  'Очистите картофель, нарежьте кубиками и отварите в подсоленной воде около 12 минут до мягкости. Слейте воду и разомните картофель.',
  'Разомните картофель в миске. Добавьте сыр, яйцо, муку, соль, перец и воду, затем перемешайте до однородности.',
  'Сформируйте небольшие котлеты. Разогрейте оставшееся масло в сковороде и обжаривайте котлеты по 3–4 минуты с каждой стороны до золотистой корочки.',
  'Дайте котлетам постоять 2 минуты и подавайте горячими.'
 ],
 'tomato-cheese-pasta':[
  'Разогрейте духовку до 200 °C. Подготовьте 160 г пасты, 2 помидора, 60 г сыра, небольшую луковицу, 2 зубчика чеснока, 500 мл воды, соль, перец и 1 ст. л. растительного масла. Нарежьте помидоры и лук, измельчите чеснок и натрите сыр.',
  'Положите сырую пасту, помидоры, лук, чеснок, воду, масло, соль и перец в форму для духовки с крышкой. Перемешайте, чтобы паста была почти полностью покрыта жидкостью.',
  'Плотно накройте фольгой и запекайте 25 минут. Осторожно снимите фольгу и перемешайте пасту.',
  'Проверьте готовность пасты. Если она ещё твёрдая, накройте и запекайте ещё 5 минут; если блюдо сухое, добавьте немного воды.',
  'Посыпьте пасту сыром и запекайте без крышки 5 минут, чтобы сыр расплавился. Немного остудите и подавайте.'
 ]
};

export function localizedRecipeStep(id:string,stepIndex:number,original:string,language:Language,ingredients?:{name:string;quantity:string}[],baseServings=2,servings=baseServings){
 let text=language==='ru'?(recipeSteps[id]?.[stepIndex]??original):original;
 if(ingredients&&baseServings>0&&servings!==baseServings){
  for(const ingredient of [...ingredients].sort((a,b)=>b.quantity.length-a.quantity.length)){
   const scaled=scaleQuantity(ingredient.quantity,baseServings,servings);
   if(scaled===ingredient.quantity)continue;
   const quantities=language==='ru'?[ingredient.quantity,localizedQuantity(ingredient.quantity,language)]:[ingredient.quantity];
   const translated=localizedQuantity(scaled,language);
   for(const quantity of quantities)if(quantity)text=text.replaceAll(quantity,translated);
  }
 }
 return text;
}

const russianMessages:Record<string,string>={
 'Something went wrong.':'Что-то пошло не так.','Failed to fetch':'Не удалось связаться с сервером. Проверьте подключение и попробуйте ещё раз.',
 'Too many attempts. Please wait and try again.':'Слишком много попыток. Подождите и попробуйте снова.',
 'Please sign in.':'Войдите в аккаунт.','Please sign in again.':'Войдите в аккаунт ещё раз.',
 'Your free trial is used. Create an account to continue.':'Бесплатные попытки закончились. Создайте аккаунт, чтобы продолжить.',
 'Your free trial is used. Create an account to continue browsing recipes.':'Бесплатные попытки закончились. Создайте аккаунт, чтобы продолжить просмотр рецептов.',
 'Email verification is not configured. Set the SMTP values in .env first.':'Подтверждение почты не настроено. Сначала укажите параметры SMTP в .env.',
 'An account with this email already exists. Sign in instead.':'Аккаунт с таким адресом уже существует. Войдите в него.',
 "We couldn't send the verification email. Check SMTP settings and request a new link.":'Не удалось отправить письмо для подтверждения. Проверьте настройки SMTP и запросите новую ссылку.',
 "We couldn't send the verification email. Check SMTP settings and try again.":'Не удалось отправить письмо для подтверждения. Проверьте настройки SMTP и попробуйте ещё раз.',
 'This verification link is invalid or expired. Request a new one.':'Ссылка для подтверждения недействительна или устарела. Запросите новую.',
 'Email or password is incorrect.':'Неверный адрес электронной почты или пароль.',
 'Confirm your email address before signing in.':'Подтвердите адрес электронной почты, чтобы войти.',
 'Choose a valid recipe category.':'Выберите допустимую категорию рецепта.',
 'No matching ingredients were found in our recipe catalog.':'Не удалось найти эти продукты в каталоге рецептов.',
 'Recipe not found.':'Рецепт не найден.','That cooking step does not exist.':'Такого шага приготовления нет.',
 'Shopping list can contain at most 200 items.':'В списке покупок может быть не более 200 позиций.',
 'Add at least one ingredient first.':'Сначала добавьте хотя бы один ингредиент.',
 'Choose at least one available appliance or turn off the equipment filter.':'Выберите хотя бы один доступный прибор или отключите фильтр по технике.',
 'No recipes match those preferences. Try a longer time limit or different equipment.':'По этим параметрам рецептов не найдено. Увеличьте время приготовления или измените набор техники.',
 'No recipes match your preferences. Try different ingredients or filters.':'По вашим предпочтениям рецептов не найдено. Измените ингредиенты или фильтры.',
 'This page is saved to your CookAI account.':'Эта страница связана с вашим аккаунтом CookAI.',
 'Your account is ready.':'Аккаунт готов. Проверьте почту, чтобы продолжить.',
 'Check your email to verify your account.':'Проверьте почту и подтвердите аккаунт.',
 'Verification email sent.':'Письмо для подтверждения отправлено.',
 'This development account is now verified. Sign in to continue.':'Аккаунт подтверждён. Войдите, чтобы продолжить.',
 'Development account created and signed in. Email sending is disabled locally.':'Аккаунт создан, вы вошли. Локально отправка почты отключена.',
 'If this address can be registered, a verification email will be sent.':'Если адрес можно зарегистрировать, мы отправим письмо для подтверждения.',
 'Email verification is disabled in local development. Sign in to continue.':'В локальной версии подтверждение почты отключено. Войдите, чтобы продолжить.',
 'If this address has an unverified account, a new verification email will be sent.':'Если для этого адреса есть неподтверждённый аккаунт, мы отправим новое письмо.',
 'Confirming your email…':'Подтверждаем адрес электронной почты…',
 'This verification link is invalid. Request a new one by registering or signing in.':'Ссылка для подтверждения недействительна. Зарегистрируйтесь или войдите, чтобы запросить новую.',
};

export function localizeMessage(message:string,language:Language){
 if(language==='en')return message;
 return russianMessages[message]??message;
}
