import {View,div,image} from "gpui-kit";
import {v_flex,h_flex,InputState,Input,TextView,ScrollHandle,Checkbox} from "gpui-base";
import {pickFiles,theme,terminalRows,focused,checking,props,closeOverlay} from "herdr";
import {local,thumbnail,collect} from "./bridge.js";
import {web,loopback,filename,category,kind,filtered,groups,types,extension,toggleFilter,asMarkdown,remember,selectedText,startGroup,originKey,batchItems} from "./model.js";
import {platform} from "./platform.js";
import {favoriteFilters,storeFilters,favorites,toggleStar,preference,rememberPreference} from "./favorites.js";
import {pl,en} from "./strings.js";

function read(key){
  try {return JSON.parse(localStorage.getItem(key)||"[]")} catch {return []}
}
function button(id,label,fn,primary=false){
  const t=theme();
  return div().id(id).rounded(7).px(10).py(7).flex_none()
    .bg(primary?t.accent:t.hover).text_color(primary?t.accent_foreground:t.foreground)
    .cursor_pointer().hover(s=>s.bg(primary?t.foreground:t.accent).text_color(primary?t.background:t.accent_foreground))
    .on_click((e,ctx)=>{ctx.stop_propagation();fn(ctx)}).child(label);
}
export default class OpenLocal extends View {
  init(_,cx){
    this.settingsOpen=false;
    this.device=platform();
    this.handle=cx.focus_handle();
    this.scroll=ScrollHandle.new();
    this.lang=localStorage.getItem("language")==="pl"?pl:en;
    this.preferSaved=preference();
    this.filters=favoriteFilters();
    this.data={items:[],host:"",cwd:""};
    this.saved=[]; this.recent=[]; this.group=startGroup(this.preferSaved,this.filters); this.rows=[];
    this.cache=new Map(); this.message=this.lang.loading;
    this.input=InputState.new({placeholder:this.lang.search});
    this.input.on("change",(_,ctx)=>this.refresh(ctx));
    this.input.on("submit",(_,ctx)=>{this.input.blur();this.handle.focus();this.go(ctx,this.active,"open")});
    if(checking()) return;
    this.handle.focus();
    const focus=focused();
    const terminal=props()?.terminal||focus?.shown||focus?.terminal||focus?.agent;
    this.terminal=terminal;
    this.load(cx,[],selectedText(focus,terminal,terminalRows));
  }
  load(cx,files=[],selection=""){
    if(this.loading||this.busy) return;
    this.loading=true;
    const terminal=this.terminal;
    this.message=this.lang.loading;
    cx.notify();
    cx.spawn(async ctx=>{
      try {
        this.saved=await favorites();
        if(!terminal) throw new Error(this.lang.terminal);
        this.data=await collect(terminal,files);
        this.data.items=this.data.items.map(item=>({...item,host:this.data.host||"",
          directory:!!this.data.host&&item.url===this.data.cwd}));
        if(selection && selection.length>2){
          const hits=filtered(this.data.items,"all",selection);
          if(hits.length){
            this.data.items=[...hits,...this.data.items.filter(x=>!hits.includes(x))];
            this.message=this.lang.selection+" · "+selection;
          }
        }
        this.prefix=(this.device.mac?"mac":this.device.os)+":"+(this.data.host||"local")+":";
        this.recent=read(this.prefix+"recent").map(item=>({...item,host:this.data.host||""}));
        this.message=this.data.warning?this.lang.warning:(this.message===this.lang.loading?"":this.message);
        if(files.length) this.group="all";
        this.input.set_value(""); this.cache.clear();
        this.refresh(ctx);
      }catch(e){this.message=String(e)}
      finally { this.loading=false;ctx.notify() }
    });
  }
  importLog(cx){
    if(this.data.host){
      const path=this.input.value().trim();
      if(!/\.(jsonl?|ndjson)$/i.test(path)){
        this.message=this.lang===pl?"Wpisz pełną zdalną ścieżkę JSON lub JSONL w polu wyszukiwania":"Enter a remote JSON or JSONL path in search";
        this.input.focus();cx.notify();return;
      }
      this.load(cx,[path]);return;
    }
    cx.spawn(async ctx=>{
      try{
        const paths=await pickFiles({prompt:"Import JSON / JSONL"});
        if(paths?.length)this.load(ctx,paths);
      }catch(e){this.message=String(e);ctx.notify()}
    });
  }
  refresh(cx){
    const base=["saved","recent"].includes(this.group)?this[this.group]:this.data.items;
    this.rows=filtered(base,this.group,this.input.value(),this.filters);
    this.active=null;
    this.select(0,cx,true);
    cx.notify();
  }
  select(i,cx,scroll=false){
    const item=this.rows[i];
    if(!item||this.active===item) return;
    this.active=item;
    if(scroll) this.scroll.scroll_to_item(i);
    cx.notify();
    if(this.data.copyOnly||this.cache.has(originKey(item))||["other","web"].includes(category(item.url))) return;
    cx.timer.after(220,ctx=>{
      if(this.active!==item||this.cache.has(originKey(item))) return;
      this.cache.set(originKey(item),null);
      ctx.spawn(async current=>{
        try {this.cache.set(originKey(item),await thumbnail(item.host||"","",item.url))}
        catch {this.cache.set(originKey(item),{})}
        current.notify();
      });
    });
  }
  downloadAll(cx){
    if(this.busy||this.loading||this.data.copyOnly)return;
    const items=batchItems(this.rows), l=this.lang;
    let skipped=this.rows.length-items.length, saved=0, failed=0, batch="";
    this.folder=null;
    this.busy=true;
    this.progress="0 / "+items.length;
    cx.notify();
    cx.spawn(async ctx=>{
      for(const [i,item] of items.entries()){
        try{
          const result=JSON.parse(await local("download",item.host||"",item.url,batch));
          if(result.state==="saved"){
            batch=result.batch; this.folder=result.folder; saved++;
          }else skipped++;
        }catch{failed++}
        this.progress=(i+1)+" / "+items.length;
        ctx.notify();
      }
      this.message=l.summary(saved,skipped,failed);
      this.busy=false; this.progress=null; ctx.notify();
    });
  }
  persist(key,items){
    this[key]=items;
    localStorage.setItem(this.prefix+key,JSON.stringify(items));
  }
  go(cx,item,action){
    if(!item||this.busy) return;
    const {url}=item, l=this.lang;
    const copies={copy:url,name:filename(url),markdown:asMarkdown(item)};
    if(copies[action]){
      cx.write_to_clipboard(copies[action]); this.message=l.copied+" · "+filename(url); cx.notify(); return;
    }
    if(action==="star"){
      this.busy=true;
      cx.spawn(async ctx=>{
        try{
          this.saved=await toggleStar(item);
          if(this.group==="saved")this.refresh(ctx);
        }catch(e){this.message=String(e)}
        finally{this.busy=false;ctx.notify()}
      });
      return;
    }
    if(this.data.copyOnly){this.message="Python 3.10+ · "+l.copy;cx.notify();return;}
    if(item.directory){this.message=l.remoteFolder;cx.notify();return;}
    if(action==="quick"&&web(url)) return;
    if(action==="open"&&item.host&&loopback(url))action="tunnel";
    this.busy=true;this.message=l.wait;cx.notify();
    cx.spawn(async ctx=>{
      try{
        const result=await local(action,item.host||"","",url);
        if(action==="save")ctx.write_to_clipboard(result.trim());
        this.message=action==="save"?l.saved:action==="tunnel"?l.tunnel:l.done.replace("macOS",this.device.os);
        if(!web(url)){
          const key=(this.device.mac?"mac":this.device.os)+":"+(item.host||"local")+":recent";
          const recent=remember(read(key),item);
          localStorage.setItem(key,JSON.stringify(recent));
          if(key===this.prefix+"recent")this.recent=recent.map(x=>({...x,host:item.host||""}));
        }
      }catch(e){this.message=String(e)}
      this.busy=false;ctx.notify();
    });
  }
  list(t,l){
    const list=v_flex().id("results").flex_1().min_w(0).min_h(0).overflow_y_scrollbar().track_scroll(this.scroll).gap(7);
    this.rows.forEach((item,i)=>{
      const active=this.active===item;
      const act=(action,label)=>button(action+i,label,ctx=>this.go(ctx,item,action),action==="open"&&active);
      const row=h_flex().items_center().gap(6).child(div().flex_1().truncate().text_size(12).text_color(t.dim).child((this.group==="saved"?(item.host||l.local)+" · ":"")+filename(item.url)))
        .when(!this.data.copyOnly&&!item.directory,el=>el.child(act("open",item.host&&loopback(item.url)?"SSH ↗":l.open)));
      if(!this.data.copyOnly&&!item.directory&&!web(item.url)) row.child(act("finder",this.device.files));
      list.child(v_flex().id("item"+i).flex_none().rounded(10).bg(t.background).p(11).gap(8)
        .border_1().border_color(active?t.accent:t.background)
        .on_hover((over,ctx)=>{if(over)this.select(i,ctx)})
        .on_click((_,ctx)=>{this.handle.focus();this.select(i,ctx)})
        .child(h_flex().items_center().gap(8)
          .child(div().rounded(5).bg(t.hover).px(6).py(3).text_size(10).font_semibold().text_color(t.accent).child(item.directory?l.directory:kind(item.url)))
          .child(div().flex_1().truncate().font_semibold().child(item.title))
          .child(div().text_color(t.accent).child(this.saved.some(x=>originKey(x)===originKey(item))?"★":item.visible?"●":"")))
        .child(row.child(act("copy",l.copy))));
    });
    if(!this.rows.length)list.child(div().p(18).text_color(t.dim).child(l.empty));
    return list;
  }
  detail(t,l,item){
    const url=item.url,shot=this.cache.get(originKey(item));
    const star=this.saved.some(x=>originKey(x)===originKey(item));
    const can=!this.data.copyOnly&&!["web","other"].includes(category(url));
    const act=(a,name,primary=false)=>button("d-"+a,name,ctx=>this.go(ctx,item,a),primary);
    const frame=div().h(268).w_full().flex_none().rounded(9).overflow_hidden().bg(t.popover).flex().items_center().justify_center();
    if(shot?.path)frame.child(image(shot.path).size_full());
    else if(shot?.text){
      const text=/^(MD|MARKDOWN)$/.test(kind(url))
        ? TextView.markdown("md-"+url,shot.text.split("![").join("[")).raw_html(false).selectable(true)
        : div().font_family("Menlo").text_size(12).child(shot.text);
      frame.child(v_flex().id("text-"+url).size_full().p(12).overflow_y_scrollbar().child(text));
    } else if(web(url)){
      frame.child(v_flex().w_full().p(18).gap(10).items_center()
        .child(div().text_size(12).text_color(t.accent).child(loopback(url)?"LOCALHOST":url.split(":")[0].toUpperCase()))
        .child(div().text_size(20).font_semibold().child(url.split("/")[2].split("@").pop()))
        .child(div().text_size(12).text_color(t.dim).child(l===pl?"Bez wczytywania strony":"Page not loaded")));
    }
    else frame.child(div().text_size(can?15:32).text_color(t.dim).child(item.directory?l.directory:can?(shot?l.missing:l.loading):kind(url)));
    const actions=h_flex().gap(7).child(act("open",item.host&&loopback(url)?l.ssh:l.open+"  ↵",true));
    if(!web(url))actions.child(act("quick",this.device.quick)).child(act("finder",this.device.files));
    const panel=v_flex().id("detail").w(446).flex_none().min_h(0).overflow_y_scrollbar().bg(t.background).rounded(12).p(16).gap(13)
      .child(h_flex().items_center().justify_between()
        .child(div().font_semibold().text_color(t.accent).child(l.preview))
        .child(div().text_size(12).text_color(t.dim).child(item.directory?l.directory:(l===en?kind(url):shot?.label)||kind(url))))
      .child(frame).child(div().text_size(17).font_semibold().child(item.title))
      .child(div().text_size(12).text_color(t.dim).child(url))
      .when(!this.data.copyOnly,el=>el.child(item.directory?div().text_color(t.dim).child(l.remoteFolder):actions))
      .child(div().h(1).bg(t.border))
      .child(div().text_size(11).text_color(t.dim).child(l.copy.toUpperCase()))
      .child(h_flex().gap(7).child(act("copy",web(url)?l.link:l.path)).child(act("name",l.name)).child(act("markdown","Markdown")));
    const tools=h_flex().gap(7).child(act("star",star?"★ "+l.remove:"☆ "+l.star));
    if(!this.data.copyOnly&&!item.directory&&item.host&&!web(url))tools.child(act("save",l.save));
    panel.child(tools);
    const ext=extension(url);
    if(ext)panel.child(h_flex().child(this.filterStar(ext,l,true)));
    return panel;
  }
  filterStar(key,l,full=false){
    const on=this.filters.includes(key);
    const name=key.startsWith(".")?key:l.groups[groups.indexOf(key)];
    const label=(on?l.unpin:l.pin)+" "+name;
    return button("filter-"+key,(on?"★":"☆")+" "+(full?label:name),ctx=>this.changeFilter(key,ctx),on).tooltip(label);
  }
  changeFilter(key,ctx){
    const l=this.lang;
    const name=key.startsWith(".")?key:l.groups[groups.indexOf(key)];
    this.filters=toggleFilter(this.filters,key);
    storeFilters(this.filters);
    if(this.group==="favorites"&&!this.filters.length)this.group="all";
    this.message=(this.filters.includes(key)?l.added:l.removed)+" "+name;
    if(this.group==="favorites"||!this.filters.length)this.refresh(ctx);
    else ctx.notify();
  }
  toggleSettings(ctx){
    this.settingsOpen=!this.settingsOpen;
    this.input.blur();this.handle.focus();ctx.notify();
  }
  filterBar(t,l){
    const bar=h_flex().items_center().flex_none().flex_wrap().gap(4);
    groups.forEach((g,i)=>{
      if(g==="saved")bar.child(div().flex_1().min_w(8));
      const active=this.group===g;
      const tab=div().id(g).flex_none().rounded(7).px(10).py(6).cursor_pointer()
        .bg(active?t.accent:t.popover).text_color(active?t.accent_foreground:t.foreground)
        .hover(style=>style.bg(t.hover).text_color(t.foreground))
        .on_click((_,ctx)=>{
          this.input.blur();this.handle.focus();this.group=g;this.message="";
          if(g==="favorites"&&!this.filters.length)this.settingsOpen=true;
          this.refresh(ctx);
        }).child(l.groups[i]);
      if(g==="favorites"&&this.filters.length)tab.tooltip(this.filters.map(k=>k.startsWith(".")?k:l.groups[groups.indexOf(k)]).join(" · "));
      bar.child(tab);
    });
    return bar;
  }
  settingsPanel(t,l){
    const choices=h_flex().items_center().gap(6).flex_wrap();
    for(const key of types)choices.child(this.filterStar(key,l));
    for(const key of this.filters.filter(k=>k.startsWith("."))){
      choices.child(button("remove-"+key,key+"  ×",ctx=>this.changeFilter(key,ctx),true).tooltip(l.unpin+" "+key));
    }
    const actions=h_flex().gap(6).items_center().flex_wrap()
      .child(button("reload",l.reload,ctx=>this.load(ctx)))
      .child(button("import","Import",ctx=>this.importLog(ctx)))
      .child(button("paste",l===pl?"Wklej":"Paste",ctx=>{
        const text=ctx.read_from_clipboard();
        if(typeof text==="string"){
          this.input.set_value(text.trim().slice(0,512));this.input.focus();this.refresh(ctx);
        }
      }))
      .child(button("language",l===pl?"English":"Polski",ctx=>{
        this.lang=l===pl?en:pl;localStorage.setItem("language",this.lang===en?"en":"pl");ctx.notify();
      }));
    if(this.recent.length)actions.child(button("clear",l.clear,ctx=>{
      this.persist("recent",[]);if(this.group==="recent")this.refresh(ctx);else ctx.notify();
    }));
    return v_flex().id("options").max_h(210).overflow_y_scrollbar().flex_none().gap(10).p(12).rounded(10).bg(t.background)
      .child(h_flex().items_center().justify_between()
        .child(div().font_semibold().child(l.settings+"  ·  "+l.groups[groups.indexOf("favorites")]))
        .child(this.startCheckbox(t,l)))
      .child(choices).child(div().h(1).bg(t.border)).child(actions);
  }
  startCheckbox(t,l){
    const checked=this.preferSaved;
    return h_flex()
      .child(Checkbox.new("prefer-saved").checked(checked).flex().items_center().gap(8)
        .cursor_pointer().rounded(6).px(8).py(5).hover(s=>s.bg(t.hover))
        .on_change((value,ctx)=>{
          rememberPreference(value);
          this.preferSaved=value;
          ctx.notify();
        })
        .child(div().size(16).rounded(4).border_1().border_color(checked?t.accent:t.dim)
          .bg(checked?t.accent:t.background).flex().items_center().justify_center()
          .text_color(t.accent_foreground).child(checked?"✓":""))
        .child(div().child(l.preferSaved)));
  }
  footer(t,l){
    const hint=this.data.copyOnly?"Python 3.10+ · "+l.copy:this.message||l.tip.replace("Quick Look",this.device.quick);
    const total=(this.group==="saved"?this.saved:this.group==="recent"?this.recent:this.data.items).length;
    return h_flex().items_center().gap(12).flex_none().text_color(t.dim)
      .child(div().flex_1().min_w(0).truncate().child(hint))
      .child(div().truncate().child(this.data.copyOnly?"Copy only":this.data.providers?.join(" · ")||"Terminal"))
      .child(div().child(this.rows.length+" / "+total));
  }
  searchBox(t,l){
    return h_flex().h(36).items_center().flex_1().min_w(0).rounded(8).border_1().border_color(t.border).bg(t.background)
      .child(Input.new(this.input).h(34).flex_1().min_w(0).px(11).text_size(14).text_color(t.foreground))
      .when(Boolean(this.input.value()),el=>el.child(button("reset","×",ctx=>{
        this.input.set_value("");this.handle.focus();this.refresh(ctx);
      }).tooltip(l===pl?"Wyczyść":"Clear")));
  }
  render(cx){
    const t=theme(),l=this.lang,close=()=>closeOverlay(props().overlay);
    const body=h_flex().flex_1().min_h(0).gap(15).child(this.list(t,l));
    if(this.active) body.child(this.detail(t,l,this.active));
    return v_flex().id("local").track_focus(this.handle).size_full().min_h(0).p(19).gap(12)
      .bg(t.popover).text_color(t.foreground).text_size(13)
      .on_key_down((e,ctx)=>{
        const i=this.rows.indexOf(this.active);
        if(e.key==="escape"){
          if(!this.settingsOpen)return close();
          ctx.stop_propagation();return this.toggleSettings(ctx);
        }
        if(e.key==="down"||e.key==="up")this.select(i+(e.key==="down"?1:-1),ctx,true);
        else if(e.key==="enter")this.go(ctx,this.active,"open");
        else if(e.key==="space"&&this.handle.is_focused())this.go(ctx,this.active,"quick");
        else if(e.key==="/")this.input.focus();
        else return;
        ctx.stop_propagation();
      })
      .child(h_flex().items_center().gap(10)
        .child(div().text_size(18).font_semibold().child("Open Local"))
        .child(div().max_w(160).truncate().text_color(t.accent).child(this.data.host||this.device.os))
        .child(this.searchBox(t,l))
        .when(Boolean(this.folder),el=>el.child(button("folder",l.folder,ctx=>{
          ctx.spawn(async current=>{
            try{await local("open","","",this.folder)}catch(e){this.message=String(e);current.notify()}
          });
        })))
        .when(!this.data.copyOnly,el=>el.child(button("download",this.progress||l.download,ctx=>this.downloadAll(ctx),!this.busy&&batchItems(this.rows).length>0)))
        .child(button("settings","⚙︎",ctx=>this.toggleSettings(ctx),this.settingsOpen).text_size(17).tooltip(l.settings))
        .child(button("close","×",close).text_size(17).tooltip(l.close+" · Esc")))
      .child(this.filterBar(t,l))
      .when(this.settingsOpen,el=>el.child(this.settingsPanel(t,l)))
      .child(body).child(this.footer(t,l));
  }
}
