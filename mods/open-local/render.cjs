const fs = require("node:fs");
const path = require("node:path");
const { chromium } = require(path.join(__dirname, "../../data/open-local/runtime/node_modules/playwright-core"));
async function render(file, target) {
  const root = path.dirname(file) + path.sep;
  const browser = await chromium.launch({...(process.env.OPEN_LOCAL_CHROMIUM ? {executablePath:process.env.OPEN_LOCAL_CHROMIUM} : {channel:"chrome"}), chromiumSandbox:true, timeout:4500});
  try {
    const page = await browser.newPage({javaScriptEnabled:false,serviceWorkers:"block",acceptDownloads:false,viewport:{width:1200,height:840}});
    let remaining=24000000;
    await page.route("**/*", async route=>{
      try {
        const req=route.request(), url=new URL(req.url());
        if (url.origin!=="https://preview.invalid" || req.frame()!==page.mainFrame()) return route.abort();
        const asset=fs.realpathSync(path.join(root,decodeURIComponent(url.pathname)));
        if (!asset.startsWith(root) || (asset!==file && !/\.(css|png|jpe?g|gif|webp|svg|avif|woff2?|ttf|ico)$/i.test(asset))) return route.abort();
        const stat=fs.statSync(asset);
        if (!stat.isFile() || (remaining-=stat.size)<0) return route.abort();
        return route.fulfill({path:asset,headers:{"Content-Security-Policy":"default-src 'none'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self' data:; base-uri 'none'"}});
      } catch {return route.abort()}
    });
    await page.goto("https://preview.invalid/"+encodeURIComponent(path.basename(file)),{timeout:3500});
    await page.screenshot({path:target,timeout:2500});
  } finally {await browser.close()}
}
render(...process.argv.slice(2)).catch(e=>{console.error(e.message);process.exitCode=1});
