import {local} from "./bridge.js";
export async function handleLink({link,source}) {
  if(link.kind!=="file") return "pass";
  try {await local("open",source.machine||"",source.cwd||"",link.path||link.raw)}
  catch(e){
    if(!source.machine && String(e).includes("Python 3.10+ required"))return "pass";
    throw e;
  }
  return "handled";
}
