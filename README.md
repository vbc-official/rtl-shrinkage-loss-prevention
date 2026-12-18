# Kiểm soát thất thoát, hao hụt hàng hóa tại kho và điểm bán

> **Nhóm chuyên môn:** Bán lẻ, POS, Kho vận & Chuỗi cung ứng | **Kho độc lập:** `vbc-official/rtl-shrinkage-loss-prevention` | **Giấy phép:** MIT

Xây dựng hệ thống phòng chống thất thoát (Loss Prevention) toàn diện tại kho hàng và cửa hàng bán lẻ nhằm kiểm soát tỷ lệ hao hụt (Shrinkage) từ gian lận nội bộ, trộm cắp bên ngoài, sai sót hành chính và hư hỏng.

---

## 1. Chức năng cốt lõi của Skill

Skill này giúp AI Agent và người dùng thực hiện trọn vẹn nghiệp vụ **Kiểm soát thất thoát, hao hụt hàng hóa tại kho và điểm bán** theo quy trình chuẩn hóa:
1. **Kiểm tra & thu thập đủ đầu vào bắt buộc:** Tự động rà soát 4 trường dữ liệu đầu vào trước khi xử lý.
2. **Thực thi theo quy trình 5 bước chuẩn:** Dẫn dắt từng bước từ phân tích điều kiện, áp dụng căn cứ pháp lý đến hoàn thiện hồ sơ/kết quả đầu ra.
3. **Kiểm soát rủi ro & nghiệm thu:** Áp dụng các quy tắc kiểm soát bắt buộc, cảnh báo lỗi thường gặp và xuất checklist nghiệm thu 4 điểm.

## 2. Khi nào kích hoạt & Câu lệnh gọi mẫu

- Kết quả kiểm kê định kỳ cho thấy tỷ lệ thất thoát hàng hóa vượt mức cho phép (ví dụ > 0.5% - 1% doanh thu) gây sụt giảm lợi nhuận nghiêm trọng.
- Cửa hàng bán lẻ có nhiều mặt hàng nhỏ gọn, giá trị cao (mỹ phẩm, phụ kiện điện tử, thực phẩm chức năng) dễ bị mất cắp.
- Cần rà soát các lỗ hổng trong quy trình nhập xuất, thu ngân và kiểm soát an ninh để ngăn chặn gian lận nội bộ.

**Ví dụ câu lệnh gọi AI Agent (Prompt mẫu):**
- *"Áp dụng skill `rtl-shrinkage-loss-prevention` để thực hiện: Kiểm soát thất thoát, hao hụt hàng hóa tại kho và điểm bán."*
- *"Kiểm tra dữ liệu đầu vào và lập checklist nghiệm thu cho nghiệp vụ Kiểm soát thất thoát, hao hụt hàng hóa tại kho và điểm bán."*
- *"Hướng dẫn chi tiết từng bước và cảnh báo lỗi thường gặp khi làm Kiểm soát thất thoát, hao hụt hàng hóa tại kho và điểm bán."*

## 3. Căn cứ pháp lý & Chuẩn nghiệp vụ

- Bộ luật Lao động 2019 (Điều 129 về Bồi thường thiệt hại của người lao động khi làm mất, hư hỏng tài sản công ty và nội quy lao động).
- Thông tư 200/2014/TT-BTC (Tài khoản 1381 - Tài sản thiếu chờ xử lý) và quy định hạch toán hao hụt trong định mức / ngoài định mức.
- Mô hình 4 nguồn gây thất thoát (4 Buckets of Retail Shrinkage): Trộm cắp bên ngoài (Shoplifting), Gian lận nội bộ (Employee Theft), Sai sót hành chính (Admin Error) và Gian lận nhà cung cấp (Vendor Fraud).

## 4. Dữ liệu đầu vào cần chuẩn bị

