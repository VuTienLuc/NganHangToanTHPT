# -*- coding: utf-8 -*-
"""📺 GIẢI BÀI TẬP SGK — TRÌNH CHIẾU TRÊN LỚP (HTML một file, đăng lên web như bài giảng).

Dữ liệu vào là JSON do AI soạn theo prompt-ai/prompt_giai_sgk_trinh_chieu.md. Mỗi câu một slide:
  • loai "dai_so"  (Đại số – Giải tích): Giả thiết / Kết luận / Hướng giải ngắn hiện từng bước (chữ lớn, màu) / Đáp số.
  • loai "hinh"    (Hình học không gian): Giả thiết / Kết luận ngắn, hình vẽ SVG hiện TỪNG BƯỚC (nét đậm, màu theo bước,
                   nét khuất đứt), hình chiếm 2/3 màn hình, phím H ẩn hình để xem hướng giải; chỉ hiện đáp số.
Trang có đủ mọi phím của bài giảng slide khác (nên học sinh vào lớp học trực tiếp xem được cùng thầy).

Dùng:  python3 giai_sgk_web.py vao.json ra.html
"""
import json, re, sys

MAU_HOP_LE = {"xanh", "do", "cam", "luc", "tim", "den", "hong", "vang"}


def kiem_tra(dl):
    """Trả (loi_nang, canh_bao). Lỗi nặng thì không dựng được."""
    loi, cb = [], []
    if not isinstance(dl, dict):
        return ["Dữ liệu phải là một đối tượng JSON có khoá \"cau\"."], cb
    cau = dl.get("cau")
    if not isinstance(cau, list) or not cau:
        return ["Thiếu danh sách \"cau\" (mỗi câu một mục)."], cb
    for i, c in enumerate(cau, 1):
        ten = f"Câu {i} ({c.get('so', '?')})" if isinstance(c, dict) else f"Câu {i}"
        if not isinstance(c, dict):
            loi.append(f"{ten}: phải là đối tượng."); continue
        if c.get("loai") not in ("dai_so", "hinh"):
            loi.append(f"{ten}: \"loai\" phải là \"dai_so\" hoặc \"hinh\"."); continue
        if not (c.get("dap_so") or "").strip():
            cb.append(f"{ten}: chưa có \"dap_so\".")
        if c["loai"] == "hinh":
            h = c.get("hinh")
            if not isinstance(h, dict) or not isinstance(h.get("diem"), dict) or not h["diem"]:
                loi.append(f"{ten}: thiếu hinh.diem (toạ độ các điểm)."); continue
            if not isinstance(h.get("buoc"), list) or not h["buoc"]:
                loi.append(f"{ten}: thiếu hinh.buoc (các bước vẽ)."); continue
            for k, p in h["diem"].items():
                if not (isinstance(p, list) and len(p) in (2, 3) and all(isinstance(v, (int, float)) for v in p)):
                    loi.append(f"{ten}: điểm {k} phải là [x,y,z] hoặc [X,Y] số.")
            ds = set(h["diem"])
            for j, b in enumerate(h["buoc"], 1):
                for e in (b.get("them") or []):
                    for ten_d in (e.get("c") or []) + (e.get("mat") or []) + (e.get("gv") or []) + (e.get("goc") or []) + ([e["d"]] if isinstance(e.get("d"), str) else []) + ([e["tai"]] if isinstance(e.get("tai"), str) else []):
                        if ten_d not in ds:
                            loi.append(f"{ten}, bước {j}: điểm {ten_d} chưa có trong hinh.diem.")
                    if e.get("mau") and e["mau"] not in MAU_HOP_LE:
                        cb.append(f"{ten}, bước {j}: màu \"{e['mau']}\" lạ (dùng: {', '.join(sorted(MAU_HOP_LE))}).")
    return loi, cb


def chuan(dl):
    """Dữ liệu sạch cho SLIDES."""
    ten = (dl.get("ten_bai") or "Giải bài tập SGK").strip()
    lop = str(dl.get("lop") or "").strip()
    chuong = (dl.get("chuong") or "").strip()
    cs = []
    for c in dl["cau"]:
        x = {k: c.get(k) for k in ("so", "loai", "de", "gt", "kl", "goi_y", "dap_so", "hinh")}
        for k in ("gt", "kl"):
            v = x.get(k)
            x[k] = [v] if isinstance(v, str) and v.strip() else ([str(t) for t in v] if isinstance(v, list) else [])
        gy = []
        for t in (x.get("goi_y") or []):
            gy.append({"t": t, "mau": ""} if isinstance(t, str) else {"t": str(t.get("t", "")), "mau": t.get("mau", "")})
        x["goi_y"] = gy
        x["de"] = (x.get("de") or "").strip()
        x["so"] = (x.get("so") or "").strip()
        x["dap_so"] = (x.get("dap_so") or "").strip()
        cs.append(x)
    slides = [{"kieu": "bia", "tieu": "Bìa", "phu": ten, "ten_bai": ten, "lop": lop, "chuong": chuong,
               "ds": [{"so": x["so"], "loai": x["loai"]} for x in cs]}]
    for i, x in enumerate(cs):
        slides.append({"kieu": x["loai"], "tieu": x["so"] or f"Câu {i + 1}", "phu": ten, "cau": x, "stt": i + 1})
    slides.append({"kieu": "tong", "tieu": "Bảng đáp số", "phu": ten, "ds": [{"so": x["so"], "dap_so": x["dap_so"]} for x in cs]})
    return ten, slides


