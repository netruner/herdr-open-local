import {window as app} from "herdr";
export function platform(){
  const os=app()?.platform||"macos";
  const mac=os==="macos";
  return {os,mac,files:mac?"Finder":os==="windows"?"Explorer":"Files",
    quick:mac?"Quick Look":os==="windows"?"Explorer":"Preview",hotkey:mac?"⌘⇧O":"Ctrl+Shift+O"};
}
