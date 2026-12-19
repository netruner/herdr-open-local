export const types=["html","image","doc","code","web","other"];
export const groups=["all",...types,"favorites","saved","recent"];
export function extension(url){
  if(web(url))return "";
  return filename(url).match(/\.[a-z0-9]{1,16}$/i)?.[0].toLowerCase()||"";
}
export function normalizeFilters(values){
  if(!Array.isArray(values))return [];
  return [...new Set(values.filter(x=>typeof x==="string"&&(types.includes(x)||/^\.[a-z0-9]{1,16}$/.test(x))))];
}
export function toggleFilter(values,key){
  return values.includes(key)?values.filter(x=>x!==key):normalizeFilters([...values,key]);
}
export const filename=url=>(web(url)?url.split(/[?#]/)[0]:url).replaceAll("\\","/").split("/").pop()||url;
export const web=url=>/^https?:\/\//i.test(url);
export const loopback=url=>/^https?:\/\/(localhost|127\.0\.0\.1|\[::1\]):\d+(?:[/?#]|$)/i.test(url);
export function kind(url){
  if(web(url)) return "WWW";
  return (filename(url).match(/\.([a-z0-9]{1,9})$/i)?.[1]||"file").toUpperCase();
}
export function category(url){
  const k=kind(url);
  if(web(url)) return "web";
  if(/^(HTML?|XHTML)$/.test(k)) return "html";
  if(/^(PNG|JPE?G|WEBP|GIF|HEIC|BMP|AVIF|TIFF)$/.test(k)) return "image";
  if(/^(MD|MARKDOWN|TXT|CSV|PDF)$/.test(k)) return "doc";
  if(/^(JSON|[CM]?JSX?|TSX?|PY|RS|GO|CS|CSS|SQL|SWIFT|YA?ML|TOML|SH|XML|VUE|JAVA|CPP|H)$/.test(k)) return "code";
  return "other";
}
export function filtered(items,group,query,filters=[]){
  const words=query.trim().toLowerCase().split(/\s+/);
  const any=["all","saved","recent"].includes(group);
  const allowed=new Set(group==="favorites"?filters:[group]);
  return items.filter(item=>(any||allowed.has(category(item.url))||allowed.has(extension(item.url)))
    && words.every(w=>(item.title+" "+item.url).toLowerCase().includes(w)));
}
export function asMarkdown(item){
  return "["+item.title.replace(/[\[\]]/g,"") + "](<"+item.url.replaceAll("\\","/").replace(/>/g,"%3E")+">)";
}
export function remember(items,item){
  return [{title:item.title,url:item.url},...items.filter(x=>x.url!==item.url)].slice(0,40);
}
export function selectedText(focus,terminal,read){
  if(!focus?.selection || (focus.shown||focus.terminal)!==terminal) return "";
  const {start,end}=focus.selection;
  if(start.row!==end.row) return "";
  const cells=read(terminal,start.row,1)?.rows?.[0]?.cells||[];
  const from=Math.min(start.col,end.col),to=Math.max(start.col,end.col);
  let col=0,text="";
  for(const cell of cells){
    if(col>=from && col<=to) text+=cell.text||" ";
    col+=cell.wide?2:1;
  }
  return text.trim().slice(0,240);
}

// Minimal mode still offers copy and search when the Python helper is unavailable.
export function screenItems(text){
  const found=new Set();
  for(const token of text.split(/\s+/)){
    const value=token.replace(/[.,;:)\]}]+$/,"");
    if(/^(?:https?:\/\/|file:\/\/\/|\/|[a-z]:[\\/]|~\/|\.\/).+/i.test(value)&&!value.includes("…"))
      found.add(value);
    if(found.size>=120)break;
  }
  return [...found].map(url=>({url,title:filename(url),visible:true}));
}

export function startGroup(enabled, filters){
  return enabled && filters.length ? "favorites" : "all";
}

export function originKey(item){
  return JSON.stringify([item.host||"",item.url]);
}
export function batchItems(rows){
  const files=new Map();
  for(const item of rows){
    if(!item.directory&&!web(item.url)&&/^(?:\/(?!\/)|[a-z]:[\\/]|file:\/\/\/)/i.test(item.url))
      files.set(originKey(item),item);
  }
  return [...files.values()];
}
export function updateStars(list,item){
  const key=originKey(item);
  if(list.some(x=>originKey(x)===key))return list.filter(x=>originKey(x)!==key);
  return [{url:item.url,title:item.title,host:item.host||""},...list];
}
