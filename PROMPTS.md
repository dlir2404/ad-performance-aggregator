# PROMPTS

Raw prompts sent to the AI coding assistant (Claude Code), in order, unedited.

The one exception is the "Review session" section at the end: that prompt was
written by Claude at my request, not typed by me, and is marked as such there.

---

## Prompt 1

```text
tôi đang làm bài kiểm tra kỹ thuật vòng 1 của Flinters cho vị trí software engineer, hạn nộp tối nay. đề bài ở đây, đọc README kỹ giúp tôi:
https://github.com/flinters-vietnam/recruitment/tree/main/fv-sec-001-software-engineer-challenge

tôi định viết bằng Python.

chưa viết code vội. đọc đề xong thì:
1. tóm tắt đề bài theo cách bạn hiểu, gồm cả những gì repo nộp cần có
2. liệt kê các chỗ dễ sai
3. đề xuất cấu trúc project và kế hoạch từng bước

chỗ nào đề không rõ thì hỏi tôi, đừng tự đoán.
```

---

## Prompt 2

```text
ok, tải về và xem dữ liệu đi. báo tôi: số dòng, số campaign, spend có tối đa mấy số lẻ, có dòng hỏng không, có impressions = 0 không.

các câu hỏi thì tôi chốt trước mấy cái này:
- CPA khi conversions = 0 thì để trống
- bằng điểm thì sắp xếp phụ theo campaign_id tăng dần
- CTR 4 số lẻ, CPA và spend 2 số lẻ, làm tròn half-up
- dòng hỏng thì bỏ qua, đếm lại và in cảnh báo ra stderr
- chỉ dùng thư viện chuẩn trước, đo xong mới tính chuyện tối ưu

còn cách xử lý tiền (cent hay Decimal) và impressions = 0 thì đợi xem dữ liệu rồi quyết.

thêm nữa: tạo PROMPTS.md luôn, ghi nguyên văn mọi prompt tôi gõ từ đầu session này, kể cả prompt đầu tiên nhờ đọc và tóm tắt đề. mỗi lần tôi gửi prompt mới thì tự append vào, không sửa chữ nào.
```

---

## Prompt 3

```text
chốt: lưu tiền bằng cent kiểu int nếu spend đúng là tối đa 2 số lẻ, có dòng nào hơn thì báo tôi. cộng dồn tất cả các dòng, không loại trùng (campaign, date), ghi lý do vào README. giờ bắt đầu viết reader và aggregate kèm test.
```

---

## Prompt 4

```text
ok, đồng ý các quyết định bạn tự đưa ra. impressions = 0 thì để trống CTR và loại khỏi top CTR như bạn đề xuất.

git init luôn, commit phần reader và aggregate hiện tại trước. từ giờ mỗi bước xong thì commit riêng, message ngắn gọn bằng tiếng Anh.

sau đó viết tiếp ranking, writer và CLI kèm test end-to-end.
```

---

## Prompt 5

```text
ok, ghi điểm CTR/CPA bằng nhau sau làm tròn vào README như bạn đề xuất, giữ định dạng số theo đề.

làm tiếp theo thứ tự:
1. README đầy đủ: setup, cách chạy, thư viện, benchmark, design decisions
2. benchmark log
3. Dockerfile đơn giản
4. kiểm tra PROMPTS.md đã đủ và đúng nguyên văn các prompt chưa
5. merge vào main

xong thì dừng lại cho tôi xem trước khi push.
```

---

## Prompt 6

```text
ok, build thử docker image, chạy container trên file ad_data.csv gốc (mount vào), rồi so output với hai file trong results/ xem có khớp từng byte không.
```

---

## Prompt 7

```text
ok commit đi, sau đó đọc lại README của đề từ đầu đến cuối, lập checklist từng yêu cầu và tiêu chí chấm, đánh dấu cái nào đã đạt, ở file nào, cái nào còn thiếu. kiểm tra luôn không còn dead code hay code bị comment.

xong thì dừng lại cho tôi review, chưa tạo repo và chưa push.
```

---

## Prompt 8

```text
viết prompt cho một session claude mới review repo này như người chấm của Flinters. session đó chỉ ghi kết quả vào REVIEW.md, không sửa file khác. thêm mục review riêng trong PROMPTS.md.
```

---

## Prompt 9

```text
session kia đã review xong, bạn check thử review.md nhé
```

---

## Prompt 10

```text
sửa nhóm đề xuất luôn: Q1, N2, N6, N7, N8 và cache ngày. N4 thì trả exit 1 khi không có dòng hợp lệ nào, ghi lý do vào README. giữ REVIEW.md trong repo. mỗi việc một commit, xong chạy lại toàn bộ test và benchmark, cập nhật README rồi dừng cho tôi xem.
```

---

## Prompt 11

```text
merge đi. build lại docker với code mới, check output vẫn khớp results/ rồi cập nhật README.
```

---

## Prompt 12

```text
tạo repo public ad-performance-aggregator bằng gh, sửa url clone trong README, xoá 2 branch cũ rồi push main. gửi tôi link.
```

