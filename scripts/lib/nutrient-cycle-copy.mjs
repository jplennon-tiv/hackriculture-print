import fs from 'node:fs';
import {fileURLToPath} from 'node:url';

export const nutrientCopyPath = fileURLToPath(new URL('../../../hackriculture-resources/summaries/nutrient-cycles/copy.json', import.meta.url));

// Same {measurementName} / {imperial, metric} convention as the other topic pages.
export function resolveNutrientCycleCopy(copy, units) {
  if (!['imperial', 'metric'].includes(units)) throw new Error('Unsupported units: ' + units);
  const resolve = value => {
    if (typeof value === 'string') return value.replace(/\{(\w+)\}/g, (_, key) => {
      const pair = copy.measurements?.[key];
      if (!pair || !['imperial', 'metric'].every(unit => typeof pair[unit] === 'string' && pair[unit].trim())) {
        throw new Error('Missing measurement pair: ' + key);
      }
      return pair[units];
    });
    if (Array.isArray(value)) return value.map(resolve);
    if (value && typeof value === 'object') return Object.fromEntries(Object.entries(value).map(([key, item]) => [key, resolve(item)]));
    return value;
  };
  return resolve(copy);
}

export function readNutrientCycleCopy(units) {
  return resolveNutrientCycleCopy(JSON.parse(fs.readFileSync(nutrientCopyPath, 'utf8')), units);
}
