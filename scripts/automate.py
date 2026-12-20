#!/usr/bin/env python3
"""一鍵流水線：測試 -> 三語/離線檢查 -> 密鑰掃描 -> 打包 zip + SHA-256 -> 報告"""
import hashlib, os, re, subprocess, sys, zipfile
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
def run(cmd):
    print("+"," ".join(cmd)); r=subprocess.run(cmd,capture_output=True,text=True)
    print(r.stdout.strip()[-500:]); 
    if r.returncode: print(r.stderr[-1000:]); sys.exit(r.returncode)
run(["node","tests/test.mjs"])
html=open("index.html",encoding="utf-8").read()
assert not re.search(r'src="https?:|href="https?:',html),"external resource"
print("offline check OK, index.html",len(html),"bytes")
pat=re.compile(r"(sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY|api[_-]?key\s*[:=]\s*[\"\'][^\"\']{8,})",re.I)
hits=[]
for dp,dn,fn in os.walk("."):
    dn[:]=[d for d in dn if d not in (".git","__pycache__")]
    for f in fn:
        p=os.path.join(dp,f)
        if f.endswith((".png",".zip",".jpg")): continue
        try: t=open(p,encoding="utf-8",errors="ignore").read()
        except: continue
        if pat.search(t): hits.append(p)
assert not hits,f"secret-like patterns: {hits}"
print("secret scan clean")
out=os.path.expanduser("~/workspace/your_files/HkIdPhotoMaker.zip")
os.makedirs(os.path.dirname(out),exist_ok=True)
with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED) as z:
    for dp,dn,fn in os.walk("."):
        dn[:]=[d for d in dn if d not in (".git","__pycache__")]
        for f in fn:
            p=os.path.join(dp,f)
            if p.endswith(".zip"): continue
            z.write(p,os.path.join("HkIdPhotoMaker",os.path.relpath(p,".")))
sha=hashlib.sha256(open(out,"rb").read()).hexdigest()
open(out+".sha256","w").write(f"{sha}  HkIdPhotoMaker.zip\n")
print("zip:",out,os.path.getsize(out),"bytes sha256",sha)
