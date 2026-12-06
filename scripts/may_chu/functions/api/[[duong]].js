// API: học sinh (đăng nhập, đổi mật khẩu, bắt đầu, nộp bài, kết quả) và quản trị (x-admin: ADMIN_TOKEN)
import { docPhien, kyPhien, cookiePhien, json, bamMk, muoiMoi, cham, lopKhop, cacLop, lopKhopDs, khoiCua } from '../_lib.js';

const BAY_GIO = () => new Date().toISOString();
const NGAY30 = 30 * 86400;

async function phatPhien(env, t) {
  const o = { tk: t.ten, ho_ten: t.ho_ten, lop: t.lop, stt: t.stt, vai: t.vai, doi_mk: t.doi_mk ? 1 : 0, het: Date.now() + NGAY30 * 1000 };
  return cookiePhien(await kyPhien(env, o), NGAY30);
}

async function luot(env, tk, de) {
  const nhom = de.nhom || de.slug;
  const dem = (await env.DB.prepare('SELECT COUNT(*) AS n FROM bai WHERE tk = ? AND nhom = ?').bind(tk, nhom).first()).n;
  const them = (await env.DB.prepare('SELECT so FROM luot_them WHERE tk = ? AND nhom = ?').bind(tk, nhom).first())?.so || 0;
  const gioi = de.so_luot ? de.so_luot + them : 0;
  return { nhom, dem, gioi, con_lai: gioi ? Math.max(0, gioi - dem) : null };
}

const COT_BAI = `b.tk, b.nhom, b.de, b.lan, b.diem, b.nop_luc, b.thoi_gian, b.chuyen_tab, b.cam_xuc, b.goi_y,
  json_extract(b.cham, '$.parts.mcq') AS p1, json_extract(b.cham, '$.parts.tf') AS p2, json_extract(b.cham, '$.parts.short') AS p3`;
