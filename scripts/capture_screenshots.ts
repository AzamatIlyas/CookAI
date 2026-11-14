import { mkdir } from 'node:fs/promises';
import { createRequire } from 'node:module';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
const require=createRequire(resolve(dirname(fileURLToPath(import.meta.url)),'../frontend/package.json'));
const {chromium}=require('@playwright/test');
async function main(){
 const browser=await chromium.launch({headless:true});
 try {
  for (const [variant,folder] of [['A','before'],['B','after']] as const) {
   const page=await browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:1});
   const out=resolve('../docs/screenshots',folder); await mkdir(out,{recursive:true});
   await page.route('**/api/feedback',route=>route.fulfill({status:200,contentType:'application/json',body:'{}'}));
   await page.goto(`http://localhost:5173/${variant.toLowerCase()}`); await page.getByLabel('Ingredient').fill('chicken'); await page.getByRole('button',{name:'Add'}).click();
   await page.getByLabel('Ingredient').fill('rice'); await page.getByRole('button',{name:'Add'}).click();
   await page.getByLabel('Ingredient').fill('tomato'); await page.getByRole('button',{name:'Add'}).click();
   await page.getByRole('button',{name:'Remove rice'}).click();
   await page.screenshot({path:`${out}/01-ingredients.png`,fullPage:true});
   if(variant==='B'){
    await page.getByLabel('Limit recipes by available equipment').check();
    await page.getByLabel('stove').check(); await page.getByLabel('pot').check(); await page.getByLabel('frying pan').check();
    await page.getByLabel('Maximum cooking time').selectOption('45');
   }
   await page.getByRole('button',{name:'Find Recipes'}).click(); await page.waitForURL(`**/${variant.toLowerCase()}/recipes`); await page.screenshot({path:`${out}/02-recommendations.png`,fullPage:true});
   await page.getByRole('button',{name:'View recipe'}).first().click(); await page.waitForURL(/\/recipe\//); await page.screenshot({path:`${out}/03-recipe.png`,fullPage:true});
   await page.getByRole('button',{name:'Start Cooking'}).first().click(); await page.getByText('STEP 1 OF 5',{exact:true}).waitFor();
   await page.getByRole('button',{name:'Next step'}).click(); await page.getByText('STEP 2 OF 5',{exact:true}).waitFor();
   await page.getByRole('link',{name:'← Recipe'}).click(); await page.waitForURL(/\/recipe\//);
   await page.getByRole('button',{name:'Start Cooking'}).first().click(); await page.getByText('STEP 2 OF 5',{exact:true}).waitFor();
   await page.screenshot({path:`${out}/04-cooking.png`,fullPage:true});
   for(let step=3;step<=5;step++){await page.getByRole('button',{name:'Next step'}).click(); await page.getByText(`STEP ${step} OF 5`,{exact:true}).waitFor();}
   await page.getByRole('button',{name:'Finish'}).click(); await page.getByText('How did it go?').waitFor();
   await page.screenshot({path:`${out}/05-feedback.png`,fullPage:true});
   if(variant==='B'){
    await page.getByLabel('Optional comment').fill('The steps were clear.');
    await page.getByLabel('How difficult was it? (optional)').selectOption('2');
   }
   const cooked=page.getByRole('button',{name:'I Cooked It'}); if(await cooked.count()) await cooked.click();
   await page.getByText('Your result was saved.').waitFor(); await page.screenshot({path:`${out}/06-feedback-saved.png`,fullPage:true}); await page.close();
  }
 } finally {await browser.close();}
}
main().catch(error=>{console.error(error);process.exitCode=1;});
