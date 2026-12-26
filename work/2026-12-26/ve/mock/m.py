import subprocess
CSS="""<html><head><meta charset=utf-8><style>*{box-sizing:border-box;margin:0;padding:0}body{width:1600px;height:1000px;font-family:'Segoe UI',Inter,sans-serif;background:#fff;overflow:hidden;color:#222}
.rib{height:70px;background:#107c41;color:#fff;display:flex;align-items:center;padding:0 30px;font-size:26px;font-weight:600;gap:40px}
.fx{height:64px;border-bottom:2px solid #ddd;display:flex;align-items:center;font-size:26px}
.nm{width:120px;border-right:2px solid #ddd;height:100%;display:flex;align-items:center;justify-content:center;color:#444}
.fb{padding:0 20px;font-family:Consolas,'JetBrains Mono',monospace;color:#1a1a1a}
table{border-collapse:collapse;font-size:24px}td,th{border:1px solid #d4d4d4;padding:9px 14px;height:46px;white-space:nowrap}
th{background:#f3f3f3;font-weight:500;color:#555}.rn{background:#f3f3f3;color:#666;text-align:center;width:50px}
.sel{outline:4px solid #107c41;outline-offset:-3px}.sp{background:#e8f4ec}
</style></head><body>%s</body></html>"""
data=[("Ad","Şehir","Satış"),("Ayşe","İzmir","12.400"),("Mert","Ankara","8.900"),("Zeynep","İzmir","15.200"),("Can","İstanbul","9.700"),("Elif","İzmir","11.050"),("Burak","Ankara","7.300"),("Deniz","İstanbul","13.600")]
res=[("Ayşe","İzmir","12.400"),("Zeynep","İzmir","15.200"),("Elif","İzmir","11.050")]
def sheet(formula, cell, right):
    rows="<tr><th></th>"+"".join(f"<th>{c}</th>" for c in "ABCDEFG")+"</tr>"
    for i in range(12):
        r=data[i] if i<len(data) else ("","","")
        rr=right[i] if i<len(right) else ("","","")
        cls=lambda j: (' class="sel sp"' if (i==1 and j==0 and right) else (' class=sp' if rr[0] and right else ''))
        rows+=f"<tr><td class=rn>{i+1}</td>"+"".join(f"<td style='width:170px;{'font-weight:700' if i==0 else ''}'>{x}</td>" for x in r)+"<td style='width:60px'></td>"+"".join(f"<td{cls(j)} style='width:170px;{'font-weight:700;background:#fff' if i==0 else ''}'>{x}</td>" for j,x in enumerate(rr))+"</tr>"
    return f"<div class=rib><span>Dosya</span><span>Giriş</span><span>Ekle</span><span>Formüller</span><span>Veri</span><span style='margin-left:auto;font-weight:400'>satislar.xlsx · Excel</span></div><div class=fx><div class=nm>{cell}</div><div class=fb>{formula}</div></div><div style='padding:0'><table>{rows}</table></div>"
right=[("Ad","Şehir","Satış")]+res
a=sheet("","E2",[("Ad","Şehir","Satış")])
b=sheet('=FİLTRE(A2:C8; B2:B8="İzmir"; "Yok")',"E2",right)
items=[("EĞERHATA","Hata yerine boş ya da kendi yazını göster"),("METİNBİRLEŞTİR","Bir sütunu virgülle tek hücrede birleştir"),("SIRALA","Tabloyu formülle sırala, kaynak bozulmaz"),("BENZERSİZ","Tekrar edenleri at, listeyi temizle"),("FİLTRE","Şarta uyan satırları tek hücreden çek")]
lst="<div style='height:1000px;background:#0f1f17;color:#fff;padding:60px 80px'><div style='font-size:34px;color:#7fd3a0;font-weight:700;letter-spacing:2px'>EXCEL · 5 FORMÜL</div>"+"".join(f"<div style='display:flex;align-items:center;gap:36px;margin-top:38px'><span style='width:84px;height:84px;border-radius:18px;background:{'#21a366' if i==4 else '#1d3b2c'};font-size:44px;font-weight:800;display:flex;align-items:center;justify-content:center'>{i+1}</span><div><div style='font-size:46px;font-weight:800;font-family:Consolas,monospace'>={n}( )</div><div style='font-size:28px;color:#b9d8c6;margin-top:4px'>{d}</div></div></div>" for i,(n,d) in enumerate(items))+"</div>"
for n,body in [("a",a),("b",b),("liste",lst)]:
    open(n+".html","w").write(CSS.replace("%s",body))
    subprocess.run(["python3","/home/claude/tugpiksel-studio/studio/scripts/mock.py",n+".html","../"+n+".png","--w","1600","--h","1000"],check=True)