def dung_html(dl, bat_dau=0):
    loi, _ = kiem_tra(dl)
    if loi:
        raise ValueError("; ".join(loi[:8]))
    ten, slides = chuan(dl)
    js = json.dumps(slides, ensure_ascii=False).replace("</", "<\\/")
    return (MAU.replace("__TIEU__", (ten + " — Giải bài tập trình chiếu").replace("&", "&amp;").replace("<", "&lt;"))
            .replace("/*SLIDES*/[]", js).replace("goSlide(/*BD*/0)", f"goSlide({int(bat_dau)})"))


MAU = r'''<!doctype html>
<html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TIEU__</title>
<script>window.MathJax={tex:{inlineMath:[['$','$'],['\\(','\\)']],displayMath:[['$$','$$'],['\\[','\\]']],macros:{heva:['\\left\\{\\begin{aligned}#1\\end{aligned}\\right.',1],hoac:['\\left[\\begin{aligned}#1\\end{aligned}\\right.',1],vec:['\\overrightarrow{#1}',1]}},options:{skipHtmlTags:['script','noscript','style','textarea','pre']}};</script>
<script async src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-chtml-full.js"></script>
<style>
:root{--bg:#f1f5f9;--card:#fff;--txt:#0f172a;--sub:#475569;--vien:#cbd5e1;--xanh:#2563eb;--do:#dc2626;--cam:#ea580c;--luc:#16a34a;--tim:#7c3aed;--hong:#db2777;--vang:#ca8a04;--den:#0f172a}
body.dark{--bg:#0b1220;--card:#162033;--txt:#f8fafc;--sub:#cbd5e1;--vien:#334155;--den:#e2e8f0}
*{box-sizing:border-box}html,body{height:100%;margin:0}
body{background:var(--bg);color:var(--txt);font-family:"Be Vietnam Pro",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;display:flex;flex-direction:column}
.dau{display:flex;align-items:center;gap:12px;padding:8px 18px;background:linear-gradient(90deg,#1e3a8a,#2563eb);color:#fff}
.dau h1{font-size:20px;margin:0;font-weight:800}.dau .phu{margin-left:auto;font-size:14px;opacity:.9}
.stage{flex:1;min-height:0;padding:12px 16px}
#s-noi{height:100%;overflow:hidden}
.bar{display:flex;gap:8px;flex-wrap:wrap;align-items:center;padding:8px 14px;background:var(--card);border-top:1px solid var(--vien)}
.bar button,.bar select{font:inherit;font-size:14px;font-weight:700;border:1px solid var(--vien);border-radius:10px;padding:7px 12px;background:var(--card);color:var(--txt);cursor:pointer}
.bar button.chinh{background:#2563eb;color:#fff;border-color:#2563eb}.bar button.on{background:#7c3aed;color:#fff;border-color:#7c3aed}
.bar .gian{flex:1}
.bia{height:100%;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;gap:10px}
.bia .nhan{background:#dbeafe;color:#1e40af;border-radius:999px;padding:6px 18px;font-weight:800;letter-spacing:.04em}
.bia h1{font-size:2.4em;margin:4px 0;line-height:1.2;color:var(--xanh)}.bia .ct{color:var(--sub);font-size:1.1em}
.bia .luoi{display:flex;flex-wrap:wrap;gap:10px;justify-content:center;margin-top:14px;max-width:1100px}
.bia .luoi button{font:inherit;font-weight:800;font-size:1.05em;border:0;border-radius:14px;padding:12px 20px;color:#fff;cursor:pointer}
.tc{display:grid;gap:12px;height:100%;align-content:start}
.dh{display:flex;align-items:center;gap:12px}.dh .so{background:var(--xanh);color:#fff;border-radius:12px;padding:6px 16px;font-weight:800;font-size:1.05em;white-space:nowrap}
.dh .de{color:var(--sub);font-size:1em}
.hop{border-radius:16px;padding:12px 18px;background:var(--card);box-shadow:0 2px 12px rgba(15,23,42,.08);border-left:10px solid}
.hop .nh{font-weight:900;font-size:.72em;letter-spacing:.12em;margin-bottom:4px}
.hop.gt{border-color:var(--xanh)}.hop.gt .nh{color:var(--xanh)}.hop.kl{border-color:var(--cam)}.hop.kl .nh{color:var(--cam)}
.hop p{margin:2px 0;font-size:1.25em;line-height:1.45;font-weight:600}
.cot{display:grid;grid-template-columns:5fr 6fr;gap:14px;min-height:0}.cot>div{display:grid;gap:12px;align-content:start}
.hg{display:grid;gap:10px;align-content:start}
.hg h3{margin:0;font-size:.8em;letter-spacing:.1em;color:var(--tim)}
.b{display:flex;gap:12px;align-items:flex-start;border-radius:14px;padding:10px 16px;background:var(--card);box-shadow:0 2px 10px rgba(15,23,42,.08);border-left:10px solid var(--c);opacity:0;transform:translateX(-14px);transition:opacity .35s,transform .35s}
.b.hien{opacity:1;transform:none}.b .n{flex:none;width:2em;height:2em;border-radius:50%;background:var(--c);color:#fff;display:grid;place-items:center;font-weight:900}
.b .t{font-size:1.3em;line-height:1.45;font-weight:600}
.giai-box{border-radius:18px;padding:12px 22px;background:#dcfce7;border:4px solid var(--luc);color:#14532d;opacity:0;transform:scale(.97);transition:opacity .4s,transform .4s;font-size:1.5em;font-weight:900}
body.dark .giai-box{background:#14532d;color:#dcfce7}
.giai-box.hien{opacity:1;transform:none}.giai-box small{display:block;font-size:.5em;letter-spacing:.14em}
.hinh{display:grid;grid-template-columns:2fr 1fr;gap:14px;height:100%;min-height:0}
body.an-hinh .hinh{grid-template-columns:1fr}body.an-hinh .hinh .fig{display:none}
.fig{background:var(--card);border-radius:18px;box-shadow:0 2px 12px rgba(15,23,42,.08);display:grid;min-height:0;overflow:hidden}
.fig svg{width:100%;height:100%}
.pn{display:grid;gap:10px;align-content:start;min-height:0;overflow:hidden}
.cap{border-radius:14px;padding:10px 16px;color:#fff;font-weight:800;font-size:1.15em;background:var(--c)}
.lg{display:none}body.an-hinh .lg{display:grid}
body.an-hinh .cap{display:none}
.tong{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:12px;align-content:start}
.tong .o{background:var(--card);border-radius:14px;padding:12px 16px;border-left:10px solid var(--luc);box-shadow:0 2px 10px rgba(15,23,42,.08)}
.tong .o b{display:block;color:var(--sub);font-size:.8em}.tong .o span{font-size:1.4em;font-weight:900}
.nhan-b{position:fixed;right:14px;bottom:64px;background:#0f172a;color:#fff;border-radius:999px;padding:4px 12px;font-weight:700;font-size:13px;opacity:.85}
@keyframes vao{from{opacity:0}to{opacity:1}}.moi{animation:vao .45s ease-out}
canvas#ve{position:fixed;inset:0;z-index:50;pointer-events:none}canvas#ve.on{pointer-events:auto;cursor:crosshair}
</style></head><body>
<div class="dau"><h1 id="s-tieu"></h1><span class="phu" id="s-phu"></span></div>
<div class="stage"><div id="s-noi"></div></div>
<canvas id="ve"></canvas>
<div class="bar">
 <button onclick="prevSlide()">◀ Trước</button><select id="s-sel" onchange="goSlide(+this.value)"></select><button onclick="nextSlide()">Sau ▶</button>
 <button class="chinh" id="b-buoc" onclick="tien()">▶ Bước tiếp (Space)</button><button onclick="lui()">◀ Bước lại</button>
 <button id="b-hinh" onclick="anHinh()" style="display:none">👁 Ẩn hình (H)</button>
 <span class="gian"></span>
 <button onclick="zoom(-1)">A−</button><button onclick="zoom(1)">A+</button><button id="btn-pen" onclick="togglePen()">✏ Bút</button><button onclick="xoaNet()">🧹</button>
 <button onclick="document.body.classList.toggle('dark')">🌙</button><button onclick="toggleFull()">⛶</button>
</div>
<script>
const SLIDES=/*SLIDES*/[];
const MAU={xanh:'#2563eb',do:'#dc2626',cam:'#ea580c',luc:'#16a34a',tim:'#7c3aed',den:'#0f172a',hong:'#db2777',vang:'#ca8a04'};
const CYC=['xanh','do','luc','cam','tim','hong'];
let cur=0,bs=0,mx=0,zm=1,penOn=false,veDang=false;
const esc=s=>String(s==null?'':s).replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));
const md=s=>esc(s).replace(/\*\*(.+?)\*\*/g,'<b>$1</b>');
const mauCss=m=>'var(--'+(MAU[m]?m:'xanh')+')';
const $=s=>document.querySelector(s);
const hopHTML=(nh,cl,ds)=>ds&&ds.length?`<div class="hop ${cl}"><div class="nh">${nh}</div>${ds.map(t=>'<p>'+md(t)+'</p>').join('')}</div>`:'';
const dapHTML=s=>`<div class="giai-box" data-da="${esc(s.dap_so)}"><small>ĐÁP SỐ</small>${s.dap_so?md(s.dap_so):'—'}</div>`;

/* ---------- hình không gian: SVG từng bước ---------- */
function veHinh(h,upto){
  const kx=(h.kx!=null?h.kx:.46),ky=(h.ky!=null?h.ky:.34),W=1000,H=740,M=70;
  const pr=p=>p.length===3?[p[0]+kx*p[1],p[2]+ky*p[1]]:[p[0],p[1]];
  const ks=Object.keys(h.diem),P2={};ks.forEach(k=>P2[k]=pr(h.diem[k]));
  const xs=ks.map(k=>P2[k][0]),ys=ks.map(k=>P2[k][1]);
  const x0=Math.min(...xs),x1=Math.max(...xs),y0=Math.min(...ys),y1=Math.max(...ys);
  const sc=Math.min((W-2*M)/Math.max(x1-x0,1e-6),(H-2*M)/Math.max(y1-y0,1e-6));
  const ox=(W-sc*(x1-x0))/2-sc*x0,oy=(H-sc*(y1-y0))/2+sc*y1;
  const S=k=>[ox+sc*P2[k][0],oy-sc*P2[k][1]];
  const cx=ks.reduce((a,k)=>a+S(k)[0],0)/ks.length,cy=ks.reduce((a,k)=>a+S(k)[1],0)/ks.length;
  const mauBuoc=i=>(h.buoc[i].mau&&MAU[h.buoc[i].mau])||(i===0?(document.body.classList.contains('dark')?'#e2e8f0':'#0f172a'):MAU[CYC[(i-1)%CYC.length]]);
  let mat='',canh='',diem='',goc='',chu='';const hien={};
  const n=Math.min(upto,h.buoc.length);
  for(let i=0;i<n;i++){
    const cur_=i===n-1,mb=mauBuoc(i),dam=cur_?7:4.2,cls=cur_?' class="moi"':'';
    for(const e of (h.buoc[i].them||[])){
      const mc=(e.mau&&MAU[e.mau])||mb;
      if(e.mat){const pts=e.mat.map(k=>S(k).join(',')).join(' ');e.mat.forEach(k=>hien[k]=hien[k]||mc);mat+=`<polygon${cls} points="${pts}" fill="${mc}" fill-opacity="${cur_?.26:.14}" stroke="none"/>`}
      if(e.c){const dut=e.net==='dut';for(let j=0;j+1<e.c.length;j++){const a=S(e.c[j]),b=S(e.c[j+1]);
          canh+=`<line${cls} x1="${a[0]}" y1="${a[1]}" x2="${b[0]}" y2="${b[1]}" stroke="${mc}" stroke-width="${dam}" stroke-linecap="round"${dut?' stroke-dasharray="14 11"':''}/>`;hien[e.c[j]]=hien[e.c[j]]||mc;hien[e.c[j+1]]=hien[e.c[j+1]]||mc}
        if(e.dong&&e.c.length>2){const a=S(e.c[e.c.length-1]),b=S(e.c[0]);canh+=`<line${cls} x1="${a[0]}" y1="${a[1]}" x2="${b[0]}" y2="${b[1]}" stroke="${mc}" stroke-width="${dam}" stroke-linecap="round"${dut?' stroke-dasharray="14 11"':''}/>`}}
      if(typeof e.d==='string'){hien[e.d]=hien[e.d]||mc}
      if(e.gv){const [a,b,c]=e.gv.map(S),u=[a[0]-b[0],a[1]-b[1]],v=[c[0]-b[0],c[1]-b[1]],lu=Math.hypot(...u)||1,lv=Math.hypot(...v)||1,r=30;
        const p1=[b[0]+u[0]/lu*r,b[1]+u[1]/lu*r],p3=[b[0]+v[0]/lv*r,b[1]+v[1]/lv*r],p2=[p1[0]+v[0]/lv*r,p1[1]+v[1]/lv*r];
        goc+=`<polyline${cls} points="${p1.join(',')} ${p2.join(',')} ${p3.join(',')}" fill="none" stroke="${mc}" stroke-width="3.5"/>`}
      if(e.goc){const [a,b,c]=e.goc.map(S),a1=Math.atan2(a[1]-b[1],a[0]-b[0]),a2=Math.atan2(c[1]-b[1],c[0]-b[0]);let d=a2-a1;while(d>Math.PI)d-=2*Math.PI;while(d<-Math.PI)d+=2*Math.PI;
        const r=46,pa=[b[0]+r*Math.cos(a1),b[1]+r*Math.sin(a1)],pc=[b[0]+r*Math.cos(a2),b[1]+r*Math.sin(a2)],m=a1+d/2;
        goc+=`<path${cls} d="M${pa} A${r} ${r} 0 0 ${d>0?1:0} ${pc}" fill="none" stroke="${mc}" stroke-width="4"/>`;
        if(e.nhan)goc+=`<text${cls} x="${b[0]+(r+26)*Math.cos(m)}" y="${b[1]+(r+26)*Math.sin(m)+9}" text-anchor="middle" font-size="30" font-weight="800" fill="${mc}">${esc(e.nhan)}</text>`}
      if(e.chu){const q=typeof e.tai==='string'?S(e.tai):[W/2,H/2];chu+=`<text${cls} x="${q[0]+(e.dx||0)}" y="${q[1]+(e.dy||-14)}" text-anchor="middle" font-size="32" font-weight="800" font-style="italic" fill="${mc}">${esc(e.chu)}</text>`}
    }
  }
  const huong={tl:[-1,-1],t:[0,-1],tr:[1,-1],l:[-1,0],r:[1,0],bl:[-1,1],b:[0,1],br:[1,1]};
  for(const k of Object.keys(hien)){const [x,y]=S(k);let dx=x-cx,dy=y-cy;const l=Math.hypot(dx,dy)||1;dx/=l;dy/=l;
    if(h.nhan&&huong[h.nhan[k]]){[dx,dy]=huong[h.nhan[k]];const l2=Math.hypot(dx,dy);dx/=l2;dy/=l2}
    diem+=`<circle cx="${x}" cy="${y}" r="6.5" fill="${hien[k]}"/><text x="${x+dx*30}" y="${y+dy*30+11}" text-anchor="middle" font-size="38" font-weight="900" fill="${hien[k]}" stroke="var(--card)" stroke-width="5" paint-order="stroke">${esc(k)}</text>`}
  return `<svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="xMidYMid meet">${mat}${canh}${goc}${diem}${chu}</svg>`;
}

/* ---------- dựng từng loại slide ---------- */
function htmlSlide(s){
  if(s.kieu==='bia'){
    const mc=['xanh','do','luc','cam','tim','hong'];
    return `<div class="bia"><div class="nhan">GIẢI BÀI TẬP SGK · TRÌNH CHIẾU TRÊN LỚP</div><h1>${esc(s.ten_bai)}</h1>
    <div class="ct">${esc((s.lop?'Toán '+s.lop:'Toán')+(s.chuong?' · '+s.chuong:''))} · ${s.ds.length} câu</div>
    <div class="luoi">${s.ds.map((x,i)=>`<button style="background:${MAU[mc[i%6]]}" onclick="goSlide(${i+1})">${esc(x.so||'Câu '+(i+1))}${x.loai==='hinh'?' 📐':''}</button>`).join('')}</div></div>`}
  if(s.kieu==='tong')return `<div class="tc"><div class="dh"><span class="so">Bảng đáp số</span></div><div class="tong" data-fit>${s.ds.map(x=>`<div class="o"><b>${esc(x.so)}</b><span>${md(x.dap_so||'—')}</span></div>`).join('')}</div></div>`;
  const c=s.cau,ds=dapHTML(c);
  if(s.kieu==='dai_so'){
    const m=c.goi_y.length;mx=m+1;
    return `<div class="tc"><div class="dh"><span class="so">${esc(c.so||'Câu '+s.stt)}</span><span class="de">${c.de?md(c.de):''}</span></div>
    <div class="cot" data-fit><div>${hopHTML('GIẢ THIẾT','gt',c.gt)}${hopHTML('KẾT LUẬN','kl',c.kl)}</div>
    <div class="hg"><h3>💡 HƯỚNG GIẢI</h3>${c.goi_y.map((g,i)=>`<div class="b" data-b="${i+1}" style="--c:${mauCss(g.mau||CYC[i%6])}"><span class="n">${i+1}</span><span class="t">${md(g.t)}</span></div>`).join('')}</div></div>${ds}</div>`}
  const h=c.hinh,S=h.buoc.length;mx=S+1;
  const gy=c.goi_y.map((g,i)=>`<div class="b hien" style="--c:${mauCss(g.mau||CYC[i%6])}"><span class="n">${i+1}</span><span class="t">${md(g.t)}</span></div>`).join('');
  return `<div class="hinh"><div class="fig" id="fig"></div><div class="pn" data-fit>
    <div class="dh"><span class="so">${esc(c.so||'Câu '+s.stt)}</span></div>${hopHTML('GIẢ THIẾT','gt',c.gt)}${hopHTML('KẾT LUẬN','kl',c.kl)}
    <div class="cap" id="cap"></div><div class="hg lg">${gy?'<h3>💡 HƯỚNG GIẢI</h3>'+gy:''}</div>${ds}</div></div>`;
}

/* ---------- trạng thái bước ---------- */
function apBuoc(){
  const s=SLIDES[cur],r=$('#s-noi');
  r.querySelectorAll('[data-b]').forEach(e=>e.classList.toggle('hien',+e.dataset.b<=bs));
  const g=r.querySelector('.giai-box');
  if(s.kieu==='hinh'){
    const h=s.cau.hinh,S=h.buoc.length,k=Math.max(1,Math.min(bs,S));
    $('#fig').innerHTML=veHinh(h,k);
    const cp=$('#cap');cp.style.setProperty('--c',k===1?'#334155':MAU[h.buoc[k-1].mau||CYC[(k-2)%CYC.length]]);cp.textContent='Bước '+k+'/'+S+': '+(h.buoc[k-1].ten||'');
    if(g)g.classList.toggle('hien',bs>S);
  }else if(g&&s.kieu==='dai_so'){g.classList.toggle('hien',bs>=mx)}
  $('#b-buoc').textContent=bs>=mx?'▶ Câu tiếp':'▶ Bước tiếp (Space)';
  if(window.LVsync&&(s.kieu==='hinh'||s.kieu==='dai_so'))window.LVsync({b:bs,h:document.body.classList.contains('an-hinh')});
  fitSlide();
}
function sgkApply(t){if(!t)return;const s=SLIDES[cur];if(!s)return;bs=Math.max(s.kieu==='hinh'?1:0,Math.min(mx,t.b|0));document.body.classList.toggle('an-hinh',!!t.h);apBuoc()}
function tien(){const s=SLIDES[cur];if(s.kieu==='hinh'||s.kieu==='dai_so'){if(bs<mx){bs++;apBuoc();return}}nextSlide()}
function lui(){const s=SLIDES[cur];if((s.kieu==='hinh'||s.kieu==='dai_so')&&bs>(s.kieu==='hinh'?1:0)){bs--;apBuoc();return}prevSlide()}
function anHinh(){document.body.classList.toggle('an-hinh');const a=document.body.classList.contains('an-hinh');$('#b-hinh').classList.toggle('on',a);$('#b-hinh').textContent=a?'👁 Hiện hình (H)':'👁 Ẩn hình (H)';apBuoc()}
function fitSlide(){
  const r=$('#s-noi');let sz=Math.round(Math.min(innerHeight/21,innerWidth/38)*zm);sz=Math.max(15,Math.min(46,sz));r.style.fontSize=sz+'px';
  const qua=()=>[...r.querySelectorAll('[data-fit]')].some(e=>e.scrollHeight>e.clientHeight+2)||r.scrollHeight>r.clientHeight+2;
  let n=0;while(qua()&&sz>12&&n++<60){sz--;r.style.fontSize=sz+'px'}
}
function renderSlide(){
  const s=SLIDES[cur];bs=0;mx=0;document.body.classList.remove('an-hinh');
  $('#s-tieu').textContent=s.tieu;$('#s-phu').textContent=(s.phu?s.phu+' · ':'')+(cur+1)+'/'+SLIDES.length;
  $('#s-noi').innerHTML=htmlSlide(s);$('#s-sel').value=String(cur);xoaNet();
  const hh=s.kieu==='hinh';$('#b-hinh').style.display=hh?'':'none';$('#b-hinh').classList.remove('on');$('#b-hinh').textContent='👁 Ẩn hình (H)';
  $('#b-buoc').style.display=(hh||s.kieu==='dai_so')?'':'none';
  if(hh)bs=1;
  apBuoc();fitSlide();
  if(window.MathJax&&MathJax.typesetPromise)MathJax.typesetPromise([$('#s-noi')]).then(fitSlide).catch(()=>{});
}
function goSlide(i){cur=Math.max(0,Math.min(SLIDES.length-1,i));renderSlide()}
function prevSlide(){if(cur>0)goSlide(cur-1)}function nextSlide(){if(cur<SLIDES.length-1)goSlide(cur+1)}
function chonPA(){}function toggleGiai(){const g=$('#s-noi .giai-box');if(g){bs=g.classList.contains('hien')?Math.max(0,mx-1):mx;apBuoc()}}
function zoom(d){zm=Math.max(.6,Math.min(1.6,zm+(d>0?.1:-.1)));fitSlide()}
function toggleFull(){if(!document.fullscreenElement)document.documentElement.requestFullscreen&&document.documentElement.requestFullscreen();else document.exitFullscreen&&document.exitFullscreen()}
const cv=$('#ve'),cx2=cv.getContext('2d');
function resizeCv(){cv.width=innerWidth;cv.height=innerHeight}resizeCv();addEventListener('resize',()=>{resizeCv();fitSlide()});
function xoaNet(){cx2.clearRect(0,0,cv.width,cv.height)}
function togglePen(){penOn=!penOn;cv.classList.toggle('on',penOn);$('#btn-pen').classList.toggle('on',penOn)}
cv.addEventListener('pointerdown',e=>{if(!penOn)return;veDang=true;cx2.beginPath();cx2.moveTo(e.clientX,e.clientY);cx2.strokeStyle='#ef4444';cx2.lineWidth=4;cx2.lineCap='round'});
cv.addEventListener('pointermove',e=>{if(!veDang)return;cx2.lineTo(e.clientX,e.clientY);cx2.stroke()});addEventListener('pointerup',()=>veDang=false);
document.addEventListener('keydown',e=>{
  if(/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName))return;
  const k=e.key;
  if(k==='ArrowRight'||k===' '||k==='Enter'){e.preventDefault();tien()}
  else if(k==='ArrowLeft'){lui()}else if(k==='ArrowDown'||k==='PageDown')nextSlide();else if(k==='ArrowUp'||k==='PageUp')prevSlide();
  else if(k.toLowerCase()==='h'&&SLIDES[cur].kieu==='hinh')anHinh();
  else if(k.toLowerCase()==='f')toggleFull();else if(k.toLowerCase()==='d')document.body.classList.toggle('dark');else if(k.toLowerCase()==='b')togglePen();
});
$('#s-sel').innerHTML=SLIDES.map((s,i)=>`<option value="${i}">${i+1}. ${esc(s.tieu)}</option>`).join('');
goSlide(/*BD*/0);
</script></body></html>'''


