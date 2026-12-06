// Phòng thi đấu trực tiếp (kiểu Quizizz) — mỗi phòng là một Durable Object, kết nối WebSocket (ngủ đông khi rảnh).
// Chỉ trang Pages (functions/api) gọi vào qua binding PHONG; Pages đã kiểm đăng nhập và gắn danh tính vào header.
const DIEM_CO_BAN = 600, DIEM_TOC_DO = 400, THUONG_CHUOI = 100, CHUOI_TOI_DA = 5;

function so(x) {
  const t = String(x ?? '').trim().replace(/\$/g, '').replace(/\{,\}/g, ',').replace(/\s/g, '').replace(/^\+/, '').replace(',', '.');
  return /^-?\d+(\.\d+)?$/.test(t) ? Number(t) : null;
}
function bangDapSo(got, exp) {
  if (String(got ?? '').trim() === '') return false;
  const a = so(got), b = so(exp);
  if (a !== null && b !== null) return Math.abs(a - b) <= 1e-10 * Math.max(1, Math.abs(b));
  return String(got).trim().normalize('NFC') === String(exp).trim().normalize('NFC');
}
// tỉ lệ đúng của một câu: mcq/short 0|1, tf = số ý đúng / 4
function tiLe(k, v) {
  if (!k) return 0;
  if (k.type === 'mcq') return Number.isInteger(v) && v === k.answer ? 1 : 0;
  if (k.type === 'tf') { const a = Array.isArray(v) ? v : []; return k.answer.reduce((n, x, j) => n + (a[j] === x ? 1 : 0), 0) / 4; }
  return bangDapSo(v, k.answer) ? 1 : 0;
}
function xaoMang(arr) {
  const a = [...arr];
  for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
  return a;
}
// Trộn riêng cho từng học sinh ở chế độ tự làm: giữ đúng thứ tự 3 phần (mcq → tf → short), trộn câu trong từng phần;
// trộn 4 PA trắc nghiệm; Đúng/Sai trộn 3 ý a–c và giữ cố định ý d (chỉ số 3).
function taoTron(khoa, cau) {
  const order = [];
  for (const t of ['mcq', 'tf', 'short']) {
    const idxs = [];
    khoa.forEach((k, i) => { if (k.type === t) idxs.push(i); });
    order.push(...xaoMang(idxs));
  }
  const opt = khoa.map((k, i) => {
    const n = (cau[i] && Array.isArray(cau[i].pa) ? cau[i].pa.length : cau[i]?.so_pa) || (k.type === 'short' ? 0 : 4);
    if (k.type === 'mcq' && n > 1) return xaoMang(Array.from({ length: n }, (_, j) => j));
    if (k.type === 'tf' && n >= 4) return xaoMang([0, 1, 2]).concat(Array.from({ length: n - 3 }, (_, m) => m + 3));
    if (k.type === 'tf' && n > 1) return xaoMang(Array.from({ length: n - 1 }, (_, j) => j)).concat([n - 1]);
    return null;
  });
  return { order, opt };
}
function anhXaNguoc(type, v, optMap) {
  if (!optMap) return v;
  if (type === 'mcq') return Number.isInteger(v) && v >= 0 && v < optMap.length ? optMap[v] : v;
  if (type === 'tf' && Array.isArray(v)) {
    const out = Array(optMap.length).fill(null);
    optMap.forEach((orig, disp) => { out[orig] = v[disp]; });
    return out;
  }
  return v;
}
function anhXaDapAn(type, da, optMap) {
  if (!optMap) return da;
  if (type === 'mcq') return optMap.indexOf(da);
  if (type === 'tf' && Array.isArray(da)) return optMap.map(orig => da[orig]);
  return da;
}

export class Phong {
  constructor(ctx, env) { this.ctx = ctx; this.env = env; this.s = null; }

  async nap() {
    if (!this.s) this.s = (await this.ctx.storage.get('s')) || null;
    return this.s;
  }
  async luu() { await this.ctx.storage.put('s', this.s); }

  async fetch(req) {
    const u = new URL(req.url), duong = u.pathname.replace(/^\/+/, '');
    if (duong === 'tao') {                       // Pages gửi: {ma, slug, ten, khoa, vao, nhip, doi, giay, giay_loai, gv}
      const d = await req.json();
      if (d.kieu === 'lop') {                     // lớp học trực tiếp: thầy chiếu bài giảng, học sinh xem và chọn đáp án
        this.lopTao(d); await this.luu();
        await this.ctx.storage.setAlarm(Date.now() + 8 * 3600e3);
        return Response.json({ ok: true });
      }
      const gMac = Math.max(5, Math.min(600, d.giay | 0 || 30));
      const gl = d.giay_loai && typeof d.giay_loai === 'object'
        ? { mcq: Math.max(5, Math.min(600, d.giay_loai.mcq | 0 || gMac)), tf: Math.max(5, Math.min(600, d.giay_loai.tf | 0 || gMac)), short: Math.max(5, Math.min(600, d.giay_loai.short | 0 || gMac)) }
        : { mcq: gMac, tf: gMac, short: gMac };
      this.s = { ma: d.ma, slug: d.slug, ten: d.ten, khoa: d.khoa, vao: d.vao, nhip: d.nhip, kieu: d.kieu === 'phieu' ? 'phieu' : 'thi_dau', so_doi: Math.max(0, Math.min(8, d.doi | 0)), giay: gMac, giay_loai: gl,
        gv: d.gv, tao_luc: Date.now(), giai_doan: 'cho', cur: -1, cau: [], nguoi: {}, het_luc: 0 };
      await this.luu();
      await this.ctx.storage.setAlarm(Date.now() + 6 * 3600e3);       // phòng tự xoá sau 6 giờ
      return Response.json({ ok: true });
    }
    const s = await this.nap();
    if (duong === 'dat-ds') {
      if (!s || s.kieu !== 'lop') return Response.json({ ok: false });
      const d = await req.json(); s.ds = Array.isArray(d.ds) ? d.ds.slice(0, 400) : []; s.cac_lop = Array.isArray(d.cac_lop) ? d.cac_lop.slice(0, 12) : [];
      s.khoa_lop = s.ds.length > 0 && d.khoa_lop !== false;
      await this.luu(); this.lopPhat(true); return Response.json({ ok: true });
    }
    if (duong === 'thong-tin') {
      if (!s) return Response.json({ ok: false, loi: 'Không có phòng này (sai mã hoặc phòng đã đóng).' });
      return Response.json({ ok: true, ten: s.ten, vao: s.vao, nhip: s.nhip, giai_doan: s.giai_doan, so_doi: s.so_doi, kieu: s.kieu });
    }
    if (duong === 'ket-qua') {
      if (!s) return Response.json({ ok: false });
      if (s.kieu === 'lop') return Response.json({ ok: true, ...this.bangLop() });
      return Response.json({ ok: true, ...this.bangKetQua(true) });
    }
    if (duong === 'ws') {
      if (!s) return new Response('Không có phòng', { status: 404 });
      if (req.headers.get('Upgrade') !== 'websocket') return new Response('Cần WebSocket', { status: 426 });
      const vai = req.headers.get('X-Vai') === 'gv' ? 'gv' : 'hs';
      const id = vai === 'gv' ? 'gv' : (req.headers.get('X-Tk') || (req.headers.get('X-Khach') ? 'k' + req.headers.get('X-Khach') : 'k' + crypto.randomUUID().slice(0, 8)));
      const [a, b] = Object.values(new WebSocketPair());
      this.ctx.acceptWebSocket(b, [vai, id]);
      b.serializeAttachment({ vai, id, tk: req.headers.get('X-Tk') || '', ho_ten: decodeURIComponent(req.headers.get('X-Ho-Ten') || ''),
        lop: req.headers.get('X-Lop') || '', stt: req.headers.get('X-Stt') || '' });
      return new Response(null, { status: 101, webSocket: a });
    }
    return new Response('?', { status: 404 });
  }

