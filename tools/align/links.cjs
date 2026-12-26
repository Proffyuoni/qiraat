/* The links of every recitation in library.js, for the other tools: node links.cjs <app folder> > A.json
   {"<name of its word times>": [114 links]} */
const fs=require('fs'),d=process.argv[2],grab=(f,a,z)=>{const t=fs.readFileSync(d+'/'+f,'utf8'),i=t.indexOf(a);return t.slice(i,z?t.indexOf(z,i)+z.length:undefined)};
const{R,SN,L}=new Function(fs.readFileSync(d+'/library.js','utf8')+';const pad=n=>String(n).padStart(3,"0");'+grab('index.html','const SN=[','];')+grab('index.html','const linkTo=','\n')+';return{R:READERS,SN,L:linkTo}')();
const o={};for(const r of R)for(const n of r.n)for(const v of[{times:n.id,...n},...n.more||[]])o[v.times]=SN.map((_,s)=>L(v,s));
console.log(JSON.stringify(o));
