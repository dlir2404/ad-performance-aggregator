# REVIEW — FV-SEC001 Ad Performance Aggregator

Người chấm: Claude (vai trò người chấm vòng 1), ngày 2026-12-14.
Repo chấm: nhánh `main`, HEAD `f991f94` ("Add review prompt section to PROMPTS.md"). Working tree sạch trước và sau khi chấm, chỉ thêm file này.
Đề gốc: `flinters-vietnam/recruitment/fv-sec-001-software-engineer-challenge/README.md`, đã đọc từ đầu đến cuối.

---

## 1. Kết luận chung

**Qua vòng: CÓ. Điểm ước lượng: 8.0 / 10.**

Tôi tái hiện được kết quả đúng trên mọi dữ liệu tự tạo: 300 file ngẫu nhiên khớp từng byte với một cách tính độc lập bằng `Decimal`. 58 test đều qua. Code sạch, chia module rõ, không có dead code, và các quyết định khó (tiền tính bằng cent kiểu int, xếp hạng theo giá trị chính xác, làm tròn half-up, không loại trùng) đều được giải thích trong README. Bài bị trừ điểm chủ yếu ở hai chỗ. Thứ nhất, cách xử lý lỗi chưa đúng như README nói: chỉ một dấu `"` lạc trong file lớn là đủ làm cả lần chạy dừng với exit 1 và không ghi output, dù README bảo dòng hỏng chỉ bị bỏ qua. Thứ hai, hiệu năng chỉ ở mức chấp nhận được (khoảng 40 s/GB, đơn luồng) và chưa thử tối ưu chỗ tốn kém nhất. Tôi chưa so được `results/` với dữ liệu thật vì chưa tải file 1 GB (xem mục 6).

---

## 2. Checklist theo đề

| # | Yêu cầu / tiêu chí (theo đề) | Trạng thái | Bằng chứng | Ghi chú |
|---|---|---|---|---|
| 1 | CLI, chạy được kiểu `python aggregator.py --input ad_data.csv --output results/` | Đạt | `aggregator.py`, `ad_aggregator/cli.py:21-32`; đã chạy nhiều lần trong thư mục tạm | Thiếu `--input` thì exit 2 (argparse); `--output` mặc định là `results` |
| 2 | Gộp theo `campaign_id`: total_impressions/clicks/spend/conversions | Đạt | `aggregate.py:14-50`; fuzz 300 ca khớp tham chiếu | Spend cộng bằng cent kiểu int nên chính xác |
| 3 | CTR = clicks/impressions | Đạt | `aggregate.py:28-33` | Impressions = 0 thì để trống và loại khỏi top CTR; đề không nói rõ trường hợp này, README có ghi |
| 4 | CPA = spend/conversions, conversions = 0 thì bỏ qua hoặc null | Đạt | `aggregate.py:35-40`, `writer.py:40-41` | Ô trống; loại khỏi top CPA |
| 5 | `top10_ctr.csv`: 10 campaign CTR cao nhất | Đạt | `ranking.py:15-19`; fuzz; `results/top10_ctr.csv` nhất quán nội bộ | Bằng điểm thì xếp theo `campaign_id` tăng dần |
| 6 | `top10_cpa.csv`: 10 campaign CPA thấp nhất, loại conversions = 0 | Đạt | `ranking.py:22-26`; fuzz | |
| 7 | Định dạng output đúng mẫu (cột, 4 số lẻ CTR, 2 số lẻ spend/CPA) | Đạt | `writer.py:11-21`; `test_writer.py:38-44` dùng đúng dòng CMP042 của đề | Đề không quy định cách làm tròn; ứng viên chọn half-up và có ghi lại |
| 8 | Ít hơn 10 campaign | Đạt | fuzz với 1/3/9 campaign; `test_ranking.py:47-49` | |
| 9 | Xử lý file ~1 GB hiệu quả về bộ nhớ | Đạt | Đọc theo luồng (`reader.py:131-155`); tôi đo được max RSS 21.2 MiB trên 2.68 triệu dòng (115 MB) | Bộ nhớ chỉ tăng theo số campaign |
| 10 | Hiệu năng tốt | Một phần | ~4.1 s cho 115 MB, tức ~40 s/GB, khớp với log của ứng viên | Đơn luồng, chưa tối ưu; xem vấn đề Q2 |
| 11 | Source code trên GitHub | Chưa kiểm chứng | Repo local, chưa có remote (`git remote` rỗng) | Ứng viên nói chưa push (PROMPTS.md, prompt 7) |
| 12 | Có output `top10_ctr.csv`, `top10_cpa.csv` | Đạt | `results/` | Nhất quán nội bộ; chưa so với dữ liệu thật (mục 6) |
| 13 | README: setup | Đạt | `README.md:12-31` | `git clone <this repository>` vẫn là placeholder (N1) |
| 14 | README: cách chạy | Đạt | `README.md:33-78` | Có exit code, định dạng output, Docker |
| 15 | README: thư viện dùng | Đạt | `README.md:91-95` | Chỉ dùng thư viện chuẩn |
| 16 | README: thời gian xử lý file 1 GB | Đạt (chưa kiểm chứng trên dữ liệu thật) | `README.md:97-116`, `benchmarks/benchmark.log` | Tốc độ ngoại suy từ file tổng hợp khớp con số 40 s |
| 17 | README: peak memory | Đạt | như trên | Tôi đo được 21.2 MiB, khớp với 21.3–21.4 MiB ứng viên báo |
| 18 | Dockerfile (khuyến khích) | Có, chưa build thử | `Dockerfile`, `.dockerignore` | Không build vì máy chưa có image `python:3.12-slim`, build sẽ phải tải về |
| 19 | Benchmark log (khuyến khích) | Đạt | `benchmarks/benchmark.log`, `scripts/benchmark.sh` | |
| 20 | PROMPTS.md | Đạt | `PROMPTS.md` | Không kiểm chứng được là "nguyên văn"; xem N7 |
| 21 | Correct results | Đạt (trên dữ liệu tự tạo) | fuzz 300 ca, 0 lệch; 13 file input xấu | Chưa so với dữ liệu thật |
| 22 | Clean code, không dead code, không có code bị comment | Đạt | Đã đọc toàn bộ; grep không thấy code bị comment hay TODO | Comment trong code đều giải thích "tại sao" |
| 23 | Error handling: file thiếu, dòng hỏng, edge case | Một phần | mục 6, bảng input xấu | File thiếu, rỗng, thiếu cột, thư mục, output là file: đều tốt. Dấu nháy lạc hoặc field quá dài thì dừng cả lần chạy (Q1) |
| 24 | Performance awareness | Đạt | README giải thích streaming và lý do không chạy song song | |
| 25 | Tests | Đạt | 58 test, unit + end-to-end chạy subprocess | Thiếu test cho dấu nháy và field quá dài (Q1) |
| 26 | Documented decisions | Đạt, nổi bật | `README.md:143-206` | Có số liệu thật để chứng minh (số dòng 1 và 2 số lẻ, 9,050 cặp campaign/date) |

