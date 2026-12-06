const fractionValues:Record<string,number>={'½':0.5,'⅓':1/3,'⅔':2/3,'¼':0.25,'¾':0.75,'⅛':0.125,'⅜':0.375,'⅝':0.625,'⅞':0.875};

function parseAmount(value:string):number|null{
 const mixed=value.match(/^(\d+)\s+(\d+)\/(\d+)$/);
 if(mixed)return Number(mixed[1])+Number(mixed[2])/Number(mixed[3]);
 const fraction=value.match(/^(\d+)\/(\d+)$/);
 if(fraction)return Number(fraction[1])/Number(fraction[2]);
 const attached=value.match(/^(\d+(?:\.\d+)?)([½⅓⅔¼¾⅛⅜⅝⅞])$/u);
 if(attached)return Number(attached[1])+fractionValues[attached[2]];
 if(value in fractionValues)return fractionValues[value];
 const amount=Number(value);
 return Number.isFinite(amount)?amount:null;
}

export function scaleQuantity(quantity:string,baseServings:number,servings:number):string{
 if(!quantity||baseServings<=0||servings===baseServings)return quantity;
 const match=quantity.match(/^\s*(\d+(?:\.\d+)?(?:\s+\d+\/\d+|\s*[½⅓⅔¼¾⅛⅜⅝⅞])?|\d+\/\d+|[½⅓⅔¼¾⅛⅜⅝⅞])(?=\s|$)(.*)$/u);
 if(!match)return quantity;
 const amount=parseAmount(match[1].trim());
 if(amount===null)return quantity;
 const scaled=Math.round(amount*servings/baseServings*100)/100;
 const formatted=Number.isInteger(scaled)?String(scaled):scaled.toFixed(2).replace(/0+$/,'').replace(/\.$/,'');
 return `${formatted}${match[2]}`;
}