# ------------------------------------------------------------------ câu lệnh AI, bóc JSON, thư viện bài đã lưu
import os, shutil, time
THU_MUC = None


def _goc():
    from nh_core import GOC
    return GOC


def trich_json(t):
    """Bóc khối JSON đầu tiên … cuối cùng từ câu trả lời của AI (có thể kèm ```json)."""
    m = re.search(r"\{.*\}", t or "", re.S)
    if not m:
        raise ValueError("Chưa thấy khối JSON (bắt đầu bằng { và kết thúc bằng }).")
    try:
        return json.loads(m.group(0))
    except json.JSONDecodeError as e:
        raise ValueError(f"JSON chưa hợp lệ (dòng {e.lineno}, cột {e.colno}): {e.msg}. Nhờ AI sửa lại và gửi lại.")


def trich_cau(t):
    """Nhận 1 câu mới nhập: đối tượng có "loai", hoặc {"cau":[…]} (lấy câu đầu), hoặc danh sách."""
    m = re.search(r"[\[{].*[\]}]", t or "", re.S)
    if not m:
        raise ValueError("Chưa thấy JSON của câu.")
    try:
        d = json.loads(m.group(0))
    except json.JSONDecodeError as e:
        raise ValueError(f"JSON chưa hợp lệ (dòng {e.lineno}, cột {e.colno}): {e.msg}")
    if isinstance(d, list) and d:
        d = d[0]
    if isinstance(d, dict) and isinstance(d.get("cau"), list) and d["cau"]:
        d = d["cau"][0]
    if not isinstance(d, dict) or "loai" not in d:
        raise ValueError("Câu phải là một đối tượng có \"loai\" (\"dai_so\" hoặc \"hinh\").")
    loi, _ = kiem_tra({"cau": [d]})
    if loi:
        raise ValueError("Câu chưa đúng: " + "; ".join(x.split(": ", 1)[-1] for x in loi[:4]))
    return d