---

## 3. Các vấn đề

### Nghiêm trọng

Không có. Không có sai kết quả, không có crash kèm traceback, và không thiếu yêu cầu bắt buộc nào tôi kiểm tra được. Riêng việc chưa push lên GitHub là do bài chưa được nộp, không tính là lỗi.

### Quan trọng

**Q1. Một dấu nháy lạc (hoặc một field dài hơn 128 KB) làm dừng cả lần chạy hoặc âm thầm nuốt các dòng hợp lệ. Đã tái hiện.**

- Vị trí: `ad_aggregator/reader.py:140-141` (dùng `csv.reader` mặc định, nên `"` mở một field kéo qua nhiều dòng) và `reader.py:162-163` (`csv.Error` biến thành `InputFileError`, dừng toàn bộ). Mâu thuẫn với README `README.md:186-192`, nơi nói dòng hỏng bị bỏ qua, không làm dừng chương trình.
- Hậu quả:
  1. File lớn, có một `"` không đóng: cả lần chạy dừng với `error: input file is not valid CSV: field larger than field limit (131072)`, exit 1, không ghi output. Với file 1 GB, chỉ một byte hỏng là mất toàn bộ kết quả của một lần chạy 40 s.
  2. File nhỏ, có `"` không đóng: các dòng hợp lệ phía sau bị gộp vào một "dòng" rồi bị bỏ qua. Cảnh báo báo sai số lượng: 4 dòng dữ liệu nhưng báo `skipped 1 malformed row(s) out of 2`, trong đó 2 dòng hợp lệ (C3, C4) mất mà không ai biết.
