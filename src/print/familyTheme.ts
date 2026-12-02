import themes from './familyThemes.json';
const neutralTheme={id:'unassigned',group:'Unassigned',name:'Neutral',accent:'#808580',deep:'#4f5f55',soft:'#e7e9df',wash:'#f3f3e9',ink:'#173e2c',dark:'#064d32',paper:'#fff8e9',note:'Fallback for an explicitly unassigned category; never a crop-family assignment.'};
export function familyPalette(category:unknown){return themes.find(p=>p.group===category)??neutralTheme}
// Explicit guide identity, including groups spanning botanical/navigation families.
export const troubleFamilies:Record<string,string>={bean_and_pea_troubles:'Peas & Beans',beetroot_troubles:'Roots & Onions',brassica_troubles:'Brassicas',carrot_and_parsnip_troubles:'Roots & Onions',celery_troubles:'Salads & Leafy Crops',florence_fennel_troubles:'Salads & Leafy Crops',cucurbit_troubles:'Cucumbers, Squash & Sweetcorn',lettuce_troubles:'Salads & Leafy Crops',oriental_leaves_troubles:'Brassicas',onion_and_leek_troubles:'Roots & Onions',potato_troubles:'Potato & Tomato Family',spinach_troubles:'Salads & Leafy Crops',tomato_troubles:'Potato & Tomato Family',turnip_swede_radish_troubles:'Brassicas'};
// The primary palette does not imply that every subject belongs to one group.
// Celery Troubles also covers celeriac; show both real labels without inventing
// an eighth category. These are category labels, not condition subheadings.
export const troubleCategoryOverrides:Record<string,string[]>={celery_troubles:['Salads & Leafy Crops','Roots & Onions']};
export function troubleCategoryLabels(slug:string){return troubleCategoryOverrides[slug]??(troubleFamilies[slug]?[troubleFamilies[slug]]:[])}
export function themeStyle(category:unknown){const p=familyPalette(category);return Object.fromEntries(['ink','dark','deep','accent','soft','wash','paper'].map(k=>['--'+k,p[k as keyof typeof p]]))}
