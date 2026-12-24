// node fish.js jobs.json 出力フォルダ
const {chromium}=require("playwright"),fs=require("fs"),http=require("http"),path=require("path"); const root="/home/user/fishingbase-japan/scripts/cg";
const T={".js":"text/javascript",".html":"text/html",".glb":"model/gltf-binary",".webp":"image/webp"};
const sv=http.createServer((q,r)=>{const p=path.join(root,decodeURIComponent(q.url.split("?")[0]));fs.readFile(p,(e,b)=>{r.writeHead(e?404:200,{"content-type":T[path.extname(p)]||"application/octet-stream"});r.end(b)})}).listen(0,async()=>{
 const b=await chromium.launch({args:["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader"]}); const p=await b.newPage(); p.on("console",m=>m.type()=="error"&&console.log(m.text())); p.on("pageerror",e=>console.log(e.message)); await p.goto(`http://localhost:${sv.address().port}/_fish.html`); await p.waitForFunction("window.ready",{timeout:60000});
 for(const j of JSON.parse(fs.readFileSync(process.argv[2]))){const r=await p.evaluate(o=>shot(o),j); fs.writeFileSync(`${process.argv[3]}/${j.name}.png`,Buffer.from(r.png.split(",")[1],"base64")); console.log(j.name,r.mouth.map(v=>+v.toFixed(3)),r.max,r.m.map(v=>+v.toFixed(3)))}
 await b.close(); sv.close()});