- Tái hiện (trong thư mục tạm):
  ```bash
  printf 'campaign_id,date,impressions,clicks,spend,conversions\nC1,2025-01-01,10,1,1.00,1\n"C2,2025-01-01,10,1,1.00,1\nC3,2025-01-01,10,1,1.00,1\nC4,2025-01-01,10,1,1.00,1\n' > uq.csv
  python3 aggregator.py --input uq.csv --output out   # chỉ còn C1; "skipped 1 ... out of 2"
  python3 -c "print('campaign_id,date,impressions,clicks,spend,conversions'); print('C1,2025-01-01,10,1,1.00,1'); print('\"C2,2025-01-01,10,1,1.00,1'); [print(f'C{i%50},2025-01-01,10,1,1.00,1') for i in range(20000)]" > sq.csv
  python3 aggregator.py --input sq.csv --output out   # exit 1, không có output
  ```
- Gợi ý sửa: schema không có field nào chứa dấu phẩy hay xuống dòng, nên có thể đọc theo từng dòng vật lý (`for line_number, line in enumerate(handle)` rồi `line.rstrip('\r\n').split(',')`, hoặc `csv.reader` trên từng dòng). Khi đó một dòng hỏng chỉ ảnh hưởng chính nó, và cách này còn nhanh hơn. Nếu vẫn muốn hỗ trợ dấu nháy, ít nhất bắt `csv.Error` theo từng dòng thay vì cho cả file. Cần thêm test cho dấu nháy không đóng và field quá dài.

**Q2. Hiệu năng ở mức chấp nhận được nhưng chưa tối ưu. Đã đo trên file tổng hợp.**

- Vị trí: `reader.py:91-100`, `reader.py:103-120`, `aggregate.py:43-50`.
- Mô tả: ~40 s cho 1 GB, đơn luồng. Đề nhấn mạnh "good performance and memory optimization". Bộ nhớ thì rất tốt, còn tốc độ chỉ trung bình với Python. Mỗi dòng tạo một `AdRecord`, gọi `datetime.date.fromisoformat`, và gọi 4 hàm parse có `strip`/`isascii`/`isdigit`. Đối chiếu: script tham chiếu của tôi dùng `csv.DictReader` + `Decimal` (không validate) chạy 3.2 s trên cùng file, so với 4.1 s của bài. Validation chiếm khoảng 25% thời gian. README có giải thích vì sao không chạy song song, nên đây là quyết định có cân nhắc, nhưng người chấm vẫn có thể trừ điểm nhẹ.
- Gợi ý: cache ngày hợp lệ (dữ liệu chỉ có vài trăm ngày khác nhau, nên một `set` các chuỗi ngày đã kiểm tra bỏ được 26.8 triệu lần gọi `fromisoformat`); cộng thẳng vào list hoặc mảng thay vì tạo `AdRecord`; chia file theo byte range rồi dùng `multiprocessing` và gộp kết quả (README đã nêu hướng này). Nên có một con số đo trước và sau để chứng minh.

### Nhỏ

**N1.** `README.md:18-19`: `git clone <this repository>` / `cd <repository folder>` vẫn là placeholder. Cần thay bằng URL thật khi push.

**N2.** `reader.py:149`: dòng chỉ có khoảng trắng (ví dụ `   `) bị tính là dòng hỏng (`expected 6 fields, got 1`), trong khi README (`README.md:192`) nói "Blank lines are ignored". Đã tái hiện bằng file BOM + CRLF có dòng `   `. Sửa: bỏ qua cả dòng mà mọi field đều rỗng sau khi `strip`, hoặc nói rõ trong README.

**N3.** `reader.py:86-87`: spend có hơn 2 số lẻ (ví dụ `1.005`) làm bỏ cả dòng, mất luôn impressions, clicks và conversions của dòng đó. Đề ghi kiểu của spend là `float`, nên đây là input hợp lệ theo schema. Lựa chọn này có ghi trong README và không ảnh hưởng dữ liệu thật (ứng viên đã kiểm tra), nhưng đáng bàn: có thể dùng `Fraction`/`Decimal` cho spend mà vẫn chính xác. Tương tự, `.5` (`reader.py:82`) bị coi là dòng hỏng dù là số thực hợp lệ. Đã tái hiện cả hai.

**N4.** `cli.py:60-61`: khi mọi dòng đều hỏng, chương trình chỉ cảnh báo và trả exit 0, ghi hai file chỉ có header. Một pipeline tự động sẽ coi đó là thành công. Cân nhắc trả mã lỗi khác 0 khi 0 dòng hợp lệ, hoặc khi tỉ lệ dòng hỏng vượt một ngưỡng.

**N5.** `cli.py:66-68`: hai file được ghi trực tiếp và không atomic. Nếu ghi file thứ hai lỗi, thư mục output chứa `top10_ctr.csv` mới và `top10_cpa.csv` cũ hoặc ghi dở. Đây là điều tôi chỉ suy ra từ code, chưa tái hiện. Sửa: ghi ra file tạm rồi `os.replace`.

