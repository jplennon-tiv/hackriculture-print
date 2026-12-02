import {describe,it,expect} from 'vitest';
import themes from './familyThemes.json';
import {familyPalette,troubleFamilies,troubleCategoryLabels} from './familyTheme';
import groups from '../../../hackriculture-data/growing_rotation.json';
import vegetables from '../../../hackriculture-data/generated/master/vegetables.json';
import troubles from '../../../hackriculture-data/generated/master/troubles.json';

function luminance(hex:string){
 const v=[1,3,5].map(i=>parseInt(hex.slice(i,i+2),16)/255).map(v=>v<=.04045?v/12.92:((v+.055)/1.055)**2.4);
 return v[0]*.2126+v[1]*.7152+v[2]*.0722;
}
function contrast(a:string,b:string){const x=luminance(a),y=luminance(b);return(Math.max(x,y)+.05)/(Math.min(x,y)+.05)}

describe('seven growing-group print themes',()=>{
 it('joins the shared rotation groups by the same exact ID and label',()=>{
  expect(themes.map(t=>({id:t.id,label:t.group}))).toEqual(groups.groups.map(g=>({id:g.id,label:g.label})));
 });
 it('resolves every live crop and Troubles page without a legacy or neutral fallback',()=>{
  for(const [key,v]of Object.entries(vegetables))expect(familyPalette(v.category).group,key).toBe(v.category);
  for(const key of Object.keys(troubles)){
   expect(troubleFamilies[key],key).toBeTruthy();
   expect(familyPalette(troubleFamilies[key]).group,key).toBe(troubleFamilies[key]);
   for(const label of troubleCategoryLabels(key))expect(familyPalette(label).group,key).toBe(label);
  }
  expect(familyPalette('Root Crops').group).toBe('Unassigned');
  expect(troubleCategoryLabels('celery_troubles')).toEqual(['Salads & Leafy Crops','Roots & Onions']);
 });
 it('keeps body copy and category headings readable over their supporting fills',()=>{
  for(const theme of themes){
   for(const surface of ['paper','soft','wash']as const)expect(contrast(theme.ink,theme[surface]),`${theme.group} ink/${surface}`).toBeGreaterThanOrEqual(4.5);
   expect(contrast(theme.deep,theme.paper),`${theme.group} heading/paper`).toBeGreaterThanOrEqual(4.5);
  }
 });
});
