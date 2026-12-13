import {screenItems} from "./model.js";
import {hc,appHome,exec,window as app} from "herdr";
let runtime;
async function python(){
  if(runtime) return runtime;
  const candidates=app()?.platform==="windows"?[["py","-3"],["python"],["python3"]]:[["python3"],["/opt/homebrew/bin/python3"],["/usr/local/bin/python3"]];
  for(const candidate of candidates){
    const [cmd,...args]=candidate;
    try{
      const r=await exec(cmd,[...args,"-c","import sys;sys.exit(sys.version_info<(3,10))"],{timeout:3000});
      if(r.code===0) return runtime=candidate;
    } catch {}
  }
  throw new Error("Python 3.10+ required");
}
async function invoke(script,args,timeout){
  const [cmd,...flags]=await python();
  const r=await exec(cmd,[...flags,"-B","-X","utf8",appHome()+"/mods/open-local/"+script,...args],{timeout});
  if(r.code!==0) throw new Error(r.stderr.trim().slice(-240)||"Open Local error");
  return r.stdout;
}
export function local(...args){return invoke("local.py",args,27000)}
export async function thumbnail(host,cwd,url){return JSON.parse(await invoke("preview.py",[host,cwd,url],24000))}

export async function collect(terminal,files){
  try {return JSON.parse(await local("list",terminal,...files))}
  catch(error){
    if(files.length)throw error;
    const r=await hc(["read",terminal,"--json"]);
    if(r.code!==0)throw error;
    const items=screenItems(JSON.parse(r.stdout).text);
    return {host:terminal.includes("/")?terminal.split("/")[0]:"",items,providers:["Terminal"],copyOnly:true};
  }
}
