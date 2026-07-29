# CHAT-14 — AI Agent Voice-to-text & Tóm tắt tin nhắn thoại
## Ý tưởng tính năng khác biệt

---

## 0. Vấn đề của bản mô tả gốc

Mô tả đề tài hiện tại (STT → tóm tắt → trích task → hỏi đáp) là **đúng nhưng phổ biến**. Nếu chỉ làm đúng phần "Cơ bản + Nâng cao", sản phẩm sẽ trông giống một wrapper quanh Whisper + GPT-4o-mini. Hội đồng/giảng viên sẽ hỏi ngay: *"Cái này khác gì tính năng transcribe có sẵn của Zalo/Messenger/Telegram?"*

**Ba chỗ để tạo khác biệt thật:**

1. **Tiếng Việt nói thật** — số đếm, ngày giờ, tiếng lóng, code-switching, giọng vùng miền. Đây là chỗ các tool quốc tế yếu nhất và là lợi thế sân nhà rõ ràng nhất.
2. **Tính agentic thật** — không chỉ tóm tắt một chiều, mà lập kế hoạch, tự nhận biết chỗ mình không chắc, hỏi lại, và hành động có xác nhận.
3. **Grounding (căn cứ)** — mọi thứ agent nói ra đều truy ngược được về giây thứ mấy trong audio. Đây là điểm phân biệt sản phẩm "dùng được" với demo LLM.

---

## A. Nhóm trải nghiệm nghe — "không phải đọc cả transcript"

### A1. ⭐ Nghe nhanh (Smart Skim Playback)
**Insight:** Người ta không muốn *đọc* tóm tắt, họ muốn *nghe* nhanh hơn.

Voice 5 phút → agent chọn ra 4–6 đoạn cốt lõi → ghép thành audio 30–40 giây **từ chính audio gốc** (không phải TTS). Người nghe vẫn nghe đúng giọng, đúng ngữ điệu của người gửi, chỉ mất 1/8 thời gian.

- **Cách làm:** LLM trả về list `[(start, end, lý do)]` từ transcript có timestamp → ffmpeg concat + crossfade 100ms.
- **Độ khó:** Trung bình. **Wow factor: rất cao** — dễ demo, ai cũng hiểu ngay giá trị.

### A2. Transcript có "bản đồ nhiệt"
Thanh timeline tô màu theo mật độ thông tin: đoạn nào chỉ chào hỏi/ậm ừ → xám nhạt; đoạn có số liệu, deadline, quyết định → đậm. Click thẳng vào đoạn đậm để nghe.

- **Cách làm:** chấm điểm từng câu (có thực thể? có số? có động từ mệnh lệnh?) — làm được bằng rule + LLM scoring, rẻ.

### A3. Tóm tắt cá nhân hóa theo người nghe
Cùng một voice trong nhóm 5 người, mỗi người nhận một tóm tắt khác nhau: "**Việc của bạn:** gửi báo giá trước thứ 5" thay vì tóm tắt chung chung. Ai không được nhắc tên thì thấy "Không có việc cho bạn — 15 giây, đọc lướt là đủ."

---

## B. Nhóm tiếng Việt sâu — lợi thế sân nhà

### B1. ⭐ Chuẩn hoá cách nói của người Việt (Vietnamese Normalizer)
Đây là **module đáng giá nhất về mặt kỹ thuật** và gần như không tool nào làm tốt.

| Người nói | STT thô cho ra | Sau khi chuẩn hoá |
|---|---|---|
| "hai trăm rưỡi" | hai trăm rưỡi | 250 |
| "5 củ" / "2 lít" | năm củ | 5.000.000 đ |
| "bảy giờ kém mười lăm" | bảy giờ kém 15 | 06:45 |
| "mùng 3 tháng sau" | mùng ba tháng sau | 03/09/2026 |
| "thứ 5 tuần này" | thứ năm tuần này | 30/07/2026 |
| "chốt đơn 3 thùng loại to" | — | SP: loại to, SL: 3 thùng |

- **Cách làm:** tầng rule-based (regex + từ điển) chạy trước, LLM chỉ xử lý phần rule không bắt được → vừa chính xác vừa rẻ. Neo mọi mốc thời gian tương đối vào `timestamp` lúc gửi tin nhắn.
- **Đây là chỗ nên viết test case đàng hoàng** — rất dễ chứng minh "trước / sau" khi bảo vệ.