**N6.** `cli.py:76` và `cli.py:39`: in ra "1 campaigns" (đã thấy khi chạy với 1 campaign), và dùng "row(s)". Chỉ là câu chữ.

**N7.** `PROMPTS.md:3` nói "Raw prompts ... unedited", nhưng phần "Review session" (`PROMPTS.md:107-148`) là prompt do Claude viết. Phần này có ghi rõ như vậy nên không phải gian lận, nhưng nó không phải prompt ứng viên gõ. Tôi không kiểm chứng được 8 prompt kia có đúng nguyên văn hay không.

**N8.** `scripts/benchmark.sh:26-27`: script gọi `aggregator.py` theo đường dẫn tương đối nên phải chạy từ thư mục gốc repo (không ghi trong comment). Với `set -o pipefail`, nếu `grep` không khớp dòng nào (ví dụ `/usr/bin/time` của Linux in khác định dạng hoặc không được cài) thì script dừng. Điều này tôi chỉ suy ra từ code, chưa chạy trên Linux.

**N9.** `Dockerfile`: container chạy bằng root và không ghim digest của image. Với bài này thì chấp nhận được.

---

## 4. Điểm mạnh

- **Kết quả đúng và có chứng minh**: không dùng float ở bất kỳ đâu. Spend là cent kiểu int, CTR/CPA là `Fraction`, làm tròn half-up bằng số nguyên (`writer.py:24-37`). Xếp hạng theo giá trị chính xác chứ không theo giá trị đã làm tròn. Điều này quan trọng với dữ liệu này, vì cả 10 dòng top CTR đều hiển thị `0.0275`, và tôi đã xác nhận thứ tự trong `results/` đơn điệu theo giá trị chính xác.
- **Quyết định dựa trên dữ liệu**: trước khi code, ứng viên đã đo số chữ số lẻ của spend, số cặp (campaign, date) và việc có hay không impressions = 0. Lý do không loại trùng được giải thích bằng số cụ thể.
- **Code sạch**: module nhỏ, mỗi file một việc, type hint đầy đủ, hằng số có tên, comment giải thích "tại sao". Không có dead code.
- **Xử lý lỗi phần lớn tốt**: file thiếu, rỗng, là thư mục, thiếu cột, thiếu header, output là file đều cho thông báo rõ và exit 1, không có traceback. Dòng hỏng có số dòng và lý do. BOM, CRLF, byte không phải UTF-8, cột đổi thứ tự đều được xử lý.
- **Test tốt**: có test cho cả phần khó (làm tròn half-up, so sánh giá trị chính xác, bằng điểm, spend không bị trôi qua 1 triệu dòng) và end-to-end chạy bằng subprocess.
- **Benchmark trung thực**: 3 lần chạy, có script để tái hiện, và con số khớp với phép đo của tôi.
- **PROMPTS.md cho thấy cách làm việc tốt với AI**: bắt AI đọc đề và hỏi lại trước khi code, tự chốt các quyết định mơ hồ, xem dữ liệu trước khi chọn cách lưu tiền, commit từng bước, yêu cầu tự kiểm tra checklist.

---

## 5. Câu hỏi cho vòng phỏng vấn

1. Nếu file có một dấu `"` không đóng ở dòng 1000, chương trình của bạn làm gì? Bạn sửa thế nào để một dòng hỏng chỉ ảnh hưởng chính nó?
2. 40 s là đủ nhanh chưa? Muốn xuống dưới 10 s thì bạn làm gì đầu tiên, và đo để biết thời gian đang tốn ở đâu bằng cách nào?
3. Nếu chia file theo byte range để chạy song song, bạn xử lý dòng bị cắt ở ranh giới thế nào? Còn header, và trường hợp có field chứa xuống dòng?
4. Nếu có 100 triệu campaign khác nhau, không còn vừa RAM, thì thiết kế thay đổi ra sao?
5. Vì sao chọn bỏ cả dòng khi spend có 3 số lẻ, thay vì dùng `Decimal`/`Fraction` và giữ dòng? Đề ghi spend là `float`.
6. Cột hiển thị cho thấy cả 10 campaign có CTR `0.0275`. Bạn giải thích thứ tự này cho người dùng nghiệp vụ thế nào? Có nên in thêm chữ số không?
7. Bạn quyết định không loại trùng (campaign, date) dù mỗi cặp lặp lại hàng nghìn lần. Nếu đây là lỗi pipeline gửi trùng dữ liệu thì sao? Bạn sẽ hỏi bên cung cấp dữ liệu điều gì?
8. Khi 100% dòng hỏng, chương trình vẫn trả exit 0. Nếu đây là job chạy theo lịch thì bạn muốn hành vi nào?
9. 11 commit được tạo trong khoảng 27 phút (07:41–08:08). Phần nào bạn tự viết hoặc tự sửa, phần nào để AI viết? Bạn đã tự kiểm tra lại output của AI thế nào?
10. `aggregate.py` import `CENTS_PER_DOLLAR` từ `reader.py`. Bạn nghĩ gì về hướng phụ thuộc giữa các module này?

