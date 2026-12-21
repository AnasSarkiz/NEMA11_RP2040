import fs from "fs"; import {convertCircuitJsonToGerberFiles} from "circuit-json-to-gerber"
const d=JSON.parse(fs.readFileSync(process.argv[2])); const o=process.argv[3]; fs.mkdirSync(o,{recursive:true})
let f=convertCircuitJsonToGerberFiles(d); if(f.then) f=await f
for(const [k,v] of Object.entries(f)) fs.writeFileSync(o+"/"+k,v)
console.log(Object.keys(f).join(" "))