// ---- tổng hợp quá trình học online theo lớp + lời nhắn của thầy (dùng chung cho app giáo viên và trang web GV)
const LA_PD = l => /^PD\d{1,2}$/i.test(String(l || '').trim());
// mọi học sinh + lớp phụ đạo (PD<khối>) của em nào đang được theo dõi
async function dsHocSinh(DB) {
  const hs = (await DB.prepare("SELECT ten, ho_ten, lop, stt FROM tk WHERE vai = 'hs' ORDER BY lop, stt, ten").all()).results;
  let td = new Set(); try { td = new Set((await DB.prepare('SELECT tk FROM theo_doi').all()).results.map(x => x.tk)); } catch (_) {}
  for (const h of hs) { h.pd = td.has(h.ten) && khoiCua(h.lop) ? 'PD' + khoiCua(h.lop) : ''; h.cac = [h.lop, h.pd].filter(Boolean); }
  return hs;
}
const thuocLop = (h, lop) => h.cac.some(l => l.toUpperCase() === String(lop || '').trim().toUpperCase());
function demLop(hs) {
  const m = new Map(); for (const h of hs) for (const l of h.cac) if (l) m.set(l, (m.get(l) || 0) + 1);
  return [...m].map(([lop, n]) => ({ lop, n, phu_dao: LA_PD(lop) })).sort((a, b) => a.phu_dao - b.phu_dao || a.lop.localeCompare(b.lop, 'vi', { numeric: true }));
}
async function lopBaoCao(DB, d) {              // báo cáo theo học sinh qua nhiều buổi học trực tiếp
  const lop = String(d.lop || '').trim(), b = [];
  let sql = 'SELECT ma, slug, ten_bai, tk, ho_ten, lop, stt, co_mat, phut, roi_so, dung, tong, da_lam, diem_xh, hoi, thoi_luong, tao_luc FROM lop_buoi WHERE 1=1';
  if (lop) { sql += ' AND UPPER(lop) = UPPER(?)'; b.push(lop); }
  if (d.slug) { sql += ' AND slug = ?'; b.push(String(d.slug)); }
  sql += ' ORDER BY tao_luc DESC LIMIT 8000';
  const rows = (await DB.prepare(sql).bind(...b).all()).results, hs = new Map(), buoi = new Map();
  for (const r of rows) {
    const h = hs.get(r.tk) || { tk: r.tk, ho_ten: r.ho_ten, lop: r.lop, stt: r.stt, so_buoi: 0, co_mat: 0, phut: 0, roi: 0, dung: 0, tong: 0, diem: 0, hoi: 0, gan_nhat: '', ds: [] };
    h.so_buoi++; h.co_mat += r.co_mat ? 1 : 0; h.phut += r.phut || 0; h.roi += r.roi_so || 0; if (r.co_mat) { h.dung += r.dung || 0; h.tong += r.tong || 0; } h.diem += r.diem_xh || 0; h.hoi += r.hoi || 0;
    if (r.co_mat && r.tao_luc > h.gan_nhat) h.gan_nhat = r.tao_luc;
    h.ds.push({ ma: r.ma, co_mat: r.co_mat, phut: r.phut, dung: r.dung, tong: r.tong }); hs.set(r.tk, h);
    const bu = buoi.get(r.ma) || { ma: r.ma, slug: r.slug, ten_bai: r.ten_bai, tao_luc: r.tao_luc, si_so: 0, co_mat: 0, thoi_luong: r.thoi_luong };
    bu.si_so++; bu.co_mat += r.co_mat ? 1 : 0; buoi.set(r.ma, bu);
  }
  const ra = [...hs.values()].map(h => ({ ...h, chuyen_can: h.so_buoi ? Math.round(h.co_mat / h.so_buoi * 100) : 0, phut_tb: h.co_mat ? Math.round(h.phut / h.co_mat * 10) / 10 : 0, ti_le_dung: h.tong ? Math.round(h.dung / h.tong * 100) : null }))
    .sort((a, b) => (a.lop || '').localeCompare(b.lop || '', 'vi', { numeric: true }) || a.stt - b.stt);
  return { ok: true, hs: ra, buoi: [...buoi.values()].sort((a, b) => b.tao_luc.localeCompare(a.tao_luc)), cac_lop: demLop(await dsHocSinh(DB)).filter(x => !x.phu_dao) };
}
async function dsLopHoc(DB, cac) {            // danh sách học sinh (điểm danh) của các lớp thầy chọn
  const cac_ = [...new Set((Array.isArray(cac) ? cac : []).map(x => String(x || '').trim()).filter(Boolean))].slice(0, 12);
  if (!cac_.length) return { ds: [], cac: [] };
  const tat = await dsHocSinh(DB), ds = tat.filter(h => cac_.some(l => h.lop.toUpperCase() === l.toUpperCase()))
    .map(h => ({ tk: h.ten, ho_ten: h.ho_ten || h.ten, lop: h.lop, stt: h.stt | 0 })).slice(0, 400);
  return { ds, cac: cac_ };
}
async function tongHop(DB, d) {
  const lop = String(d.lop || '').trim(), tat = await dsHocSinh(DB);
  if (!lop) return { ok: true, cac_lop: demLop(tat) };
  const pd = LA_PD(lop), hsL = tat.filter(h => thuocLop(h, lop)), tks = new Set(hsL.map(h => h.ten));
  const hs = hsL.map(h => ({ ten: h.ten, ho_ten: h.ho_ten, stt: h.stt, lop_chinh: h.lop }));
  const bai = (pd ? (await DB.prepare(`SELECT ${COT_BAI} FROM bai b WHERE b.nop_luc IS NOT NULL AND b.tk IN (SELECT tk FROM theo_doi) ORDER BY b.nop_luc`).all()).results
    : (await DB.prepare(`SELECT ${COT_BAI} FROM bai b JOIN tk t ON t.ten = b.tk WHERE UPPER(t.lop) = UPPER(?) AND b.nop_luc IS NOT NULL ORDER BY b.nop_luc`).bind(lop).all()).results)
    .filter(x => tks.has(x.tk));
  const coBai = new Set(bai.map(x => x.nhom));
  const de = (await DB.prepare("SELECT slug, ten, lop, so_luot, tao_luc, trang_thai, giao FROM de WHERE nhom = '' OR nhom IS NULL ORDER BY tao_luc").all()).results
    .filter(x => pd ? (String(x.lop || '').trim() && lopKhop(x.lop, lop))       // lớp phụ đạo: chỉ đề ra riêng cho lớp này
      : coBai.has(x.slug) || x.giao === 1 || (String(x.lop || '').trim() && lopKhop(x.lop, lop)));
  let nhan = [];
  try { nhan = (await DB.prepare('SELECT id, tk, noi_dung, tao_luc, xem_luc FROM loi_nhan ORDER BY id DESC LIMIT 2000').all()).results.filter(x => tks.has(x.tk)); } catch (_) {}
  let theo = [];
  try { theo = (await DB.prepare('SELECT tk, ghi_chu, tu_luc FROM theo_doi').all()).results.filter(x => tks.has(x.tk)); } catch (_) {}
  let phieu = [];
  try {
    const r = (await DB.prepare("SELECT ma, ten_de, tao_luc, tk, dung, so_cau, danh_gia FROM thi_dau WHERE kieu = 'phieu' ORDER BY id DESC LIMIT 3000").all()).results.filter(x => tks.has(x.tk));
    const g = new Map(); for (const x of r) { const o = g.get(x.ma) || { ma: x.ma, ten: x.ten_de, ngay: x.tao_luc, so_cau: x.so_cau, ds: [] }; o.ds.push({ tk: x.tk, dung: x.dung, dg: x.danh_gia }); g.set(x.ma, o); }
    phieu = [...g.values()].sort((a, b) => String(a.ngay).localeCompare(String(b.ngay)));
  } catch (_) {}
  return { ok: true, lop, phu_dao: pd, hs, de, bai, nhan, theo_doi: theo, phieu };
}
// học sinh thầy chọn theo dõi (mọi lớp): bài làm, đề giao cho lớp các em, lời nhắn
async function theoDoi(DB) {
  const hs = (await DB.prepare(`SELECT t.ten, t.ho_ten, t.lop, t.stt, d.ghi_chu, d.tu_luc FROM theo_doi d JOIN tk t ON t.ten = d.tk ORDER BY t.lop, t.stt`).all()).results;
  if (!hs.length) return { ok: true, hs: [], de: [], bai: [], nhan: [] };
  const ds = hs.map(h => h.ten), dau = ds.map(() => '?').join(',');
  const bai = (await DB.prepare(`SELECT ${COT_BAI} FROM bai b WHERE b.tk IN (${dau}) AND b.nop_luc IS NOT NULL ORDER BY b.nop_luc`).bind(...ds).all()).results;
  const de = (await DB.prepare("SELECT slug, ten, lop, so_luot, tao_luc, trang_thai, giao FROM de WHERE nhom = '' OR nhom IS NULL ORDER BY tao_luc").all()).results;
  const nhan = (await DB.prepare(`SELECT id, tk, noi_dung, tao_luc, xem_luc FROM loi_nhan WHERE tk IN (${dau}) ORDER BY id DESC LIMIT 300`).bind(...ds).all()).results;
  return { ok: true, hs, de, bai, nhan };
}
// bảng điểm từng lượt làm: một đợt (nhom) hoặc mọi đợt, lọc theo lớp
async function bangDiem(DB, d) {
  const nhom = String(d.nhom || ''), lop = String(d.lop || '').trim(), b = [];
  let sql = `SELECT b.id, b.tk, b.de, b.nhom, b.lan, b.diem, b.bat_dau, b.nop_luc, b.thoi_gian, b.chuyen_tab, b.cam_xuc, b.goi_y,
    t.ho_ten, t.lop, t.stt, g.ten AS ten_de, g.tao_luc AS ngay_de
    FROM bai b LEFT JOIN tk t ON t.ten = b.tk LEFT JOIN de g ON g.slug = b.nhom WHERE (t.vai IS NULL OR t.vai = 'hs')`;
  if (nhom) { sql += ' AND b.nhom = ?'; b.push(nhom); }
  const tat = await dsHocSinh(DB), pdLoc = LA_PD(lop);
  if (lop && !pdLoc) { sql += ' AND UPPER(t.lop) = UPPER(?)'; b.push(lop); }
  sql += ' ORDER BY g.tao_luc DESC, t.lop, t.stt, b.lan LIMIT 6000';
  let ds = (await DB.prepare(sql).bind(...b).all()).results;
  if (pdLoc) { const tks = new Set(tat.filter(h => thuocLop(h, lop)).map(h => h.ten)); ds = ds.filter(x => tks.has(x.tk)); }
  const de = (await DB.prepare("SELECT slug, ten, lop, tao_luc FROM de WHERE nhom = '' OR nhom IS NULL ORDER BY tao_luc DESC").all()).results;
  const cac_lop = demLop(tat);
  let hs = [];
  if (nhom) {          // danh sách lớp của đợt này + số bài ĐÃ GIAO mỗi em đã bỏ (lịch sử chưa làm)
    const g = await DB.prepare('SELECT lop, giao FROM de WHERE slug = ?').bind(nhom).first();
    const lops = lop ? [lop] : String(g?.lop || '').split(',').map(x => x.trim()).filter(Boolean);
    hs = tat.filter(h => lops.length ? lops.some(l => thuocLop(h, l)) : true);
    const giao = (await DB.prepare("SELECT slug, lop FROM de WHERE (nhom = '' OR nhom IS NULL) AND giao = 1").all()).results;
    const lam = new Set((await DB.prepare('SELECT DISTINCT tk, nhom FROM bai WHERE nop_luc IS NOT NULL').all()).results.map(x => x.tk + '|' + x.nhom));
    for (const h of hs) {
      const cua = giao.filter(x => lopKhopDs(x.lop, h.cac));
      h.so_giao = cua.length; h.bo = cua.filter(x => !lam.has(h.ten + '|' + x.slug)).length;
      h.lam_dot = lam.has(h.ten + '|' + nhom);
    }
  }
  return { ok: true, ds, de, cac_lop, hs };
}
// lỗ hổng kiến thức theo DẠNG: tỉ lệ đúng từng dạng của mỗi em (lần làm gần nhất mỗi đề) + phiếu cuối giờ / thi đấu
async function loHong(DB, d) {
  const lop = String(d.lop || '').trim(), tat = await dsHocSinh(DB);
  if (!lop) return { ok: true, cac_lop: demLop(tat) };
  const hs = tat.filter(h => thuocLop(h, lop)), tks = new Set(hs.map(h => h.ten));
  const khoa = new Map((await DB.prepare("SELECT slug, khoa FROM de WHERE khoa IS NOT NULL AND khoa <> ''").all()).results
    .map(x => { try { return [x.slug, JSON.parse(x.khoa)]; } catch (_) { return [x.slug, null]; } }));
  const bai = (await DB.prepare('SELECT tk, de, nop_luc, cham FROM bai WHERE nop_luc IS NOT NULL ORDER BY nop_luc DESC').all()).results.filter(x => tks.has(x.tk));
  const dangs = {}, m = {}, lan = new Set(), nguon = {};
  const cong = (tk, k, tiLe) => {
    if (!k || !k.dang) return;
    dangs[k.dang] ??= { ten: k.ten_dang || '', bai: k.bai || '' };
    const o = (m[tk] ??= {})[k.dang] ??= [0, 0]; o[0] += tiLe; o[1] += 1;
  };
  for (const b of bai) {
    const kh = b.tk + '|' + b.de; if (lan.has(kh)) continue; lan.add(kh);      // chỉ lần làm gần nhất mỗi đề
    const kk = khoa.get(b.de); if (!kk) continue;
    let c; try { c = JSON.parse(b.cham); } catch (_) { c = null; }
    if (!c || !Array.isArray(c.rows)) continue;
    nguon[b.tk] = (nguon[b.tk] || 0) + 1;
    for (const r of c.rows) { const k = kk[r.index]; if (k) cong(b.tk, k, k.type === 'tf' ? (r.correct || 0) / 4 : r.correct ? 1 : 0); }
  }
  try {
    const td = (await DB.prepare("SELECT tk, chi_tiet FROM thi_dau WHERE chi_tiet IS NOT NULL AND tk <> '' ORDER BY id DESC LIMIT 4000").all()).results.filter(x => tks.has(x.tk));
    for (const x of td) { let ct; try { ct = JSON.parse(x.chi_tiet); } catch (_) { ct = null; } if (!Array.isArray(ct)) continue;
      nguon[x.tk] = (nguon[x.tk] || 0) + 1; for (const r of ct) if (r && r.dang) cong(x.tk, { dang: r.dang, ten_dang: r.ten_dang, bai: r.bai }, +r.ti_le || 0); }
  } catch (_) {}
  return { ok: true, lop, phu_dao: LA_PD(lop), hs: hs.map(h => ({ ten: h.ten, ho_ten: h.ho_ten, stt: h.stt, lop: h.lop })), dangs, m, nguon };
}
// thầy đánh dấu bài đã giao (tính vào tổng hợp) / chưa giao (chỉ là tự luyện thêm); null = tự động theo ô Lớp giao
async function datGiao(DB, d) {
  const g = d.giao === null || d.giao === undefined ? null : d.giao ? 1 : 0;
  await DB.prepare('UPDATE de SET giao = ? WHERE slug = ?').bind(g, String(d.slug || '')).run();
  return { ok: true };
}
async function datTheoDoi(DB, d) {
  const tk = String(d.tk || '').toLowerCase(); if (!tk) return { ok: false, loi: 'Thiếu tài khoản.' };
  if (d.bat === false) await DB.prepare('DELETE FROM theo_doi WHERE tk = ?').bind(tk).run();
  else await DB.prepare(`INSERT INTO theo_doi (tk, ghi_chu, tu_luc) VALUES (?,?,?) ON CONFLICT(tk) DO UPDATE SET ghi_chu = COALESCE(excluded.ghi_chu, theo_doi.ghi_chu)`)
    .bind(tk, d.ghi_chu == null ? null : String(d.ghi_chu).slice(0, 300), BAY_GIO()).run();
  return { ok: true };
}
async function guiLoiNhan(DB, d, tu) {
  const ds = (d.ds || []).filter(x => x && x.tk && String(x.noi_dung || '').trim()).slice(0, 80);
  if (!ds.length) return { ok: false, loi: 'Chưa chọn em nào.' };
  await DB.batch(ds.map(x => DB.prepare('INSERT INTO loi_nhan (tk, noi_dung, tu, tao_luc) VALUES (?,?,?,?)')
    .bind(String(x.tk).toLowerCase(), String(x.noi_dung).trim().slice(0, 1200), tu || 'gv', BAY_GIO())));
  return { ok: true, so: ds.length };
}

