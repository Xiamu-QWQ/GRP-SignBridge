import {readFile, readdir, access} from 'node:fs/promises';
import {resolve, dirname, join} from 'node:path';
import {fileURLToPath} from 'node:url';
import {spawnSync} from 'node:child_process';
const project=fileURLToPath(new URL('../',import.meta.url));
const dist=join(project,'dist');
async function walk(dir){const files=[];for(const entry of await readdir(dir,{withFileTypes:true})){const p=join(dir,entry.name);files.push(...(entry.isDirectory()?await walk(p):[p]));}return files;}
const files=await walk(dist);
let references=0;
for(const file of files){
  if(!/\.(html|css|js)$/.test(file))continue;
  const source=await readFile(file,'utf8');
  if(file.endsWith('.js')){const result=spawnSync(process.execPath,['--check',file],{encoding:'utf8'});if(result.status)throw new Error(result.stderr);}
  for(const match of source.matchAll(/(?:src|href)="(\.\/[^"#?]+)"|url\(['"]?(\.\/[^)'"?]+)['"]?\)/g)){
    const ref=match[1]||match[2];
    const from=file.endsWith('.js')?dist:dirname(file);
    await access(resolve(from,ref));references++;
  }
  for(const match of source.matchAll(/href="#(\/[^"?]*)/g)){
    if(!['/','/project','/studio','/progress','/team'].includes(match[1]))throw new Error(`Unknown route ${match[1]} in ${file}`);
  }
}
const index=await readFile(join(dist,'index.html'),'utf8');
for(const name of ['Zhihan Yao','Zheyu Wang','Shuyi Li','Zhinan Zheng','Yunxi Dong','Chongji Zhao','Kian Ming Lim','Team202606']){
  if(!index.includes(name))throw new Error(`Missing static course information: ${name}`);
}
console.log(`Checked ${files.length} published files, ${references} local asset references, JavaScript syntax, routes and course information.`);
