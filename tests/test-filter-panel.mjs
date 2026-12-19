import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import vm from "node:vm";
import * as model from "../mods/open-local/model.js";
import * as strings from "../mods/open-local/strings.js";

// Exercise the panel lifecycle with an in-memory Herdr settings store.
const source=name=>readFileSync(new URL("../mods/open-local/"+name+".js",import.meta.url),"utf8")
  .replace(/^import .*$/gm,"").replace(/^export (default )?/gm,"");
const settings=new Map([["open-local.preferSaved",true]]);
const saved=[{url:"/old/sample.png",title:"Old file",host:"remote"}];
const items=["a.html","b.PNG","c.jpg","d.md"].map(name=>({title:name,url:"/session/"+name}));
let session={items,providers:["Test"]};
const jobs=[];
const cx={focus_handle:()=>({focus(){}}),notify(){},timer:{after(){}},spawn:fn=>jobs.push(fn(cx))};
const Panel=vm.runInNewContext(source("favorites")+"\n"+source("main")+"\nOpenLocal",{
  ...model,...strings,View:class {},platform:()=>({mac:true}),ScrollHandle:{new:()=>({scroll_to_item(){}})},
  localStorage:{getItem:()=>null},shared:key=>settings.get(key),setShared:(k,v)=>settings.set(k,v),
  InputState:{new:()=>({on(){},blur(){},value:()=>"",set_value(){}})},checking:()=>false,props:()=>({}),
  focused:()=>({terminal:"active"}),terminalRows(){},appHome:()=>"/mock",readTextFile:async()=>JSON.stringify(saved),
  collect:async()=>session
});
async function open(){
  const view=new Panel();
  view.init(null,cx);
  await Promise.all(jobs.splice(0));
  return view;
}
const names=view=>Array.from(view.rows,item=>item.title);
let view=await open();
assert.equal(view.group,"all");
view.changeFilter("html",cx);
view.changeFilter("image",cx);
view=await open();
assert.equal(view.group,"favorites");
assert.deepEqual(names(view),["a.html","b.PNG","c.jpg"]);
assert.equal(view.settingsOpen,false);
view.toggleSettings(cx);
assert.equal(view.settingsOpen,true);
view.toggleSettings(cx);
assert.equal(view.settingsOpen,false);
assert.equal(view.group,"favorites");
assert.deepEqual(names(view),["a.html","b.PNG","c.jpg"]);
assert.equal(view.saved[0].host,"remote");
view.changeFilter("image",cx);
view.changeFilter(".png",cx);
view=await open();
assert.deepEqual(names(view),["a.html","b.PNG"]);
view.changeFilter(".png",cx);
view.changeFilter("html",cx);
assert.equal(view.group,"all");
assert.equal(view.rows.length,4);
view.changeFilter(".md",cx);
settings.set("open-local.preferSaved",false);
assert.equal((await open()).group,"all");
session={items:[{title:"Project folder",url:"/session"},...items],host:"remote",cwd:"/session"};
view=await open();
assert.equal(view.data.items[0].directory,true);
assert.equal(view.data.items[1].directory,false);
assert.equal(model.batchItems(view.data.items).length,4);
view.go(cx,view.data.items[0],"open");
assert.equal(view.message,strings.en.remoteFolder);
assert.equal(view.busy,undefined);
console.log("Panel reopen, type and extension preferences, preserved files PASS");
