# Google Sheets · phiên bản 2.1

Ứng dụng GitHub Pages hoạt động tại chỗ nếu không có liên kết riêng. Không gửi dữ liệu nếu người làm khảo sát không đồng ý. Chỉ gửi 138 câu có cấu trúc (xem Question_Bank), các mục tiêu đã chọn và kết luận; không gửi tên, trường, ngày sinh, ghi chú tự do. Không đưa ID Sheet hoặc mã bí mật lên repo.

1. Mở Google Sheet đã chuẩn bị; Share > General access > Restricted. Không chia sẻ bảng công khai.
2. Extensions > Apps Script. Dán nội dung file apps-script/Code.gs vào Code.gs, lưu. Trong editor chạy setupOwner_ một lần, cấp quyền cho chính tài khoản chủ Sheet. Lấy mã riêng từ Execution log; không công khai hoặc gửi qua GitHub. Chạy lại hàm sẽ đổi mã.
3. Deploy > New deployment > Web app, Execute as Me, Who has access: Anyone (nếu chính sách tài khoản cho phép). Copy URL /exec. Bảng vẫn Restricted; endpoint chỉ chấp nhận mã riêng, xác minh đồng ý và tự tính điểm phía server. Không có API đọc dữ liệu.
4. Cách khuyến nghị: gửi link Web app /exec#code=MA_RIENG cho học sinh. Web app đọc giao diện GitHub Pages và lưu bằng google.script.run, hiển thị xác nhận từ server. Cách tùy chọn: gửi link GitHub Pages #save=URL_EXEC_ENCODED&code=MA_RIENG (URL phải encodeURIComponent). Endpoint và mã không cần commit. Nếu trình duyệt chặn xác nhận iframe, dùng link Web app trực tiếp.
5. Kiểm tra bằng câu trả lời giả, không dùng dữ liệu của học sinh: mở link riêng, đồng ý lưu, hoàn thành; xem dòng mới ở Responses, các tab kết luận tự cập nhật. Gửi lại cùng lượt không tạo dòng trùng. Khi website đổi phiên bản/schema cần cập nhật và deploy lại Apps Script. Mỗi mã giới hạn 40 lượt/ngày; nếu nghi ngờ link bị lộ hãy chạy setupOwner_ lại và thu hồi link cũ.

Lưu ý: mã là quyền gửi dữ liệu (không phải quyền đọc), chỉ gửi riêng; người nhận có thể chuyển tiếp. Không bật Apps Script trước khi bảng được Restricted. GitHub Pages và Apps Script cần thử nghiệm thật sau khi chủ tài khoản deploy; ứng dụng chỉ báo đã lưu nếu nhận xác nhận. Không đảm bảo nghề không bị AI thay thế, trọng số là rubric tham khảo chưa kiểm định.

## Lưu ý 2.1
Các lượt 2.0 đã lưu vẫn được giữ nguyên; tra cứu `Question_Bank` cũ. Lượt 2.1 tra cứu `Question_Bank_v21`. Cập nhật Code.gs, Manage deployments → Edit → New version → Deploy, giữ URL/mã hiện có nếu không chạy lại setupOwner_. 4 tình huống kiểm chứng AI mới tùy chọn nằm trong Goals_JSON.quiz vị trí 3–6 (0-based). Thang đo và nội dung đã sửa; không so sánh điểm 2.0 và 2.1 trực tiếp. Code.gs mới chỉ nhận version 2.1.

## Bản sửa giao diện 2.1.1
Không đổi phiên bản giao thức `2.1`, công thức chấm điểm hoặc cấu trúc Sheets; không cần deploy lại Code.gs nếu đã dùng Code.gs 2.1. Có tùy chọn lưu bản nháp trong sessionStorage (chỉ đáp án có cấu trúc, không lưu danh tính hoặc đồng ý gửi); lưu nháp mặc định tắt. Sau khi chỉnh đáp án, cần đồng ý lại ở bước cuối trước khi gửi. Link GitHub Pages thông thường chỉ xem kết quả; link riêng mới có thể lưu. Xóa/làm lại trên website không xóa các lượt đã gửi trong Sheets.
