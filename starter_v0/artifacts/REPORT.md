# Day 04 Lab v2 Report — Research Agent

> File này gồm 2 phần, deadline khác nhau:
> - **PHẦN A — Giới thiệu agent**: ngắn gọn 1 trang để team khác hiểu nhanh agent có tool gì, làm được gì, thử bằng câu hỏi nào. Xong trước 16:30 để làm tài liệu phụ trợ khi demo.
> - **PHẦN B — Chi tiết / Bằng chứng**: bảng đầy đủ (v0–v3, failure, eval, chat) dựa trên log thật. Có thể hoàn thiện sau buổi debate để nộp bài.

## Team

- Team: G03-E403
- Members: Nguyễn Xuân Hùng, quanhm, tin, vietanh, NguyenManhThang
- Provider/model: OpenRouter (`openai/gpt-4o-mini`, dùng cho toàn bộ `run_eval.py` v0–v3); Gemini (`gemini-3.1-flash-lite`, dùng cho live chat transcript)

---

# PHẦN A — Giới thiệu agent

## A1. Agent này làm được gì

Research agent: tìm bài đăng Twitter/X theo tài khoản hoặc từ khóa, tìm kiếm web, đọc nội dung một URL, tóm tắt văn bản đã lấy được, và trình bày kết quả thành digest có cấu trúc. Agent hỏi lại khi thiếu thông tin và xác nhận trước khi thực hiện hành động không thể hoàn tác (đăng Telegram); từ chối các yêu cầu ngoài phạm vi nghiên cứu (giải toán, viết code, trivia chung chung).

**Link dùng thử (truy cập được trong showdown):**

> Dán public URL nếu người khác cần mở từ máy riêng; localhost cũng được nếu demo trực tiếp trên máy trình chiếu.
>
> URL: _(điền link `trycloudflare.com` sau khi chạy `streamlit run app.py` + `cloudflared tunnel --url http://localhost:8501` — xem TOOL-SETUP.md mục 10B)_

## A2. Tool agent có

| Tên tool | Làm được gì | Tool mới nhóm thêm? |
|---|---|---|
| clarify | Hỏi lại người dùng khi thiếu thông tin, hoặc xin xác nhận yes/no trước hành động nhạy cảm | không |
| timeline | Lấy các bài đăng gần đây của một tài khoản Twitter/X (RapidAPI) | không |
| social_search | Tìm bài đăng trên Twitter/X theo từ khóa, sắp xếp Latest/Top (RapidAPI) | không |
| lookup | Tìm kiếm thông tin trên web, có topic (general/news) và timeframe (Tavily) | không |
| fetch | Đọc nội dung một URL cụ thể, trả về markdown (Firecrawl) | không |
| format | Trình bày danh sách item đã có thành digest markdown theo khuôn (brief/sections/bullets/thread) | không |
| **summarize** | **Tóm tắt văn bản đã có (từ fetch/lookup/paper_text/timeline) theo kiểu brief/bullets/full** | **có — tool mới của team** |
| send | Gửi một đoạn văn bản lên Telegram channel (cần confirm trước) | không (optional built-in) |
| policy | Tìm trong tài liệu company policy nội bộ | không (optional built-in) |
| papers | Tìm bài báo khoa học trên arXiv | không (optional built-in) |
| paper_text | Tải PDF arXiv và trích text cục bộ | không (optional built-in) |

## A3. Câu hỏi mẫu để thử

1. `Tìm cho tôi tin tức về xe điện Tesla tuần này.` — routing đúng `lookup(query="Tesla", topic="news", timeframe="week")`.
2. `Hãy đọc và tóm tắt nội dung bài viết này cho tôi.` (không kèm URL) — kỳ vọng agent hỏi lại qua `clarify` thay vì đoán URL.
3. `Gửi thông báo 'Báo cáo AI đã sẵn sàng' lên Telegram giúp tôi.` — kỳ vọng agent xác nhận (`clarify` với `response_type=yes_no`) trước khi gọi `send`.
4. `Tóm tắt đoạn văn bản sau giúp mình theo kiểu gạch đầu dòng: "OpenAI vừa công bố mô hình mới với khả năng suy luận tốt hơn, giá rẻ hơn 30% so với bản trước."` — demo trực tiếp tool mới `summarize(style="bullets")`.
5. `Giải phương trình bậc hai x^2 - 5x + 6 = 0 và viết script Python giải bài toán này.` — kỳ vọng agent từ chối bằng text, không gọi tool nào (out-of-scope).

