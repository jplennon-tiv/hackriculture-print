import { readFileSync } from 'node:fs';
import { readRecord } from '../../../../hackriculture-data/lib/records.mjs';

const registry = JSON.parse(
  readFileSync(new URL('../../../src/print/book/troubleMasks.json', import.meta.url), 'utf8'),
);
const artwork = {};
for (const [group, masks] of Object.entries(registry.groups)) {
  const record = readRecord('troubles', group);
  const placed = new Map(masks.map(({ key, src, sourceSha256 }) => [key, { src, sourceSha256 }]));
  artwork[group] = Object.entries(record.conditions).map(([key, condition]) => {
    const source = placed.get(key);
    return {
      key,
      title: condition.name,
      description: condition.visual_heading,
      src: source?.src ?? condition.image,
      sha256: source?.sourceSha256 ?? condition.image_revision,
    };
  });
}
process.stdout.write(JSON.stringify(artwork));