### B2. Từ điển ngữ cảnh theo hội thoại (Contextual Biasing)
Whisper hay nghe sai tên riêng: "anh Tuấn" → "anh Toán", "Bình Dương" → "bình thường". 

Giải pháp: gom tên thành viên trong nhóm chat + các danh từ riêng đã xuất hiện trong lịch sử chat → nhét vào `initial_prompt` của Whisper. **Chi phí ~0, giảm WER trên danh từ riêng rất rõ.** Rồi làm thêm bước hậu kiểm: fuzzy-match từ trong transcript với từ điển này, sửa lại nếu độ tương đồng cao.

### B3. Xử lý code-switching Việt–Anh
Người Việt nói: *"deadline con task đấy là thứ 6, nhớ check lại cái file rồi confirm với client."* Whisper hay phiên âm sai thành "đét lai", "chếch". Cần từ điển thuật ngữ công việc + bước sửa lỗi phiên âm.

### B4. Nhận diện giọng vùng miền → định tuyến model
Phân loại nhanh giọng Bắc/Trung/Nam ở 5 giây đầu → chọn prompt/model phù hợp, hoặc cảnh báo "giọng Trung, độ chính xác có thể thấp hơn". Giọng Trung là điểm yếu lớn nhất của mọi STT tiếng Việt — **nêu ra được vấn đề này đã là điểm cộng.**

---

## C. Nhóm agentic thật sự

### C1. ⭐⭐ Trích xuất có căn cứ (Grounded Extraction)
**Đây là tính năng quan trọng nhất về mặt học thuật.**

Mọi task / số liệu / kết luận agent trích ra đều gắn `(start_ms, end_ms)` của câu nguồn. Trên UI hiện icon 🔊 — click là nghe lại đúng câu đó. Nếu agent không tìm được căn cứ audio, nó **không được phép** xuất ra mục đó.

- **Vì sao ăn tiền:** đây là cơ chế chống hallucination cụ thể, đo được, chứ không phải "chúng em có prompt cẩn thận".
- **Cách làm:** structured output bắt buộc trường `evidence_span`; validator đối chiếu span với transcript, span không khớp → loại bỏ hoặc retry.

### C2. ⭐ Vùng nghi ngờ & agent chủ động hỏi lại
Whisper trả về `avg_logprob` / `no_speech_prob` theo từng segment. Segment có confidence thấp → tô vàng trong transcript, và agent **chủ động nhắn**:

> "Đoạn 1:23 nghe không rõ, mình đoán là *'gửi báo giá cho bên Hoà Phát'* — có đúng không ạ?"

Đúng ràng buộc **human-in-the-loop** đề bài yêu cầu, và biến điểm yếu (STT sai) thành tính năng.

### C3. Vòng đời task, không chỉ trích task
Đa số nhóm dừng ở "trích ra task". Đi xa hơn:

- Task đã trích → chờ user xác nhận → vào danh sách.
- Voice sau đó có câu *"cái báo giá anh gửi rồi nhé"* → agent tự đề xuất **đóng task** đó.
- Task quá hạn chưa đóng → nhắc lại.

Đây là chỗ dùng **memory hội thoại** đúng nghĩa, không phải chỉ nhét lịch sử vào prompt.

### C4. Hỏi–đáp xuyên kho voice có trích dẫn audio
*"Hồi trước anh Nam báo giá bao nhiêu?"* → RAG trên pgvector toàn bộ voice của hội thoại → trả lời **kèm nút phát lại** đoạn audio gốc. Trích dẫn bằng âm thanh thuyết phục hơn trích dẫn bằng text rất nhiều.

### C5. Voice → biểu mẫu (Voice-to-Artifact)
Chọn "khuôn" đầu ra và agent điền vào:

- Voice họp → **biên bản họp** (quyết định / việc / người phụ trách / hạn).
- Voice khách đặt hàng qua Zalo → **bảng đơn hàng** (mặt hàng, SL, đơn giá, địa chỉ giao).
- Voice bàn giao ca → **checklist**.

Use case bán hàng qua Zalo rất "Việt Nam" và cực dễ kể chuyện khi demo.