  // ---------- tiện ích gửi ----------
  gui(ws, m) { try { ws.send(JSON.stringify(m)); } catch (_) {} }
  cacWs(vai) { return this.ctx.getWebSockets(vai); }
  guiGV(m) { for (const w of this.cacWs('gv')) this.gui(w, m); }
  guiHS(m) { for (const w of this.cacWs('hs')) this.gui(w, m); }
  wsCua(id) { return this.ctx.getWebSockets(id)[0]; }

  danhSach() {
    const s = this.s;
    return Object.values(s.nguoi).map(p => ({ id: p.id, ten: p.ten, lop: p.lop, stt: p.stt, doi: p.doi, diem: p.diem, chuoi: p.chuoi,
      dung: p.dung, da_lam: Object.keys(p.tl).length, onl: !!this.wsCua(p.id), danh_gia: p.danh_gia ?? null }));
  }
  bangDoi() {
    const s = this.s; if (!s.so_doi) return [];
    const d = Array.from({ length: s.so_doi }, (_, i) => ({ doi: i, tong: 0, n: 0 }));
    for (const p of Object.values(s.nguoi)) if (p.doi != null && d[p.doi]) { d[p.doi].tong += p.diem; d[p.doi].n++; }
    return d.map(x => ({ doi: x.doi, n: x.n, diem: x.n ? Math.round(x.tong / x.n) : 0 })).sort((a, b) => b.diem - a.diem);
  }
  // quy ra thang 10 theo cách chấm đề THPT (TN 0,25 · Đ/S 0,1/0,25/0,5/1 · TLN 0,5) để so được với bài làm thường
  diem10(p) {
    let t = 0;
    for (const [i, x] of Object.entries(p.tl)) { const k = this.s.khoa[i]; if (!k || !x) continue;
      t += k.type === 'mcq' ? .25 * x.ti_le : k.type === 'tf' ? [0, .1, .25, .5, 1][Math.round(x.ti_le * 4)] : .5 * x.ti_le; }
    return Math.round(t * 100) / 100;
  }
  bangKetQua(day) {
    const s = this.s, ds = this.danhSach().sort((a, b) => b.diem - a.diem).map((p, i) => ({ ...p, hang: i + 1, diem10: this.diem10(s.nguoi[p.id]) }));
    return { ten: s.ten, slug: s.slug, ma: s.ma, so_cau: s.cau.length, so_doi: s.so_doi, nhip: s.nhip, vao: s.vao,
      kieu: s.kieu, nguoi: day ? ds.map(p => ({ ...p, tk: s.nguoi[p.id].tk, ho_ten: s.nguoi[p.id].ho_ten, tl: s.nguoi[p.id].tl, chi_tiet: this.chiTiet(s.nguoi[p.id]) })) : ds, doi: this.bangDoi() };
  }
  chiTiet(p) {
    return Object.entries(p.tl).map(([i, x]) => { const k = this.s.khoa[i] || {}; return { i: +i, dang: k.dang || '', ten_dang: k.ten_dang || '', bai: k.bai || '', ti_le: x.ti_le, v: x.v }; });
  }
  // thống kê từng câu (chế độ tự làm / phiếu): % đúng, số em chọn từng phương án, đáp án sai nhiều nhất
  thongKe() {
    const s = this.s;
    return s.khoa.map((k, i) => {
      const ds = Object.values(s.nguoi).map(p => p.tl[i]).filter(Boolean);
      const chon = k.type === 'mcq' ? [0, 1, 2, 3].map(j => ds.filter(x => x.v === j).length) : null;
      const sai = {}; for (const x of ds) if (x.ti_le < 1 && x.v != null) { const kh = JSON.stringify(x.v); sai[kh] = (sai[kh] || 0) + 1; }
      const top = Object.entries(sai).sort((a, b) => b[1] - a[1])[0];
      return { n: ds.length, dung: ds.length ? ds.reduce((a, x) => a + x.ti_le, 0) / ds.length : null, chon, sai_nhieu: top ? { v: JSON.parse(top[0]), so: top[1] } : null,
        type: k.type, dap_an: k.answer, ten_dang: k.ten_dang || '' };
    });
  }
  giayCau(origIdx) {
    const s = this.s, k = origIdx >= 0 ? s.khoa[origIdx] : null, gl = s.giay_loai || {};
    return (k && gl[k.type]) || s.giay || 30;
  }
  // trạng thái gửi màn hình thầy
  trangThaiGV() {
    const s = this.s, k = s.cur >= 0 ? s.khoa[s.cur] : null;
    const dem = s.cur >= 0 ? Object.values(s.nguoi).filter(p => p.tl[s.cur]).length : 0;
    const chon = k && k.type === 'mcq' ? [0, 1, 2, 3].map(j => Object.values(s.nguoi).filter(p => p.tl[s.cur] && p.tl[s.cur].v === j).length) : null;
    return { t: 'phong', ma: s.ma, ten: s.ten, vao: s.vao, nhip: s.nhip, so_doi: s.so_doi, giay: s.cur >= 0 ? this.giayCau(s.cur) : s.giay, giay_loai: s.giay_loai || null, giai_doan: s.giai_doan, cur: s.cur,
      so_cau: s.cau.length, het_luc: s.het_luc, bay_gio: Date.now(), nguoi: this.danhSach(), doi: this.bangDoi(), da_tl: dem, chon,
      dap_an: s.giai_doan === 'dap_an' && k ? k.answer : null, co_cau: s.cau.length > 0, kieu: s.kieu,
      thong_ke: s.nhip === 'tu_do' ? this.thongKe() : null,
      danh_gia: [0, 1, 2].map(j => Object.values(s.nguoi).filter(p => p.danh_gia === j).length) };
  }
  // câu gửi cho học sinh (không kèm đáp án; nếu có optMap ở chế độ tự làm thì dựng lại thứ tự phương án đã trộn)
  cauHS(origIdx, dispIdx = origIdx, optMap = null) {
    const c = this.s.cau[origIdx];
    if (!c) return null;
    let html = c.html;
    if (optMap && Array.isArray(c.pa) && c.pa.length === optMap.length && c.type !== 'short') {
      html = (c.de || '') + '<ol class="pa-ds" type="' + (c.type === 'mcq' ? 'A' : 'a') + '">' + optMap.map(j => '<li>' + c.pa[j] + '</li>').join('') + '</ol>';
    }
    return { i: dispIdx, type: c.type, html, so_pa: c.so_pa };
  }
  damBaoTron(p) {
    if (!p.tron || !Array.isArray(p.tron.order) || p.tron.order.length !== this.s.khoa.length) {
      p.tron = taoTron(this.s.khoa, this.s.cau);
    }
    return p.tron;
  }
  trangThaiHS(p) {
    const s = this.s;
    const m = { t: 'trang_thai', kieu: s.kieu, ten: s.ten, nhip: s.nhip, giai_doan: s.giai_doan, so_cau: s.cau.length, bay_gio: Date.now(), giay: s.giay,
      toi: p ? { id: p.id, ten: p.ten, doi: p.doi, diem: p.diem, chuoi: p.chuoi, hang: this.hangCua(p.id) } : null, so_doi: s.so_doi };
    if (s.nhip === 'gv') {
      m.cur = s.cur; m.het_luc = s.het_luc;
      if (s.cur >= 0) m.giay = this.giayCau(s.cur);
      if (s.cur >= 0 && (s.giai_doan === 'cau' || s.giai_doan === 'dap_an')) {
        m.cau = this.cauHS(s.cur); const x = p ? p.tl[s.cur] : null;
        m.da_tl = x ? (s.giai_doan === 'dap_an' ? x : { v: x.v }) : null;      // chưa công bố thì không lộ đúng/sai
        if (s.giai_doan === 'dap_an') m.dap_an = s.khoa[s.cur].answer;
      }
    } else if (p && s.giai_doan === 'cau') {
      const pos = p.cur ?? 0;
      if (pos < s.cau.length) {
        const tr = this.damBaoTron(p), orig = tr.order[pos];
        m.cur = pos; m.cau = this.cauHS(orig, pos, tr.opt[orig]); m.het_luc = p.het_luc; m.giay = this.giayCau(orig);
      } else { m.xong = true; m.danh_gia = p.danh_gia ?? null; }
    }
    if (s.giai_doan === 'ket_thuc') m.ket_qua = { top: this.danhSach().sort((a, b) => b.diem - a.diem).slice(0, 5), doi: this.bangDoi() };
    return m;
  }
  hangCua(id) { const ds = Object.values(this.s.nguoi).sort((a, b) => b.diem - a.diem); return ds.findIndex(p => p.id === id) + 1; }
  phatTat() {
    this.guiGV(this.trangThaiGV());
    for (const w of this.cacWs('hs')) { const a = w.deserializeAttachment(); this.gui(w, this.trangThaiHS(this.s.nguoi[a.id])); }
  }

