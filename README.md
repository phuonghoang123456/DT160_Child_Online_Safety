# DT160 • Bộ tích hợp dữ liệu hai thời kỳ

Giải nén vào D:\DT160_Child_Online_Safety để tạo DT160_Complete cạnh dt160 và DT160_Final. Không ghi đè dự án cũ. Nhấp đúp CHAY_DT160.cmd hoặc chạy từ thư mục dự án cũ với .venv đang bật.

```powershell
python .\DT160_Complete\run_all.py
```

Không cần chạy compare.py riêng. Tệp snapshot/DT160_results.xlsx chứa kết quả sẵn có. Mỗi lần chạy mới tạo runs/<mốc UTC>/DT160_results.xlsx. Xem Matched, Full_evidence, Text_overlap, Two_periods, Lag_sensitivity, Risk_controls, Review_queue và Archive_audit. Tệp human/DT160.xlsx chỉ dùng cho người chấm.

study/archive_cache có 18 HTML, 18 biên nhận, 17 TXT. Không mở HTML lưu trữ bằng trình duyệt để đọc dữ liệu động, chương trình phân tích tĩnh khi chạy. SRC008 chỉ có cấu hình trang và không đủ văn bản. SRC002 sau mốc bị loại. Không lấy văn bản 2026 thay thế. Các SHA256 gốc của 18 bản lưu ở study/inputs/expected_archives.json. Cột Matches supplied digest đối chiếu gói đã cung cấp, không xác nhận nguồn gốc pháp lý. Bản hiện tại sử dụng 19 TXT, tự kiểm tra các tệp HTML/PDF gốc nếu tìm thấy trong dự án cũ.

study/inputs/historical_review.psv lưu 89 nhãn AI kèm vị trí tìm theo cụm từ. Các nhãn dựa vào toàn văn, có tham khảo nhãn hiện tại. Chỉ đưa mức vào bảng khi mã băm và cụm từ khớp. Nếu cụm lặp lại, chương trình hiển thị lần xuất hiện đầu. Mỗi tài liệu chỉ đại diện cho phạm vi chính sách của chính nó. Các cụm từ được chọn trên cùng dữ liệu nên tỷ lệ trùng điểm không thể dùng làm độ tin cậy giữa hai người chấm. Nên ưu tiên đọc lại các nguồn có Jaccard thấp, đặc biệt SRC001, SRC014 và SRC009. Bảng Archive_hits cũ chỉ giữ một lần khớp mỗi cặp từ khóa và nguồn, vì vậy số ô ở đây khác DT160_Pairs. Xem tests/test_snapshot.py để kiểm tra lại dữ liệu đã đóng gói.

# DT160 • An toàn trẻ em trên năm nền tảng trò chơi

Chương trình Python 3.12 chạy tại máy. Không cần website, tài khoản trò chơi hay dữ liệu cá nhân. Bản riêng phục vụ học tập có tài liệu người dùng đã cung cấp. Không đưa nguyên ZIP lên kho công khai. Quyền phân phối lại, đặc biệt với SRC002, chưa được xác nhận.

## Chạy từ dự án đang có

Giải nén ZIP vào D:\DT160_Child_Online_Safety để có đúng một cấp DT160_Complete. Giữ nguyên thư mục dt160 cũ bên cạnh DT160_Complete. Đóng các bảng Excel trước khi lưu chỉnh sửa. Nhấp đúp CHAY_DT160.cmd hoặc chạy trong PowerShell tại thư mục dự án cũ với .venv đang bật.

```powershell
python .\DT160_Complete\run_all.py
```

Mặc định chạy ngoại tuyến. Thêm --sync nếu cần thử tải lại bản lưu còn thiếu. Nếu giải nén ở chỗ khác, thêm --workspace "D:\DT160_Child_Online_Safety". Mỗi lần chạy tạo DT160_Complete\runs\<mốc UTC> riêng. Có thể mở ngay snapshot\DT160_results.xlsx để xem lần chạy ngoại tuyến đã đóng gói. Tệp human\DT160.xlsx chỉ dành cho phần người chấm.

## Cài trên máy trống

