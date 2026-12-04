import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {nutrientCopyPath, readNutrientCycleCopy, resolveNutrientCycleCopy} from './lib/nutrient-cycle-copy.mjs';
const source = JSON.parse(fs.readFileSync(nutrientCopyPath, 'utf8'));
const seaweed = copy => copy.examples.find(example => example.key === 'seaweed').text;
test('live source gives each edition only its own seaweed depth and preserves the advice', () => {
  assert.match(seaweed(source), /Pile it up to \{seaweedDepth\} deep/);
  for (const [units, depth, other] of [['imperial', '6 inches', '15 cm'], ['metric', '15 cm', '6 inches']]) {
    const resolved = readNutrientCycleCopy(units);
    assert.equal(seaweed(resolved), seaweed(source).replace('{seaweedDepth}', depth));
    assert.ok(!seaweed(resolved).includes(other));
    assert.ok(!seaweed(resolved).includes('{'));
    assert.deepEqual(resolved.table, source.table);
    assert.deepEqual(resolved.examples.slice(0, 2), source.examples.slice(0, 2));
  }
  assert.match(seaweed(source), /\{seaweedDepth\}/);
});
test('missing unit values and unknown tokens stop generation', () => {
  const broken = structuredClone(source); delete broken.measurements.seaweedDepth.metric;
  assert.throws(() => resolveNutrientCycleCopy(broken, 'imperial'), /Missing measurement pair/);
  broken.examples[2].text = 'Pile it {unknownDepth} deep';
  assert.throws(() => resolveNutrientCycleCopy(broken, 'metric'), /Missing measurement pair/);
  assert.throws(() => readNutrientCycleCopy('traditional'), /Unsupported units/);
});
