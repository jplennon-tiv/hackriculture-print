// Publish/verify the accepted current edition; never reinstall a retired assembly.
import fs from 'node:fs';
import path from 'node:path';
import {createHash} from 'node:crypto';
import {fileURLToPath} from 'node:url';
const root = fileURLToPath(new URL('../', import.meta.url));
const record = JSON.parse(fs.readFileSync(path.join(root, 'docs/publication/current-edition/EDITION.json'), 'utf8'));
const hash = async file => {
  const sum = createHash('sha256');
  for await (const chunk of fs.createReadStream(file)) sum.update(chunk);
  return sum.digest('hex');
};
const verify = async item => {
  const file = path.resolve(root, item.path);
  if (!file.startsWith(root) || !fs.existsSync(file) || await hash(file) !== item.sha256)
    throw new Error(`Accepted edition source is missing or changed: ${item.path}. Review the edition record; do not fall back to the retired book.`);
  return file;
};
if (record.status !== 'official-working-edition') throw new Error('No adopted current edition is recorded.');
const source = await verify(record.accepted_assembly);
for (const item of record.sources) await verify(item);
const destination = path.resolve(root, record.pdf.path);
if (!destination.startsWith(root) || record.pdf.sha256 !== record.accepted_assembly.sha256)
  throw new Error('The current edition must be the exact accepted assembly.');
if (!fs.existsSync(destination)) {
  fs.mkdirSync(path.dirname(destination), {recursive: true});
  fs.copyFileSync(source, destination, fs.constants.COPYFILE_EXCL);
}
await verify(record.pdf);
console.log(`Official interior verified: ${destination}`);
console.log(`${record.pages} pages. Native text and independent artwork layers preserved. Image-resolution and printer preparation remain pending.`);
