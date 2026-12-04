import fs from 'node:fs/promises';
import path from 'node:path';
import crypto from 'node:crypto';
import sharp from 'sharp';
const root='/Users/johnlennon/Documents/web_site/hackriculture-print';
const output=path.join(root,'output/pdf/opener-soft-focus-correction-2026-12-04');
await fs.mkdir(path.join(output,'images'),{recursive:true});
const names=new Set(['Vegetable-Guides-7','Vegetable-Troubles-97']);
const jobs=JSON.parse(await fs.readFile(path.join(root,'docs/publication/remaining-upscayl-2026-12-04/JOBS.json'),'utf8')).filter(j=>names.has(j.name));
const reports=[];
for (const j of jobs) {
 const input=path.join(root,j.input);const source=await fs.readFile(input);
 if(crypto.createHash('sha256').update(source).digest('hex')!==j.inputSha256)throw Error('Input changed');
 const dest=path.join(output,'images',`${j.name}-Original-Cubic-3x.png`);
 try{await fs.access(dest);throw Error('Refusing to replace existing output');}catch(e){if(e.code!=='ENOENT')throw e;}
 const info=await sharp(source).resize({width:j.pixels[0]*3,height:j.pixels[1]*3,kernel:sharp.kernel.cubic,fit:'fill'}).png({compressionLevel:9}).toFile(dest);
 const check=await sharp(dest).metadata();if(check.width!==j.pixels[0]*3||check.height!==j.pixels[1]*3)throw Error('Wrong dimensions');
 reports.push({...j,rejectedOutput:j.output,output:path.relative(root,dest),method:'Conventional cubic interpolation of original pixels; no AI, sharpen, denoise or added blur',sharpVersion:sharp.versions.sharp,outputSha256:crypto.createHash('sha256').update(await fs.readFile(dest)).digest('hex')});
 console.log(j.name,check.width,check.height);
}
await fs.writeFile(path.join(output,'JOBS.json'),JSON.stringify(reports,null,2)+'\n');
