# DT160 · An toàn cho trẻ em trên các trò chơi hướng metaverse

**Học phần** An toàn bảo mật hệ thống thông tin  
**Sinh viên** Hoàng Quang Phương · 1150080112 · 11_ĐH_CNPM2  
**Hình thức** Đồ án cá nhân · Python 3.12 · Phân tích tài liệu công khai

Dự án so sánh cách Roblox, Minecraft, Fortnite, PlayStation và Xbox mô tả các biện pháp bảo vệ trẻ em. Người đọc có thể tra từng nhận định về một tính năng, xem tài liệu hỗ trợ và so sánh hai thời kỳ. Quy trình chạy cục bộ, không cần máy chủ web hay tài khoản trò chơi.

**Xem nhanh** · [Kết quả Excel](snapshot/DT160_results.xlsx) · [So sánh hai phương án](snapshot/Search.csv) · [Bộ tiêu chí mở rộng](dt160/rubric.txt) · [Đối chiếu hai thời kỳ](snapshot/Two_periods.csv)

> Các mức đánh giá do AI đề xuất đang chờ rà soát. Nghiên cứu đo mức độ tài liệu mô tả biện pháp bảo vệ. Hiệu quả thực tế đối với trẻ em nằm ngoài phạm vi khảo sát.

## 1. Câu hỏi nghiên cứu

- Có thể tái lập phần nào trong sáu bảng kết quả của bài báo gốc?
- Với cùng một bộ tài liệu, bổ sung cách diễn đạt tương đương giúp tìm thêm bao nhiêu bằng chứng và làm tăng bao nhiêu trường hợp báo nhầm?
- Khi so sánh hai thời kỳ, những kết luận nào còn đủ căn cứ nếu chỉ giữ cùng nguồn tài liệu?