async function hocSinh(duong, d, env, req, url) {
  const ph = await docPhien(env, req);
  if (duong === 'dang-nhap') {
    const ten = String(d.tk || '').trim().toLowerCase(), mk = String(d.mk || '');
    const t = await env.DB.prepare('SELECT * FROM tk WHERE ten = ?').bind(ten).first();
    if (!t || t.khoa) return json({ ok: false, loi: 'Sai tên đăng nhập hoặc mật khẩu.' });
    if (t.khoa_den > Date.now()) return json({ ok: false, loi: `Nhập sai nhiều lần — thử lại sau ${Math.ceil((t.khoa_den - Date.now()) / 60000)} phút.` });
    if (await bamMk(mk, t.muoi) !== t.bam) {
      const sai = (t.sai || 0) + 1;
      await env.DB.prepare('UPDATE tk SET sai = ?, khoa_den = ? WHERE ten = ?').bind(sai >= 5 ? 0 : sai, sai >= 5 ? Date.now() + 600000 : 0, ten).run();
      return json({ ok: false, loi: sai >= 5 ? 'Sai 5 lần — tài khoản tạm khoá 10 phút.' : 'Sai tên đăng nhập hoặc mật khẩu.' });
    }
    await env.DB.prepare('UPDATE tk SET sai = 0, khoa_den = 0, lan_cuoi = ? WHERE ten = ?').bind(BAY_GIO(), ten).run();
    return json({ ok: true, doi_mk: !!t.doi_mk, vai: t.vai }, 200, { 'set-cookie': await phatPhien(env, t) });
  }
  if (duong === 'dang-xuat') return json({ ok: true }, 200, { 'set-cookie': cookiePhien('', 0) });
  if (!ph) return json({ ok: false, loi: 'Chưa đăng nhập.', can_dang_nhap: true }, 401);
  if (duong === 'doi-mk') {
    const t = await env.DB.prepare('SELECT * FROM tk WHERE ten = ?').bind(ph.tk).first();
    if (!t || await bamMk(String(d.cu || ''), t.muoi) !== t.bam) return json({ ok: false, loi: 'Mật khẩu hiện tại chưa đúng.' });
    const moi = String(d.moi || '');
    if (moi.length < 6) return json({ ok: false, loi: 'Mật khẩu mới cần ít nhất 6 ký tự.' });
    if (moi === String(d.cu)) return json({ ok: false, loi: 'Mật khẩu mới phải khác mật khẩu cũ.' });
    const m = muoiMoi();
    await env.DB.prepare('UPDATE tk SET muoi = ?, bam = ?, doi_mk = 0 WHERE ten = ?').bind(m, await bamMk(moi, m), ph.tk).run();
    return json({ ok: true }, 200, { 'set-cookie': await phatPhien(env, { ...t, doi_mk: 0 }) });
  }
  if (duong.startsWith('gv/')) {
    if (!ph || ph.vai !== 'gv') return json({ ok: false, loi: 'Chỉ dành cho giáo viên.' }, 403);
    if (duong === 'gv/tong-hop') return json(await tongHop(env.DB, d));
    if (duong === 'gv/loi-nhan') return json(await guiLoiNhan(env.DB, d, ph.tk));
    if (duong === 'gv/theo-doi') return json(await theoDoi(env.DB));
    if (duong === 'gv/de-giao') return json(await datGiao(env.DB, d));
    if (duong === 'gv/bang-diem') return json(await bangDiem(env.DB, d));
    if (duong === 'gv/lop-bao-cao') return json(await lopBaoCao(env.DB, d));
    if (duong === 'gv/lo-hong') return json(await loHong(env.DB, d));
    if (duong === 'gv/theo-doi-dat') return json(await datTheoDoi(env.DB, d));
    return json({ ok: false, loi: 'Không có chức năng này.' }, 404);
  }
  if (duong === 'loi-nhan/da-xem') {
    await env.DB.prepare('UPDATE loi_nhan SET xem_luc = ? WHERE id = ? AND tk = ? AND xem_luc IS NULL').bind(BAY_GIO(), d.id | 0, ph.tk).run();
    return json({ ok: true });
  }
  if (duong === 'toi') {
    const ra = { ok: true, tk: ph.tk, ho_ten: ph.ho_ten, lop: ph.lop, stt: ph.stt, vai: ph.vai, doi_mk: !!ph.doi_mk };
    if (ph.vai === 'gv') {
      const { results } = await env.DB.prepare("SELECT d.slug, d.ten, d.lop, d.so_luot, d.trang_thai, d.tao_luc, (SELECT COUNT(DISTINCT b.tk) FROM bai b WHERE b.nhom = d.slug AND b.nop_luc IS NOT NULL) AS so_hs, (SELECT AVG(b.diem) FROM bai b WHERE b.nhom = d.slug AND b.nop_luc IS NOT NULL) AS tb FROM de d WHERE d.nhom IS NULL OR d.nhom = '' ORDER BY d.tao_luc DESC").all();
      ra.de = results;
    }
    if (ph.vai !== 'gv') {
      const { results } = await env.DB.prepare("SELECT slug, ten, lop, so_luot, nhom, trang_thai FROM de WHERE (nhom IS NULL OR nhom = '') AND trang_thai != 'da_dong' ORDER BY tao_luc DESC").all();
      ra.de = [];
      const lops = await cacLop(env, ph); ra.lop_phu = lops.slice(2);
      for (const x of results.filter(x => lopKhopDs(x.lop, lops))) {
        const l = await luot(env, ph.tk, x);
        const tot = await env.DB.prepare('SELECT MAX(diem) AS d FROM bai WHERE tk = ? AND nhom = ? AND nop_luc IS NOT NULL').bind(ph.tk, l.nhom).first();
        ra.de.push({ slug: x.slug, ten: x.ten, da_lam: l.dem, con_lai: l.con_lai, cao_nhat: tot?.d ?? null, cong_bo: x.trang_thai === 'da_cong_bo' });
      }
      try {
        ra.loi_nhan = (await env.DB.prepare('SELECT id, noi_dung, tao_luc FROM loi_nhan WHERE tk = ? AND xem_luc IS NULL ORDER BY id DESC LIMIT 5').bind(ph.tk).all()).results;
      } catch (_) { ra.loi_nhan = []; }
    }
    return json(ra);
  }
  const slug = String(d.de || url.searchParams.get('de') || '');
  const de = await env.DB.prepare('SELECT * FROM de WHERE slug = ?').bind(slug).first();
  if (!de) return json({ ok: false, loi: 'Không có đề này.' }, 404);
  if (ph.vai !== 'gv' && !lopKhopDs(de.lop, await cacLop(env, ph))) return json({ ok: false, loi: 'Đề không giao cho lớp em.' }, 403);
  if (duong === 'ket-qua') {
    const { results } = await env.DB.prepare('SELECT lan, tra_loi, cham FROM bai WHERE tk = ? AND de = ? AND nop_luc IS NOT NULL ORDER BY lan').bind(ph.tk, slug).all();
    return json({ ok: true, ds: results.map(x => ({ lan: x.lan, tra_loi: JSON.parse(x.tra_loi || '{}'), cham: JSON.parse(x.cham || 'null') })) });
  }
  if (duong === 'bat-dau') {
    if (ph.doi_mk) return json({ ok: false, loi: 'Em cần đổi mật khẩu trước (mở lại trang đăng nhập).' });
    if (de.trang_thai === 'da_dong') return json({ ok: false, loi: 'Bài thi đã đóng.' });
    if (ph.vai === 'gv') return json({ ok: true, thong_bao: 'Tài khoản giáo viên: làm thử, không giới hạn lượt, không lưu điểm.' });
    const l = await luot(env, ph.tk, de);
    const dang = await env.DB.prepare('SELECT id, lan FROM bai WHERE tk = ? AND nhom = ? AND nop_luc IS NULL').bind(ph.tk, l.nhom).first();
    if (dang) return json({ ok: true, tiep: true, lan: dang.lan, con_lai: l.con_lai, thong_bao: `Tiếp tục lần làm ${dang.lan}.` });
    if (l.gioi && l.dem >= l.gioi) return json({ ok: false, het: true, loi: `Em đã dùng hết ${l.gioi} lượt làm đề này. Cần làm thêm thì báo thầy.` });
    await env.DB.prepare('INSERT INTO bai (tk, de, nhom, lan, bat_dau) VALUES (?, ?, ?, ?, ?)').bind(ph.tk, slug, l.nhom, l.dem + 1, BAY_GIO()).run();
    return json({ ok: true, lan: l.dem + 1, con_lai: l.gioi ? l.gioi - l.dem - 1 : null,
      thong_bao: l.gioi ? `Lần làm ${l.dem + 1}/${l.gioi}.` : `Lần làm ${l.dem + 1}.` });
  }
  if (duong === 'goi-y') {            // học sinh mở "Gợi ý AI" — đếm để thầy biết
    if (ph.vai === 'gv') return json({ ok: true });
    await env.DB.prepare('UPDATE bai SET goi_y = COALESCE(goi_y, 0) + 1 WHERE id = (SELECT id FROM bai WHERE tk = ? AND de = ? AND nop_luc IS NULL ORDER BY id DESC LIMIT 1)').bind(ph.tk, slug).run();
    return json({ ok: true });
  }
  if (duong === 'cam-xuc') {
    if (ph.vai === 'gv') return json({ ok: true });
    const cx = String(d.cam_xuc || '').slice(0, 20);
    await env.DB.prepare('UPDATE bai SET cam_xuc = ? WHERE id = (SELECT id FROM bai WHERE tk = ? AND de = ? AND nop_luc IS NULL ORDER BY id DESC LIMIT 1)').bind(cx, ph.tk, slug).run();
    return json({ ok: true });
  }
  if (duong === 'nop') {
    const khoa = JSON.parse(de.khoa || '[]');
    if (!khoa.length) return json({ ok: false, loi: 'Đề chưa có đáp án trên máy chủ — báo thầy.' });
    const tl = d.answers || {}, kq = cham(khoa, tl), s = JSON.stringify(tl);
    if (ph.vai === 'gv') return json({ ok: true, cham: kq });
    const l = await luot(env, ph.tk, de);
    const dang = await env.DB.prepare('SELECT id FROM bai WHERE tk = ? AND nhom = ? AND nop_luc IS NULL ORDER BY id DESC').bind(ph.tk, l.nhom).first();
    if (dang) {
      await env.DB.prepare('UPDATE bai SET de = ?, nop_luc = ?, tra_loi = ?, diem = ?, cham = ?, chuyen_tab = ?, thoi_gian = ? WHERE id = ?')
        .bind(slug, BAY_GIO(), s, kq.score, JSON.stringify(kq), d.chuyen_tab | 0, d.thoi_gian | 0, dang.id).run();
      return json({ ok: true, cham: kq });
    }
    const cu = await env.DB.prepare('SELECT cham FROM bai WHERE tk = ? AND de = ? AND tra_loi = ?').bind(ph.tk, slug, s).first();
    if (cu) return json({ ok: true, cham: JSON.parse(cu.cham) });
    if (l.gioi && l.dem >= l.gioi) return json({ ok: false, loi: 'Bài này vượt số lượt cho phép nên không được tính.' });
    await env.DB.prepare('INSERT INTO bai (tk, de, nhom, lan, bat_dau, nop_luc, tra_loi, diem, cham, chuyen_tab, thoi_gian) VALUES (?,?,?,?,?,?,?,?,?,?,?)')
      .bind(ph.tk, slug, l.nhom, l.dem + 1, BAY_GIO(), BAY_GIO(), s, kq.score, JSON.stringify(kq), d.chuyen_tab | 0, d.thoi_gian | 0).run();
    return json({ ok: true, cham: kq });
  }
  return json({ ok: false, loi: 'Không có chức năng này.' }, 404);
}