### C6. Soạn sẵn câu trả lời
Sau khi tóm tắt, agent đề xuất 3 câu trả lời ngắn để user chỉ việc chọn và gửi (có sửa được). Kèm tuỳ chọn **trả lời bằng voice** qua TTS tiếng Việt — khép kín vòng "voice vào, voice ra".

---

## D. Nhóm tin cậy & riêng tư

### D1. Che thông tin nhạy cảm tự động
Transcript tự động che số điện thoại, số CCCD, số tài khoản: `09xx xxx 789`. Bản đầy đủ chỉ hiện khi user bấm "hiện". Đề bài đã nêu ràng buộc riêng tư — làm cái này là trả lời trực tiếp.

### D2. Vòng đời audio rõ ràng
- Audio thô tự xoá sau N giờ (mặc định 24h), chỉ giữ transcript + embedding.
- **Không lưu voiceprint** — diarization chỉ gán nhãn "Người nói 1/2" trong phạm vi một file, không định danh xuyên file.
- Có chế độ "voice nhạy cảm": ép chạy PhoWhisper self-host, không gửi ra API bên ngoài.

Nêu rõ trade-off này trong báo cáo → thể hiện tư duy kỹ sư, không chỉ tư duy sinh viên làm bài tập.

### D3. Nhãn "AI có thể sai"
Mọi output đều gắn mức độ tin cậy (Cao/Trung bình/Thấp) tính từ confidence STT + độ chắc chắn của extraction. Task confidence thấp thì **bắt buộc** phải xác nhận thủ công.

---

## E. Nhóm chi phí & vận hành

### E1. ⭐ Định tuyến theo tầng (Cascade Routing)
Không phải voice nào cũng cần model to:

| Điều kiện | Xử lý |
|---|---|
| < 15 giây | faster-whisper `small` local, không tóm tắt (transcript là đủ ngắn) |
| 15s – 2 phút | faster-whisper `medium` + tóm tắt bằng GPT-4o-mini |
| > 2 phút | `large-v3` / PhoWhisper + tóm tắt phân đoạn (map-reduce) |

Cộng thêm: **VAD cắt khoảng lặng trước khi gửi STT** — thực tế giảm 20–40% thời lượng phải trả phí. Và **cache theo hash audio** — cùng một voice forward nhiều nơi thì chỉ transcribe một lần.

Có dashboard chi phí thật (đ/phút, tổng tháng) → phần "cảnh báo chi phí STT" trong đề bài được làm đến nơi đến chốn.

### E2. Streaming transcript
Dùng WebSocket đẩy transcript ra dần trong lúc còn đang xử lý, thay vì bắt user chờ spinner. Voice 3 phút mà chờ 20 giây im lặng là trải nghiệm tệ. Kỹ thuật không khó nhưng **cảm giác demo khác hẳn.**

---

## F. Bảng ưu tiên

| Tính năng | Tác động | Công sức | Ưu tiên |
|---|---|---|---|
| C1. Trích xuất có căn cứ | Rất cao | Trung bình | **Làm ngay** |
| B1. Chuẩn hoá tiếng Việt | Rất cao | Trung bình | **Làm ngay** |
| A1. Nghe nhanh | Rất cao | Trung bình | **Làm ngay** |
| C2. Vùng nghi ngờ + hỏi lại | Cao | Thấp | **Làm ngay** |
| B2. Từ điển ngữ cảnh | Cao | Thấp | **Làm ngay** |
| E1. Cascade + VAD + cache | Cao | Thấp | **Làm ngay** |
| D1/D2. Che PII + vòng đời audio | Trung bình | Thấp | Nên có |
| C5. Voice → biểu mẫu | Cao | Trung bình | Nên có |
| C4. Hỏi đáp có trích dẫn audio | Cao | Cao | Nên có |
| E2. Streaming | Trung bình | Trung bình | Nên có |
| C3. Vòng đời task | Cao | Cao | Nếu còn thời gian |
| A3. Tóm tắt cá nhân hoá | Trung bình | Trung bình | Nếu còn thời gian |
| C6. Trả lời bằng voice | Trung bình | Thấp | Nếu còn thời gian |
| B4. Giọng vùng miền | Trung bình | Cao | Nêu trong báo cáo |

---

## G. Ba hướng định vị — chọn 1

