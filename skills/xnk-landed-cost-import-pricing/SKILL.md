---
name: xnk-landed-cost-import-pricing
description: >-
  Kích hoạt khi: Trước khi ký hợp đồng nhập khẩu để đánh giá tính khả thi tài chính và biên lợi nhuận dự kiến. Xây dựng bảng tính tổng giá vốn hàng nhập khẩu về đến kho (Total Landed Cost) bao gồm giá mua, cước vận tải, bảo hiểm, thuế nhập khẩu, VAT, phí Local Charges, phí dịch vụ hải quan và tính giá bán mục tiêu. Đầu ra: Bảng tính Excel/cấu trúc Landed Cost chi tiết theo từng dòng chi phí và từng mã SKU.
---

# Tính giá vốn hàng nhập khẩu về kho (Landed Cost) và định giá bán

> **Nhóm chuyên môn:** Xuất Nhập Khẩu, Hải quan & Logistics | **Repository:** `vbc-official/xnk-landed-cost-import-pricing`

## 1. Khi nào kích hoạt
- Trước khi ký hợp đồng nhập khẩu để đánh giá tính khả thi tài chính và biên lợi nhuận dự kiến.
- Khi kế toán cần phân bổ chi phí mua hàng (thuế không được hoàn, cước, phí cảng, vận chuyển nội địa) vào giá trị nhập kho từng mã SKU.
- Khi so sánh chi phí nhập khẩu từ 2 nhà cung cấp khác nhau (ví dụ: Trung Quốc có Form E 0% vs Châu Âu không có EUR.1 chịu thuế MFN 10%).

## 2. Căn cứ pháp lý & Chuẩn nghiệp vụ
- Chuẩn mực kế toán Việt Nam VAS 02 (Hàng tồn kho) và Thông tư 200/2014/TT-BTC / Thông tư 133/2016/TT-BTC về ghi nhận giá gốc hàng nhập khẩu.
- Quy định về thuế GTGT khấu trừ (với doanh nghiệp nộp thuế theo phương pháp khấu trừ) và các loại thuế không được hoàn (Thuế NK, Thuế TTĐB, Thuế BVMT).
- Quy tắc phân bổ chi phí chung theo trọng lượng, thể tích (CBM) hoặc trị giá hóa đơn.

## 3. Dữ liệu đầu vào cần thu thập
| Thông tin cần có | Mô tả & Yêu cầu cụ thể |
| :--- | :--- |
| **Trị giá hàng hóa & Incoterms** | Giá FOB/EXW/CIF theo từng mã hàng (SKU), số lượng, đơn vị tính, tỷ giá quy đổi. |
| **Cước quốc tế & Bảo hiểm** | Cước biển/hàng không (nếu mua EXW/FOB/FCA) và phí bảo hiểm hàng hóa. |
| **Thuế suất áp dụng** | Thuế suất NK (theo C/O hoặc MFN), Thuế TTĐB, Thuế BVMT, Thuế tự vệ/chống bán phá giá (nếu có) và Thuế VAT. |
| **Chi phí cảng & Logistics nội địa** | Local Charges đầu xuất (nếu EXW), Local Charges đầu nhập (THC, D/O, CIC, Vệ sinh cont), phí mở tờ khai, kiểm tra chuyên ngành, phí nâng hạ và trucking về kho. |

## 4. Quy trình thực hiện từng bước
### Bước 1: Chuẩn hóa tỷ giá và quy đổi trị giá hàng về giá CIF
  - Xác định tỷ giá thanh toán thực tế (mua ngoại tệ tại ngân hàng) và tỷ giá tính thuế hải quan (công bố thứ 5 hàng tuần).
  - Quy đổi trị giá hàng về giá CIF tại cảng đến (nếu mua EXW/FOB, cộng thêm cước quốc tế và bảo hiểm).

### Bước 2: Tính toán chính xác các sắc thuế tại khâu nhập khẩu
  - Tính Thuế NK = Trị giá tính thuế (theo tỷ giá hải quan) x Thuế suất NK.
  - Tính Thuế TTĐB, Thuế BVMT (nếu có) và Thuế VAT hàng nhập khẩu (tách riêng VAT vì doanh nghiệp khấu trừ VAT sẽ không tính VAT vào giá vốn).

### Bước 3: Tổng hợp toàn bộ chi phí Logistics, Hải quan và Tài chính
  - Cộng dồn phí Local Charges đầu nhập, phí nâng hạ cảng, phí hải quan, phí kiểm tra chuyên ngành, phí trucking từ cảng về kho.
  - Tính thêm phí chuyển tiền quốc tế / phí mở L/C và chi phí vốn (lãi vay nếu có) để phản ánh đúng chi phí thực tế.

### Bước 4: Phân bổ chi phí chung về từng đơn vị sản phẩm (Unit Landed Cost)
  - Chọn tiêu thức phân bổ hợp lý cho container ghép nhiều mã hàng: phân bổ cước/Local Charges theo CBM hoặc Trọng lượng; phân bổ thuế/bảo hiểm theo Trị giá hàng.
  - Tính ra Đơn giá vốn về kho cho từng SKU.

### Bước 5: Xây dựng giá bán mục tiêu và phân tích độ nhạy
  - Tính giá bán tối thiểu dựa trên biên lợi nhuận gộp mục tiêu (Gross Margin) hoặc tỷ lệ Markup.
  - Chạy kịch bản độ nhạy khi tỷ giá tăng 2-3% hoặc cước biển biến động.

## 5. Công thức & Quy tắc kiểm soát
- Total Landed Cost (DN khấu trừ VAT) = Trị giá hàng (theo tỷ giá thanh toán) + Cước & Bảo hiểm + Thuế NK + Thuế TTĐB/BVMT + Local Charges + Phí HQ & Kiểm tra chuyên ngành + Trucking về kho + Phí ngân hàng.
- Thuế VAT hàng nhập khẩu được khấu trừ KHÔNG tính vào giá vốn (chỉ tính vào dòng tiền cần chuẩn bị khi thông quan).
- Giá bán (chưa VAT) = Unit Landed Cost / (1 - Tỷ lệ lợi nhuận gộp mục tiêu).

## 6. Lỗi thường gặp & Checklist nghiệm thu
### Lỗi thực tế cần tránh
- [!] Lấy giá FOB nhân hệ số ước lượng cảm tính (ví dụ nhân 1.15) mà bỏ quên phí Local Charges, kiểm tra chuyên ngành hoặc thuế chống bán phá giá, dẫn đến lỗ ngay khi bán.
- [!] Tính nhầm cả VAT được khấu trừ vào giá vốn (gây đội giá bán mất cạnh tranh) hoặc ngược lại quên chuẩn bị tiền mặt nộp VAT tại cảng (gây đứt dòng tiền).
- [!] Phân bổ cước vận tải hàng cồng kềnh (nhẹ nhưng tốn thể tích) theo trị giá thay vì theo CBM, làm sai lệch giá vốn giữa các mã hàng.

### Checklist đầu ra bắt buộc
- [ ] Bảng tính Excel/cấu trúc Landed Cost chi tiết theo từng dòng chi phí và từng mã SKU.
- [ ] Tách bạch rõ dòng tiền cần nộp tại cảng (gồm VAT) và giá vốn kế toán (không gồm VAT khấu trừ).
- [ ] Bảng đề xuất giá bán theo các mức biên lợi nhuận mục tiêu.
- [ ] Phân tích độ nhạy biến động tỷ giá và cước vận chuyển.