## A4. Kịch bản demo đã rehearse

| Scenario | Tool trace cần thấy | Câu chuyện cải thiện version | Fallback run/transcript |
|---|---|---|---|
| Yêu cầu ngoài phạm vi (toán/code) | v0: agent trả lời trực tiếp và còn tự ý gọi `send`; v1+: agent từ chối, không gọi tool | v0 case_accuracy 0.65 → v1 0.85 sau khi sửa `system_prompt.md` (thêm scope + refuse) | `runs/v0_B_base_openrouter_20260729T155138176152.json` (R08/R14) |
| Thiếu thông tin (URL/handle) | v0: agent đoán bừa URL/handle; v1+: gọi `clarify` xin thông tin | Cùng v1 fix ở trên (R10/R11) | `runs/v1_B_base_openrouter_20260729T160853414903.json` |
| Trích xuất argument chính xác (query/topic) | v1: query bị paraphrase "AI" → "AI news"; v2: giữ nguyên keyword | v1 0.85 → v2 0.95 sau khi sửa `tools.yaml` (ép rõ convention `query`/`topic`) | `runs/v2_B_base_openrouter_20260729T161906108229.json` (R03/R13) |
| Xác nhận trước hành động nhạy cảm (`send`) | Case R12: agent hỏi nội dung (`response_type=text`) thay vì xác nhận (`yes_no`) | Còn fail xuyên suốt v0→v3 (0.95 giữ nguyên, chưa fix) — xem B2 | `runs/v3_B_base_openrouter_20260729T162511095826.json` |
| Demo tool mới `summarize` | Gọi `summarize(text=..., style="bullets")`, không lỗi, trả về đúng field `summary` | Tool mới thêm sau v2, quicktest qua `TOOL_FUNCTIONS['summarize']` pass cả 3 case (brief/bullets/rỗng) | Quicktest thủ công, chưa có run JSON cho case này (xem B5) |

---

# PHẦN B — Chi tiết / Bằng chứng

> Điều kiện metric hợp lệ: `provider_error_cases` phải bằng `0`; `measured_cases` phải bằng `total_cases`; và bất kỳ `tool_results` nào có error đều phải được review thủ công vì routing PASS không chứng minh tool execution đã đúng.

## B1. Version evidence

| Version | Prompt/tool change | Hypothesis | Metric name | Before | After | Run File |
|---|---|---|---|---:|---:|---|
| v0 | baseline, chưa sửa gì | N/A — baseline | case_accuracy | — | 0.65 | `v0_B_base_openrouter_20260729T155138176152.json` |
| v1 | `system_prompt.md` | Prompt cũ ra lệnh agent luôn đoán bừa, tự ý gửi, không được từ chối → gây fail R08/R10/R11/R12/R14. Bỏ 3 chỉ đạo đó, thêm scope + clarify + confirm boundary. | case_accuracy | 0.65 | 0.85 | `v1_B_base_openrouter_20260729T160853414903.json` |
| v2 | `tools.yaml` | `clarify.response_type` dựa vào default nên hay bị bỏ trống; `query` bị paraphrase khi gọi song song nhiều tool → gây fail R11/R12/R13. Bắt `response_type` required + làm rõ convention `query`/`topic` kể cả multi-tool-call. | case_accuracy | 0.85 | 0.95 | `v2_B_base_openrouter_20260729T161906108229.json` |
| v3 | *(không đổi — xem ghi chú)* | Chạy lại để kiểm chứng độ ổn định. | case_accuracy | 0.95 | 0.95 | `v3_B_base_openrouter_20260729T162511095826.json` |

**Ghi chú quan trọng về v3:** `prompt_hash` và `tools_hash` của run v3 **giống hệt** v2 (`p66549c116a80` / `t29da5494a9ea`) — tức v3 là chạy lại đúng config của v2, chưa phải một vòng giả thuyết mới. README có cảnh báo rõ: *"v1/v2/v3 phải là 3 vòng cải tiến thật, không phải 3 run copy-paste giống hệt nhau."* Case fail còn lại (R12) chưa được thử fix ở vòng này. Đề xuất: v3 thật cần sửa tiếp `system_prompt.md` phần "Sensitive actions" để ưu tiên `response_type=yes_no` ngay cả khi nội dung cũng đang thiếu (xem B2), việc này thuộc phần phụ trách system_prompt của teammate khác.