  chiaDoi() {
    const s = this.s; if (!s.so_doi) { for (const p of Object.values(s.nguoi)) p.doi = null; return; }
    const ds = Object.values(s.nguoi).sort(() => Math.random() - .5);
    ds.forEach((p, i) => { p.doi = i % s.so_doi; });
  }

  // ---------- nhận tin ----------
  async webSocketMessage(ws, raw) {
    const s = await this.nap(); if (!s) return;
    let m; try { m = JSON.parse(raw); } catch (_) { return; }
    const a = ws.deserializeAttachment();
    if (s.kieu === 'lop') return a.vai === 'gv' ? this.lopGV(ws, m) : this.lopHS(ws, a, m);
    if (a.vai === 'gv') return this.lenhGV(ws, m);
    return this.lenhHS(ws, a, m);
  }

  async lenhGV(ws, m) {
    const s = this.s;
    if (m.t === 'chao') return this.gui(ws, this.trangThaiGV());
    if (m.t === 'nap') {                        // màn hình thầy gửi câu hỏi đã dựng sẵn (HTML, chưa có đáp án)
      if (!Array.isArray(m.cau) || m.cau.length !== s.khoa.length) return this.gui(ws, { t: 'loi', loi: 'Số câu không khớp đáp án trên máy chủ.' });
      s.cau = m.cau.map((c, i) => ({
        type: s.khoa[i].type,
        de: typeof c.de === 'string' ? c.de.slice(0, 300000) : '',
        pa: Array.isArray(c.pa) ? c.pa.map(x => String(x || '').slice(0, 50000)) : null,
        html: String(c.html || '').slice(0, 400000),
        so_pa: c.so_pa | 0
      }));
      await this.luu(); return this.phatTat();
    }
    if (m.t === 'cai_dat' && s.giai_doan === 'cho') {
      if (m.so_doi != null) s.so_doi = Math.max(0, Math.min(8, m.so_doi | 0));
      if (m.giay) s.giay = Math.max(5, Math.min(300, m.giay | 0));
      if (m.nhip === 'gv' || m.nhip === 'tu_do') s.nhip = m.nhip;
      this.chiaDoi(); await this.luu(); return this.phatTat();
    }
    if (m.t === 'chia_lai' && s.giai_doan === 'cho') { this.chiaDoi(); await this.luu(); return this.phatTat(); }
    if (m.t === 'moi_ra' && m.id && s.nguoi[m.id]) {
      delete s.nguoi[m.id]; const w = this.wsCua(m.id); if (w) { this.gui(w, { t: 'bi_moi_ra' }); try { w.close(4000, 'out'); } catch (_) {} }
      await this.luu(); return this.phatTat();
    }
    if (m.t === 'bat_dau_phieu' && s.giai_doan === 'cho' && s.kieu === 'phieu' && s.cau.length) {
      s.giai_doan = 'cau'; for (const p of Object.values(s.nguoi)) { p.cur = 0; p.tron = taoTron(s.khoa, s.cau); p.het_luc = Date.now() + this.giayCau(p.tron.order[0]) * 1000; }
      await this.luu(); return this.phatTat();
    }
    if (m.t === 'bat_dau' && s.giai_doan === 'cho') {
      if (!s.cau.length) return this.gui(ws, { t: 'loi', loi: 'Chưa nạp câu hỏi.' });
      if (s.so_doi && Object.values(s.nguoi).some(p => p.doi == null)) this.chiaDoi();
      if (s.nhip === 'tu_do') {
        s.giai_doan = 'cau';
        for (const p of Object.values(s.nguoi)) { p.cur = 0; p.tron = taoTron(s.khoa, s.cau); p.het_luc = Date.now() + this.giayCau(p.tron.order[0]) * 1000; }
        await this.luu(); return this.phatTat();
      }
      return this.moCau(0);
    }
    if (s.nhip === 'gv') {
      if (m.t === 'cau' && Number.isInteger(m.i) && m.i >= 0 && m.i < s.cau.length && s.giai_doan !== 'ket_thuc') return this.moCau(m.i);
      if (m.t === 'het_gio' && s.giai_doan === 'cau') return this.dapAn();
      if (m.t === 'them_gio' && s.giai_doan === 'cau') { s.het_luc += 10000; await this.datHen(); await this.luu(); return this.phatTat(); }
    }
    if (m.t === 'ket_thuc') { s.giai_doan = 'ket_thuc'; await this.luu(); return this.phatTat(); }
  }