def _doc_prompt():
    return open(os.path.join(_goc(), "prompt-ai", "prompt_giai_sgk_trinh_chieu.md"), encoding="utf-8").read()


def prompt(ten="", lop="", ghi_chu="", co_tep=False):
    t = _doc_prompt()
    ds = "(xem ảnh / PDF đính kèm; lấy các câu hình và câu nâng cao)" if co_tep else "[[DANH SÁCH BÀI TẬP]]"
    if ghi_chu.strip():
        ds += "\n  Ghi chú của thầy: " + ghi_chu.strip()
    return t.replace("[[TÊN BÀI]]", ten or "[[TÊN BÀI]]").replace("[[LỚP]]", str(lop or "[[LỚP]]")).replace("[[DANH SÁCH BÀI TẬP]]", ds)


def prompt_sua(cau, ghi_chu="", ten="", lop="", co_tep=False):
    """Câu lệnh sửa ĐÚNG MỘT câu (ảnh / PDF gốc đính kèm nếu có)."""
    cs = _doc_prompt().split("## Ví dụ mẫu")[0]
    cs = cs.split("---", 1)[-1]
    return (f"Bạn là giáo viên Toán THPT giỏi. Dưới đây là dữ liệu trình chiếu giải bài tập SGK của bài **{ten}** (lớp {lop}). "
            f"Có **một câu** đang sai hoặc chưa tốt. Hãy sửa ĐÚNG CÂU ĐÓ{', căn cứ ảnh / PDF đề đính kèm' if co_tep else ''} và trả về **MỘT đối tượng JSON duy nhất của câu đó** "
            f"(không bọc trong \"cau\", không giải thích), đúng cấu trúc quy định bên dưới.\n\n"
            f"### Câu hiện tại\n```json\n{json.dumps(cau, ensure_ascii=False, indent=1)}\n```\n\n### Chỗ chưa đúng thầy báo\n{ghi_chu.strip() or '(không nêu — hãy tự kiểm tra lại đề, đáp số, toạ độ điểm, nét khuất)'}\n\n"
            f"### Quy định cấu trúc\n{cs}")


