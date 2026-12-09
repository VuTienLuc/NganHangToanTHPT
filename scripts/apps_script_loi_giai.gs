/**
 * Nhận file PDF lời giải từ app Ra đề → lưu vào thư mục Drive → trả về link xem (chỉ XEM, ai có link).
 * Cách dùng: script.google.com → Dự án mới → dán toàn bộ file này → đổi MAT_KHAU →
 * Triển khai → Triển khai mới → loại "Ứng dụng web" → Thực thi với tư cách: Tôi; Người có quyền truy cập: Bất kỳ ai
 * → chép URL (đuôi /exec) dán vào ô "Apps Script" trong menu Luyện tập tự luận.
 */
const THU_MUC = '1Td7QOFedJ40ApUwkI0bZfFa97k_vaQbz';   // thư mục Drive chứa lời giải
const MAT_KHAU = 'doi-mat-khau-nay';                  // đặt mật khẩu riêng, nhập cùng mật khẩu ở app

function doPost(e) {
  try {
    const d = JSON.parse(e.postData.contents);
    if (d.mat_khau !== MAT_KHAU) return ra({ ok: false, loi: 'Sai mật khẩu' });
    const blob = Utilities.newBlob(Utilities.base64Decode(d.base64), 'application/pdf', d.ten || 'loi-giai.pdf');
    const f = DriveApp.getFolderById(THU_MUC).createFile(blob);
    f.setSharing(DriveApp.Access.ANYONE_WITH_LINK, DriveApp.Permission.VIEW);   // học sinh chỉ xem được
    return ra({ ok: true, url: f.getUrl(), id: f.getId() });
  } catch (err) {
    return ra({ ok: false, loi: String(err) });
  }
}
function ra(o) { return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON); }
