#!/usr/bin/env python3
"""Browser test + screenshots (Playwright/Chromium). Synthetic portrait only."""
import os, struct, sys
from PIL import Image, ImageDraw
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(f"{ROOT}/docs/screenshots",exist_ok=True)
# synthetic portrait 1200x1500, near-white bg, simple head/shoulders
im=Image.new("RGB",(1200,1500),(238,240,242)); d=ImageDraw.Draw(im)
d.ellipse([380,180,820,760],fill=(240,200,170))          # face
d.pieslice([360,120,840,560],180,360,fill=(60,45,35))    # hair
d.ellipse([500,430,560,480],fill=(40,40,40)); d.ellipse([640,430,700,480],fill=(40,40,40))
d.arc([520,540,680,660],15,165,fill=(160,80,70),width=10)
d.rectangle([560,720,640,860],fill=(240,200,170))
d.polygon([(200,1500),(350,900),(850,900),(1000,1500)],fill=(35,70,110))  # shirt
sample="/tmp/hkid-sample.png"; im.save(sample)

from playwright.sync_api import sync_playwright
def jpeg_size(path):
    with open(path,"rb") as f: data=f.read()
    i=2
    while i<len(data)-9:
        if data[i]!=0xFF: i+=1; continue
        m=data[i+1]
        if m in (0xC0,0xC1,0xC2):
            h,w=struct.unpack(">HH",data[i+5:i+9]); return w,h
        ln=struct.unpack(">H",data[i+2:i+4])[0]; i+=2+ln
    return None
checks=[]
def ok(c,m): checks.append((bool(c),m)); print(("PASS " if c else "FAIL ")+m)
with sync_playwright() as p:
    b=p.chromium.launch()
    for name,w,h in [("mobile",390,844),("tablet",820,1180),("desktop",1440,900)]:
        pg=b.new_page(viewport={"width":w,"height":h})
        errors=[]; pg.on("pageerror",lambda e:errors.append(str(e)))
        pg.goto("file://"+ROOT+"/index.html"); pg.wait_for_timeout(400)
        overflow=pg.evaluate("document.documentElement.scrollWidth>document.documentElement.clientWidth+1")
        ok(not overflow,f"{name} no horizontal overflow")
        ok(not errors,f"{name} no page errors {errors}")
        if name=="desktop":
            pg.set_input_files("#fileInput",sample); pg.wait_for_timeout(600)
            ok("1200" in pg.inner_text("#photoStatus"),"photo loaded status")
            # background blue
            pg.click('.sw[data-bg="#438edb"]'); pg.wait_for_timeout(300)
            px=pg.evaluate("""()=>{const c=document.getElementById('preview');const d=c.getContext('2d').getImageData(4,4,1,1).data;return [d[0],d[1],d[2]]}""")
            ok(abs(px[0]-0x43)<25 and abs(px[2]-0xdb)<25,f"bg replaced blue corner {px}")
            # downloads: passport digital 1200x1600, sheet 1200x1800, home digital 354x472
            for btn,exp,label in [("#dlDigitalJpg",(1200,1600),"passport digital"),
                                  ("#dlSheetJpg",(1200,1800),"4R sheet"),
                                  ("#dlPrintPng",None,"print png")]:
                with pg.expect_download() as dl: pg.click(btn)
                path="/tmp/"+dl.value.suggested_filename; dl.value.save_as(path)
                if exp: ok(jpeg_size(path)==exp,f"{label} size {jpeg_size(path)}")
                else:
                    with Image.open(path) as i2: ok(i2.size==(472,591),f"print png {i2.size}")
            pg.click("#specCards .spec:nth-child(3)"); pg.wait_for_timeout(300)  # home
            with pg.expect_download() as dl: pg.click("#dlDigitalJpg")
            path="/tmp/"+dl.value.suggested_filename; dl.value.save_as(path)
            sz=os.path.getsize(path)
            ok(jpeg_size(path)==(354,472),f"home digital {jpeg_size(path)}")
            ok(15000<=sz<=90000,f"home digital bytes {sz} (target 20-80KB)")
            # language switch
            pg.select_option("#langSel","en"); pg.wait_for_timeout(300)
            ok("Choose purpose" in pg.inner_text("body"),"english UI")
            pg.select_option("#langSel","zh-Hans"); pg.wait_for_timeout(300)
            ok("选用途" in pg.inner_text("body"),"simplified UI")
            pg.select_option("#langSel","zh-Hant"); pg.wait_for_timeout(300)
            # advanced + custom + template
            pg.click("#modeBtn"); pg.fill("#custW","29"); pg.fill("#custH","35"); pg.click("#custApply")
            pg.wait_for_timeout(300)
            ok("29×35" in pg.inner_text("#outputInfo"),"custom 29x35 applied")
            pg.fill("#tplName","test-tpl"); pg.click("#tplSave"); pg.wait_for_timeout(200)
            ok("test-tpl" in pg.inner_text("#tplSel"),"template saved")
            # clear
            pg.click("#clearBtn"); pg.wait_for_timeout(200)
            ok(pg.inner_text("#photoStatus")!="","clear status shown")
            pg.evaluate("window.scrollTo(0,0)")
        pg.screenshot(path=f"{ROOT}/docs/screenshots/{name}.png",full_page=False)
        pg.close()
    b.close()
failed=[m for c,m in checks if not c]
print(f"\n{len(checks)-len(failed)}/{len(checks)} browser checks passed")
sys.exit(1 if failed else 0)