---

## 6. Các lệnh đã chạy và kết quả

Mọi file thử và output nằm trong thư mục tạm `/private/tmp/claude-502/s/138032545595/scratchpad/review.z4wb`, ngoài repo. `results/` của repo không bị ghi; `git status` sạch trước và sau.

| Lệnh / thao tác | Kết quả |
|---|---|
| `curl` README.md của đề gốc | Đọc toàn bộ đề |
| `git status`, `git log`, `git ls-files`, `git show --stat` | Working tree sạch, 11 commit trên `main`, không có remote |
| `python3 -m unittest discover -s tests -t .` (Python 3.12.12, `PYTHONDONTWRITEBYTECODE=1`) | `Ran 58 tests ... OK` |
| grep tìm code bị comment, TODO, FIXME | Không có |
| `scripts/ref.py`: cách tính độc lập bằng `csv.DictReader` + `Decimal` (prec 60) + `ROUND_HALF_UP`, sort `(-ctr, id)` / `(cpa, id)` | Dùng làm tham chiếu |
| `scripts/fuzz.py`: 300 file ngẫu nhiên (1–25 campaign, 1–200 dòng, có impressions = 0, conversions = 0, spend 0/1/2 số lẻ, có trường hợp bằng điểm), so từng byte cả hai file output | **0 lệch / 300** |
| 13 file input xấu: rỗng, chỉ header, thiếu cột, không header, thừa/thiếu field, số âm, `10.0` ở cột int, spend `1.005`/`.5`/`1e2`/` 2.00 `, ngày `2025-02-30`/`25-01-01`, dấu nháy hợp lệ (`"C,2"`), dấu nháy không đóng, BOM + CRLF + dòng trống + dòng khoảng trắng, byte `\xff`, campaign có impressions = conversions = 0, field 200 KB | Hầu hết đúng như README. Tái hiện được Q1 (dấu nháy không đóng nuốt dòng; field > 128 KB dừng cả lần chạy), N2 (dòng khoảng trắng bị tính là dòng hỏng), N3 (`1.005`, `.5` bị bỏ) |
| File không tồn tại, input là thư mục, `--output` là một file | Đều exit 1, thông báo rõ, không có traceback |
| Không truyền `--output` (chạy trong thư mục tạm) | Tạo `./results/` trong thư mục đang đứng |
| File tổng hợp 2,684,354 dòng (115.7 MB, CRLF, 50 campaign) + `/usr/bin/time -l` | 4.07 s, max RSS 22,216,704 B (21.2 MiB); output trùng từng byte với tham chiếu. Ngoại suy ~40 s/GB, khớp README |
| Kiểm tra `results/` của repo: tính lại CTR/CPA từ các tổng, kiểm tra thứ tự theo giá trị chính xác, kiểm tra campaign xuất hiện ở cả hai file có cùng số liệu | Nhất quán: CTR/CPA khớp với tổng, thứ tự đơn điệu, CMP004/CMP022 giống nhau ở hai file |

### Những gì không kiểm chứng được

- **So `results/` với dữ liệu thật và đo lại trên file 1 GB**: chưa làm. Đề bài giao (prompt) yêu cầu hỏi người dùng trước khi tải file zip 363 MB, và tôi chưa tải. Vì vậy tôi chỉ xác nhận được `results/` nhất quán nội bộ, chưa xác nhận được các tổng đúng với `ad_data.csv`.
- **Docker**: không build. Máy chỉ có `python:3.11-slim`/`python:3.11-alpine`, build sẽ phải tải `python:3.12-slim`.
- **PROMPTS.md là nguyên văn**: không có cách kiểm chứng.
- **`scripts/benchmark.sh` trên Linux** (N8): chỉ đọc code, chưa chạy.
- **Ghi file không atomic** (N5): chỉ suy ra từ code, chưa tái hiện được lỗi ghi giữa chừng.
