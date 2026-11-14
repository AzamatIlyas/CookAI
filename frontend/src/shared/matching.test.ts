import {describe,it,expect} from 'vitest';
import {normalizeIngredient} from './normalizeIngredient';
describe('ingredient normalization for recipe details',()=>{
 it('normalizes simple plurals and case',()=>{expect(normalizeIngredient(' TOMATOES ')).toBe('tomato');expect(normalizeIngredient('potatoes')).toBe('potato');expect(normalizeIngredient('eggs')).toBe('egg')});
 it('maps the supported chicken and Russian aliases',()=>{expect(normalizeIngredient('Chicken breast')).toBe('chicken');expect(normalizeIngredient('КУРИЦА')).toBe('chicken');expect(normalizeIngredient('помидор')).toBe('tomato')});
});