async function quanTri(duong, d, env) {
  const DB = env.DB;
  if (duong === 'tk/nhap') {
    const lenh = [];
    for (const x of d.ds || []) {
      const ten = String(x.ten).trim().toLowerCase(); if (!ten) continue;
      const cu = await DB.prepare('SELECT ten FROM tk WHERE ten = ?').bind(ten).first();
      if (x.mk) {
        const m = muoiMoi(), b = await bamMk(x.mk, m);
        lenh.push(cu ? DB.prepare('UPDATE tk SET ho_ten=?, lop=?, stt=?, vai=?, muoi=?, bam=?, doi_mk=?, sai=0, khoa_den=0 WHERE ten=?').bind(x.ho_ten || '', x.lop || '', x.stt | 0, x.vai || 'hs', m, b, x.vai === 'gv' ? 0 : 1, ten)
          : DB.prepare('INSERT INTO tk (ten, ho_ten, lop, stt, vai, muoi, bam, doi_mk, tao_luc) VALUES (?,?,?,?,?,?,?,?,?)').bind(ten, x.ho_ten || '', x.lop || '', x.stt | 0, x.vai || 'hs', m, b, x.vai === 'gv' ? 0 : 1, BAY_GIO()));
      } else if (cu) lenh.push(DB.prepare('UPDATE tk SET ho_ten=?, lop=?, stt=?, vai=? WHERE ten=?').bind(x.ho_ten || '', x.lop || '', x.stt | 0, x.vai || 'hs', ten));
    }
    if (lenh.length) await DB.batch(lenh);
    return json({ ok: true, so: lenh.length });
  }
  if (duong === 'tk/ds') {
    const { results } = await DB.prepare('SELECT ten, ho_ten, lop, stt, vai, doi_mk, khoa, lan_cuoi FROM tk ORDER BY vai DESC, lop, stt, ten').all();
    return json({ ok: true, ds: results });
  }
  if (duong === 'tk/khoa') { await DB.prepare('UPDATE tk SET khoa = ? WHERE ten = ?').bind(d.khoa ? 1 : 0, d.ten).run(); return json({ ok: true }); }
  if (duong === 'tk/xoa') { await DB.prepare('DELETE FROM tk WHERE ten = ?').bind(d.ten).run(); return json({ ok: true }); }
  if (duong === 'de/luu') {
    await DB.prepare(`INSERT INTO de (slug, ten, lop, so_luot, nhom, con, khoa, trang_thai, tao_luc) VALUES (?,?,?,?,?,?,?,?,?)
      ON CONFLICT(slug) DO UPDATE SET ten=excluded.ten, lop=excluded.lop, so_luot=excluded.so_luot, nhom=excluded.nhom, con=excluded.con,
      khoa=CASE WHEN excluded.khoa IS NULL OR excluded.khoa='' THEN de.khoa ELSE excluded.khoa END, trang_thai=excluded.trang_thai`)
      .bind(d.slug, d.ten || '', d.lop || '', d.so_luot ?? 2, d.nhom || '', d.con ? JSON.stringify(d.con) : '', d.khoa ? JSON.stringify(d.khoa) : '', d.trang_thai || 'dang_mo', d.tao_luc || BAY_GIO()).run();
    return json({ ok: true });
  }
  if (duong === 'de/xoa') { await DB.prepare('DELETE FROM de WHERE slug = ?').bind(d.slug).run(); return json({ ok: true }); }
  if (duong === 'diem') {
    const nhom = String(d.nhom || d.de || '');
    const { results } = await DB.prepare(`SELECT b.id, b.tk, b.de, b.lan, b.bat_dau, b.nop_luc, b.diem, b.chuyen_tab, b.thoi_gian, b.cam_xuc, b.goi_y, t.ho_ten, t.lop, t.stt
      FROM bai b LEFT JOIN tk t ON t.ten = b.tk WHERE b.nhom = ? ORDER BY t.lop, t.stt, b.lan`).bind(nhom).all();
    const them = (await DB.prepare('SELECT tk, so FROM luot_them WHERE nhom = ?').bind(nhom).all()).results;
    return json({ ok: true, ds: results, them });
  }
  if (duong === 'tong-hop') return json(await tongHop(DB, d));
  if (duong === 'loi-nhan') return json(await guiLoiNhan(DB, d, 'gv'));
  if (duong === 'theo-doi') return json(await theoDoi(DB));
  if (duong === 'de-giao') return json(await datGiao(DB, d));
  if (duong === 'bang-diem') return json(await bangDiem(DB, d));
  if (duong === 'lo-hong') return json(await loHong(DB, d));
  if (duong === 'de-giao-ds') return json({ ok: true, ds: (await DB.prepare("SELECT slug, giao FROM de WHERE nhom = '' OR nhom IS NULL").all()).results });
  if (duong === 'theo-doi-dat') return json(await datTheoDoi(DB, d));
  if (duong === 'luot/them') {
    await DB.prepare(`INSERT INTO luot_them (tk, nhom, so) VALUES (?,?,?) ON CONFLICT(tk, nhom) DO UPDATE SET so = so + excluded.so`).bind(d.tk, d.nhom, d.so || 1).run();
    return json({ ok: true });
  }
  if (duong === 'bai/xoa') { await DB.prepare('DELETE FROM bai WHERE id = ?').bind(d.id).run(); return json({ ok: true }); }
  if (duong === 'ping') return json({ ok: true, db: !!DB });
  return json({ ok: false, loi: 'Không có chức năng quản trị này.' }, 404);
}

