import {appHome,readTextFile,writeTextFile,shared,setShared} from "herdr";
import {updateStars,normalizeFilters} from "./model.js";

const filterKey="open-local.favoriteFilters";
export const favoriteFilters=()=>normalizeFilters(shared(filterKey));
export const storeFilters=values=>setShared(filterKey,values);

const key="open-local.preferSaved";
const file=()=>appHome()+"/data/open-local/favorites.json";
export function preference(){
  return shared(key)??(localStorage.getItem("preferSaved")==="true");
}
export function rememberPreference(value){
  localStorage.setItem("preferSaved",String(value));
  setShared(key,value);
}
export async function favorites(){
  const raw=await readTextFile(file());
  if(raw===null)return [];
  const entries=JSON.parse(raw);
  if(!Array.isArray(entries))throw new Error("Invalid favorites");
  return entries;
}
export async function toggleStar(item){
  const raw=await readTextFile(file());
  const list=updateStars(raw===null?[]:JSON.parse(raw),item);
  await writeTextFile(file(),JSON.stringify(list),raw);
  return list;
}