**Hướng 1 — "Nghe 5 phút trong 30 giây"** *(dễ demo nhất)*
Trục chính: A1 + A2 + C1 + E1. Câu chuyện gọn, wow ngay giây đầu tiên. Rủi ro: hơi mỏng về phần "agent".

**Hướng 2 — "Voice message tiếng Việt, hiểu đúng từng con số"** *(chắc về kỹ thuật nhất)*
Trục chính: B1 + B2 + B3 + C1 + C2. Có số liệu WER trước/sau để chứng minh. Đây là hướng dễ được điểm cao ở phần đánh giá kỹ thuật, và khó bị hỏi "khác gì Zalo".

**Hướng 3 — "Trợ lý chốt đơn qua voice"** *(có mùi sản phẩm thật nhất)*
Trục chính: C5 + B1 + C3 + D1. Nhắm nhóm bán hàng online — người nhận hàng chục voice đặt hàng mỗi ngày. Có người dùng thật để phỏng vấn, có bài toán tiền bạc rõ ràng.

> **Gợi ý:** lấy **Hướng 2 làm lõi kỹ thuật** + **A1 làm điểm demo** — vừa chắc vừa đẹp.

---

## H. Kịch bản demo 5 phút

1. **(0:00)** Gửi vào một voice 4 phút thật — giọng nói nhanh, có tiếng ồn nền, có số tiền và ngày tháng nói kiểu Việt. Bấm phát → để hội đồng nghe 15 giây và tự thấy "dài quá".
2. **(0:30)** Transcript hiện dần theo thời gian thực, có bản đồ nhiệt.
3. **(1:15)** Bấm **"Nghe nhanh"** → 35 giây, nghe đủ ý. *Đây là khoảnh khắc wow.*
4. **(2:00)** Bảng trích xuất: 3 task + 2 con số. Click 🔊 một task → phát đúng câu gốc. *Chứng minh không bịa.*
5. **(2:45)** Chỉ vào một đoạn vàng → agent hỏi lại "chỗ này nghe không rõ, có phải là…?" → xác nhận → transcript tự sửa.
6. **(3:30)** Hỏi: *"tháng trước anh ấy báo giá bao nhiêu?"* → trả lời + phát lại đoạn audio cũ.
7. **(4:15)** Mở dashboard chi phí: "voice này tốn 340đ, tiết kiệm 38% nhờ cắt khoảng lặng."
8. **(4:45)** Một slide về quyền riêng tư: audio thô đã xoá, số điện thoại đã che.

---

## I. Chỉ số cần đo (đừng chỉ đo WER)

| Chỉ số | Cách đo |
|---|---|
| **WER tổng thể** | Bộ test tự thu 30–50 voice thật + FLEURS-vi / Common Voice vi |
| **WER trên danh từ riêng** | Đo riêng — đây là chỗ B2 tạo khác biệt |
| **Độ chính xác chuẩn hoá số/ngày** | Bộ 100 câu tự tạo, đo exact-match |
| **F1 trích task** | So với nhãn người gán — chỉ số này quan trọng hơn WER |
| **Tỷ lệ bịa (hallucination)** | % mục trích xuất không có `evidence_span` hợp lệ |
| **Độ trễ** | Thời gian tới token transcript đầu tiên; tổng thời gian cho voice 3 phút |
| **Chi phí** | đ/phút audio, trước và sau tối ưu |
| **Tỷ lệ nén nghe** | Thời lượng bản "nghe nhanh" / bản gốc, kèm khảo sát "có đủ ý không?" |

---

## J. Rủi ro & cách xử lý

| Rủi ro | Xử lý |
|---|---|
| Whisper bịa chữ khi audio im lặng/nhiễu | VAD lọc trước; chặn theo ngưỡng `no_speech_prob`; chặn segment lặp lại |
| Giọng Trung / nhiều người nói chồng nhau | Nêu rõ giới hạn; cảnh báo cho user; đo riêng để chứng minh đã khảo sát |
| Chi phí GPU vượt dự kiến | Cascade routing + cache + giới hạn thời lượng/ngày mỗi user |
| Diarization sai người nói | Chỉ dùng nhãn tương đối "Người nói 1/2"; cho phép user đổi tên thủ công |
| Không có dữ liệu test thật | Tự thu 30–50 voice từ bạn bè trong nhóm, gán nhãn tay — 1 buổi là xong, và là tài sản của đồ án |