Trong thư mục chứa run_all.py, dùng Python 3.12 và chạy các lệnh sau. Hai gói mạng hỗ trợ br và zstd. Gzip và deflate có sẵn trong Python. Có thể bỏ lệnh cài requirements_network.txt khi chạy ngoại tuyến.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements_network.txt
.\.venv\Scripts\python.exe run_all.py --workspace .
.\.venv\Scripts\python.exe tests\test_final.py
.\.venv\Scripts\python.exe dt160\test_dt160.py
```

requirements_giai_doan_2.txt lưu môi trường cũ để tham khảo. Phần phân tích TXT dùng openpyxl và et_xmlfile đã khóa phiên bản. PyMuPDF phục vụ đọc PDF. Môi trường và thời gian thực tế của từng lần chạy ở metrics.json. Các script OCR cũ cần Tesseract nếu muốn trích lại bản scan. Không cần OCR lại để dùng gói này.

## Dữ liệu và thao tác

- study/inputs/txt lưu 19 bản văn đã trích. quality.json giữ mã băm văn bản chuẩn hóa và mã băm tệp gốc. local_files.csv đối chiếu bản gốc tại dt160/work/files. TEXT_ONLY nghĩa là đang dùng văn bản đã lưu. MISMATCH yêu cầu kiểm tra lại. Chương trình không thay dữ liệu đầu vào khi tệp cục bộ khác bản chụp.
- history_log.csv trong study/inputs ghi lại thời điểm truy vấn và hai đích chuyển hướng trong nhật ký bạn cung cấp. --sync tìm biên nhận SRCxxx.json và bản lưu trong dt160/work/historical_downloads, kiểm tra URL, thời gian và SHA256, rồi thử tải các bản còn thiếu từ Wayback Machine. Cache tại study/archive_cache. Không tự xác nhận nội dung. SRC002 muộn 90 ngày nên loại. SRC015 chỉ cho phép khác dấu / cuối đường dẫn. SRC001 và SRC006 dùng giờ đích chuyển hướng đã quan sát. Nếu bị giới hạn 429 hoặc 503, chương trình dừng gửi thêm yêu cầu và giữ kết quả. Kiểm tra History và archive_receipts.csv trước khi thử lại.
- TEXT_PENDING cho biết đủ chữ để dò từ. Archive_hits chứa trích đoạn, Temporal so sánh dấu hiệu từ khóa trên các cặp tài liệu. Archive_window đếm mức sẵn có theo độ lệch ngày. Thay đổi văn bản hoặc tên chính sách chưa chứng minh tính năng thay đổi. Xem Source_scope, đặc biệt SRC008 là điều khoản chung Epic và SRC009 là quy tắc nhà phát triển.
- Giữ nguyên thư mục data/reference. Bảng Paper_crosswalk đối chiếu Bảng 3–8 của DOI 10.1093/cybsec/tyag016. 0, 1, 2 là quy ước mã hóa của dự án. Các ô AI hiện tại chỉ nhận 1 khi tìm thấy mô tả chung, 2 khi có chi tiết theo tiêu chí, hoặc trống nếu chưa đủ căn cứ. Không cộng chung EC và X. EC_current và X_current dẫn tới tệp, trang hoặc dòng và cụm từ. Các tệp anchors.txt, levels.json và x_review.txt là nhãn gợi ý đã lưu cho đúng bộ dữ liệu này. Không dùng chúng cho bộ tài liệu khác.
- X gồm 15 tiêu chí trong dt160/rubric.txt. Dimensions đếm số ô có căn cứ, Action nêu nội dung cần làm rõ cho mức 1. Với Privacy, thiếu căn cứ cho cả 15 ô nên chưa thể kết luận mức bảo vệ. Threats mô tả ranh giới tin cậy. SCP là đề xuất gắn kỹ thuật với 21 tiêu chí.
- Câu hỏi thực nghiệm là mở rộng cách diễn đạt có giúp tìm đủ bằng chứng trực tiếp hơn không. Giả thuyết thăm dò là F1 tăng. Search so sánh biểu thức đầu mỗi dòng patterns.txt với toàn dòng, lấy hợp theo nền tảng. Nhãn dương là DIRECT. Các mục còn lại chỉ là âm trong bài toán tìm bằng chứng. Search_raw và Errors cho phép kiểm tra lỗi. Quy tắc và nhãn AI được xây trên cùng bộ tài liệu, nên F1 là mô tả nội bộ, chưa đo khả năng tổng quát. Không có mô hình huấn luyện hay tập kiểm thử độc lập.
- Rounds và raw_bootstrap.csv lưu 3 lần lấy mẫu lại theo cụm tiêu chí, mỗi lần 2.000 mẫu có hoàn lại cho 21 cụm, mỗi cụm giữ đủ 5 nền tảng. P2.5 và P97.5 là phân vị thực nghiệm của chênh lệch F1. Peak Python bytes đo cấp phát lúc lấy mẫu. Ablation bỏ từng nguồn và giữ nguyên nhãn. Không diễn giải bootstrap như ba lượt chấm tay.
- Mỗi lần chạy lưu sha256.json cho đầu ra, metrics.json cho nguồn và chỉ số. Các kiểm thử dùng dữ liệu mô phỏng trong thư mục tạm, tách khỏi kết quả nghiên cứu.

## Chấm độc lập khi có người tham gia

Chương trình ưu tiên dt160/work trong dự án cũ nếu có sources.xlsx, nếu thiếu sẽ dùng bộ mẫu trong gói. Tệp kết quả ghi human_input. Hai người lớn A và B làm việc độc lập, không xem nhãn AI hay bảng điểm bài báo trước khi chấm. Chỉ dùng tài liệu công khai. Không nhập dữ liệu trẻ em.

1. Đối chiếu nội dung, tên và phiên bản thực tế từng nguồn. Với bản lịch sử đã xác minh, sao chép bản HTML/PDF từ cache vào work/files của bộ chấm, điền dòng historical tương ứng trong Sources. Cột G–M lần lượt là tên tệp, URL thực, ngày truy cập UTC, ngày phiên bản hoặc ngày bản lưu, điều khoản, xác nhận YES và SHA256. Ngày theo YYYY-MM-DD. Nếu chưa biết ngày phiên bản hiện tại thì để trống. Không điền ngày giả cho SRC019. Chỉ xác nhận sau khi đọc và kiểm tra quyền sử dụng.
2. R1_A.xlsx đến R3_B.xlsx có cột G–J dành cho điểm, mã nguồn cách nhau bằng dấu phẩy, vị trí và lý do. Thiếu bằng chứng thì để trống. Điểm 0 chỉ dùng sau khi rà hết nguồn của nền tảng cùng kỳ, dẫn đủ các mã. Không sao chép điểm giữa các vòng.
3. Chạy lại run_all.py. Agreement trong human/DT160.xlsx hiện số cặp, tỷ lệ trùng, Cohen kappa và MAE. Kappa trống khi thiếu cặp hoặc kỳ vọng trùng bằng 1. PARTIAL STUDY báo số ô chấm độc lập còn thiếu trên 2.160 ô kế hoạch. Không dùng điểm AI để lấp chỗ trống.