| Trường dữ liệu | Mô tả & Yêu cầu cụ thể |
| :--- | :--- |
| **Báo cáo chênh lệch kiểm kê** | Dữ liệu kiểm kê 3-6 tháng gần nhất phân tích theo từng cửa hàng/kho và từng nhóm SKU bị mất nhiều nhất. |
| **Dữ liệu ngoại lệ POS (POS Exceptions)** | Danh sách các giao dịch hủy hóa đơn (Void), giảm giá bằng tay, hoàn tiền (Refund), mở két tiền không có giao dịch (No Sale). |
| **Hệ thống an ninh hiện có** | Bản đồ góc quay Camera CCTV, cổng từ an ninh (EAS), tem từ cứng/mềm và quy trình bảo vệ. |
| **Định mức hao hụt ngành** | Ngưỡng tỷ lệ thất thoát cho phép của doanh nghiệp (ví dụ 0.3% cho điện máy/thời trang, 0.8%-1.5% cho thực phẩm tươi sống). |

**Mẫu JSON đầu vào (`input.json`):**
```json
{
  "Báo cáo chênh lệch kiểm kê": "<Dữ liệu kiểm kê 3-6 tháng gần nhất phân tích the>",
  "Dữ liệu ngoại lệ POS (POS Exceptions)": "<Danh sách các giao dịch hủy hóa đơn (Void), giảm>",
  "Hệ thống an ninh hiện có": "<Bản đồ góc quay Camera CCTV, cổng từ an ninh (EA>",
  "Định mức hao hụt ngành": "<Ngưỡng tỷ lệ thất thoát cho phép của doanh nghiệ>"
}
```

## 5. Quy trình thực hiện chi tiết từng bước

### Bước 1: Đo lường tỷ lệ thất thoát và khoanh vùng điểm nóng
  - Tính toán tỷ lệ Shrinkage (%) cho từng kho và từng cửa hàng để xếp hạng các điểm có rủi ro cao nhất.
  - Lập danh sách Top 20 SKU thường xuyên bị thiếu hụt (High-shrink SKUs) để áp dụng biện pháp bảo vệ đặc biệt.

### Bước 2: Kiểm soát sai sót hành chính và gian lận nhà cung cấp
  - Kiểm tra quy trình nhập hàng tại cửa hàng/kho: bắt buộc đếm 100% hàng nhập, không ký nhận khống theo phiếu giao hàng của tài xế NCC.
  - Rà soát các mã hay bị quét nhầm biến thể (ví dụ quét 1 sản phẩm giá rẻ 2 lần thay vì quét 2 sản phẩm khác màu/khác giá) và lỗi quy đổi đơn vị tính.

### Bước 3: Kiểm toán các giao dịch ngoại lệ tại quầy POS (POS Exception Audit)
  - Thiết lập phân quyền trên POS: Thu ngân không được tự ý xóa dòng hàng, hủy bill, giảm giá tay hoặc hoàn tiền mà phải có mã PIN/thẻ của Cửa hàng trưởng.
  - Kiểm tra chéo camera tại quầy thu ngân đối với các giao dịch hủy bill, trả hàng hoặc mở ngăn kéo tiền bất thường.

### Bước 4: Gia cố an ninh vật lý tại điểm bán và kho hàng
  - Gắn tem từ (EAS) hoặc đặt trong tủ kính có khóa đối với các SKU giá trị cao, kích thước nhỏ; xóa góc chết camera ở khu vực thay đồ, góc khuất kệ hàng và cửa sau.
  - Áp dụng quy định kiểm tra túi xách/tư trang nhân viên khi ra về và khóa cửa xuất rác/nhận hàng khi không có giám sát.

### Bước 5: Xây dựng cơ chế thưởng phạt và văn hóa minh bạch
  - Ban hành Nội quy lao động quy định rõ trách nhiệm vật chất và định mức hao hụt được phép; gắn KPI giữ tỷ lệ thất thoát dưới ngưỡng vào thưởng hiệu suất của Cửa hàng trưởng/Thủ kho.
  - Thực hiện kiểm kê đột xuất (Spot Check) các nhóm hàng nhạy cảm hàng tuần để tạo tính răn đe.