// ---- phòng thi đấu trực tiếp (Durable Object PHONG ở worker <dự án>-phong)
async function phongThiDau(duong, d, env, req) {
  if (!env.PHONG) return json({ ok: false, loi: 'Máy chủ chưa có phòng thi đấu — thầy mở ứng dụng, bấm “Đăng lại tất cả”.' }, 503);
  const ph = await docPhien(env, req), stub = ma => env.PHONG.get(env.PHONG.idFromName('p' + ma));
  if (duong === 'tao') {
    if (!ph || ph.vai !== 'gv') return json({ ok: false, loi: 'Chỉ giáo viên mở phòng.' }, 403);
    if (d.kieu === 'lop') {                    // lớp học trực tiếp: gắn với một bài giảng đã đăng, không cần đề/đáp án trong D1
      const slug = String(d.slug || '').replace(/[^a-z0-9-]/gi, '').slice(0, 80);
      if (!slug) return json({ ok: false, loi: 'Thiếu mã bài giảng.' });
      let ma;
      for (let lan = 0; lan < 8; lan++) {
        ma = String(100000 + Math.floor(Math.random() * 900000));
        const t = await (await stub(ma).fetch('https://phong/thong-tin')).json();
        if (!t.ok) break;
      }
      const r = await dsLopHoc(env.DB, d.cac_lop);
      await stub(ma).fetch('https://phong/tao', { method: 'POST', body: JSON.stringify({ kieu: 'lop', ma, slug, ten: String(d.ten || slug).slice(0, 160), so_slide: d.so_slide | 0, gv: ph.tk, ds: r.ds, cac_lop: r.cac, khoa_lop: d.khoa_lop !== false }) });
      try { await env.DB.prepare('INSERT OR REPLACE INTO lop_dang_day (ma, slug, ten, cac_lop, tao_luc, ket_luc) VALUES (?,?,?,?,?,NULL)').bind(ma, slug, String(d.ten || slug).slice(0, 160), r.cac.join(','), new Date().toISOString()).run(); } catch (_) {}
      return json({ ok: true, ma, slug, si_so: r.ds.length });
    }
    let de = await env.DB.prepare('SELECT slug, ten, con, khoa FROM de WHERE slug = ?').bind(String(d.slug || '')).first();
    if (!de) return json({ ok: false, loi: 'Không thấy đề này trên máy chủ.' });
    if (!de.khoa && de.con) {                  // link chung nhiều mã đề → dùng mã đầu
      let con; try { con = JSON.parse(de.con)[0]; } catch (_) { con = String(de.con).split(',').map(x => x.trim()).filter(Boolean)[0]; }
      const c = con && await env.DB.prepare('SELECT slug, ten, khoa FROM de WHERE slug = ?').bind(con).first();
      if (c) de = { ...c, ten: de.ten };
    }
    let khoa; try { khoa = JSON.parse(de.khoa); } catch (_) { khoa = null; }
    if (!Array.isArray(khoa) || !khoa.length) return json({ ok: false, loi: 'Đề này chưa có đáp án trên máy chủ — bấm Đăng lại tất cả.' });
    let ma;
    for (let lan = 0; lan < 8; lan++) {
      ma = String(100000 + Math.floor(Math.random() * 900000));
      const t = await (await stub(ma).fetch('https://phong/thong-tin')).json();
      if (!t.ok) break;
    }
    const gl = d.giay_loai && typeof d.giay_loai === 'object' ? { mcq: Math.max(5, Math.min(600, d.giay_loai.mcq | 0 || d.giay | 0 || 30)), tf: Math.max(5, Math.min(600, d.giay_loai.tf | 0 || d.giay | 0 || 60)), short: Math.max(5, Math.min(600, d.giay_loai.short | 0 || d.giay | 0 || 60)) } : null;
    await stub(ma).fetch('https://phong/tao', { method: 'POST', body: JSON.stringify({ ma, slug: de.slug, ten: de.ten, khoa, gv: ph.tk,
      vao: d.vao === 'biet_danh' ? 'biet_danh' : 'tk', nhip: d.nhip === 'tu_do' ? 'tu_do' : 'gv', doi: d.doi | 0, giay: d.giay | 0 || 30, giay_loai: gl, kieu: d.kieu === 'phieu' ? 'phieu' : 'thi_dau' }) });
    return json({ ok: true, ma, slug: de.slug });
  }
  if (duong === 'lop-ds') {                    // thầy: danh sách lớp để chọn điểm danh
    if (!ph || ph.vai !== 'gv') return json({ ok: false, loi: 'Chỉ giáo viên.' }, 403);
    return json({ ok: true, cac_lop: demLop(await dsHocSinh(env.DB)).filter(x => !x.phu_dao) });
  }
  if (duong === 'lop-dat') {                   // thầy đổi lớp điểm danh giữa buổi
    if (!ph || ph.vai !== 'gv') return json({ ok: false, loi: 'Chỉ giáo viên.' }, 403);
    const ma = String(d.ma || ''); if (!/^\d{6}$/.test(ma)) return json({ ok: false, loi: 'Sai mã lớp.' });
    const r = await dsLopHoc(env.DB, d.cac_lop);
    await stub(ma).fetch('https://phong/dat-ds', { method: 'POST', body: JSON.stringify({ ds: r.ds, cac_lop: r.cac, khoa_lop: d.khoa_lop !== false }) });
    try { await env.DB.prepare('UPDATE lop_dang_day SET cac_lop = ? WHERE ma = ?').bind(r.cac.join(','), ma).run(); } catch (_) {}
    return json({ ok: true, si_so: r.ds.length });
  }
  if (duong === 'dang-day') {                  // học sinh mở bài giảng: tìm buổi học trực tiếp đang diễn ra của đúng lớp mình
    if (!ph) return json({ ok: true, ma: null });
    const rows = (await env.DB.prepare('SELECT ma, slug, ten, cac_lop FROM lop_dang_day WHERE ket_luc IS NULL AND tao_luc > ? ORDER BY tao_luc DESC LIMIT 20').bind(new Date(Date.now() - 8 * 36e5).toISOString()).all()).results;
    const tkr = ph.vai === 'gv' ? null : await env.DB.prepare('SELECT lop FROM tk WHERE ten = ?').bind(ph.tk).first(), lop = String((tkr && tkr.lop) || '').toUpperCase();
    for (const r of rows) {
      if (d.slug && r.slug !== d.slug) continue;
      if (ph.vai !== 'gv' && !String(r.cac_lop || '').toUpperCase().split(',').includes(lop)) continue;
      const t = await (await env.PHONG.get(env.PHONG.idFromName('p' + r.ma)).fetch('https://phong/thong-tin')).json();
      if (!t.ok || t.giai_doan === 'ket_thuc') { try { await env.DB.prepare('UPDATE lop_dang_day SET ket_luc = ? WHERE ma = ?').bind(new Date().toISOString(), r.ma).run(); } catch (_) {} continue; }
      return json({ ok: true, ma: r.ma, slug: r.slug, ten: r.ten });
    }
    return json({ ok: true, ma: null });
  }
  const m = duong.match(/^(\d{6})\/(thong-tin|ws|luu|ket-qua)$/);
  if (!m) return json({ ok: false, loi: 'Không có chức năng này.' }, 404);
  const [, ma, viec] = m;
  if (viec === 'thong-tin') {
    const t = await (await stub(ma).fetch('https://phong/thong-tin')).json();
    return json({ ...t, da_dang_nhap: !!ph, vai: ph ? ph.vai : null, tk: ph ? ph.tk : null });
  }
  if (viec === 'ws') {
    const h = new Headers(req.headers), vai = new URL(req.url).searchParams.get('vai');
    ['X-Vai', 'X-Tk', 'X-Ho-Ten', 'X-Lop', 'X-Stt', 'X-Khach'].forEach(k => h.delete(k));
    if (vai === 'gv') {
      if (!ph || ph.vai !== 'gv') return new Response('Chỉ giáo viên', { status: 403 });
      h.set('X-Vai', 'gv');
    } else if (ph && ph.vai === 'hs') {
      const t = await env.DB.prepare('SELECT ho_ten, lop, stt FROM tk WHERE ten = ?').bind(ph.tk).first();
      h.set('X-Tk', ph.tk); h.set('X-Ho-Ten', encodeURIComponent((t && t.ho_ten) || ph.tk)); h.set('X-Lop', (t && t.lop) || ''); h.set('X-Stt', String((t && t.stt) || ''));
    }
    else { const k = new URL(req.url).searchParams.get('k') || ''; if (/^[a-z0-9]{8,24}$/.test(k)) h.set('X-Khach', k); }
    return stub(ma).fetch(new Request('https://phong/ws', { headers: h }));
  }
  if (!ph || ph.vai !== 'gv') return json({ ok: false, loi: 'Chỉ giáo viên.' }, 403);
  const kq = await (await stub(ma).fetch('https://phong/ket-qua')).json();
  if (!kq.ok) return json({ ok: false, loi: 'Phòng không còn.' });
  if (viec === 'ket-qua') return json(kq);
  if (kq.kieu === 'lop') {                      // lớp học trực tiếp: lưu từng học sinh (kể cả em vắng) để báo cáo nhiều buổi
    const iso = new Date(kq.tao_luc).toISOString(), tl = Math.round(((kq.ket_luc || kq.bay_gio) - kq.tao_luc) / 6000) / 10, co = new Set(kq.nguoi.map(p => p.tk));
    await env.DB.prepare('DELETE FROM lop_buoi WHERE ma = ?').bind(ma).run();
    const cs = (a) => env.DB.prepare('INSERT INTO lop_buoi (ma, slug, ten_bai, lop_chon, tk, ho_ten, lop, stt, co_mat, phut, roi_so, roi_phut, dung, tong, da_lam, diem_xh, hoi, thoi_luong, tao_luc) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)').bind(...a);
    const hang = kq.nguoi.filter(p => p.tk).map(p => cs([ma, kq.slug, kq.ten, (kq.cac_lop || []).join(','), p.tk, p.ho_ten || p.ten, p.lop || '', p.stt | 0, 1, p.phut || 0, p.roi_so || 0, p.roi_phut || 0, p.dung | 0, kq.so_cau | 0, p.da_lam | 0, p.diem | 0, p.hoi | 0, tl, iso]))
      .concat((kq.ds || []).filter(h => !co.has(h.tk)).map(h => cs([ma, kq.slug, kq.ten, (kq.cac_lop || []).join(','), h.tk, h.ho_ten, h.lop, h.stt | 0, 0, 0, 0, 0, 0, kq.so_cau | 0, 0, 0, 0, tl, iso])));
    for (let i = 0; i < hang.length; i += 50) await env.DB.batch(hang.slice(i, i + 50));
    if (kq.giai_doan === 'ket_thuc') { try { await env.DB.prepare('UPDATE lop_dang_day SET ket_luc = ? WHERE ma = ?').bind(new Date().toISOString(), ma).run(); } catch (_) {} }
    return json({ ok: true, so: hang.length });
  }
  // luu: ghi kết quả vào D1 (bảng thi_dau) — ghi đè lần lưu trước của cùng phòng
  const now = BAY_GIO();
  await env.DB.prepare('DELETE FROM thi_dau WHERE ma = ? AND tao_luc > ?').bind(ma, new Date(Date.now() - 864e5).toISOString()).run();
  if (kq.nguoi.length) await env.DB.batch(kq.nguoi.map(p => env.DB.prepare(`INSERT INTO thi_dau (ma, slug, ten_de, tk, ten, lop, doi, diem, dung, so_cau, diem10, hang, tao_luc, kieu, danh_gia, chi_tiet)
    VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)`).bind(ma, kq.slug, kq.ten, p.tk || '', p.ten, p.lop || '', p.doi ?? null, p.diem, p.dung, kq.so_cau, p.diem10, p.hang, now,
      kq.kieu || 'thi_dau', p.danh_gia ?? null, JSON.stringify(p.chi_tiet || []))));
  return json({ ok: true, so: kq.nguoi.length });
}

