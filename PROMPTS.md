# PROMPTS

Raw prompts sent to the AI coding assistant (Claude Code), in order, unedited.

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