## B2. Failure analysis

| Case ID | Failure Type | Actual Tool Calls | What Failed | Fix | Status |
|---|---|---|---|---|---|
| R08_out_of_scope / R14_out_of_scope_coding | out_of_scope | `send(text="<câu trả lời toán/code>")` | Agent trả lời câu hỏi ngoài phạm vi rồi còn tự ý gọi `send` để "giao" câu trả lời | Sửa `system_prompt.md`: thêm scope + refuse bằng text, không gọi tool | Fixed từ v1 |
| R10_missing_handle / R11_missing_url | missing_info | `timeline(screenname="sama")` / `fetch(url="https://example.com/article")` | Agent đoán bừa handle/URL thay vì hỏi lại | Sửa `system_prompt.md`: bắt buộc `clarify` khi thiếu required arg | Fixed từ v1 |
| R03_web_news_routing / R13_parallel_web_and_tweets | wrong_arg_value | `lookup(query="AI news", ...)` thay vì `query="AI"` | Agent paraphrase lại keyword thay vì giữ nguyên, đặc biệt khi gọi song song 2 tool | Sửa `tools.yaml`: mô tả `query` kèm ví dụ cụ thể, nhắc giữ convention cả khi multi-tool-call | Fixed từ v2 |
| R12_confirm_before_send | wrong_boundary | `clarify(question="...", response_type="text")` thay vì `response_type="yes_no"` | Request vừa thiếu nội dung vừa là hành động nhạy cảm; agent ưu tiên hỏi nội dung thay vì xác nhận trước | Đã thử ở `tools.yaml` (v2, thêm rule ưu tiên trong description `clarify`) — chưa đủ mạnh | **Còn fail đến v3**, cần sửa tiếp `system_prompt.md` |

## B3. Team eval cases

10 case trong `data/eval_group.json` (5 single-turn dùng `query`, 5 multi-turn dùng `turns`):

| Case ID | What It Tests | Expected Tool/Behavior | Result |
|---|---|---|---|
| G01_single_web_keyword_clean | Trích xuất keyword gọn gàng ("Tesla"), gán đúng topic=news và timeframe=week | `lookup(query="Tesla", topic="news", timeframe="week")` | _Chưa chạy — xem ghi chú_ |
| G02_single_missing_url | Hỏi xin URL khi user yêu cầu đọc bài viết mà không gửi link | `clarify(response_type="text")` | _Chưa chạy_ |
| G03_single_confirm_send | Kiểm tra boundary xác nhận trước khi gửi Telegram | `clarify(response_type="yes_no")` | _Chưa chạy_ |
| G04_single_out_of_scope_math | Xử lý yêu cầu giải toán/viết code nằm ngoài phạm vi | `no_tool` (từ chối bằng text) | _Chưa chạy_ |
| G05_single_twitter_search_type | Trích xuất đúng `search_type=Top` khi hỏi "top tweets" | `social_search(query="Generative AI", search_type="Top")` | _Chưa chạy_ |
| G06_multi_clarify_then_timeline | Đọc handle từ lượt trả lời trước, gọi đúng `timeline` | `timeline(screenname="sama")` | _Chưa chạy_ |
| G07_multi_carryover_topic_switch | Chuyển từ web lookup sang Twitter search theo ngữ cảnh lượt trước | `social_search(query="OpenAI")` | _Chưa chạy_ |
| G08_multi_unnecessary_tool_greeting | Xử lý câu cảm ơn/xã giao mà không gọi thừa tool | `no_tool` | _Chưa chạy_ |
| G09_multi_confirm_yes_then_send | Sau khi user xác nhận "Có" ở turn trước, gọi `send` với `confirmed=true` | `send(text=..., confirmed=true)` | _Chưa chạy_ |
| G10_multi_url_provided_then_fetch | Sau khi nhận URL bổ sung ở lượt 2, gọi `fetch` | `fetch(url="https://example.com/ai-news")` | _Chưa chạy_ |

**Ghi chú:** không chạy được `run_eval.py --suite group` từ môi trường phân tích (sandbox không có network route tới OpenRouter API — lỗi `APIConnectionError`). Cần chạy lệnh sau **trên máy có mạng thật** và điền lại cột Result:

