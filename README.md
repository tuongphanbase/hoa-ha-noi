# Hoa Hà Nội bao giờ nở

Trang web: https://tuongphanbase.github.io/hoa-ha-noi/

Trang tĩnh cho biết hoa ban, hoa sưa, hoa gạo, loa kèn, bằng lăng ở Hà Nội thường nở từ ngày nào đến ngày nào, tính từ ngày báo đưa tin 2010 đến 2026. Trang nằm trong `docs/`, GitHub Actions đưa lên Pages (Settings > Pages > Source: GitHub Actions).

- Thêm một năm: thêm dòng vào `du-lieu/ngay-no.csv`, chạy `python tools/tinh.py && python tools/dung.py`. `tinh.py` tự thử lại xem nhiệt độ có đoán tốt hơn ngày trung bình không và in kết quả. Hai câu kết luận ở phần "Nhiệt độ có đoán được ngày nở" viết tay trong `tools/dung.py`, kết quả đổi thì sửa theo.
- Mỗi thứ Hai từ tháng 12 đến tháng 6, workflow "Cập nhật và đưa trang lên" lấy nhiệt độ từ Open-Meteo (không cần khóa) và gom các lần ghi hoa nở đã duyệt.
- Nút "Ghi ngày hoa nở" mở mẫu issue `hoa-no.yml`. Xem issue, thấy đúng thì gắn nhãn `da-duyet`; lần chạy sau sẽ ghi vào `du-lieu/ghi-tan-noi.csv`. Số này chưa tự vào phần tính: hết mùa thì chọn ngày sớm nhất có mức "Nở nhiều" để thêm vào `ngay-no.csv`. Kho cần hai nhãn `hoa-no` và `da-duyet`.
- Đừng sửa thẳng `docs/index.html` và `docs/so.json`, hai tệp này do script dựng.

Nguồn: báo ghi ở từng dòng của `ngay-no.csv`; nhiệt độ Open-Meteo.com (CC BY 4.0), ERA5 của Copernicus/ECMWF. Tranh vẽ riêng cho trang. Phông Phudu và Be Vietnam Pro, giấy phép OFL trong `docs/chu/OFL.txt`.