Bài báo nền là Cavaioni và cộng sự (2026), [*Situational crime prevention and child online safety: a comparative analysis of metaverse-ready games*](https://doi.org/10.1093/cybsec/tyag016), *Journal of Cybersecurity*. Dự án tái lập có chọn lọc các bảng 3–8 và sử dụng khung phòng ngừa tội phạm theo tình huống (SCP) gồm 5 nhóm, 25 kỹ thuật.

## 2. Chạy trên Windows bằng PowerShell

Các đường dẫn bên dưới tính từ thư mục chứa [run_all.py](run_all.py). Nếu tải ZIP từ GitHub, hãy giải nén đầy đủ và mở PowerShell tại thư mục đó. Giữ nguyên các thư mục dữ liệu đi kèm để chạy ngoại tuyến.

### Cài lần đầu

Cài Python 3.12 và dùng các lệnh sau. Bước cài thư viện cần kết nối mạng nếu máy chưa có bộ cài cục bộ.

```powershell
Get-Item .\run_all.py, .\requirements.txt, .\study\inputs\quality.json
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r .\requirements.txt
.\.venv\Scripts\python.exe .\run_all.py --workspace .
```

Lệnh cuối dùng bộ dữ liệu đi kèm. Không cần kích hoạt môi trường ảo hoặc cài Tesseract để phân tích lại văn bản đã trích xuất.

### Chạy từ dự án gốc đã có môi trường ảo

Nếu thư mục hiện tại chứa cả `.venv`, `dt160` và `DT160_Complete`, dùng lệnh sau thay cho nhóm lệnh cài lần đầu.

```powershell
.\.venv\Scripts\python.exe .\DT160_Complete\run_all.py --workspace .
```

Tham số `--workspace` xác định thư mục chứa `dt160/work` để chương trình tìm bản gốc và phiếu chấm. Nếu bỏ tham số, chương trình dùng thư mục cha của thư mục chứa `run_all.py`. Có thể nhấp đúp `CHAY_DT160.cmd` trên Windows khi đã cài đủ thư viện.

### Mở kết quả vừa tạo

Mỗi lần chạy tạo thư mục riêng trong `runs/` theo thời gian UTC. Xem đường dẫn ở dòng `OPEN:` hoặc dùng đoạn sau từ thư mục chứa `run_all.py`.

```powershell
$run = Get-ChildItem .\runs -Directory |
    Where-Object { Test-Path (Join-Path $_.FullName 'DT160_results.xlsx') } |
    Sort-Object Name -Descending |
    Select-Object -First 1
if ($run) {
    Invoke-Item (Join-Path $run.FullName 'DT160_results.xlsx')
}
```

**Hai tệp Excel có vai trò riêng.** `DT160_results.xlsx` chứa kết quả phân tích tài liệu. `human/DT160.xlsx` tổng hợp phiếu chấm của người đánh giá. Thư mục `snapshot/` lưu kết quả có sẵn để đối chiếu với lần chạy mới.

## 3. Dữ liệu và phương pháp

| Thành phần | Phạm vi | Cách sử dụng |
|---|---|---|
| Bài báo gốc | 6 chủ đề, 15 tiểu mục, 21 tiêu chí EC | Quy đổi ký hiệu của 105 ô để lập bảng tham chiếu |
| Kỳ hiện tại | 19 tài liệu, 53.068 từ, truy cập ngày 25/12/2026 | Phân tích văn bản trích từ 15 HTML và 4 PDF |
| Kỳ lịch sử | 17 nguồn đọc được, 31.178 từ | So sánh với nguồn tương ứng ở kỳ hiện tại |
| Phần mở rộng | 15 tiêu chí X, 3 tiêu chí mỗi nhóm | Đánh giá trò chuyện, báo cáo, quyền riêng tư, kiểm duyệt và kiểm soát của phụ huynh |

Mốc lịch sử theo nhóm là 09/06/2024 cho Roblox và Minecraft, 10/06/2024 cho Fortnite, 15/07/2025 cho PlayStation và Xbox. Bản lưu SRC002 muộn hơn mốc 90 ngày. SRC008 lịch sử chỉ trích xuất được một từ. Cả hai bị loại khỏi phép so sánh văn bản theo cặp. Xem [nhật ký nguồn](snapshot/History.csv) và [bảng kiểm tra bản lưu](snapshot/Archive_audit.csv).

### Từ văn bản đến kết quả

1. Đối chiếu SHA-256 khi có tệp gốc. Ghi trạng thái từng nguồn vào `local_files.csv`.
2. Áp dụng [quy tắc tìm kiếm](study/inputs/patterns.txt) cho từng tài liệu. Phương án cơ sở dùng nhánh đầu của biểu thức. Phương án mở rộng dùng toàn bộ các nhánh.
3. Tổng hợp kết quả theo cặp nền tảng và tiêu chí. Một ô được dự đoán dương khi ít nhất một tài liệu của nền tảng khớp quy tắc. Nhãn AI `DIRECT` là mốc đối chiếu dương cho phép đo tìm kiếm.
4. Ghép hai thời kỳ theo mã nguồn và tiêu chí. Đọc lại đoạn văn khi có thay đổi để phân biệt thay đổi cách viết với thay đổi chính sách.
5. Lấy mẫu lại theo cụm tiêu chí, lần lượt loại từng nguồn và kiểm tra độ nhạy với khoảng cách ngày lưu.

**Quy ước chấm.** Bảng tham chiếu giữ các mức 0, 1, 2 theo phép quy đổi của dự án. Với đánh giá mới, thiếu căn cứ được để trống hoặc ghi NA. Mức 1 và 2 phản ánh mức chi tiết của bằng chứng theo từng tiêu chí. Không tự chuyển ô thiếu thành điểm 0.

## 4. Kết quả có thể đối chiếu

| Chỉ số | Kết quả | Diễn giải |
|---|---:|---|
| Tổng điểm tham chiếu | 101/210 | Có 95/105 ô tham chiếu mang mức 1 hoặc 2 |
| EC hiện tại | 61/105 (58,10%) | Số ô có bằng chứng trực tiếp theo nhãn sơ bộ |
| X hiện tại | 39/75 (52,00%) | Số ô có bằng chứng trực tiếp theo 15 câu hỏi mở rộng |
| Cặp nguồn và tiêu chí EC | 357 | 17 nguồn × 21 tiêu chí, trong đó 10 cặp đổi trạng thái khớp từ khóa |

Trong [năm nhóm mở rộng](snapshot/Dimensions.csv), kiểm duyệt có 11/15 ô đủ căn cứ, trò chuyện và kiểm soát của phụ huynh cùng có 10/15, báo cáo có 8/15 và quyền riêng tư có 0/15. Ví dụ, việc tài liệu mô tả cách chỉnh quyền hiển thị hồ sơ chưa cho biết ai có thể xem hồ sơ trẻ theo thiết lập mặc định.

### Hiệu quả tìm kiếm trên 105 ô EC

| Phương án | TP | FP | FN | TN | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Cơ sở | 30 | 2 | 31 | 42 | 93,75% | 49,18% | 64,52% |
| Mở rộng | 61 | 6 | 0 | 38 | 91,04% | 100,00% | 95,31% |

Phương án mở rộng tìm thêm 31 ô dương theo nhãn AI và tạo thêm 4 báo nhầm. Người rà soát phải đọc 67 gợi ý thay vì 32. Các quy tắc và nhãn được xây dựng trên cùng bộ tài liệu. F1 đo mức trùng trong tập này, chưa cho biết hiệu quả trên tài liệu mới.

Ba lần bootstrap dùng seed 42, 43, 44, mỗi lần lấy 2.000 mẫu có hoàn lại từ 21 cụm tiêu chí. Mỗi cụm giữ đủ năm nền tảng. [Rounds](snapshot/Rounds.csv) ghi phân vị của chênh lệch F1, thời gian và bộ nhớ Python trong vòng lấy mẫu. [Ablation](snapshot/Ablation.csv) cho biết kết quả khi bỏ lần lượt từng nguồn.

## 5. Cách kiểm tra một nhận định

Ví dụ với tiêu chí đăng ký tuổi của Roblox, mở `DT160_results.xlsx` và thực hiện lần lượt các bước sau.

1. Trong `EC_current`, lọc `Platform = RB` và `Code = EC01`. Kiểm tra mã SRC002, trang 4 và cụm từ định vị.
2. Trong `Search_raw`, tìm SRC002 và EC01 để xem cụm từ mà hai phương án phát hiện.
3. Trong `Inventory`, tra đường dẫn tài liệu. Đọc đoạn gốc và kiểm tra đó là yêu cầu đăng ký tuổi hay chỉ là lời nhắc về ngày sinh.
4. Trong `Two_periods`, đối chiếu hai kỳ. Ô lịch sử còn trống chưa đủ để kết luận tính năng mới xuất hiện.

| Câu hỏi | Trang tính nên mở |
|---|---|
| Nguồn nào được đưa vào phân tích? | Inventory, Source_scope, History, Archive_audit |
| Bằng chứng nằm ở đâu? | EC_current, X_current, Full_evidence, Review_queue |
| Còn thiếu thông tin gì? | Provisional, Dimensions, Action |
| Quy tắc nào gây lỗi? | Search, Search_raw, Errors |
| Kết quả thay đổi theo thời gian thế nào? | Temporal, Text_overlap, Two_periods, Matched, Lag_sensitivity |
| Rủi ro và biện pháp nào cần xem xét? | Threats, SCP, Risk_controls |

## 6. Kiểm thử và giới hạn

Chạy từ thư mục chứa `run_all.py` sau khi cài môi trường tại đây.

```powershell
.\.venv\Scripts\python.exe .\tests\test_final.py
.\.venv\Scripts\python.exe .\dt160\test_dt160.py
.\.venv\Scripts\python.exe .\tests\test_snapshot.py
```

Ba bộ kiểm thử lần lượt có 12, 6 và 5 ca. Khi thành công, mỗi bộ kết thúc bằng `OK`. Các kiểm thử xác nhận hành vi phần mềm và tính nhất quán của dữ liệu đóng gói.

**Tình trạng chấm độc lập.** Bộ phiếu đi kèm dành cho 3 vòng, 2 người chấm, 2 thời kỳ, 5 nền tảng và 36 tiêu chí, tổng cộng 2.160 ô. Bản mẫu ghi nhận 0/38 hồ sơ xác minh thủ công và 0/2.160 điểm độc lập. Thông báo `PARTIAL STUDY` cho biết các ô thiếu được loại khỏi phép tính. Đồ án cá nhân chưa có kết quả đồng thuận giữa hai người chấm. Hệ số kappa giữa quy tắc và AI trong Search không thay thế phép đánh giá này.

### Xử lý thông báo thường gặp

| Thông báo | Cách xử lý |
|---|---|
| Không tìm thấy requirements.txt | Kiểm tra thư mục đang mở bằng `Get-Location` và `Get-ChildItem`. Chuyển tới thư mục có run_all.py. |
| TEXT_ONLY | Có văn bản trích sẵn nhưng thiếu bản gốc tại workspace. Vẫn có thể chạy ngoại tuyến. Kiểm tra `dt160/work/files` nếu cần xác minh tệp gốc. |
| MISMATCH | Xem `local_files.csv`, đối chiếu bản gốc và mã băm trước khi sử dụng kết quả. |
| TEXT_PENDING | Có văn bản lịch sử cần rà soát nội dung. Xem Archive_audit và Full_evidence. |
| Check human inputs | Xem trường human trong `metrics.json`, kiểm tra `sources.xlsx` và phiếu chấm ở workspace. |

## 7. Tổ chức mã nguồn và dữ liệu

| Đường dẫn | Chức năng |
|---|---|
| [run_all.py](run_all.py) | Điều phối phân tích, ghi Excel, JSON và danh sách mã băm |
| [study/](study/) | Phân tích hiện tại, xử lý bản lưu và so sánh hai thời kỳ |
| [dt160/](dt160/) | Kiểm tra tài liệu, OCR, bộ tiêu chí và xử lý phiếu chấm |
| [src/](src/) · [configs/](configs/) | Chuẩn bị dữ liệu và cấu hình tái lập bài báo |
| [tests/](tests/) | Kiểm thử chương trình và kết quả đóng gói |
| [snapshot/](snapshot/) | Bản kết quả đã lưu để đối chiếu |
| `runs/<UTC>/` | Đầu ra mới gồm Excel, CSV, metrics.json, sha256.json và thư mục human |

### Tùy chọn cập nhật bản lưu

Chỉ dùng khi cần thử lấy lại bản lưu còn thiếu qua mạng. Để đối chiếu với kết quả đóng gói, ưu tiên chạy ngoại tuyến trước.

```powershell
.\.venv\Scripts\python.exe -m pip install -r .\requirements_network.txt
.\.venv\Scripts\python.exe .\run_all.py --workspace . --sync
```

Khả năng tải lại phụ thuộc dịch vụ lưu trữ. Kiểm tra ngày lưu, địa chỉ đích và nội dung thực nhận trước khi dùng bản mới.

## 8. Phạm vi sử dụng và chia sẻ

Dự án chỉ phân tích tài liệu công khai, không thu thập dữ liệu cá nhân của trẻ em hay tương tác với tài khoản trẻ em. Khi chia sẻ mã nguồn, loại bỏ môi trường ảo, thông tin đăng nhập và dữ liệu riêng tư. Kiểm tra quyền phân phối lại từng tài liệu, đặc biệt SRC002, trước khi công khai bản gốc, toàn văn trích xuất hoặc bản lưu HTML. Nếu kho chỉ có mã nguồn, cần cung cấp riêng bộ đầu vào được phép sử dụng để chạy đầy đủ.
