const aliases:Record<string,string>={
  курица:'chicken', рис:'rice', картофель:'potato', помидор:'tomato', яйцо:'egg', сыр:'cheese', молоко:'milk', лук:'onion', чеснок:'garlic',
  'chicken breast':'chicken','chicken breasts':'chicken','chicken fillet':'chicken','chicken fillets':'chicken',
  tomatoes:'tomato',potatoes:'potato',eggs:'egg',
};
export function normalizeIngredient(value:string):string{
  const normalized=value.trim().toLowerCase().replace(/\s+/g,' ');
  if(aliases[normalized]) return aliases[normalized];
  return normalized.endsWith('s')&&normalized.length>3&&!normalized.endsWith('ss')?normalized.slice(0,-1):normalized;
}