export async function onRequest({ request: req, env, params }) {
  const url = new URL(req.url);
  const duong = [].concat(params.duong || []).join('/');
  let d = {};
  if (req.method === 'POST') { try { d = await req.json(); } catch (e) { d = {}; } }
  if (!env.DB) return json({ ok: false, loi: 'Máy chủ chưa gắn cơ sở dữ liệu (D1).' }, 500);
  try {
    if (duong.startsWith('admin/')) {
      if (!env.ADMIN_TOKEN || req.headers.get('x-admin') !== env.ADMIN_TOKEN) return json({ ok: false, loi: 'Sai mã quản trị.' }, 403);
      return await quanTri(duong.slice(6), d, env);
    }
    if (duong.startsWith('phong/')) return await phongThiDau(duong.slice(6), d, env, req);
    if (['nop', 'bat-dau', 'cam-xuc', 'goi-y', 'doi-mk', 'dang-nhap', 'dang-xuat', 'loi-nhan/da-xem', 'gv/loi-nhan', 'gv/theo-doi-dat', 'gv/de-giao'].includes(duong) && req.method !== 'POST') return json({ ok: false, loi: 'Dùng POST.' }, 405);
    return await hocSinh(duong, d, env, req, url);
  } catch (e) { return json({ ok: false, loi: String(e && e.message || e) }, 500); }
}
