/* LỚP HỌC TRỰC TIẾP — chèn vào mọi bài giảng slide đã đăng (/bai-giang/<slug>/).
   Thầy: bấm «🎓 Dạy trực tiếp» → mã lớp 6 số; học sinh mở bài bằng ?live=<mã> sau khi đăng nhập.
   Học sinh chỉ xem đúng slide thầy đang chiếu và chọn đáp án; thầy xem thống kê, công bố đáp án, ghi chú, tổng kết. */
(() => {
  if (window.__LV || typeof SLIDES === 'undefined' || typeof goSlide !== 'function' || typeof renderSlide !== 'function') return;
  window.__LV = 1;
  const Q = new URLSearchParams(location.search);
  let MA = (Q.get('live') || '').replace(/\D/g, '').slice(0, 6);
  const SLUG = decodeURIComponent((location.pathname.split('/')[2] || '')).replace(/[^a-z0-9-]/gi, '');
  const LET = 'ABCDEF', COL = ['#e11d48', '#2563eb', '#d97706', '#059669', '#7c3aed', '#0891b2'];
  const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const $ = s => document.querySelector(s);
  let GV = false, ME = null, ws = null, ST = null, lech = 0, retry = 0, MO_TK = false, BI_MOI = false;
  let ALLOW = false, CHART = {}, REVIEW = null, KQ = null;
  const goOrig = window.goSlide, renderOrig = window.renderSlide, chonOrig = window.chonPA;
  const gui = m => { if (ws && ws.readyState === 1) ws.send(JSON.stringify(m)); };
  const bay = () => Date.now() + lech;
  const slideTen = i => { const s = SLIDES[i] || {}; return (s.tieu || 'Slide ' + (i + 1)); };
  const conLai = q => Math.max(0, Math.ceil((q.het_luc - bay()) / 1000));
  const fmt = t => Math.floor(t / 60) + ':' + String(t % 60).padStart(2, '0');
  const quyUoc = () => { const g = document.querySelector('#s-noi .giai-box[data-da]'), b = document.querySelectorAll('#s-noi .pa-btn');
    return { n: b.length || 0, da: g ? LET.indexOf(String(g.dataset.da || '').trim().toUpperCase()) : -1 }; };
  const cauSlide = (i) => { if (!ST) return null; const ds = ST.thu_tu.filter(id => ST.cau[id].slide === i); return ds.length ? ST.cau[ds[ds.length - 1]] : null; };

  // ---------------------------------------------------------------- giao diện chung
  const css = document.createElement('style'); css.textContent = `
#lv-chip{position:fixed;z-index:9990;right:14px;top:12px;display:flex;gap:8px;align-items:center;background:#0f172a;color:#fff;border-radius:999px;padding:6px 14px;font:700 14px system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;cursor:pointer;box-shadow:0 6px 20px rgba(0,0,0,.25)}
#lv-chip .cham{width:10px;height:10px;border-radius:50%;background:#22c55e}#lv-chip.mat .cham{background:#ef4444}
#lv-start{position:fixed;z-index:9990;left:14px;bottom:14px;background:#7c3aed;color:#fff;border:0;border-radius:999px;padding:12px 20px;font:800 16px system-ui,sans-serif;cursor:pointer;box-shadow:0 8px 24px rgba(124,58,237,.45)}
#lv-gv{position:fixed;z-index:9980;right:10px;top:54px;bottom:10px;width:350px;max-width:calc(100vw - 20px);overflow:auto;background:#0f172a;color:#f1f5f9;border-radius:16px;box-shadow:0 12px 40px rgba(0,0,0,.4);font:15px/1.45 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;display:none}
#lv-gv.mo{display:block}#lv-gv *{box-sizing:border-box}
#lv-gv .kh{padding:12px 14px;border-bottom:1px solid #1e293b}#lv-gv h3{margin:0 0 6px;font-size:13px;letter-spacing:.06em;text-transform:uppercase;color:#94a3b8}
#lv-gv button,#lv-tk button,#lv-hs button{font:inherit;font-weight:700;border:0;border-radius:10px;padding:8px 12px;cursor:pointer;background:#334155;color:#fff}
#lv-gv button.chinh,#lv-tk button.chinh{background:#7c3aed}#lv-gv button.xanh,#lv-tk button.xanh{background:#16a34a}#lv-gv button.do,#lv-tk button.do{background:#dc2626}
#lv-gv button:disabled{opacity:.45;cursor:default}#lv-gv select,#lv-gv textarea,#lv-gv input{font:inherit;border-radius:8px;border:1px solid #475569;background:#1e293b;color:#fff;padding:6px 8px}
#lv-gv textarea{width:100%;min-height:72px}#lv-gv .ma{font:900 38px/1 ui-monospace,Menlo,monospace;letter-spacing:.08em;color:#fde68a}
#lv-gv .hang{display:flex;gap:6px;flex-wrap:wrap;align-items:center;margin:6px 0}#lv-gv small{color:#94a3b8}
#lv-gv .chip{display:inline-block;background:#1e293b;border-radius:999px;padding:2px 10px;margin:2px;font-size:13px}#lv-gv .chip.on{background:#14532d}#lv-gv .chip.off{opacity:.4}#lv-gv .chip.sai{background:#7f1d1d}
.lv-bar{display:flex;align-items:center;gap:8px;margin:5px 0;font-weight:700}.lv-bar .nh{width:22px;height:22px;border-radius:6px;color:#fff;display:grid;place-items:center;font-size:13px}
.lv-bar .c{flex:1;height:20px;background:#1e293b;border-radius:6px;overflow:hidden;position:relative}.lv-bar .c i{display:block;height:100%;transition:width .35s}
.lv-bar .so{min-width:62px;text-align:right;font-variant-numeric:tabular-nums}.lv-bar.dung .nh{outline:3px solid #fde68a}
#lv-dh{font:900 34px/1 ui-monospace,Menlo,monospace;background:#7c3aed;border-radius:12px;padding:6px 12px;display:inline-block}#lv-dh.gap{background:#dc2626;animation:lvN .5s infinite alternate}@keyframes lvN{to{opacity:.6}}
#lv-chart{position:fixed;z-index:9970;left:50%;bottom:86px;transform:translateX(-50%);width:min(680px,92vw);background:rgba(15,23,42,.94);color:#fff;border-radius:16px;padding:12px 18px;font:16px system-ui,sans-serif;box-shadow:0 12px 40px rgba(0,0,0,.4);display:none}
#lv-chart.mo{display:block}#lv-chart .tt{font-weight:800;margin-bottom:4px}
#lv-note{margin-top:8px;background:#fef3c7;color:#78350f;border-radius:10px;padding:8px 12px;font-weight:600;white-space:pre-wrap}
body.lv-hs .bar,body.lv-hs #btn-pen,body.lv-hs #bang-diem{display:none!important}body.lv-hs .stage{padding-bottom:210px}
#lv-top{position:fixed;z-index:9990;left:0;right:0;top:0;display:none;align-items:center;gap:12px;padding:8px 16px;background:#0f172a;color:#fff;font:700 14px system-ui,sans-serif}
body.lv-hs #lv-top{display:flex}body.lv-hs .stage{margin-top:40px}#lv-top .cham{width:10px;height:10px;border-radius:50%;background:#22c55e}#lv-top.mat .cham{background:#ef4444}
#lv-hs{position:fixed;z-index:9985;left:0;right:0;bottom:0;background:#0f172a;color:#fff;padding:12px 16px calc(12px + env(safe-area-inset-bottom));font:16px/1.4 system-ui,sans-serif;display:none;box-shadow:0 -10px 30px rgba(0,0,0,.35)}
#lv-hs.mo{display:block}#lv-hs .luoi{display:grid;grid-template-columns:repeat(auto-fit,minmax(70px,1fr));gap:10px;margin-top:8px}
#lv-hs .pa{font-size:26px;padding:14px 0;border-radius:14px;color:#fff;border:3px solid transparent}#lv-hs .pa.chon{border-color:#fde68a;transform:scale(1.04)}#lv-hs .pa:disabled{opacity:.55}
#lv-hs .pa.dung{border-color:#86efac;box-shadow:0 0 0 3px #16a34a}#lv-hs .pa.sai{opacity:.35}#lv-hs .tt{font-weight:800}
.pa-btn.lv-chon{outline:4px solid #7c3aed}
#lv-kq,#lv-tk{position:fixed;z-index:9999;inset:0;background:#f1f5f9;color:#0f172a;overflow:auto;display:none;font:16px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
#lv-kq.mo,#lv-tk.mo{display:block}#lv-tk *{box-sizing:border-box}
#lv-tk .vo{max-width:1100px;margin:0 auto;padding:22px 20px 60px}#lv-tk h1{margin:0;font-size:28px;color:#1e3a8a}#lv-tk h2{font-size:19px;margin:26px 0 10px;color:#1e3a8a;border-bottom:2px solid #c7d2fe;padding-bottom:4px}
#lv-tk .kpi{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin-top:14px}#lv-tk .kpi div{background:#fff;border-radius:14px;padding:14px 16px;box-shadow:0 2px 10px rgba(15,23,42,.08)}
#lv-tk .kpi b{display:block;font-size:30px;color:#1d4ed8}#lv-tk .kpi span{color:#64748b;font-size:14px}
#lv-tk table{width:100%;border-collapse:collapse;background:#fff;border-radius:12px;overflow:hidden;box-shadow:0 2px 10px rgba(15,23,42,.08)}
#lv-tk th{background:#e0e7ff;text-align:left;padding:8px 10px;font-size:14px}#lv-tk td{padding:8px 10px;border-top:1px solid #e2e8f0;vertical-align:middle;font-size:15px}
#lv-tk .pb{display:flex;height:16px;border-radius:5px;overflow:hidden;min-width:130px;background:#e2e8f0}#lv-tk .pb i{display:block;height:100%}
#lv-tk .th{display:inline-block;border-radius:999px;padding:2px 10px;font-weight:700;font-size:13px}.th.can{background:#fee2e2;color:#991b1b}.th.on{background:#fef3c7;color:#92400e}.th.tot{background:#dcfce7;color:#166534}
#lv-tk .tro{display:flex;gap:8px;flex-wrap:wrap;margin-top:14px}#lv-tk .the{background:#fff;border-radius:12px;padding:12px 16px;margin:8px 0;box-shadow:0 2px 10px rgba(15,23,42,.08)}
#lv-tk .ht{display:inline-block;background:#e0e7ff;border-radius:999px;padding:2px 10px;margin:2px;font-size:14px}#lv-tk .ht.can{background:#fee2e2}
#lv-rv{position:fixed;z-index:9985;left:50%;bottom:14px;transform:translateX(-50%);display:none;gap:8px;align-items:center;background:#0f172a;color:#fff;border-radius:14px;padding:8px 14px;font:700 15px system-ui,sans-serif;box-shadow:0 8px 30px rgba(0,0,0,.4)}
#lv-rv.mo{display:flex}#lv-rv button{font:inherit;font-weight:700;border:0;border-radius:10px;padding:8px 12px;cursor:pointer;background:#334155;color:#fff}
#lv-kq .vo{max-width:640px;margin:0 auto;padding:40px 20px;text-align:center}#lv-kq .so{font:900 64px/1 system-ui;color:#1d4ed8}#lv-kq .the{background:#fff;border-radius:14px;padding:12px 16px;margin:10px 0;text-align:left;box-shadow:0 2px 10px rgba(15,23,42,.08)}
#lv-kq button{font:inherit;font-weight:700;border:0;border-radius:12px;padding:12px 22px;cursor:pointer;background:#7c3aed;color:#fff;margin-top:14px}
#lv-cl{position:fixed;z-index:99998;inset:0;background:rgba(15,23,42,.6);display:grid;place-items:center;font:16px system-ui,sans-serif}
#lv-cl .hop{background:#fff;color:#0f172a;border-radius:16px;padding:20px 22px;width:min(420px,92vw);max-height:86vh;overflow:auto;box-shadow:0 20px 60px rgba(0,0,0,.4)}
#lv-cl h3{margin:0 0 4px}#lv-cl label{display:inline-flex;align-items:center;gap:6px;background:#eef2ff;border-radius:999px;padding:6px 14px;margin:4px;font-weight:700;cursor:pointer}
#lv-cl button{font:inherit;font-weight:700;border:0;border-radius:10px;padding:10px 16px;cursor:pointer;background:#7c3aed;color:#fff;margin:10px 6px 0 0}#lv-cl button.pha{background:#e2e8f0;color:#0f172a}
#lv-gv .chip.roi{background:#78350f}#lv-gv .chip.vang{background:#7f1d1d}
#lv-ve{position:fixed;left:0;top:0;width:100vw;height:100vh;z-index:9970;pointer-events:none}#lv-ve.vi{pointer-events:auto;cursor:crosshair;touch-action:none}
#lv-vt{position:fixed;z-index:9985;left:50%;bottom:12px;transform:translateX(-50%);display:flex;gap:6px;align-items:center;background:#0f172a;border-radius:999px;padding:6px 10px;box-shadow:0 8px 24px rgba(0,0,0,.35)}
#lv-vt button{font:700 14px system-ui;border:0;border-radius:999px;padding:6px 12px;cursor:pointer;background:#1e293b;color:#fff}#lv-vt button.on{background:#7c3aed}#lv-vt .mau{width:24px;height:24px;padding:0;border:2px solid #fff}
#lv-hq{position:fixed;z-index:9975;left:10px;bottom:10px;display:none;flex-direction:column;gap:6px;align-items:flex-start;max-width:min(320px,90vw);font:600 14px system-ui}
body.lv-hs #lv-hq{display:flex}body.lv-hs.lv-pa-mo #lv-hq{bottom:230px}
#lv-hq .hang{display:flex;gap:6px;flex-wrap:wrap}#lv-hq button{font:700 14px system-ui;border:0;border-radius:999px;padding:8px 14px;cursor:pointer;background:#7c3aed;color:#fff;box-shadow:0 4px 14px rgba(0,0,0,.3)}
#lv-hq input{font:inherit;border:2px solid #7c3aed;border-radius:10px;padding:7px 10px;width:210px}#lv-hq .ds{background:#0f172a;color:#e2e8f0;border-radius:10px;padding:6px 10px;font-size:13px}
#lv-xh{position:fixed;z-index:9972;left:10px;top:54px;background:#0f172ae6;color:#fff;border-radius:12px;padding:8px 12px;font:600 13px system-ui;max-width:230px;display:none}body.lv-hs #lv-xh.mo{display:block}
#lv-xhc{position:fixed;z-index:9971;left:14px;top:70px;background:#0f172af2;color:#fff;border-radius:16px;padding:14px 18px;font:700 20px system-ui;min-width:280px;display:none}#lv-xhc.mo{display:block}#lv-xhc h4{margin:0 0 8px;font-size:15px;color:#fbbf24}
#lv-bn{position:fixed;z-index:9973;left:50%;top:50px;transform:translateX(-50%);background:#7c3aed;color:#fff;border-radius:14px;padding:10px 18px;font:700 17px system-ui;display:none;max-width:90vw;text-align:center}#lv-bn.mo{display:block}
#lv-tbar{height:8px;border-radius:99px;background:#334155;margin:6px 0;overflow:hidden}#lv-tbar i{display:block;height:100%;background:#fbbf24;transition:width .5s linear}
#lv-kt,#lv-bc{position:fixed;inset:0;z-index:99998;background:#0f172af2;display:none;align-items:center;justify-content:center;padding:18px;overflow:auto}#lv-kt.mo,#lv-bc.mo{display:flex}
#lv-kt .vo{background:#fff;color:#0f172a;border-radius:18px;padding:26px;max-width:460px;text-align:center;font:600 17px/1.5 system-ui}
#lv-bc .vo{background:#fff;color:#0f172a;border-radius:18px;padding:20px;width:min(980px,100%);max-height:94vh;overflow:auto;font:14px/1.4 system-ui;align-self:flex-start}
#lv-bc table{border-collapse:collapse;width:100%;margin:8px 0}#lv-bc th,#lv-bc td{border:1px solid #cbd5e1;padding:5px 8px;text-align:left}#lv-bc th{background:#eef2ff}
#lv-bc button,#lv-bc select{font:inherit;font-weight:700;border:0;border-radius:8px;padding:7px 12px;cursor:pointer;background:#7c3aed;color:#fff}#lv-bc select{background:#e2e8f0;color:#0f172a}
#lv-bn2{position:fixed;z-index:99997;left:50%;top:14px;transform:translateX(-50%);background:#16a34a;color:#fff;border-radius:14px;padding:12px 20px;font:700 17px system-ui;display:none}#lv-bn2.mo{display:block}
#lv-gv .chip.nhac{background:#9a3412}#lv-gv .hoi{background:#1e293b;border-radius:10px;padding:6px 8px;margin:4px 0}#lv-gv .hoi small{color:#94a3b8}
@media print{body>*:not(#lv-tk){display:none!important}#lv-tk{position:static!important;background:#fff!important;overflow:visible!important}#lv-tk .tro,#lv-tk .khong-in{display:none!important}}`;
  document.head.appendChild(css);
  const dom = (id, html) => { const d = document.createElement('div'); d.id = id; if (html) d.innerHTML = html; document.body.appendChild(d); return d; };

  // ---------------------------------------------------------------- tiện ích: âm báo, bản vẽ
  let AC = null;
  function bip(tan, ms) { try { AC = AC || new (window.AudioContext || window.webkitAudioContext)(); const o = AC.createOscillator(), g = AC.createGain(); o.frequency.value = tan || 880; g.gain.value = .08; o.connect(g); g.connect(AC.destination); o.start(); setTimeout(() => o.stop(), ms || 120); } catch (_) {} }
  const VE = { nets: [], mau: '#ef4444', on: false, che: 'but', tro: null };
  function veCanvas() { let c = $('#lv-ve'); if (!c) { c = document.createElement('canvas'); c.id = 'lv-ve'; document.body.appendChild(c); } if (c.width !== innerWidth || c.height !== innerHeight) { c.width = innerWidth; c.height = innerHeight; } return c; }
  const veRect = () => ($('#s-noi') || document.body).getBoundingClientRect();
  function veVe() {
    const c = veCanvas(), g = c.getContext('2d'), r = veRect(); g.clearRect(0, 0, c.width, c.height); g.lineCap = 'round'; g.lineJoin = 'round';
    for (const n of VE.nets) { g.strokeStyle = n.mau; g.globalAlpha = n.hl ? .35 : 1; g.lineWidth = n.hl ? n.w * 3.5 : n.w; g.beginPath();
      for (let i = 0; i + 1 < n.p.length; i += 2) { const x = r.left + n.p[i] * r.width, y = r.top + n.p[i + 1] * r.height; i ? g.lineTo(x, y) : g.moveTo(x, y); }
      if (n.p.length === 2) g.lineTo(r.left + n.p[0] * r.width + .1, r.top + n.p[1] * r.height); g.stroke(); }
    g.globalAlpha = 1; if (VE.tro) { const x = r.left + VE.tro.x * r.width, y = r.top + VE.tro.y * r.height; g.fillStyle = 'rgba(239,68,68,.85)'; g.beginPath(); g.arc(x, y, 14, 0, 7); g.fill(); g.strokeStyle = '#fff'; g.lineWidth = 3; g.stroke(); }
  }
  window.addEventListener('resize', () => { if ($('#lv-ve')) veVe(); });
  function veXuLy(m) {
    if (m.t === 've_het') VE.nets = (m.nets || []).map(n => ({ ...n }));
    else if (m.k === 'xoa') VE.nets = [];
    else if (m.k === 'tro') VE.tro = m.tat ? null : { x: m.x, y: m.y };
    else if (m.k === 'net') { let n = VE.nets.find(x => x.id === m.id); if (!n) VE.nets.push(n = { id: m.id, mau: m.mau, w: m.w, hl: m.hl, p: [] }); n.p.push(...m.p); }
    veVe();
  }
  function khoiVeGV() {           // thanh công cụ vẽ của thầy: bật bằng nút hoặc phím P
    const t = dom('lv-vt');
    const MAU = ['#ef4444', '#2563eb', '#16a34a', '#f59e0b', '#ffffff'];
    t.innerHTML = '<button id="vt-b" title="Vẽ lên bài giảng (phím P)">✏️ Vẽ</button><span id="vt-c" style="display:none;gap:6px;align-items:center"><button data-c="but" class="on">Bút</button><button data-c="hl">🖍 Dạ</button><button data-c="tro">🔴 Trỏ</button>'
      + MAU.map(m => `<button class="mau" data-m="${m}" style="background:${m}"></button>`).join('') + '<button id="vt-x">🧹 Xoá</button></span>';
    const c = veCanvas(); const bat = v => { VE.on = v; c.classList.toggle('vi', v); $('#vt-b').classList.toggle('on', v); $('#vt-c').style.display = v ? 'inline-flex' : 'none'; };
    $('#vt-b').onclick = () => bat(!VE.on);
    document.addEventListener('keydown', e => { if (e.key.toLowerCase() === 'p' && !/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName)) bat(!VE.on); });
    t.querySelectorAll('[data-c]').forEach(b => b.onclick = () => { VE.che = b.dataset.c; t.querySelectorAll('[data-c]').forEach(x => x.classList.toggle('on', x === b)); });
    t.querySelectorAll('[data-m]').forEach(b => b.onclick = () => { VE.mau = b.dataset.m; });
    $('#vt-x').onclick = () => { VE.nets = []; veVe(); gui({ t: 've', k: 'xoa' }); };
    let net = null, buf = [], tm = 0;
    const toa = e => { const r = veRect(); return [Math.max(0, Math.min(1, (e.clientX - r.left) / r.width)), Math.max(0, Math.min(1, (e.clientY - r.top) / r.height))]; };
    const xa = fin => { if (!net) return; if (buf.length || fin) gui({ t: 've', k: 'net', id: net.id, mau: net.mau, w: net.w, hl: net.hl, p: buf, fin: !!fin }); buf = []; };
    c.addEventListener('pointerdown', e => { if (!VE.on) return; c.setPointerCapture(e.pointerId); const [x, y] = toa(e);
      if (VE.che === 'tro') { VE.tro = { x, y }; veVe(); gui({ t: 've', k: 'tro', x, y }); return; }
      net = { id: Math.random().toString(36).slice(2, 10), mau: VE.mau, w: VE.che === 'hl' ? 6 : 4, hl: VE.che === 'hl', p: [x, y] }; VE.nets.push(net); buf = [x, y]; xa(false); veVe(); });
    c.addEventListener('pointermove', e => { if (!VE.on) return; const [x, y] = toa(e);
      if (VE.che === 'tro') { if (e.buttons && Date.now() - tm > 50) { tm = Date.now(); VE.tro = { x, y }; veVe(); gui({ t: 've', k: 'tro', x, y }); } return; }
      if (!net || !e.buttons) return; net.p.push(x, y); buf.push(x, y); veVe(); if (Date.now() - tm > 70) { tm = Date.now(); xa(false); } });
    const len = () => { if (VE.che === 'tro') { VE.tro = null; veVe(); gui({ t: 've', k: 'tro', tat: true }); } else { xa(true); net = null; } };
    c.addEventListener('pointerup', len); c.addEventListener('pointercancel', len);
  }

  // ---------------------------------------------------------------- kết nối
  function noi() {
    if (BI_MOI) return;
    ws = new WebSocket((location.protocol === 'https:' ? 'wss://' : 'ws://') + location.host + '/api/phong/' + MA + '/ws' + (GV ? '?vai=gv' : ''));
    ws.onopen = () => { retry = 0; MO_TK = true; gui({ t: GV ? 'chao' : 'vao' }); if (!GV && document.hidden) gui({ t: 'an', an: true }); trangThai(true); };
    ws.onmessage = ev => { let m; try { m = JSON.parse(ev.data); } catch (_) { return; } xuLy(m); };
    ws.onclose = ev => { trangThai(false); if (ev.code === 4000) { BI_MOI = true; thongBao('Thầy đã mời em ra khỏi lớp.'); return; } setTimeout(noi, Math.min(8000, 700 * (++retry))); };
  }
  function trangThai(ok) { const c = $('#lv-chip'), t = $('#lv-top'); if (c) c.classList.toggle('mat', !ok); if (t) t.classList.toggle('mat', !ok); }
  function thongBao(t) { let d = $('#lv-tb'); if (!d) d = dom('lv-tb'); d.style.cssText = 'position:fixed;z-index:99999;left:50%;top:60px;transform:translateX(-50%);background:#0f172a;color:#fff;border-radius:12px;padding:10px 18px;font:700 15px system-ui;box-shadow:0 8px 30px rgba(0,0,0,.4)'; d.textContent = t; d.style.display = 'block'; clearTimeout(d._t); d._t = setTimeout(() => d.style.display = 'none', 4500); }
  function xuLy(m) {
    if (m.t === 'lop') { ST = m; lech = m.bay_gio - Date.now(); GV ? veGV() : veHS(); capChart(); if (!GV) theoGV(); }
    else if (m.t === 'loi') thongBao(m.loi || 'Có lỗi.');
    else if (m.t === 'can_vao') gui({ t: 'vao' });
    else if (m.t === 've' || m.t === 've_het') veXuLy(m);
    else if (m.t === 'nhac') { bip(660, 200); setTimeout(() => bip(880, 200), 260); try { navigator.vibrate && navigator.vibrate([200, 100, 200]); } catch (_) {} const b = $('#lv-bn2') || dom('lv-bn2'); b.textContent = '👀 Thầy nhắc em: tập trung vào bài nhé!'; b.classList.add('mo'); setTimeout(() => b.classList.remove('mo'), 4000); }
    else if (m.t === 'khong_thuoc') { BI_MOI = true; const k = $('#lv-kt') || dom('lv-kt'); k.innerHTML = '<div class="vo"><div style="font-size:44px">🚫</div>' + esc(m.loi) + '<p><a href="/">Về trang chủ</a></p></div>'; k.classList.add('mo'); try { ws.close(); } catch (_) {} }
    else if (m.t === 'bi_moi_ra') { BI_MOI = true; thongBao('Thầy đã mời em ra khỏi lớp.'); }
  }

  // ---------------------------------------------------------------- slide: thầy phát, học sinh theo
  window.renderSlide = function () { renderOrig.apply(this, arguments); if ($('#lv-ve')) { VE.nets = []; VE.tro = null; veVe(); } if (GV) { gui({ t: 'slide', i: cur }); veGV(); capChart(); theoDoiGiai(true); } else apGiai(); };
  if (true) {
    window.goSlide = function (i) { if (GV || ALLOW) return goOrig(i); };
    window.chonPA = function (btn) {
      if (GV) return chonOrig(btn);
      const q = cauSlide(cur); if (q && q.tt === 'mo') traLoi(q, LET.indexOf(btn.dataset.ch));
    };
  }
  function theoGV() { if (!ST || GV) return; if (cur !== ST.slide) { ALLOW = true; try { goOrig(ST.slide); } finally { ALLOW = false; } } apGiai(); }
  window.LVsync = t => { if (GV) setTimeout(() => gui({ t: 'tt', b: t.b, h: t.h }), 0); };   // slide giải bài SGK: bước vẽ + ẩn hình
  function apGiai() {                       // học sinh: mở/đóng khung đáp án đúng như màn hình thầy
    if (GV || !ST) return;
    if (ST.ttsl && typeof sgkApply === 'function') { const k = ST.slide + ':' + ST.ttsl.b + ':' + ST.ttsl.h; if (k !== window.__lvTt) { window.__lvTt = k; sgkApply(ST.ttsl); } }
    const g = document.querySelector('#s-noi .giai-box'); if (!g) return;
    const mo = !!ST.giai || ST.giai_doan === 'ket_thuc';
    g.classList.toggle('hien', mo); document.querySelectorAll('#s-noi .dien,#s-noi .mt-o').forEach(x => x.classList.toggle('mo', mo));
    const q = cauSlide(cur);
    document.querySelectorAll('#s-noi .pa-btn').forEach(b => { b.classList.remove('lv-chon', 'dung', 'sai'); const j = LET.indexOf(b.dataset.ch);
      if (q && q.toi === j) b.classList.add('lv-chon');
      if (q && q.tt === 'dap_an') { if (j === q.dap_an) b.classList.add('dung'); else if (q.toi === j) b.classList.add('sai'); } });
    if (typeof fitSlide === 'function') fitSlide();
  }
  let giaiCu = null;
  function theoDoiGiai(ep) {                // thầy: mỗi lần bật/tắt khung đáp án thì báo lớp
    const mo = !!document.querySelector('#s-noi .giai-box.hien'); if (ep) { giaiCu = null; return; }
    if (mo !== giaiCu) { giaiCu = mo; gui({ t: 'giai', mo }); }
  }

  // ---------------------------------------------------------------- HỌC SINH
  function khoiHS() {
    document.body.classList.add('lv-hs');
    dom('lv-top', '<span class="cham"></span><span>🎓 Lớp học trực tiếp</span><span id="lv-top-ten" style="margin-left:auto;font-weight:600;opacity:.85"></span>');
    dom('lv-hs'); dom('lv-kq'); veCanvas(); dom('lv-xh'); dom('lv-bn');
    dom('lv-hq', '<div id="hq-ds"></div><div class="hang"><button id="hq-tay">✋ Em xin trả lời</button><button id="hq-hoi">💬 Hỏi thầy</button></div><div class="hang" id="hq-in" style="display:none"><input id="hq-t" maxlength="200" placeholder="Em muốn hỏi gì?"><button id="hq-g">Gửi</button></div>');
    $('#hq-tay').onclick = () => gui({ t: 'hoi', loai: 'tay' });
    $('#hq-hoi').onclick = () => { const i = $('#hq-in'); i.style.display = i.style.display === 'none' ? 'flex' : 'none'; if (i.style.display === 'flex') $('#hq-t').focus(); };
    const gh = () => { const v = $('#hq-t').value.trim(); if (!v) return; gui({ t: 'hoi', loai: 'hoi', text: v }); $('#hq-t').value = ''; $('#hq-in').style.display = 'none'; };
    $('#hq-g').onclick = gh; $('#hq-t').onkeydown = e => { e.stopPropagation(); if (e.key === 'Enter') gh(); };
    document.addEventListener('keydown', e => { if (document.body.classList.contains('lv-hs') && !/INPUT|TEXTAREA/.test((e.target || {}).tagName || '')) { e.stopImmediatePropagation(); e.preventDefault(); } }, true);
    $('#s-noi').addEventListener('click', e => { if (document.body.classList.contains('lv-hs') && !e.target.closest('.pa-btn')) { e.stopPropagation(); e.preventDefault(); } }, true);
    document.addEventListener('visibilitychange', () => gui({ t: 'an', an: document.hidden }));
    window.addEventListener('pagehide', () => gui({ t: 'an', an: true }));
    noi(); setInterval(() => { if (ST) veHS(true); }, 500);
  }
  function traLoi(q, v) { if (v < 0 || v >= q.n || q.tt !== 'mo') return; q.toi = v; gui({ t: 'tl', q: q.id, v }); veHS(); apGiai(); }
  function barHTML(q, tong) {
    const dem = q.dem || [], n = dem.reduce((a, b) => a + b, 0) || 1;
    return dem.map((c, j) => `<div class="lv-bar${j === q.dap_an ? ' dung' : ''}"><span class="nh" style="background:${COL[j]}">${LET[j]}</span><span class="c"><i style="width:${Math.round(c / n * 100)}%;background:${COL[j]}"></i></span><span class="so">${Math.round(c / n * 100)}% · ${c}</span></div>`).join('');
  }
  function veHS(nhe) {
    if (!ST) return;
    const top = $('#lv-top-ten'); if (top && ST.toi) top.textContent = (ST.toi.ten || '') + ' · ' + (ST.ten || '').slice(0, 40);
    const p = $('#lv-hs'); if (!p) return;
    if (ST.giai_doan === 'ket_thuc') { p.classList.remove('mo'); return ketThucHS(); }
    const q = cauSlide(cur);
    let h = '';
    if (ST.giai_doan === 'tong_ket') h = '<div class="tt">📊 Thầy đang tổng kết buổi học — em theo dõi màn hình nhé.</div>';
    if (q) {
      if (q.tt === 'mo') {
        h = `<div style="display:flex;align-items:center;gap:12px"><span class="tt">Chọn đáp án</span><span id="lv-t" style="margin-left:auto;font:900 24px ui-monospace,monospace"></span></div>`
          + `<div id="lv-tbar"><i id="lv-tbi" style="width:100%"></i></div>`
          + `<div class="luoi">${Array.from({ length: q.n }, (_, j) => `<button class="pa${q.toi === j ? ' chon' : ''}" data-j="${j}" style="background:${COL[j]}">${LET[j]}</button>`).join('')}</div>`
          + `<div style="opacity:.8;margin-top:6px;font-size:14px">${q.toi != null ? '✓ Đã gửi đáp án ' + LET[q.toi] + ' — còn đổi được đến hết giờ.' : 'Bấm vào một đáp án để gửi cho thầy.'}</div>`;
      } else if (q.tt === 'dong') {
        h = `<div class="tt">⏱ Hết giờ — thầy đang tổng hợp.</div><div style="margin-top:4px">${q.toi != null ? 'Em đã chọn <b>' + LET[q.toi] + '</b>.' : 'Em chưa chọn đáp án.'}</div>`;
      } else if (q.tt === 'dap_an') {
        h = `<div class="tt" style="color:${q.dung ? '#86efac' : '#fca5a5'}">${q.dung ? '✓ Chính xác!' : (q.toi == null ? '✗ Em chưa trả lời' : '✗ Chưa đúng — em chọn ' + LET[q.toi])} · Đáp án đúng: <b>${LET[q.dap_an]}</b></div>${barHTML(q)}`
          + (q.ghi_chu ? `<div id="lv-note">📝 ${esc(q.ghi_chu)}</div>` : '');
      }
    } else if (!h) h = '';
    p.classList.toggle('mo', !!h); document.body.classList.toggle('lv-pa-mo', !!(q && q.tt === 'mo'));
    veXH(); veHoiHS();
    if (!nhe || p.dataset.h !== h) { p.innerHTML = h; p.dataset.h = h; p.querySelectorAll('.pa[data-j]').forEach(b => b.onclick = () => traLoi(q, +b.dataset.j)); }
    const tt = $('#lv-t'); if (tt && q) { const t = conLai(q); tt.textContent = fmt(t); tt.style.color = t <= 5 ? '#fca5a5' : '#fde68a'; const bi = $('#lv-tbi'); if (bi) bi.style.width = Math.max(0, Math.min(100, (q.het_luc - bay()) / (q.giay * 10))) + '%'; if (q.tt === 'mo' && q.toi == null && t > 0 && t <= 3 && window.__lvB !== q.id + t) { window.__lvB = q.id + t; bip(t === 1 ? 1100 : 800, 110); } }
    apGiai();
  }
  function veXH() {
    const x = $('#lv-xh'); if (!x) return; const r = ST.xh;
    if (!r || !r.top || !r.top.length) { x.classList.remove('mo'); return; }
    x.innerHTML = (r.hang ? `<b>🏆 Hạng ${r.hang}/${r.tong} · ${r.diem} điểm</b><br>` : '') + r.top.map(t => `${t.hang}. ${esc(String(t.ten).split(' ').slice(-2).join(' '))} — ${t.diem}`).join('<br>'); x.classList.add('mo');
  }
  function veHoiHS() {
    const b = $('#lv-bn'), h = ST.hoi_hien, m = ST.moi;
    if (b) { const t = h ? `📢 ${esc(h.ten)}${h.loai === 'tay' ? ' xin trả lời' : ' hỏi'}: ${esc(h.text)}` : (m && m.length ? '🎤 Thầy mời ' + esc(m.join(', ')) + ' trả lời' : ''); b.innerHTML = t; b.classList.toggle('mo', !!t); }
    const d = $('#hq-ds'); if (d) { const l = (ST.hoi_toi || []).filter(x => x.tt !== 'xong').map(x => `${x.tt === 'chon' ? '🎤 Thầy mời em!' : (x.loai === 'tay' ? '✋ Đang chờ thầy' : '💬 ' + esc(x.text).slice(0, 40) + ' · chờ thầy')}`); d.innerHTML = l.length ? '<div class="ds">' + l.join('<br>') + '</div>' : ''; }
  }
  function ketThucHS() {
    const k = $('#lv-kq'); if (!k || k.classList.contains('mo')) return;
    const r = ST.ket_qua || { tong: 0, dung: 0, sai: [] };
    k.innerHTML = `<div class="vo"><div style="font-size:48px">🎓</div><h2>Buổi học đã kết thúc</h2><div>Kết quả của em: </div><div class="so">${r.dung}/${r.tong}</div><div style="color:#64748b">câu đúng trong các câu thầy mở</div><div style="margin-top:8px">${r.hang ? '🏆 Hạng <b>' + r.hang + '/' + r.so_hs + '</b> · ' + r.diem + ' điểm<br>' : ''}⏱ Em học <b>${r.phut != null ? r.phut : 0} phút</b>${r.roi ? ' · rời màn hình ' + r.roi + ' lần' : ''}</div>`
      + (r.sai.length ? '<h3 style="margin-top:24px">Những câu em cần xem lại</h3>' + r.sai.map(x => `<div class="the"><b>${esc(x.tieu)}</b><br>Em chọn: ${x.chon == null ? 'không trả lời' : LET[x.chon]} · Đáp án đúng: <b>${LET[x.dap_an]}</b>${x.ghi_chu ? '<br>📝 ' + esc(x.ghi_chu) : ''}</div>`).join('') : '<p>Em làm đúng tất cả. Giỏi lắm! 🎉</p>')
      + '<button id="lv-xem-lai">Xem lại bài giảng</button></div>';
    k.classList.add('mo'); $('#lv-xem-lai').onclick = () => { k.classList.remove('mo'); document.body.classList.remove('lv-hs'); ALLOW = true; window.goSlide = goOrig; window.chonPA = chonOrig; ws && ws.close(); BI_MOI = true; };
  }

  // ---------------------------------------------------------------- THẦY
  function khoiGV() {
    dom('lv-chip', '<span class="cham"></span><span id="lv-chip-t"></span>').onclick = () => $('#lv-gv').classList.toggle('mo');
    khoiVeGV(); dom('lv-xhc');
    const g = dom('lv-gv'); dom('lv-chart'); dom('lv-tk'); dom('lv-rv');
    g.innerHTML = `<div class="kh" id="g-top"></div><div class="kh" id="g-dd"></div><div class="kh" id="g-q"></div><div class="kh" id="g-nhac" style="display:none"></div><div class="kh" id="g-hoi" style="display:none"></div><div class="kh" id="g-xh" style="display:none"></div><div class="kh" id="g-ghi" style="display:none"></div><div class="kh" id="g-ls"></div><div class="kh" id="g-lop"></div>`;
    g.classList.add('mo');
    document.addEventListener('keydown', e => { if (e.key.toLowerCase() === 'l' && !/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName)) g.classList.toggle('mo'); });
    new MutationObserver(() => theoDoiGiai(false)).observe($('#s-noi'), { subtree: true, attributes: true, attributeFilter: ['class'], childList: true });
    noi(); setInterval(() => { if (ST) tick(); }, 500);
  }
  function linkVao() { return location.origin + location.pathname + '?live=' + MA; }
  function veGV() {
    if (!ST) return;
    const c = $('#lv-chip-t'); if (c) c.textContent = `🎓 ${MA} · ${ST.onl}/${ST.nguoi.length} online`;
    $('#g-top').innerHTML = `<div class="hang"><span class="ma" title="Mã lớp">${MA}</span><span style="flex:1"></span>${ST.giai_doan === 'tong_ket' ? '<button class="xanh" id="g-tiep">▶ Dạy tiếp</button>' : ''}<button class="chinh" id="g-tk">📊 Tổng kết</button></div>`
      + `<div class="hang"><button id="g-bc">📈 Báo cáo nhiều buổi</button></div>`
      + `<div class="hang"><small>Học sinh vào: <b>${esc(location.host)}${esc(location.pathname)}?live=${MA}</b></small></div>`
      + `<div class="hang"><button id="g-chep">📋 Chép liên kết</button><button id="g-qr">QR</button><button id="g-an" title="Ẩn bảng (phím L)">Ẩn</button></div><div id="g-qr-h"></div>`;
    $('#g-chep').onclick = () => { navigator.clipboard && navigator.clipboard.writeText(linkVao()); thongBao('Đã chép liên kết vào lớp.'); };
    $('#g-qr').onclick = () => { const h = $('#g-qr-h'); h.innerHTML = h.innerHTML ? '' : `<img alt="QR" style="width:100%;border-radius:10px;background:#fff;padding:8px" src="https://api.qrserver.com/v1/create-qr-code/?size=400x400&margin=6&data=${encodeURIComponent(linkVao())}">`; };
    $('#g-an').onclick = () => $('#lv-gv').classList.remove('mo');
    $('#g-bc').onclick = baoCao; $('#g-tk').onclick = tongKet; const gt = $('#g-tiep'); if (gt) gt.onclick = () => gui({ t: 'day_tiep' });
    veDiemDanh(); veCauGV(); veNhac(); veHoiGV(); veXHGV(); veLop(); veLichSu();
  }
  function veNhac() {                 // phát hiện lơ là: rời màn hình > 20 giây hoặc bỏ ≥ 3 câu liên tiếp
    const b = $('#g-nhac'), ds = ST.nguoi.filter(p => p.onl && (p.bo >= 3 || (p.an && bay() - p.an > 20000)));
    b.style.display = ds.length ? '' : 'none'; if (!ds.length) { b.dataset.h = ''; return; }
    const h = '<h3>👀 Cần nhắc (' + ds.length + ')</h3>' + ds.map(p => `<span class="chip nhac" data-n="${esc(p.id)}" title="Bấm để nhắc riêng em này">${esc(p.ten)} · ${p.an ? 'rời màn hình' : 'bỏ ' + p.bo + ' câu'}</span>`).join('') + '<div class="hang"><button id="n-het">🔔 Nhắc tất cả</button></div>';
    if (b.dataset.h !== h) { b.innerHTML = h; b.dataset.h = h; b.querySelectorAll('[data-n]').forEach(c => c.onclick = () => { gui({ t: 'nhac', ids: [c.dataset.n] }); thongBao('Đã nhắc ' + c.textContent.split(' · ')[0]); }); $('#n-het').onclick = () => { gui({ t: 'nhac', ids: ds.map(p => p.id) }); thongBao('Đã nhắc ' + ds.length + ' em.'); }; }
  }
  function veHoiGV() {                // hộp câu hỏi / đăng ký trả lời
    const b = $('#g-hoi'), ds = (ST.hoi || []).filter(x => x.tt !== 'xong');
    b.style.display = ds.length ? '' : 'none'; if (!ds.length) { b.dataset.h = ''; return; }
    const h = '<h3>✋ Hộp câu hỏi (' + ds.length + ')</h3>' + ds.map(x => `<div class="hoi"><b>${esc(x.ten)}</b> ${x.loai === 'tay' ? '✋' : '💬 ' + esc(x.text)}${x.tt === 'chon' ? ' <small>· đang trả lời</small>' : ''}<div class="hang"><button data-a="hoi_chon" data-h="${x.id}">🎤 Chọn</button><button data-a="hoi_hien" data-h="${x.id}">📺 Hiện</button><button data-a="hoi_xong" data-h="${x.id}">✓ Xong</button><button data-a="hoi_xoa" data-h="${x.id}">✕</button></div></div>`).join('');
    if (b.dataset.h !== h) { b.innerHTML = h; b.dataset.h = h; b.querySelectorAll('[data-a]').forEach(c => c.onclick = () => gui({ t: c.dataset.a, h: c.dataset.h })); }
  }
  let XHSHOW = false;
  function veXHGV() {                 // bảng xếp hạng nhẹ: top 5
    const b = $('#g-xh'), xh = (ST.xh || []).filter(x => x.diem > 0).slice(0, 5);
    b.style.display = xh.length ? '' : 'none'; const c = $('#lv-xhc');
    if (!xh.length) { c.classList.remove('mo'); return; }
    const tr = xh.map(x => `${['🥇', '🥈', '🥉', '4.', '5.'][x.hang - 1] || x.hang + '.'} ${esc(x.ten)} <b>${x.diem}</b>`).join('<br>');
    b.innerHTML = '<h3>🏆 Xếp hạng (câu đã công bố)</h3><div style="line-height:1.7">' + tr + '</div><div class="hang"><button id="xh-chieu">' + (XHSHOW ? 'Tắt chiếu' : '📺 Chiếu lên màn hình') + '</button></div>';
    $('#xh-chieu').onclick = () => { XHSHOW = !XHSHOW; veXHGV(); };
    c.innerHTML = '<h4>🏆 TOP 5 LỚP</h4>' + tr; c.classList.toggle('mo', XHSHOW);
  }
  async function baoCao() {           // báo cáo theo học sinh qua nhiều buổi
    const o = $('#lv-bc') || dom('lv-bc'); o.classList.add('mo');
    const lop0 = (ST && ST.cac_lop && ST.cac_lop[0]) || '';
    const tai = async lop => {
      o.innerHTML = '<div class="vo">Đang tải…</div>'; let r; try { r = await (await fetch('/api/gv/lop-bao-cao', { method: 'POST', credentials: 'same-origin', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ lop }) })).json(); } catch (_) { r = null; }
      if (!r || !r.ok) { o.innerHTML = '<div class="vo">Không tải được báo cáo. <button id="bc-d">Đóng</button></div>'; $('#bc-d').onclick = () => o.classList.remove('mo'); return; }
      const opt = '<option value="">Tất cả lớp</option>' + (r.cac_lop || []).map(x => `<option${x.lop === lop ? ' selected' : ''}>${esc(x.lop)}</option>`).join('');
      const mau = p => p < 70 ? '#b91c1c' : '#15803d';
      o.innerHTML = `<div class="vo"><div class="hang" style="display:flex;gap:8px;align-items:center;flex-wrap:wrap"><h2 style="margin:0">📈 Báo cáo nhiều buổi</h2><select id="bc-l">${opt}</select><span style="flex:1"></span><button id="bc-csv">⬇ CSV</button><button id="bc-d">Đóng</button></div>`
        + `<p style="color:#475569">${r.buoi.length} buổi học đã lưu · ${r.hs.length} học sinh. Buổi chỉ được ghi khi thầy bấm «Kết thúc buổi học» (hoặc «Lưu vào hệ thống» ở trang tổng kết).</p>`
        + `<table><tr><th>Họ tên</th><th>Lớp</th><th>Số buổi</th><th>Có mặt</th><th>Chuyên cần</th><th>Phút TB</th><th>% đúng</th><th>Rời màn hình</th><th>Điểm xếp hạng</th><th>Câu hỏi</th></tr>`
        + r.hs.map(h => `<tr><td>${esc(h.ho_ten)}</td><td>${esc(h.lop)}</td><td>${h.so_buoi}</td><td>${h.co_mat}</td><td style="color:${mau(h.chuyen_can)}"><b>${h.chuyen_can}%</b></td><td>${h.phut_tb}</td><td>${h.ti_le_dung == null ? '—' : h.ti_le_dung + '%'}</td><td>${h.roi}</td><td>${h.diem}</td><td>${h.hoi}</td></tr>`).join('') + '</table>'
        + '<h3>Các buổi</h3><table><tr><th>Ngày</th><th>Bài</th><th>Có mặt/Sĩ số</th><th>Thời lượng</th></tr>' + r.buoi.map(b => `<tr><td>${new Date(b.tao_luc).toLocaleString('vi-VN')}</td><td>${esc(b.ten_bai)}</td><td>${b.co_mat}/${b.si_so}</td><td>${b.thoi_luong} phút</td></tr>`).join('') + '</table></div>';
      $('#bc-d').onclick = () => o.classList.remove('mo'); $('#bc-l').onchange = e => tai(e.target.value);
      $('#bc-csv').onclick = () => { const rows = [['Họ tên', 'Lớp', 'STT', 'Số buổi', 'Có mặt', 'Chuyên cần %', 'Phút TB', '% đúng', 'Rời màn hình', 'Điểm xếp hạng', 'Câu hỏi']].concat(r.hs.map(h => [h.ho_ten, h.lop, h.stt, h.so_buoi, h.co_mat, h.chuyen_can, h.phut_tb, h.ti_le_dung == null ? '' : h.ti_le_dung, h.roi, h.diem, h.hoi]));
        const b = new Blob(['﻿' + rows.map(x => x.map(y => '"' + String(y).replace(/"/g, '""') + '"').join(',')).join('\n')], { type: 'text/csv' }); const a = document.createElement('a'); a.href = URL.createObjectURL(b); a.download = 'bao-cao-nhieu-buoi.csv'; a.click(); };
    };
    tai(lop0);
  }
  function veDiemDanh() {
    const d = ST.dd || { si_so: 0, vang: [], co_mat: 0 }, cl = (ST.cac_lop || []).join(', ');
    $('#g-dd').innerHTML = `<h3>Điểm danh${cl ? ' · lớp ' + esc(cl) : ''}</h3>`
      + (d.si_so ? `<div class="hang"><b style="font-size:20px;color:#86efac">${d.co_mat}/${d.si_so}</b><span>có mặt</span><b style="font-size:20px;color:#fca5a5;margin-left:8px">${d.vang.length}</b><span>vắng</span></div>`
        + (d.vang.length ? '<div>' + d.vang.slice().sort((a, b) => a.lop.localeCompare(b.lop, 'vi', { numeric: true }) || a.stt - b.stt).map(h => `<span class="chip vang" title="${esc(h.lop)}">${esc(h.ho_ten)}</span>`).join('') + '</div>' : '<small>Cả lớp đã có mặt 🎉</small>')
        : '<small>Chưa chọn lớp nên chưa biết ai vắng.</small>')
      + '<div class="hang"><button id="g-chon-lop">Chọn / đổi lớp</button></div>'
      + ((ST.cac_lop || []).length ? `<label class="hang" style="cursor:pointer"><input type="checkbox" id="g-khoa"${ST.khoa_lop ? ' checked' : ''}> Chỉ học sinh lớp ${esc(cl)} được vào</label>` : '');
    $('#g-chon-lop').onclick = () => hopChonLop(false); const kh = $('#g-khoa'); if (kh) kh.onchange = () => gui({ t: 'khoa_lop', v: kh.checked });
  }
  async function hopChonLop(truocKhiMo) {         // hộp chọn lớp điểm danh
    let ds; try { ds = (await (await fetch('/api/phong/lop-ds', { method: 'POST', credentials: 'same-origin', headers: { 'content-type': 'application/json' }, body: '{}' })).json()); } catch (_) { ds = null; }
    if (!ds || !ds.ok) { thongBao((ds && ds.loi) || 'Không lấy được danh sách lớp.'); return truocKhiMo ? [] : null; }
    let truoc = []; try { truoc = ST && ST.cac_lop && ST.cac_lop.length ? ST.cac_lop : JSON.parse(localStorage.getItem('lv:lop') || '[]'); } catch (_) {}
    return new Promise(xong => {
      const h = dom('lv-cl');
      h.innerHTML = `<div class="hop"><h3>Chọn lớp để điểm danh</h3><small style="color:#64748b">Thầy chọn lớp đang học để biết em nào vắng. Có thể chọn nhiều lớp hoặc bỏ qua.</small><div style="margin-top:8px">`
        + ds.cac_lop.map(x => `<label><input type="checkbox" value="${esc(x.lop)}"${truoc.includes(x.lop) ? ' checked' : ''}>${esc(x.lop)} <small>(${x.n})</small></label>`).join('') + (ds.cac_lop.length ? '' : '<p>Chưa có lớp nào trên máy chủ.</p>')
        + `</div><button id="cl-ok">${truocKhiMo ? 'Bắt đầu dạy' : 'Lưu'}</button><button class="pha" id="cl-bo">${truocKhiMo ? 'Bỏ qua, không điểm danh' : 'Đóng'}</button></div>`;
      const dong = v => { h.remove(); xong(v); };
      $('#cl-ok').onclick = () => { const v = [...h.querySelectorAll('input:checked')].map(i => i.value); try { localStorage.setItem('lv:lop', JSON.stringify(v)); } catch (_) {} dong(v); };
      $('#cl-bo').onclick = () => dong(truocKhiMo ? [] : null);
    }).then(async v => {
      if (!truocKhiMo && v) { try { const r = await (await fetch('/api/phong/lop-dat', { method: 'POST', credentials: 'same-origin', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ ma: MA, cac_lop: v }) })).json(); thongBao(r.ok ? '✓ Đã cập nhật sĩ số ' + r.si_so + ' học sinh.' : (r.loi || 'Không lưu được.')); } catch (_) { thongBao('Không lưu được.'); } }
      return v;
    });
  }
  function veLop() {
    const ql = ST.cur_q && ST.cau[ST.cur_q];
    $('#g-lop').innerHTML = `<h3>Học sinh (${ST.onl} đang kết nối / ${ST.nguoi.length} đã vào${ST.dinh ? ' · đỉnh ' + ST.dinh : ''})</h3>`
      + (ST.nguoi.length ? ST.nguoi.slice().sort((a, b) => (b.onl - a.onl) || (a.stt - b.stt)).map(p => `<span class="chip${p.onl ? '' : ' off'}${p.an ? ' roi' : ''}${ql && ql.tt === 'mo' && p.v != null ? ' on' : ''}" title="${esc(p.lop)} · ${p.phut} phút${p.roi ? ' · rời màn hình ' + p.roi + ' lần' : ''}">${p.an ? '👀 ' : ''}${esc(p.ten)}${p.da ? ' · ' + p.dung + '/' + p.da : ''}${p.roi ? ' · ⚠' + p.roi : ''}</span>`).join('') : '<small>Chưa có học sinh nào vào. Gửi liên kết hoặc QR phía trên.</small>');
  }
  function veLichSu() {
    const ds = ST.thu_tu; if (!ds.length) { $('#g-ls').innerHTML = ''; return; }
    $('#g-ls').innerHTML = '<h3>Các câu đã mở</h3>' + ds.map((id, i) => { const q = ST.cau[id], pc = q.tt === 'dap_an' && q.da ? Math.round(q.dung / q.da * 100) : null;
      return `<div class="hang"><button data-s="${q.slide}" style="flex:1;text-align:left">Câu ${i + 1} · ${esc(q.tieu).slice(0, 34)}</button><b style="color:${pc == null ? '#94a3b8' : pc < 60 ? '#fca5a5' : '#86efac'}">${pc == null ? (q.tt === 'mo' ? 'đang mở' : '—') : pc + '%'}</b></div>`; }).join('');
    $('#g-ls').querySelectorAll('[data-s]').forEach(b => b.onclick = () => goOrig(+b.dataset.s));
  }
  function veCauGV() {
    const q = cauSlide(cur), box = $('#g-q'), qu = quyUoc();
    const giay = +(localStorage.getItem('lv:giay') || 30), nn = +(localStorage.getItem('lv:n') || (qu.n || 4));
    let h = `<h3>Slide ${cur + 1}/${SLIDES.length} · ${esc(slideTen(cur)).slice(0, 36)}</h3>`;
    const moMoi = () => `<div class="hang"><label>Số đáp án <select id="q-n">${[2, 3, 4, 5, 6].map(k => `<option${k === (qu.n || nn) ? ' selected' : ''}>${k}</option>`).join('')}</select></label>`
      + `<label>Giờ <select id="q-giay">${[15, 20, 30, 45, 60, 90, 120, 180].map(k => `<option value="${k}"${k === giay ? ' selected' : ''}>${k}s</option>`).join('')}</select></label></div>`
      + `<div class="hang"><label>Đáp án đúng <select id="q-dap"><option value="-1">chọn sau khi hết giờ</option>${Array.from({ length: 6 }, (_, j) => `<option value="${j}"${j === qu.da ? ' selected' : ''}>${LET[j]}</option>`).join('')}</select></label></div>`
      + `<button class="chinh" id="q-mo" style="width:100%">▶ Mở câu hỏi cho học sinh chọn</button>`;
    if (ST.giai_doan === 'tong_ket') h += '<small>Đang tổng kết — không mở câu mới (bấm «Dạy tiếp» để tiếp tục).</small>';
    else if (!q) h += moMoi();
    else if (q.tt === 'mo') {
      h += `<div class="hang"><span id="lv-dh">${fmt(conLai(q))}</span><span style="flex:1"></span><button id="q-them">+10s</button><button class="do" id="q-dong">⏹ Dừng</button></div>`
        + `<div id="q-live"></div>`;
    } else if (q.tt === 'dong') {
      h += `<div class="tt">Hết giờ · ${q.da}/${ST.nguoi.length} em đã chọn</div><div id="q-live"></div>`
        + (q.dap_an != null ? `<button class="xanh" id="q-cb" style="width:100%">✔ Công bố đáp án ${LET[q.dap_an]}</button>`
          : `<div class="hang"><small>Đáp án đúng là:</small>${Array.from({ length: q.n }, (_, j) => `<button data-d="${j}" style="background:${COL[j]}">${LET[j]}</button>`).join('')}</div>`)
        + `<div class="hang"><button id="q-lai">↻ Mở lại câu mới</button></div>`;
    } else {
      const pc = q.da ? Math.round(q.dung / q.da * 100) : 0;
      h += `<div class="tt" style="color:${pc < 60 ? '#fca5a5' : '#86efac'}">Đáp án ${LET[q.dap_an]} · ${pc}% đúng (${q.dung}/${q.da})</div><div id="q-live"></div>`
        + `<div class="hang"><label><input type="checkbox" id="q-chieu"${CHART[q.id] !== false ? ' checked' : ''}> Chiếu thống kê lên slide</label></div>`
        + `<div class="hang"><small>Chưa đúng:</small>${ST.nguoi.filter(p => p.v != null && p.v !== q.dap_an).map(p => `<span class="chip sai">${esc(p.ten)} (${LET[p.v]})</span>`).join('') || '<small>không có</small>'}</div>`
        + `<div class="hang"><small>Đổi đáp án đúng:</small>${Array.from({ length: q.n }, (_, j) => `<button data-d="${j}" style="background:${COL[j]};padding:4px 9px">${LET[j]}</button>`).join('')}</div>`
        + `<div class="hang"><button id="q-lai">↻ Mở lại câu mới</button></div>`;
    }
    if (box.dataset.h !== h) { box.innerHTML = h; box.dataset.h = h; ganCauGV(q); }
    ghiChuGV(q); tick();
  }
  function ganCauGV(q) {
    const on = (id, f) => { const e = $(id); if (e) e.onclick = f; };
    on('#q-mo', () => { const n = +$('#q-n').value, giay = +$('#q-giay').value, da = +$('#q-dap').value; try { localStorage.setItem('lv:giay', giay); localStorage.setItem('lv:n', n); } catch (_) {}
      const phu = (SLIDES[cur] || {}).phu || ''; gui({ t: 'mo_cau', slide: cur, n, giay, dap_an: da >= 0 ? da : null, tieu: slideTen(cur) + (phu ? ' · ' + phu : '') }); });
    on('#q-them', () => gui({ t: 'them_gio' })); on('#q-dong', () => gui({ t: 'dong_cau' }));
    on('#q-cb', () => gui({ t: 'cong_bo', q: q.id })); on('#q-lai', () => { const mo = Object.assign({}, { t: 'mo_cau', slide: cur, n: q.n, giay: q.giay, dap_an: q.dap_an, tieu: q.tieu }); gui(mo); });
    document.querySelectorAll('#g-q [data-d]').forEach(b => b.onclick = () => gui({ t: 'cong_bo', q: q.id, dap_an: +b.dataset.d }));
    const ch = $('#q-chieu'); if (ch) ch.onchange = () => { CHART[q.id] = ch.checked; capChart(); };
  }
  function ghiChuGV(q) {
    const g = $('#g-ghi'); const co = q && ST.giai_doan !== 'tong_ket' && (q.tt === 'dong' || q.tt === 'dap_an');
    g.style.display = co ? '' : 'none'; if (!co) return;
    if (g.dataset.q !== q.id) { g.dataset.q = q.id; g.innerHTML = `<h3>Sửa bài trực tiếp · ghi chú cho học sinh</h3><textarea id="gc-nd" placeholder="Gõ lời giải ngắn, lưu ý lỗi hay gặp… (học sinh thấy sau khi công bố đáp án)"></textarea><div class="hang"><button class="chinh" id="gc-gui">Gửi ghi chú</button><small id="gc-tt"></small></div>`;
      $('#gc-nd').value = q.ghi_chu || ''; $('#gc-gui').onclick = () => { gui({ t: 'ghi_chu', q: q.id, text: $('#gc-nd').value }); $('#gc-tt').textContent = '✓ Đã gửi'; };
    } else if (document.activeElement !== $('#gc-nd') && (q.ghi_chu || '') !== $('#gc-nd').value && !$('#gc-nd').dataset.sua) $('#gc-nd').value = q.ghi_chu || '';
    const nd = $('#gc-nd'); if (nd) nd.oninput = () => { nd.dataset.sua = '1'; };
  }
  function tick() {                         // đồng hồ + cột thống kê trực tiếp
    if (!ST) return;
    const q = cauSlide(cur), dh = $('#lv-dh');
    if (GV) {
      veNhac();
      if (q && q.tt === 'mo') { if (dh) { const t = conLai(q); dh.textContent = fmt(t); dh.classList.toggle('gap', t <= 5); } }
      const lv = $('#q-live'); if (lv && q) {
        const src = q.dem || Array(q.n).fill(0), tong = src.reduce((a, b) => a + b, 0) || 1;
        lv.innerHTML = src.map((c, j) => `<div class="lv-bar${j === q.dap_an && q.tt === 'dap_an' ? ' dung' : ''}"><span class="nh" style="background:${COL[j]}">${LET[j]}</span><span class="c"><i style="width:${Math.round(c / tong * 100)}%;background:${COL[j]}"></i></span><span class="so">${c} em</span></div>`).join('')
          + (q.tt === 'mo' ? `<small>${q.da}/${ST.onl} em đã chọn</small>` : '');
      }
    } else veHS(true);
  }
  function capChart() {                     // thầy: thẻ thống kê nổi trên slide (chiếu cho cả lớp)
    const c = $('#lv-chart'); if (!c || !GV || !ST) return;
    const q = cauSlide(cur);
    if (!q || q.tt !== 'dap_an' || CHART[q.id] === false) { c.classList.remove('mo'); return; }
    const pc = q.da ? Math.round(q.dung / q.da * 100) : 0;
    c.innerHTML = `<div class="tt">Đáp án ${LET[q.dap_an]} · ${pc}% đúng (${q.dung}/${q.da} em)</div>` + barHTML(q) + (q.ghi_chu ? `<div id="lv-note">📝 ${esc(q.ghi_chu)}</div>` : '');
    c.classList.add('mo');
  }

  // ---------------------------------------------------------------- TỔNG KẾT
  async function tongKet() {
    gui({ t: 'tong_ket' });
    try { const r = await fetch('/api/phong/' + MA + '/ket-qua', { credentials: 'same-origin' }); KQ = await r.json(); } catch (_) { thongBao('Không lấy được số liệu.'); return; }
    if (!KQ.ok) { thongBao(KQ.loi || 'Phòng không còn.'); return; }
    veTongKet();
  }
  function veTongKet() {
    const k = KQ, ds = k.cau.filter(q => q.dap_an != null), ns = k.nguoi;
    const pcQ = q => q.tl ? Math.round(q.dung / q.tl * 100) : 0;
    const tb = ds.length ? Math.round(ds.reduce((a, q) => a + pcQ(q), 0) / ds.length) : 0;
    const tham = ds.length && ns.length ? Math.round(ds.reduce((a, q) => a + q.tl / ns.length, 0) / ds.length * 100) : 0;
    const d2 = n => String(n).padStart(2, '0');
    const ketLuc = k.ket_luc || k.bay_gio || Date.now(), phut = Math.max(1, Math.round((ketLuc - k.tao_luc) / 60000)), ngay = new Date(k.tao_luc);
    const dd = k.dd || { si_so: 0, vang: [], co_mat: 0 }, coRoster = dd.si_so > 0, siSo = coRoster ? dd.si_so : ns.length, coMat = coRoster ? dd.co_mat : ns.length;
    const tbPhut = ns.length ? Math.round(ns.reduce((a, p) => a + (p.phut || 0), 0) / ns.length * 10) / 10 : 0, tlTg = Math.min(100, Math.round(tbPhut / phut * 100));
    const gio = ms => ms ? (d2(new Date(ms).getHours()) + ':' + d2(new Date(ms).getMinutes())) : '—';
    const tongRoi = ns.reduce((a, p) => a + (p.roi_so || 0), 0), nRoi = ns.filter(p => p.roi_so).length;
    const yeu = ds.filter(q => pcQ(q) < 60).sort((a, b) => pcQ(a) - pcQ(b));
    const nhan = p => p < 60 ? '<span class="th can">Cần chữa</span>' : p < 80 ? '<span class="th on">Tạm ổn</span>' : '<span class="th tot">Tốt</span>';
    const pb = q => { const t = q.dem.reduce((a, b) => a + b, 0) || 1; return '<div class="pb">' + q.dem.map((c, j) => c ? `<i title="${LET[j]}: ${c}" style="width:${c / t * 100}%;background:${j === q.dap_an ? '#16a34a' : COL[j]};opacity:${j === q.dap_an ? 1 : .55}"></i>` : '').join('') + '</div>'; };
    const yeuHS = ns.filter(p => ds.length && p.dung / ds.length < .5), gioi = ns.slice(0, 5);
    const t = $('#lv-tk');
    t.innerHTML = `<div class="vo"><div class="tro khong-in" style="margin:0 0 12px"><button class="xanh" id="tk-luu">💾 Lưu vào hệ thống</button><button id="tk-in">🖨 In / Lưu PDF</button><button id="tk-csv">⬇ Bảng điểm CSV</button><span style="flex:1"></span><button id="tk-dong">← Quay lại bài</button><button class="do" id="tk-kt">Kết thúc buổi học</button></div>`
      + `<h1>Tổng kết buổi học</h1><div style="color:#475569;margin-top:2px">${esc(k.ten)} · ${d2(ngay.getDate())}/${d2(ngay.getMonth() + 1)}/${ngay.getFullYear()} ${d2(ngay.getHours())}:${d2(ngay.getMinutes())} · ${phut} phút · mã lớp ${esc(k.ma)}</div>`
      + `<div class="kpi"><div><b>${coMat}${coRoster ? '/' + siSo : ''}</b><span>học sinh có mặt${coRoster ? ' · sĩ số ' + siSo + ' (lớp ' + esc((k.cac_lop || []).join(', ')) + ')' : ' (đỉnh ' + k.dinh + ' em cùng lúc)'}</span></div>`
      + (coRoster ? `<div><b style="color:#b91c1c">${dd.vang.length}</b><span>học sinh vắng</span></div>` : '')
      + `<div><b>${phut} phút</b><span>thời gian buổi học (${gio(k.tao_luc)}–${gio(ketLuc)})</span></div><div><b>${tbPhut} phút</b><span>trung bình mỗi em học (${tlTg}% thời lượng)</span></div><div><b>${ds.length}</b><span>câu hỏi đã mở và công bố</span></div><div><b>${tb}%</b><span>tỉ lệ đúng trung bình · ${tham}% em trả lời</span></div><div><b>${nRoi}</b><span>em từng rời màn hình (${tongRoi} lượt)</span></div></div>`
      + `<h2>Kết quả từng câu hỏi</h2>` + (ds.length ? `<table><tr><th>Câu</th><th>Nội dung</th><th>% đúng</th><th>Phân bố lựa chọn</th><th>Sai nhiều nhất</th><th>Nhận xét</th></tr>`
        + ds.map((q, i) => { const p = pcQ(q); return `<tr><td><b>${i + 1}</b></td><td>${esc(q.tieu)}<div class="khong-in"><a href="#" data-s="${q.slide}">xem slide</a></div></td><td><b>${p}%</b><br><small>${q.dung}/${q.tl}</small></td><td>${pb(q)}<small>đáp án ${LET[q.dap_an]}</small></td><td>${q.sai_nhieu ? LET[q.sai_nhieu.v] + ' (' + q.sai_nhieu.so + ' em)' : '—'}</td><td>${nhan(p)}</td></tr>`; }).join('') + '</table>'
        : '<p>Buổi học chưa có câu hỏi nào được công bố đáp án.</p>')
      + (yeu.length ? `<h2>Các câu học sinh làm sai nhiều</h2><div class="the">${yeu.map(q => `<div style="margin:4px 0"><b>${esc(q.tieu)}</b> — ${pcQ(q)}% đúng${q.sai_nhieu ? ' · nhiều em chọn nhầm ' + LET[q.sai_nhieu.v] : ''}</div>`).join('')}</div>`
        + `<div class="tro khong-in"><button class="chinh" id="tk-chua">▶ Chữa lại ${yeu.length} câu trên màn hình (cả lớp cùng xem)</button></div>` : (ds.length ? '<div class="the">🎉 Không có câu nào dưới 60% — cả lớp nắm bài tốt.</div>' : ''))
      + ((k.xh || []).filter(x => x.diem > 0).length ? '<h2>🏆 Bảng xếp hạng (top 5)</h2><div class="the">' + k.xh.filter(x => x.diem > 0).slice(0, 5).map(x => `<span class="ht">${x.hang}. ${esc(x.ten)} — ${x.diem} điểm</span>`).join('') + '</div>' : '')
      + `<h2>Điểm danh và thời gian học</h2><table><tr><th>#</th><th>Họ tên</th><th>Lớp</th><th>Vào lúc</th><th>Ra lúc</th><th>Số phút học</th><th>Rời màn hình</th><th>Đúng</th><th>Tỉ lệ</th></tr>${ns.map((p, i) => `<tr><td>${i + 1}</td><td>${esc(p.ten)}${p.trong_ds || !coRoster ? '' : ' <small>(ngoài danh sách)</small>'}</td><td>${esc(p.lop || '')}</td><td>${gio(p.vao_luc)}</td><td>${gio(p.ra_luc)}${p.so_lan_vao > 1 ? ' <small>(vào ' + p.so_lan_vao + ' lần)</small>' : ''}</td><td><b>${p.phut}</b> <small>/ ${phut}</small></td><td>${p.roi_so ? '<span class="th on">' + p.roi_so + ' lần · ' + p.roi_phut + ' phút</span>' : '—'}</td><td>${p.dung}/${ds.length}</td><td>${ds.length ? Math.round(p.dung / ds.length * 100) : 0}%</td></tr>`).join('')}</table>`
      + (coRoster ? `<h2>Học sinh vắng (${dd.vang.length})</h2><div class="the">${dd.vang.length ? dd.vang.slice().sort((a, b) => a.lop.localeCompare(b.lop, 'vi', { numeric: true }) || a.stt - b.stt).map(h => `<span class="ht can">${esc(h.ho_ten)} · ${esc(h.lop)}</span>`).join('') : 'Cả lớp có mặt 🎉'}</div>` : '<div class="the khong-in">Chưa chọn lớp nên chưa lập được danh sách vắng. Quay lại bài, chọn lớp ở mục Điểm danh rồi mở lại Tổng kết.</div>')
      + `<div class="the"><b>Làm tốt:</b> ${gioi.map(p => `<span class="ht">${esc(p.ten)} (${p.dung}/${ds.length})</span>`).join('') || '—'}</div><div class="the"><b>Cần hỗ trợ (đúng dưới 50%):</b> ${yeuHS.map(p => `<span class="ht can">${esc(p.ten)} (${p.dung}/${ds.length})</span>`).join('') || 'không có'}</div></div>`;
    t.classList.add('mo');
    t.querySelectorAll('[data-s]').forEach(a => a.onclick = e => { e.preventDefault(); t.classList.remove('mo'); goOrig(+a.dataset.s); });
    $('#tk-dong').onclick = () => { t.classList.remove('mo'); gui({ t: 'day_tiep' }); };
    $('#tk-in').onclick = () => print();
    $('#tk-luu').onclick = async e => { e.target.disabled = true; try { const r = await (await fetch('/api/phong/' + MA + '/luu', { credentials: 'same-origin' })).json(); thongBao(r.ok ? '✓ Đã lưu kết quả ' + r.so + ' học sinh vào hệ thống.' : (r.loi || 'Không lưu được.')); } catch (_) { thongBao('Không lưu được.'); } e.target.disabled = false; };
    $('#tk-csv').onclick = () => { const rows = [['STT', 'Họ tên', 'Lớp', 'Có mặt', 'Vào lúc', 'Ra lúc', 'Số phút học', 'Rời màn hình (lần)', 'Rời màn hình (phút)', 'Đúng', 'Tổng câu', '%'].concat(ds.map((q, i) => 'Câu ' + (i + 1)))];
      ns.forEach((p, i) => rows.push([i + 1, p.ten, p.lop || '', 'Có', gio(p.vao_luc), gio(p.ra_luc), p.phut, p.roi_so, p.roi_phut, p.dung, ds.length, ds.length ? Math.round(p.dung / ds.length * 100) : 0].concat(ds.map(q => p.tl[q.id] == null ? '' : LET[p.tl[q.id]]))));
      dd.vang.forEach((h, i) => rows.push([ns.length + i + 1, h.ho_ten, h.lop, 'Vắng', '', '', 0, 0, 0, 0, ds.length, 0]));
      const b = new Blob(['﻿' + rows.map(r => r.map(x => '"' + String(x).replace(/"/g, '""') + '"').join(',')).join('\n')], { type: 'text/csv' }); const a = document.createElement('a'); a.href = URL.createObjectURL(b); a.download = 'tong-ket-lop-' + k.ma + '.csv'; a.click(); };
    $('#tk-kt').onclick = () => { if (confirm('Kết thúc buổi học? Học sinh sẽ thấy kết quả của mình và không trả lời thêm được.')) { gui({ t: 'ket_thuc' }); thongBao('Đã kết thúc buổi học — đang lưu vào hệ thống…'); setTimeout(async () => { try { const r = await (await fetch('/api/phong/' + MA + '/luu', { credentials: 'same-origin' })).json(); thongBao(r.ok ? '✓ Đã lưu ' + r.so + ' học sinh vào báo cáo nhiều buổi.' : (r.loi || 'Chưa lưu được — bấm «Lưu vào hệ thống».')); } catch (_) { thongBao('Chưa lưu được — bấm «Lưu vào hệ thống».'); } }, 900); } };
    const ch = $('#tk-chua'); if (ch) ch.onclick = () => { t.classList.remove('mo'); batDauChua(yeu.map(q => q.id)); };
  }
  function batDauChua(ids) {                 // chữa tuần tự các câu sai nhiều: lớp đang xem cùng màn hình thầy
    REVIEW = { ids, i: 0 }; const r = $('#lv-rv'); r.classList.add('mo');
    const ve = () => { const id = REVIEW.ids[REVIEW.i], q = ST.cau[id]; goOrig(q.slide); gui({ t: 'giai', mo: true }); CHART[id] = true; capChart();
      r.innerHTML = `<button id="rv-t">◀</button><span>Chữa câu sai nhiều ${REVIEW.i + 1}/${REVIEW.ids.length}</span><button id="rv-s">▶</button><button id="rv-v">Về tổng kết</button>`;
      $('#rv-t').onclick = () => { if (REVIEW.i > 0) { REVIEW.i--; ve(); } }; $('#rv-s').onclick = () => { if (REVIEW.i < REVIEW.ids.length - 1) { REVIEW.i++; ve(); } };
      $('#rv-v').onclick = () => { r.classList.remove('mo'); REVIEW = null; $('#lv-tk').classList.add('mo'); }; };
    ve();
  }

  // ---------------------------------------------------------------- khởi động
  async function batDau() {
    try { const j = await (await fetch('/api/toi', { credentials: 'same-origin' })).json(); ME = j && j.ok ? j : null; } catch (_) { ME = null; }
    if (!ME) return;
    if (ME.vai === 'gv') {
      GV = true;
      if (MA) return khoiGV();
      const b = document.createElement('button'); b.id = 'lv-start'; b.title = 'Mở lớp học trực tiếp: học sinh đăng nhập, xem bài thầy chiếu và chọn đáp án'; b.textContent = '🎓 Dạy trực tiếp'; document.body.appendChild(b);
      $('#lv-start').onclick = async () => {
        $('#lv-start').disabled = true;
        const cac = await hopChonLop(true); if (cac === null) { $('#lv-start').disabled = false; return; }
        try { const r = await (await fetch('/api/phong/tao', { method: 'POST', credentials: 'same-origin', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ kieu: 'lop', slug: SLUG, ten: document.title.replace(/ — Trình chiếu bài học$/, ''), so_slide: SLIDES.length, cac_lop: cac, khoa_lop: true }) })).json();
          if (!r.ok) { thongBao(r.loi || 'Không mở được lớp.'); $('#lv-start').disabled = false; return; }
          MA = r.ma; history.replaceState(null, '', location.pathname + '?live=' + MA); $('#lv-start').remove(); khoiGV(); }
        catch (_) { thongBao('Không kết nối được máy chủ.'); $('#lv-start').disabled = false; }
      };
    } else if (MA) khoiHS();
    else if (!Q.get('ontap')) {                // học sinh mở bài giảng không kèm mã: tìm buổi trực tiếp đang diễn ra của lớp mình
      try { const r = await (await fetch('/api/phong/dang-day', { method: 'POST', credentials: 'same-origin', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ slug: SLUG }) })).json();
        if (r && r.ma) { const b = dom('lv-bn2'); b.innerHTML = '🎓 Lớp đang học trực tiếp — đang vào lớp… <button id="bn-o" style="margin-left:10px;border:0;border-radius:8px;padding:5px 10px;font:700 14px system-ui">Ở lại ôn tập</button>'; b.classList.add('mo'); let huy = false; $('#bn-o').onclick = () => { huy = true; b.classList.remove('mo'); };
          setTimeout(() => { if (!huy) location.replace(location.pathname + '?live=' + r.ma); }, 1500); } } catch (_) {}
    }
  }
  window.LV = { get st() { return ST; }, get gv() { return GV; } };
  batDau();
})();