  async moCau(i) {
    const s = this.s; s.cur = i; s.giai_doan = 'cau'; s.bat_dau = Date.now(); s.het_luc = s.bat_dau + this.giayCau(i) * 1000;
    await this.datHen(); await this.luu(); this.phatTat();
  }
  async datHen() { await this.ctx.storage.setAlarm(this.s.het_luc + 300); }
  async dapAn() {
    const s = this.s; if (s.giai_doan !== 'cau') return;
    s.giai_doan = 'dap_an';
    for (const p of Object.values(s.nguoi)) if (!p.tl[s.cur]) p.chuoi = 0;    // không trả lời → mất chuỗi
    await this.ctx.storage.setAlarm(Date.now() + 6 * 3600e3);
    await this.luu(); this.phatTat();
  }
  async alarm() {
    const s = await this.nap(); if (!s) return;
    if (s.kieu === 'lop') return this.lopHenGio();
    if (Date.now() - s.tao_luc > 6 * 3600e3 - 60e3) { await this.ctx.storage.deleteAll(); this.s = null; return; }
    if (s.nhip === 'gv' && s.giai_doan === 'cau' && Date.now() >= s.het_luc) return this.dapAn();
  }

  chamDiem(p, i, v, batDau, hetLuc) {
    const s = this.s, k = s.khoa[i], tl = tiLe(k, v), bay = Date.now();
    const tong = Math.max(1, hetLuc - batDau), con = Math.max(0, hetLuc - bay);
    let diem = 0;
    if (tl > 0) {
      p.chuoi = tl === 1 ? (p.chuoi || 0) + 1 : 0;
      diem = s.kieu === 'phieu' ? Math.round(tl * 1000)
        : Math.round(tl * (DIEM_CO_BAN + DIEM_TOC_DO * con / tong)) + (tl === 1 ? THUONG_CHUOI * Math.min(CHUOI_TOI_DA, Math.max(0, p.chuoi - 1)) : 0);
      if (tl === 1) p.dung++;
    } else p.chuoi = 0;
    p.diem += diem;
    p.tl[i] = { v, ti_le: tl, diem, ms: Math.max(0, bay - batDau) };
    return p.tl[i];
  }

  async lenhHS(ws, a, m) {
    const s = this.s;
    if (m.t === 'vao') {
      let p = s.nguoi[a.id];
      if (!p) {
        if (s.vao === 'tk' && !a.tk) return this.gui(ws, { t: 'loi', loi: 'Phòng này cần đăng nhập tài khoản.' });
        if (s.giai_doan === 'ket_thuc') return this.gui(ws, { t: 'loi', loi: 'Phòng đã kết thúc.' });
        let ten = a.tk ? (a.ho_ten || a.tk) : String(m.biet_danh || '').trim().replace(/\s+/g, ' ').slice(0, 24);
        if (!ten) return this.gui(ws, { t: 'can_ten' });
        if (!a.tk) { const trung = new Set(Object.values(s.nguoi).map(x => x.ten.toLowerCase())); let t0 = ten, n = 2; while (trung.has(ten.toLowerCase())) ten = t0 + ' ' + n++; }
        if (Object.keys(s.nguoi).length >= 200) return this.gui(ws, { t: 'loi', loi: 'Phòng đã đủ 200 người.' });
        p = s.nguoi[a.id] = { id: a.id, tk: a.tk, ho_ten: a.ho_ten, ten, lop: a.lop, stt: a.stt, doi: null, diem: 0, chuoi: 0, dung: 0, tl: {} };
        if (s.so_doi) { const dem = Array(s.so_doi).fill(0); for (const x of Object.values(s.nguoi)) if (x.doi != null) dem[x.doi]++; p.doi = dem.indexOf(Math.min(...dem)); }
        if (s.nhip === 'tu_do' && s.giai_doan === 'cau') { p.cur = 0; p.tron = taoTron(s.khoa, s.cau); p.het_luc = Date.now() + this.giayCau(p.tron.order[0]) * 1000; }
        await this.luu();
      }
      this.gui(ws, this.trangThaiHS(p)); this.guiGV(this.trangThaiGV()); return;
    }
    const p = s.nguoi[a.id]; if (!p) return this.gui(ws, { t: 'can_vao' });
    if (m.t === 'tl') {
      if (s.nhip === 'gv') {
        if (s.giai_doan !== 'cau' || m.i !== s.cur || p.tl[s.cur]) return;
        if (Date.now() > s.het_luc + 1500) return;
        const kq = this.chamDiem(p, s.cur, m.v, s.bat_dau, s.het_luc);
        await this.luu();
        this.gui(ws, { t: 'da_nhan', i: s.cur });               // đáp án chỉ hiện khi thầy công bố
        this.guiGV(this.trangThaiGV());
        if (Object.values(s.nguoi).every(x => x.tl[s.cur] || !this.wsCua(x.id))) await this.dapAn();
        void kq; return;
      }
      // tự làm theo tốc độ riêng: ánh xạ câu/phương án đã trộn về chỉ số gốc để chấm, trả đáp án theo thứ tự hiển thị của HS
      if (s.giai_doan !== 'cau' || m.i !== p.cur) return;
      const tr = this.damBaoTron(p), orig = tr.order[p.cur], optMap = tr.opt[orig];
      if (orig == null || p.tl[orig]) return;
      const k = s.khoa[orig], vGoc = anhXaNguoc(k.type, m.v, optMap), gNay = this.giayCau(orig);
      const batDau = p.het_luc - gNay * 1000, kq = this.chamDiem(p, orig, vGoc, batDau, Math.max(p.het_luc, Date.now()));
      const dapAnHS = anhXaDapAn(k.type, k.answer, optMap);
      p.cur++; const gSau = p.cur < s.cau.length ? this.giayCau(tr.order[p.cur]) : s.giay;
      p.het_luc = Date.now() + gSau * 1000 + 2500;     // +2,5 giây xem đáp án trước câu sau
      await this.luu();
      this.gui(ws, { t: 'ket_qua_cau', i: m.i, ti_le: kq.ti_le, diem: kq.diem, dap_an: dapAnHS, tong: p.diem, chuoi: p.chuoi, hang: this.hangCua(p.id) });
      this.guiGV(this.trangThaiGV());
      return;
    }
    if (m.t === 'tiep' && s.nhip === 'tu_do') return this.gui(ws, this.trangThaiHS(p));
    if (m.t === 'danh_gia' && [0, 1, 2].includes(m.v)) { p.danh_gia = m.v; await this.luu(); this.gui(ws, this.trangThaiHS(p)); this.guiGV(this.trangThaiGV()); return; }
    if (m.t === 'het_gio_rieng' && s.nhip === 'tu_do' && s.giai_doan === 'cau' && m.i === p.cur && Date.now() >= p.het_luc - 500) {
      const tr = this.damBaoTron(p), orig = tr.order[p.cur], optMap = tr.opt[orig];
      if (orig == null || p.tl[orig]) return;
      const gNay = this.giayCau(orig);
      p.tl[orig] = { v: null, ti_le: 0, diem: 0, ms: gNay * 1000 }; p.chuoi = 0;
      const k = s.khoa[orig], dapAnHS = anhXaDapAn(k.type, k.answer, optMap);
      p.cur++; const gSau = p.cur < s.cau.length ? this.giayCau(tr.order[p.cur]) : s.giay;
      p.het_luc = Date.now() + gSau * 1000 + 2500; await this.luu();
      this.gui(ws, { t: 'ket_qua_cau', i: m.i, ti_le: 0, diem: 0, dap_an: dapAnHS, tong: p.diem, chuoi: 0, hang: this.hangCua(p.id), het_gio: true });
      this.guiGV(this.trangThaiGV());
    }
  }

