---
name: summarize
track: team
kind: llm
provider: local
inputs:
  - text
  - style
outputs:
  - summary
side_effect: false
---

# summarize

Tóm tắt văn bản đã có.

## Khi nào dùng

- Sau fetch
- Sau paper_text
- Sau lookup
- Sau timeline

## Không dùng

- Không tìm kiếm
- Không đọc URL
- Không gửi Telegram

## Input

text
style

## Output

summary