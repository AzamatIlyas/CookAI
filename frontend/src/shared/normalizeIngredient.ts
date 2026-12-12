const aliases:Record<string,string>={
  курица:'chicken', курицу:'chicken', курицей:'chicken', курицы:'chicken', рис:'rice', картофель:'potato', картошка:'potato', картошку:'potato', помидор:'tomato', помидоры:'tomato', помидоров:'tomato', яйцо:'egg', яйца:'egg', сыр:'cheese', сыра:'cheese', молоко:'milk', лук:'onion', чеснок:'garlic',
  говядина:'beef', говядину:'beef', свинина:'pork', свинину:'pork', морепродукты:'seafood', кинза:'cilantro', 'оливковое масло':'olive oil', 'растительное масло':'vegetable oil', фасоль:'green bean', 'стручковая фасоль':'green bean', 'зелёная фасоль':'green bean', 'зеленая фасоль':'green bean',
  'chicken breast':'chicken','chicken breasts':'chicken','chicken fillet':'chicken','chicken fillets':'chicken',
  tomatoes:'tomato',potatoes:'potato',eggs:'egg',
};
export function normalizeIngredient(value:string):string{
  const normalized=value.trim().toLowerCase().replace(/\s+/g,' ');
  if(aliases[normalized]) return aliases[normalized];
  return normalized.endsWith('s')&&normalized.length>3&&!normalized.endsWith('ss')?normalized.slice(0,-1):normalized;
}