---

# Review session

The prompt below was written by Claude at my request (Prompt 8) and is meant
to be sent as-is to a new, separate Claude session that reviews this repository
as a Flinters grader would.

## Review prompt

````text
Bạn là người chấm bài kỹ thuật vòng 1 của Flinters cho vị trí Software Engineer. Repo ở thư mục hiện tại là bài nộp của một ứng viên cho đề "FV-SEC001 - Ad Performance Aggregator". Hãy chấm nó khắt khe và công bằng, như khi quyết định có cho ứng viên qua vòng hay không.

## Ràng buộc (bắt buộc)

- File duy nhất bạn được tạo hoặc ghi là REVIEW.md ở thư mục gốc của repo. Không sửa, tạo, xoá hay đổi tên bất kỳ file nào khác, kể cả khi thấy lỗi: chỉ ghi lỗi vào REVIEW.md.
- Không chạy git commit, git checkout/switch, git stash, git reset, git push hay bất kỳ lệnh nào thay đổi trạng thái git. Được đọc: git log, git show, git diff, git status.
- Không cài package. Chỉ dùng Python và thư viện chuẩn có sẵn.
- Được chạy test và chạy chương trình, nhưng mọi output và file thử phải nằm trong một thư mục tạm ngoài repo (ví dụ do mktemp -d tạo). Không ghi vào results/ của repo.
- Dữ liệu thật (ad_data.csv, khoảng 1 GB) không có trong repo. Nếu muốn chạy trên dữ liệu thật, hỏi người dùng trước khi tải file zip 363 MB từ https://media.githubusercontent.com/media/flinters-vietnam/recruitment/main/fv-sec-001-software-engineer-challenge/ad_data.csv.zip, và đặt nó trong thư mục tạm ngoài repo.

## Cách chấm

1. Đọc đề gốc trước, từ đầu đến cuối: https://github.com/flinters-vietnam/recruitment/tree/main/fv-sec-001-software-engineer-challenge (README.md). Chấm theo đề này, không theo README của ứng viên.
2. Đọc toàn bộ repo: code, tests, README.md, PROMPTS.md, Dockerfile, benchmarks/, results/.
3. Đừng tin các con số và khẳng định trong README của ứng viên. Tự kiểm chứng những gì kiểm chứng được:
   - Chạy toàn bộ test.
   - Tự viết một cách tính độc lập (trong thư mục tạm) cho các file CSV nhỏ do bạn tạo, rồi so với output của chương trình.
   - Thử các input xấu: file không tồn tại, file rỗng, chỉ có header, thiếu cột, dòng thiếu hoặc thừa trường, số âm, số thực ở cột số nguyên, spend nhiều hơn 2 số lẻ, ngày sai, ký tự không phải UTF-8, dấu nháy, dòng trống, CRLF, BOM, campaign có impressions = 0 hoặc conversions = 0, ít hơn 10 campaign, các trường hợp bằng điểm, output là một file thay vì thư mục.
   - Nếu có dữ liệu thật: so results/top10_ctr.csv và results/top10_cpa.csv với kết quả bạn tự tính, và đo lại thời gian và bộ nhớ.
4. Đánh giá theo từng mục trong đề: yêu cầu bài toán, Technical Requirements, Submission Instructions và Code Quality Expectations (correct results, clean code không dead code hay code bị comment, error handling, performance awareness, tests, documented decisions), cùng PROMPTS.md.
5. Với mỗi vấn đề, ghi rõ file:dòng, hậu quả cụ thể và cách tái hiện. Phân biệt rõ lỗi bạn đã tái hiện được với điều bạn chỉ nghi ngờ. Không bịa ra lỗi để cho đủ số lượng; nếu một mục không có vấn đề thì ghi là không có.

## Nội dung REVIEW.md (viết bằng tiếng Việt)

1. Kết luận chung: có qua vòng không, điểm ước lượng trên 10, và 2–3 câu lý do.
2. Bảng checklist theo đề: mỗi yêu cầu và tiêu chí một dòng, gồm trạng thái (đạt / chưa đạt / một phần), bằng chứng (file, lệnh đã chạy) và ghi chú.
3. Các vấn đề, xếp theo mức độ: Nghiêm trọng (sai kết quả, crash, thiếu yêu cầu bắt buộc), Quan trọng (người chấm sẽ trừ điểm), Nhỏ (style, câu chữ). Mỗi vấn đề có file:dòng, mô tả, cách tái hiện và gợi ý sửa.
4. Điểm mạnh mà người chấm sẽ ghi nhận.
5. Những câu hỏi người chấm có thể hỏi ứng viên ở vòng phỏng vấn tiếp theo về bài này.
6. Các lệnh bạn đã chạy để kiểm chứng và kết quả tóm tắt, kèm những gì bạn không kiểm chứng được và vì sao.

Khi xong, chỉ báo lại đường dẫn REVIEW.md và kết luận chung. Không sửa gì thêm.
````