  // ======================= LỚP HỌC TRỰC TIẾP (kieu 'lop') =======================
  // Thầy chiếu bài giảng (slide), học sinh đăng nhập chỉ xem đúng slide thầy đang chiếu và chọn đáp án.
  // Câu hỏi gắn với slide: mở câu → đếm giờ → hết giờ xem thống kê → công bố đáp án + ghi chú của thầy → tổng kết.
  lopTao(d) {
    this.s = { ma: d.ma, slug: d.slug, ten: d.ten, kieu: 'lop', vao: 'tk', nhip: 'gv', gv: d.gv, so_slide: Math.max(1, d.so_slide | 0),
      tao_luc: Date.now(), giai_doan: 'day', slide: 0, giai: false, cau: {}, thu_tu: [], cur_q: null, nguoi: {}, dinh: 0, so_doi: 0, khoa: [],
      ds: Array.isArray(d.ds) ? d.ds.slice(0, 400) : [], cac_lop: Array.isArray(d.cac_lop) ? d.cac_lop.slice(0, 12) : [], ket_luc: 0,
      khoa_lop: Array.isArray(d.ds) && d.ds.length > 0 && d.khoa_lop !== false, hoi: [], hoi_n: 0, hoi_hien: null };
  }
  lopThoiGian(p, den) {            // tổng ms có mặt + mốc vào đầu / ra cuối
    const ph = p.phien || [];
    return ph.reduce((t, x) => t + Math.max(0, (x[1] || den) - x[0]), 0);
  }
  lopSoDiemDanh() {                // roster: có mặt / vắng / ngoài danh sách
    const s = this.s, co = new Set(Object.values(s.nguoi).map(p => p.tk));
    const vang = (s.ds || []).filter(h => !co.has(h.tk));
    return { si_so: (s.ds || []).length, vang, co_mat: (s.ds || []).length - vang.length };
  }
  lopMoPhien(p) { p.phien = p.phien || []; const l = p.phien[p.phien.length - 1]; if (!l || l[1]) p.phien.push([Date.now(), 0]); }
  lopDongPhien(p, luc) {
    const l = p.phien && p.phien[p.phien.length - 1]; if (l && !l[1]) l[1] = luc;
    if (p.an_tu) { p.roi_so = (p.roi_so || 0) + 1; p.roi_ms = (p.roi_ms || 0) + Math.max(0, luc - p.an_tu); p.an_tu = 0; }
  }
  lopDiemCau(q, x) {                // điểm một câu: đúng 100 + tối đa 50 điểm tốc độ
    if (!x || q.dap_an == null || x.v !== q.dap_an) return 0;
    return 100 + Math.round(50 * Math.max(0, 1 - x.ms / (q.giay * 1000)));
  }
  lopXepHang() {                    // chỉ tính các câu ĐÃ công bố đáp án
    const s = this.s, ds = s.thu_tu.filter(id => s.cau[id].tt === 'dap_an');
    return Object.values(s.nguoi).map(p => ({ id: p.id, ten: p.ten, diem: ds.reduce((t, id) => t + this.lopDiemCau(s.cau[id], p.tl[id]), 0), ms: ds.reduce((t, id) => t + (p.tl[id] ? p.tl[id].ms : 0), 0) }))
      .sort((a, b) => b.diem - a.diem || a.ms - b.ms).map((x, i) => ({ ...x, hang: i + 1 }));
  }
  lopBoCau(p) {                     // số câu ĐÃ ĐÓNG liên tiếp (tính từ câu mới nhất) em chưa trả lời
    const s = this.s; let n = 0;
    for (let i = s.thu_tu.length - 1; i >= 0; i--) { const q = s.cau[s.thu_tu[i]]; if (q.tt === 'mo') continue; if (p.tl[q.id]) break; n++; }
    return n;
  }
  async lopVeNap() { if (!this.ve) this.ve = (await this.ctx.storage.get('v')) || { slide: this.s.slide, nets: [] }; return this.ve; }
  async lopVe(m, ws) {              // nét vẽ / con trỏ của thầy → chuyển cho học sinh (toạ độ 0..1 theo vùng bài giảng)
    const s = this.s, v = await this.lopVeNap();
    if (v.slide !== s.slide) { v.slide = s.slide; v.nets = []; }
    if (m.k === 'xoa') { v.nets = []; await this.ctx.storage.put('v', v); return this.guiHS({ t: 've', k: 'xoa', slide: s.slide }); }
    const so = a => (Array.isArray(a) ? a.slice(0, 400).map(x => Math.max(0, Math.min(1, +x || 0))) : []);
    if (m.k === 'tro') return this.guiHS({ t: 've', k: 'tro', slide: s.slide, x: so([m.x])[0], y: so([m.y])[0], tat: !!m.tat });
    if (m.k !== 'net' || typeof m.id !== 'string') return;
    const id = m.id.slice(0, 12), mau = /^#[0-9a-fA-F]{3,8}$/.test(m.mau || '') ? m.mau : '#ef4444', w = Math.max(1, Math.min(14, +m.w || 4)), pts = so(m.p);
    let net = v.nets.find(x => x.id === id);
    if (!net) { if (v.nets.length >= 150) v.nets.shift(); net = { id, mau, w, p: [], hl: !!m.hl }; v.nets.push(net); }
    if (net.p.length + pts.length <= 8000) net.p.push(...pts);
    if (m.fin) await this.ctx.storage.put('v', v);
    this.guiHS({ t: 've', k: 'net', slide: s.slide, id, mau, w, hl: !!m.hl, p: pts });
  }
  lopDem(q) {
    const c = Array(q.n).fill(0);
    for (const p of Object.values(this.s.nguoi)) { const x = p.tl[q.id]; if (x && Number.isInteger(x.v) && x.v >= 0 && x.v < q.n) c[x.v]++; }
    return c;
  }
  lopCauThongTin(q, day) {          // day = thầy / báo cáo: kèm đáp án; học sinh chỉ thấy sau khi công bố
    const o = { id: q.id, slide: q.slide, tieu: q.tieu, n: q.n, giay: q.giay, tt: q.tt, het_luc: q.het_luc, lan: q.lan };
    if (day || q.tt === 'dap_an') { o.dap_an = q.dap_an; o.ghi_chu = q.ghi_chu || ''; o.dem = this.lopDem(q); }
    return o;
  }
  lopTrangGV() {
    const s = this.s, dsN = Object.values(s.nguoi), cau = {};
    for (const id of s.thu_tu) {
      const q = s.cau[id], da = dsN.filter(p => p.tl[id]).length;
      cau[id] = { ...this.lopCauThongTin(q, true), da, dung: q.dap_an == null ? null : dsN.filter(p => p.tl[id] && p.tl[id].v === q.dap_an).length };
    }
    const nguoi = dsN.map(p => ({ id: p.id, ten: p.ten, lop: p.lop, stt: p.stt, onl: !!this.wsCua(p.id),
      da: Object.keys(p.tl).length, dung: s.thu_tu.filter(id => s.cau[id].dap_an != null && p.tl[id] && p.tl[id].v === s.cau[id].dap_an).length,
      roi: p.roi_so || 0, an: p.an_tu || 0, bo: this.lopBoCau(p), hoi: p.hoi_so || 0, trong_ds: (s.ds || []).some(h => h.tk === p.tk), phut: Math.round(this.lopThoiGian(p, s.ket_luc || Date.now()) / 6000) / 10,
      v: s.cur_q && p.tl[s.cur_q] ? p.tl[s.cur_q].v : null }));
    return { t: 'lop', ma: s.ma, ten: s.ten, slug: s.slug, giai_doan: s.giai_doan, slide: s.slide, so_slide: s.so_slide, giai: s.giai, cur_q: s.cur_q, ttsl: s.ttsl || null,
      cau, thu_tu: s.thu_tu, nguoi, onl: nguoi.filter(p => p.onl).length, dinh: s.dinh, bay_gio: Date.now(), tao_luc: s.tao_luc, cac_lop: s.cac_lop || [], dd: this.lopSoDiemDanh(), khoa_lop: !!s.khoa_lop, hoi: (s.hoi || []).slice(-60), hoi_hien: s.hoi_hien || null, xh: (this._xh || this.lopXepHang()).slice(0, 10) };
  }
  lopTrangHS(p) {
    const s = this.s, cau = {};
    for (const id of s.thu_tu) {
      const q = s.cau[id], x = p ? p.tl[id] : null, o = this.lopCauThongTin(q, false);
      o.toi = x ? x.v : null;
      if (q.tt === 'dap_an') o.dung = x != null && x.v === q.dap_an;
      cau[id] = o;
    }
    const m = { t: 'lop', ma: s.ma, ten: s.ten, giai_doan: s.giai_doan, slide: s.slide, so_slide: s.so_slide, giai: s.giai, cur_q: s.cur_q, ttsl: s.ttsl || null, cau, thu_tu: s.thu_tu,
      bay_gio: Date.now(), toi: p ? { id: p.id, ten: p.ten } : null };
    const xh = this._xh || this.lopXepHang(), me = p && xh.find(x => x.id === p.id);
    if (xh.length && xh[0].diem > 0) m.xh = { top: xh.slice(0, 5).map(x => ({ ten: x.ten, diem: x.diem, hang: x.hang })), hang: me ? me.hang : null, diem: me ? me.diem : 0, tong: xh.length };
    const hh = s.hoi_hien && (s.hoi || []).find(x => x.id === s.hoi_hien);
    if (hh) m.hoi_hien = { ten: hh.ten, text: hh.text, loai: hh.loai };
    const moi = (s.hoi || []).filter(x => x.tt === 'chon').map(x => x.ten); if (moi.length) m.moi = moi.slice(-3);
    if (p) m.hoi_toi = (s.hoi || []).filter(x => x.ai === p.id).slice(-4).map(x => ({ id: x.id, loai: x.loai, text: x.text, tt: x.tt }));
    if (s.giai_doan === 'ket_thuc' && p) m.ket_qua = this.lopKetQuaHS(p);
    return m;
  }
  lopKetQuaHS(p) {
    const s = this.s, ds = s.thu_tu.filter(id => s.cau[id].dap_an != null);
    const sai = ds.filter(id => !(p.tl[id] && p.tl[id].v === s.cau[id].dap_an));
    const xh = this.lopXepHang(), me = xh.find(x => x.id === p.id);
    return { hang: me ? me.hang : null, diem: me ? me.diem : 0, so_hs: xh.length, top: xh.slice(0, 5).map(x => ({ ten: x.ten, diem: x.diem, hang: x.hang })), tong: ds.length, dung: ds.length - sai.length, phut: Math.round(this.lopThoiGian(p, s.ket_luc || Date.now()) / 6000) / 10, roi: p.roi_so || 0,
      sai: sai.map(id => ({ id, tieu: s.cau[id].tieu, slide: s.cau[id].slide, chon: p.tl[id] ? p.tl[id].v : null, dap_an: s.cau[id].dap_an, ghi_chu: s.cau[id].ghi_chu || '' })) };
  }
  lopPhat(chiGV) {
    this._xh = this.lopXepHang();
    this.guiGV(this.lopTrangGV());
    if (chiGV) return;
    for (const w of this.cacWs('hs')) { const a = w.deserializeAttachment(); this.gui(w, this.lopTrangHS(this.s.nguoi[a.id])); }
  }
  lopDongCau() { const q = this.s.cur_q && this.s.cau[this.s.cur_q]; if (q && q.tt === 'mo') q.tt = 'dong'; }
  async lopHenGio() {
    const s = this.s, q = s.cur_q && s.cau[s.cur_q];
    if (Date.now() - s.tao_luc > 8 * 3600e3 - 60e3) { await this.ctx.storage.deleteAll(); this.s = null; return; }
    if (q && q.tt === 'mo' && Date.now() >= q.het_luc) { q.tt = 'dong'; await this.luu(); this.lopPhat(); }
    await this.ctx.storage.setAlarm(s.tao_luc + 8 * 3600e3);
  }
  async lopGV(ws, m) {
    const s = this.s, hang = (x, a, b) => Math.max(a, Math.min(b, x | 0));
    if (m.t === 'chao') return this.gui(ws, this.lopTrangGV());
    if (m.t === 've') return this.lopVe(m, ws);
    if (m.t === 'slide' && Number.isInteger(m.i)) {
      const i = hang(m.i, 0, s.so_slide - 1);
      if (i !== s.slide) { const q = s.cur_q && s.cau[s.cur_q]; if (q && q.tt === 'mo' && q.slide !== i) q.tt = 'dong'; s.slide = i; s.giai = false; s.ttsl = null; if (this.ve) { this.ve = { slide: i, nets: [] }; await this.ctx.storage.put('v', this.ve); this.guiHS({ t: 've', k: 'xoa', slide: i }); } else { this.ve = { slide: i, nets: [] }; await this.ctx.storage.put('v', this.ve); } }
    } else if (m.t === 'giai') s.giai = !!m.mo;
    else if (m.t === 'tt') s.ttsl = { b: hang(m.b, 0, 99), h: !!m.h };      // bước vẽ / ẩn hình của slide giải bài SGK
    else if (m.t === 'mo_cau' && Number.isInteger(m.slide)) {
      this.lopDongCau();
      const slide = hang(m.slide, 0, s.so_slide - 1), lan = s.thu_tu.filter(id => s.cau[id].slide === slide).length + 1, id = 's' + slide + '_' + lan;
      const n = hang(m.n || 4, 2, 6), giay = hang(m.giay || 30, 5, 600), now = Date.now();
      s.cau[id] = { id, slide, lan, tieu: String(m.tieu || ('Slide ' + (slide + 1))).slice(0, 90), n, giay, tt: 'mo', bat_dau: now, het_luc: now + giay * 1000,
        dap_an: Number.isInteger(m.dap_an) && m.dap_an >= 0 && m.dap_an < n ? m.dap_an : null, ghi_chu: '' };
      s.thu_tu.push(id); s.cur_q = id; s.slide = slide; s.giai = false;
      await this.ctx.storage.setAlarm(now + giay * 1000 + 300);
    } else if (m.t === 'them_gio') { const q = s.cur_q && s.cau[s.cur_q]; if (q && q.tt === 'mo') { q.het_luc += 10000; await this.ctx.storage.setAlarm(q.het_luc + 300); } }
    else if (m.t === 'dong_cau') this.lopDongCau();
    else if (m.t === 'cong_bo') {                // công bố (hoặc đính chính) đáp án đúng của câu đang mở / câu thầy chỉ định
      const q = s.cau[m.q || s.cur_q];
      if (!q) return;
      if (Number.isInteger(m.dap_an) && m.dap_an >= 0 && m.dap_an < q.n) q.dap_an = m.dap_an;
      if (q.dap_an == null) return this.gui(ws, { t: 'loi', loi: 'Chọn đáp án đúng trước khi công bố.' });
      q.tt = 'dap_an'; s.cur_q = q.id; s.slide = q.slide;
    } else if (m.t === 'ghi_chu') { const q = s.cau[m.q]; if (q) q.ghi_chu = String(m.text || '').slice(0, 3000); }
    else if (m.t === 'tong_ket') { this.lopDongCau(); s.giai_doan = 'tong_ket'; }
    else if (m.t === 'day_tiep') s.giai_doan = 'day';
    else if (m.t === 'khoa_lop') s.khoa_lop = !!m.v && (s.ds || []).length > 0;
    else if (m.t === 'nhac') {                    // nhắc học sinh tập trung
      const ids = Array.isArray(m.ids) ? m.ids.slice(0, 200) : [];
      for (const id of ids) { const w = this.wsCua(String(id)); if (w) this.gui(w, { t: 'nhac' }); }
      return;
    }
    else if (m.t === 'hoi_chon' || m.t === 'hoi_xong' || m.t === 'hoi_xoa' || m.t === 'hoi_hien') {
      const h = (s.hoi || []).find(x => x.id === m.h);
      if (m.t === 'hoi_hien') s.hoi_hien = h && s.hoi_hien !== h.id ? h.id : null;
      else if (!h) return;
      else if (m.t === 'hoi_chon') h.tt = 'chon';
      else if (m.t === 'hoi_xong') { h.tt = 'xong'; if (s.hoi_hien === h.id) s.hoi_hien = null; }
      else { s.hoi = s.hoi.filter(x => x.id !== h.id); if (s.hoi_hien === h.id) s.hoi_hien = null; }
    }
    else if (m.t === 'ket_thuc') { this.lopDongCau(); s.giai_doan = 'ket_thuc'; if (!s.ket_luc) { s.ket_luc = Date.now(); for (const p of Object.values(s.nguoi)) { const l = p.phien && p.phien[p.phien.length - 1]; if (l && !l[1]) l[1] = s.ket_luc; if (p.an_tu) { p.roi_so = (p.roi_so || 0) + 1; p.roi_ms = (p.roi_ms || 0) + Math.max(0, s.ket_luc - p.an_tu); p.an_tu = 0; } } } }
    else if (m.t === 'moi_ra' && m.id && s.nguoi[m.id]) {
      delete s.nguoi[m.id]; const w = this.wsCua(m.id); if (w) { this.gui(w, { t: 'bi_moi_ra' }); try { w.close(4000, 'out'); } catch (_) {} }
    } else return;
    await this.luu(); this.lopPhat();
  }
  async lopHS(ws, a, m) {
    const s = this.s;
    if (m.t === 'vao' || m.t === 'chao') {
      let p = s.nguoi[a.id];
      if (!p) {
        if (!a.tk) return this.gui(ws, { t: 'loi', loi: 'Cần đăng nhập tài khoản để vào lớp.' });
        if (s.giai_doan === 'ket_thuc') return this.gui(ws, { t: 'loi', loi: 'Buổi học đã kết thúc.' });
        if (s.khoa_lop && (s.ds || []).length && !s.ds.some(h => h.tk === a.tk)) return this.gui(ws, { t: 'khong_thuoc', loi: 'Tài khoản này không thuộc lớp đang học (' + (s.cac_lop || []).join(', ') + '). Em đăng nhập đúng tài khoản của mình nhé.' });
        if (Object.keys(s.nguoi).length >= 200) return this.gui(ws, { t: 'loi', loi: 'Lớp đã đủ 200 người.' });
        p = s.nguoi[a.id] = { id: a.id, tk: a.tk, ho_ten: a.ho_ten, ten: a.ho_ten || a.tk, lop: a.lop, stt: a.stt, vao_luc: Date.now(), tl: {} };
        await this.luu();
      }
      if (!s.ket_luc) { this.lopMoPhien(p); await this.luu(); }
      s.dinh = Math.max(s.dinh || 0, this.cacWs('hs').length);
      this.gui(ws, this.lopTrangHS(p));
      const v = await this.lopVeNap(); if (v.slide === s.slide && v.nets.length) this.gui(ws, { t: 've_het', slide: s.slide, nets: v.nets });
      return this.lopPhat(true);
    }
    const p = s.nguoi[a.id]; if (!p) return this.gui(ws, { t: 'can_vao' });
    if (m.t === 'hoi' && !s.ket_luc) {
      const loai = m.loai === 'tay' ? 'tay' : 'hoi', text = String(m.text || (loai === 'tay' ? 'Em xin trả lời' : '')).trim().slice(0, 200);
      if (!text || Date.now() - (p.hoi_luc || 0) < 4000) return;
      s.hoi = s.hoi || []; if (s.hoi.filter(x => x.ai === p.id && x.tt === 'cho').length >= 3) return this.gui(ws, { t: 'loi', loi: 'Em đang có 3 câu chờ thầy, đợi thầy trả lời đã nhé.' });
      p.hoi_luc = Date.now(); p.hoi_so = (p.hoi_so || 0) + 1;
      s.hoi.push({ id: 'h' + (s.hoi_n = (s.hoi_n || 0) + 1), ai: p.id, ten: p.ten, loai, text, luc: Date.now(), slide: s.slide, tt: 'cho' });
      if (s.hoi.length > 150) s.hoi = s.hoi.slice(-150);
      await this.luu(); return this.lopPhat();
    }
    if (m.t === 'an') {                       // học sinh rời / quay lại màn hình (chuyển tab, tắt màn hình)
      if (s.ket_luc) return;
      if (m.an && !p.an_tu) p.an_tu = Date.now();
      else if (!m.an && p.an_tu) { p.roi_so = (p.roi_so || 0) + 1; p.roi_ms = (p.roi_ms || 0) + Math.max(0, Date.now() - p.an_tu); p.an_tu = 0; }
      await this.luu(); return this.lopPhat(true);
    }
    if (m.t === 'tl') {
      const q = s.cau[m.q];
      if (!q || q.tt !== 'mo' || Date.now() > q.het_luc + 1500 || !Number.isInteger(m.v) || m.v < 0 || m.v >= q.n) return;
      p.tl[q.id] = { v: m.v, ms: Math.max(0, Date.now() - q.bat_dau) };
      await this.luu();
      this.gui(ws, { t: 'da_nhan', q: q.id, v: m.v });
      if (Object.values(s.nguoi).every(x => x.tl[q.id] || !this.wsCua(x.id))) { q.tt = 'dong'; await this.luu(); return this.lopPhat(); }
      return this.lopPhat(true);
    }
  }
  bangLop() {
    this._xh0 = Object.fromEntries(this.lopXepHang().map(x => [x.id, x.diem]));
    const s = this.s, ds = s.thu_tu.filter(id => s.cau[id].dap_an != null), tong = ds.length;
    const nguoi = Object.values(s.nguoi).map(p => {
      const dung = ds.filter(id => p.tl[id] && p.tl[id].v === s.cau[id].dap_an).length;
      const ms = ds.reduce((t, id) => t + (p.tl[id] ? p.tl[id].ms : 0), 0);
      const phien = p.phien || [], den = s.ket_luc || Date.now();
      return { id: p.id, tk: p.tk, ho_ten: p.ho_ten, ten: p.ten, lop: p.lop, stt: p.stt, doi: null,
        vao_luc: phien.length ? phien[0][0] : p.vao_luc, ra_luc: phien.length ? (phien[phien.length - 1][1] || (s.ket_luc ? s.ket_luc : 0)) : 0, so_lan_vao: phien.length,
        phut: Math.round(this.lopThoiGian(p, den) / 6000) / 10, roi_so: p.roi_so || 0, roi_phut: Math.round((p.roi_ms || 0) / 6000) / 10, trong_ds: (s.ds || []).some(h => h.tk === p.tk), diem: (this._xh0 || (this._xh0 = {}))[p.id] ?? 0, hoi: p.hoi_so || 0, dung, da_lam: Object.keys(p.tl).length,
        diem10: tong ? Math.round(dung / tong * 1000) / 100 : 0, danh_gia: null, ms,
        chi_tiet: s.thu_tu.map((id, i) => ({ i, dang: '', ten_dang: s.cau[id].tieu, bai: s.slug, ti_le: p.tl[id] && s.cau[id].dap_an != null && p.tl[id].v === s.cau[id].dap_an ? 1 : 0, v: p.tl[id] ? p.tl[id].v : null })),
        tl: Object.fromEntries(s.thu_tu.map(id => [id, p.tl[id] ? p.tl[id].v : null])) };
    }).sort((a, b) => b.dung - a.dung || a.ms - b.ms).map((p, i) => ({ ...p, hang: i + 1 }));
    const cau = s.thu_tu.map(id => {
      const q = s.cau[id], dem = this.lopDem(q), n = dem.reduce((a, b) => a + b, 0);
      let sai = null; dem.forEach((c, j) => { if (j !== q.dap_an && c > 0 && (!sai || c > sai.so)) sai = { v: j, so: c }; });
      return { id, slide: q.slide, tieu: q.tieu, n: q.n, dap_an: q.dap_an, dem, tl: n, dung: q.dap_an == null ? null : dem[q.dap_an], ghi_chu: q.ghi_chu || '', tt: q.tt, sai_nhieu: sai, giay: q.giay };
    });
    return { ten: s.ten, slug: s.slug, ma: s.ma, so_cau: tong, so_doi: 0, nhip: 'gv', vao: 'tk', kieu: 'lop', nguoi, doi: [], cau, dinh: s.dinh || 0, giai_doan: s.giai_doan,
      tao_luc: s.tao_luc, so_slide: s.so_slide, ket_luc: s.ket_luc || 0, xh: this.lopXepHang().slice(0, 10), hoi: s.hoi || [], ds: s.ds || [], cac_lop: s.cac_lop || [], dd: this.lopSoDiemDanh(), bay_gio: Date.now() };
  }

  async webSocketClose(ws) {
    const s = await this.nap(); if (!s) return;
    const a = ws.deserializeAttachment();
    if (s.kieu === 'lop') {
      const p = a && a.id && s.nguoi[a.id];
      if (p && !this.ctx.getWebSockets(a.id).some(w => w !== ws)) { this.lopDongPhien(p, Date.now()); await this.luu(); }
      return this.lopPhat(true);
    }
    if (a && a.vai === 'hs') this.guiGV(this.trangThaiGV());
  }
}

export default { fetch() { return new Response('Phòng thi đấu: chỉ dùng qua trang chính.', { status: 404 }); } };