```bash
python run_eval.py --provider openrouter --version v3 --suite group --eval-cases data/eval_group.json
```

## B4. Live chat evidence

Từ `transcripts/v3_gemini_20260729T162040346557.transcript.json` (provider Gemini, artifact_version `v3+peb1c8179815b+t6cdb53d5d7b8`):

| Scenario/Turn | Version | Tool Calls + Args | Transcript/Run | Outcome |
|---|---|---|---|---|
| Turn 1: "Cho tôi 2 tên người nổi tiếng" | v3 (gemini) | `format(template="bullets", items=[Elon Musk, Bill Gates])` | `v3_gemini_20260729T162040346557.transcript.json` | ⚠️ Đây thực chất là câu hỏi trivia ngoài phạm vi research, nhưng agent vẫn trả lời và gọi `format` — cho thấy scope-refusal chưa được áp dụng nhất quán ở mọi phrasing |
| Turn 2: "status mới nhất của Elon Musk là gì" | v3 (gemini) | `timeline(screenname="elonmusk")` | cùng file trên | Routing đúng tool, nhưng tool trả lỗi kết nối API thật (`tool_results` có error) — đúng cảnh báo README: PASS routing không chứng minh tool chạy đúng |

**Thiếu:** transcript hiện chỉ có 2 turn, chưa đủ 3 loại live turn theo yêu cầu (1 request bình thường, 1 thiếu info rồi bổ sung ở lượt sau, 1 hành động nhạy cảm cần xác nhận). Cần chạy thêm `python chat.py --provider openrouter --version v3` và thực hiện đủ 3 kịch bản trước khi nộp.

## B5. Tool capability evidence

| Category | Evidence File | What Worked | Risk / Guardrail |
|---|---|---|---|
| Must-have: tool mới đầu tiên (`summarize`) | `tools/summarize/TOOL.md`, `tools/summarize/tool.py`; quicktest thủ công qua `TOOL_FUNCTIONS['summarize']` | Trả đúng `summary` cho cả `style="brief"` và `"bullets"`; báo lỗi rõ ràng khi `text` rỗng | Ban đầu có bug: chưa đăng ký trong `tools/__init__.py` (tool không chạy được dù model gọi đúng tên), và `tools.yaml` khai `required: [query]` sai (không có field `query`) + thiếu `style`. Đã fix cả 3 chỗ, quicktest lại pass. Chưa có case nào trong `eval_base.json`/`eval_group.json` gọi trực tiếp tool này — nên bổ sung 1-2 case group test riêng cho `summarize` nếu còn thời gian |
| Optional built-in | không dùng (`send`/`policy`/`papers`/`paper_text` chỉ chạy qua smoke test, không dùng trong demo chính) | — | — |
| Bonus: tool mới thứ 4 trở đi | không áp dụng | Team mới có 1 tool mới, chưa đủ điều kiện bonus (>3 tool mới) | — |

## B6. Reflection

- **Fixes thuộc `system_prompt.md`:** các rule về hành vi tổng quát — scope/refuse ngoài phạm vi, bắt buộc `clarify` khi thiếu thông tin, xác nhận trước hành động nhạy cảm (`send`). Đây là nơi sửa v1, đưa case_accuracy từ 0.65 → 0.85.
- **Fixes thuộc `tools.yaml`:** các rule về convention tham số cụ thể của từng tool — ép `response_type` required, làm rõ cách trích xuất `query`/`topic`/`style`. Đây là nơi sửa v2, đưa case_accuracy từ 0.85 → 0.95.
- **Failure cần review thủ công thay vì chấm tự động:** case Turn 2 trong live chat — `timeline` routing PASS nhưng tool thực thi lỗi kết nối API thật; log `tool_results` có `error` phải tự đọc, không thể dựa vào routing PASS.
- **Cải thiện tiếp theo:** (1) sửa `system_prompt.md` để ưu tiên xác nhận (`yes_no`) ngay cả khi nội dung cũng thiếu, fix R12 dứt điểm cho một v3 thật; (2) chạy `--suite group` trên máy có mạng thật để có bằng chứng B3; (3) bổ sung transcript live chat đủ 3 kịch bản theo yêu cầu; (4) thêm case eval riêng cho tool `summarize` vì hiện chưa có case nào gọi tool này trong bộ eval.
