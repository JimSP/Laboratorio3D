import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
const [engine, library, source, target, ...defines] = process.argv.slice(2);
const {createOpenSCAD} = await import(pathToFileURL(engine));
let errors = false;
const instance = (await createOpenSCAD({noInitialRun:true, printErr(line){
  if (/ERROR:|Can't open (include|library)|Ignoring unknown module/.test(line)) errors = true;
  console.error(line);
}})).getInstance();
function load(dir, virtual, recurse) {
  for(const entry of fs.readdirSync(dir,{withFileTypes:true})){
    const f = path.join(dir,entry.name);
    const v = virtual + '/' + entry.name;
    if(entry.isFile() && entry.name.endsWith('.scad')) instance.FS.writeFile(v,fs.readFileSync(f));
    if(recurse && entry.isDirectory() && !entry.name.startsWith('.')){
      instance.FS.mkdir(v);
      load(f,v,true);
    }
  }
}
instance.FS.mkdir('/BOSL2');
load(library,'/BOSL2',true);
load(path.dirname(source),'',false);
const status=instance.callMain(['/'+path.basename(source),'-o','/saida.stl',...defines]);
if(status || errors) process.exit(1);
fs.writeFileSync(target,instance.FS.readFile('/saida.stl',{encoding:'binary'}),{flag:'wx'});