def _thu_muc():
    d = os.path.join(_goc(), "du-lieu", "giai_sgk")
    os.makedirs(d, exist_ok=True)
    return d


def _slug(s):
    return re.sub(r"[^a-z0-9-]", "", re.sub(r"\s+", "-", str(s or "").strip().lower()))[:80] or "bai"


def luu_bai(slug, ten, lop, dl):
    slug = _slug(slug)
    d = _thu_muc()
    tep = os.path.join(d, slug + ".json")
    if os.path.exists(tep):                               # giữ một bản cũ để lỡ tay còn lấy lại
        os.makedirs(os.path.join(d, "_cu"), exist_ok=True)
        shutil.copy2(tep, os.path.join(d, "_cu", f"{slug}_{time.strftime('%Y%m%d_%H%M%S')}.json"))
    json.dump({"slug": slug, "ten": ten, "lop": lop, "cap_nhat": time.strftime("%Y-%m-%d %H:%M"), "du_lieu": dl}, open(tep, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return slug


def ds_bai():
    ra = []
    for f in sorted(os.listdir(_thu_muc())):
        if f.endswith(".json"):
            try:
                x = json.load(open(os.path.join(_thu_muc(), f), encoding="utf-8"))
                ra.append({"slug": x.get("slug") or f[:-5], "ten": x.get("ten") or f[:-5], "lop": x.get("lop"), "cap_nhat": x.get("cap_nhat", ""),
                           "so_cau": len((x.get("du_lieu") or {}).get("cau") or [])})
            except Exception:
                pass
    return sorted(ra, key=lambda x: x["cap_nhat"], reverse=True)


def mo_bai(slug):
    return json.load(open(os.path.join(_thu_muc(), _slug(slug) + ".json"), encoding="utf-8"))


def xoa_bai(slug):
    """Không xoá hẳn: chuyển vào _da_xoa."""
    tep = os.path.join(_thu_muc(), _slug(slug) + ".json")
    if os.path.exists(tep):
        os.makedirs(os.path.join(_thu_muc(), "_da_xoa"), exist_ok=True)
        shutil.move(tep, os.path.join(_thu_muc(), "_da_xoa", f"{_slug(slug)}_{time.strftime('%Y%m%d_%H%M%S')}.json"))


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__); sys.exit(1)
    d = json.load(open(sys.argv[1], encoding="utf-8"))
    loi, cb = kiem_tra(d)
    for c in cb:
        print("⚠", c)
    if loi:
        print("✗ Lỗi:", *loi, sep="\n  "); sys.exit(2)
    open(sys.argv[2], "w", encoding="utf-8").write(dung_html(d))
    print("✓ Đã tạo", sys.argv[2])