## 6. Công thức, Định mức & Quy tắc kiểm soát

- Tỷ lệ thất thoát (Shrinkage Rate %) = ((Giá trị tồn kho sổ sách - Giá trị tồn kho thực tế sau kiểm kê) / Tổng doanh thu thuần trong kỳ) * 100%.
- Quy tắc Kiểm soát Quầy thu ngân (POS Rule): Cấm tuyệt đối nhân viên tự thanh toán cho chính mình hoặc người thân; mọi giao dịch hoàn tiền mặt (Refund) bắt buộc có chữ ký xác nhận của khách hàng (SĐT) và Quản lý.
- Quy tắc 3 Không tại Kho/Cửa hàng: Không có người lạ vào khu vực kho; Không tự ý mang hàng ra ngoài không có phiếu xuất; Không để hàng hóa chung khu vực đồ cá nhân nhân viên.

## 7. Lỗi thường gặp & Checklist nghiệm thu

### Lỗi thực tế cần tránh
- [!] Mặc định đổ hết lỗi mất hàng cho 'khách ăn trộm' trong khi thực tế hơn 50% thất thoát đến từ sai sót nhập liệu, nhầm mã vạch hoặc gian lận nội bộ tại quầy POS.
- [!] Lắp camera nhưng góc quay bị che bởi kệ hàng, không soi rõ bàn tay thu ngân và màn hình POS hoặc ổ cứng lưu trữ dưới 7 ngày không đủ tra cứu khi kiểm kê.
- [!] Cài đặt quyền admin/quản lý cho toàn bộ nhân viên thu ngân dẫn đến nhân viên tự hủy đơn sau khi đã thu tiền mặt của khách.

### Checklist đầu ra bắt buộc
- [ ] Báo cáo phân tích tỷ lệ Shrinkage theo cửa hàng/kho và Top SKU thất thoát cao.
- [ ] Ma trận phân quyền POS và danh sách các giao dịch ngoại lệ (Void/Refund/Discount) cần kiểm toán hàng tuần.
- [ ] Checklist kiểm tra an ninh vật lý (Camera, Cổng từ, Tem từ, Kiểm soát cửa sau & rác thải).
- [ ] Quy định nội bộ về định mức hao hụt và cơ chế xử lý/bồi thường chênh lệch kiểm kê.

## 8. Hướng dẫn Cài đặt & Cấu trúc Kho

### Cài đặt trực tiếp vào dự án / công cụ AI
```bash
git clone https://github.com/vbc-official/rtl-shrinkage-loss-prevention.git
```

- **Antigravity Plugin:** chép thư mục này vào `%USERPROFILE%\.gemini\config\plugins\rtl-shrinkage-loss-prevention` (Windows) hoặc `~/.gemini/config/plugins/rtl-shrinkage-loss-prevention` (macOS/Linux).
- **Standalone Skill (Antigravity / Claude Code / Codex / Cursor / Gemini CLI):** chép `skills/rtl-shrinkage-loss-prevention/` vào `.agents/skills/rtl-shrinkage-loss-prevention` hoặc `.claude/skills/rtl-shrinkage-loss-prevention`.

### Cấu trúc tệp trong Repository
```text
rtl-shrinkage-loss-prevention/
├── SKILL.md                              # Hướng dẫn chuẩn cho AI Agent (YAML + 6 mục)
├── skills/rtl-shrinkage-loss-prevention/SKILL.md         # Bản tương thích Plugin/Agents
├── plugin.json                           # Metadata Antigravity Plugin
├── README.md                             # Tài liệu hướng dẫn đầy đủ
└── assets/icon.svg
```

## Giấy phép

MIT License - Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).
