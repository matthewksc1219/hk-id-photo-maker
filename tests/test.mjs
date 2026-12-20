import {readFileSync} from "fs";
import assert from "assert";
const html=readFileSync(new URL("../index.html",import.meta.url),"utf8");
const core=html.match(/<script id="core">([\s\S]*?)<\/script>/)[1];
const mod={exports:{}}; new Function("module","exports",core)(mod,mod.exports);
const {SPECS,mmToPx,printPx,digitalPx,layout4R,cropTransform,headGuide,colorDist,I18N}=mod.exports;
let n=0; const ok=(c,m)=>{assert(c,m);n++;};
// spec values (checked 2026-12-19)
const byId=id=>SPECS.find(s=>s.id===id);
ok(byId("passport").wMm===40&&byId("passport").hMm===50,"passport mm");
ok(byId("passport").headMin===32&&byId("passport").headMax===36,"passport head");
ok(byId("passport").digital.w===1200&&byId("passport").digital.h===1600,"passport digital");
ok(byId("passport").digital.maxKB===5120,"passport 5MB");
ok(byId("home").wMm===33&&byId("home").hMm===48,"home mm");
ok(byId("home").digital.w===354&&byId("home").digital.h===472,"home digital");
ok(byId("home").digital.minKB===20&&byId("home").digital.maxKB===80,"home KB");
ok(byId("student").wMm===38&&byId("resume").hMm===51,"student/resume");
ok(SPECS.length===5,"5 presets");
// mm->px @300dpi
ok(mmToPx(40,300)===472&&mmToPx(50,300)===591,"40x50 px");
ok(mmToPx(33,300)===390&&mmToPx(48,300)===567,"33x48 px");
ok(mmToPx(38,300)===449&&mmToPx(51,300)===602,"38x51 px");
ok(mmToPx(25.4,300)===300,"inch");
ok(printPx(byId("passport")).w===472,"printPx");
ok(digitalPx(byId("passport")).h===1600&&digitalPx(byId("student")).w===449,"digitalPx fallback");
// 4R layout
for(const sp of SPECS){const l=layout4R(sp,999);
  ok(l.sheetW===1200&&l.sheetH===1800,"4R sheet px "+sp.id);
  ok(l.max>=4,"4R fits >=4 "+sp.id+" got "+l.max);
  ok(l.cells.every(c=>c.x>=0&&c.y>=0&&c.x+c.w<=l.sheetW&&c.y+c.h<=l.sheetH),"cells inside "+sp.id);
  const l2=layout4R(sp,2);ok(l2.cells.length===2,"count honoured "+sp.id);
  const l3=layout4R(sp,9999);ok(l3.cells.length===l3.max,"count capped "+sp.id);}
ok(layout4R(byId("passport"),99).max===4,"passport 4R max 4 (2x2, 3 rows of 50mm cannot fit 152mm with margins)");
// crop math: cover fit
let tr=cropTransform(1000,1000,400,500,1,0,0,0);
ok(tr.dw>=400&&tr.dh>=500,"cover");ok(Math.abs(tr.cx-200)<1e-9&&Math.abs(tr.cy-250)<1e-9,"centre");
tr=cropTransform(2000,1000,1200,1600,1,0,0,0);ok(tr.dh===1600&&tr.dw===3200,"landscape cover height");
tr=cropTransform(1000,1000,400,500,2,0.1,-0.1,90);
ok(Math.abs(tr.rot-Math.PI/2)<1e-9,"rot90");ok(Math.abs(tr.cx-240)<1e-9,"offset x");
// head guide within frame
for(const sp of SPECS){const g=headGuide(sp);
  ok(g.top>0&&g.chin<1&&g.chin>g.top,"guide "+sp.id);
  ok(Math.abs(g.headFrac-((sp.headMin+sp.headMax)/2)/sp.hMm)<1e-9,"headFrac "+sp.id);}
// colour distance
ok(colorDist([255,255,255],[255,255,255])===0,"dist0");
ok(colorDist([0,0,0],[255,255,255])>440,"dist max");
// i18n completeness
const langs=Object.keys(I18N);ok(langs.length===3,"3 langs");
const keys=Object.keys(I18N["zh-Hant"]);
for(const l of langs){ok(Object.keys(I18N[l]).length===keys.length,"key count "+l);
  for(const k of keys)ok(typeof I18N[l][k]==="string"&&I18N[l][k].length>0,`i18n ${l}.${k}`);}
for(const sp of SPECS)for(const l of langs)ok(sp.name[l]&&sp.sub[l]&&sp.detail[l],`spec text ${sp.id} ${l}`);
// offline: no external resources
ok(!/src="https?:/.test(html)&&!/href="https?:/.test(html),"no external src/href");
ok(!/fetch\(|XMLHttpRequest/.test(html),"no network calls");
ok(html.includes("2026-12-19"),"source date present");
ok(html.includes("唔保證")&&html.includes("does not guarantee"),"no-guarantee wording");
ok(!/adBox|adDemo|adClose|adsense|adsbygoogle/i.test(html),"ad-free: no ad slot/placeholder");
console.log(`PASS ${n} assertions`);
