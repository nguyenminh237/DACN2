# DACN2 — Ứng dụng quản lý tài chính cá nhân

Backend thực tế ở `backend_app/`: Spring Boot3.2.3, Java21, Maven Wrapper, MySQL8.0.36 qua Docker. Mobile định hướng ReactNative/TypeScript; chưa có source mobile trong workspace này.

Repo dùng chung: https://github.com/nguyenminh237/DACN2. Bạn frontend bắt đầu từ [hướng dẫn clone và chạy trên máy riêng](documents/backend/GITHUB_HANDOFF.md). Mỗi máy tạo `.env`, database và tài khoản local riêng; có thể dùng voice stub, chưa cần Groq key hoặc deploy trả phí.

T11 hiện IN_PROGRESS: backend/demoDockerlocal đã kiểm chứng215tests và63HTTPresponses phủ31operation; chưa URLstaging/Android/GroqCloud thật. Contract1.1.0. PDF/mockup một ví là tài liệu lịch sử; MVP hiện nhiều ví.

- [Trạng thái thực tế](documents/backend/STATE.md), [task](documents/backend/TASKS.md), [quyết định](documents/backend/DECISIONS.md).
- [Chạy backend hiện có](documents/backend/SETUP.md), [demo/bàn giao T11](documents/backend/T11_HANDOFF.md), [bằng chứng T11](documents/backend/T11_VERIFICATION.md).
- [ReactNative handoff](documents/backend/MOBILE_HANDOFF.md), [Groq STT/LLM](documents/backend/T10_GROQ.md), [OpenAPI](documents/backend/contracts/openapi.json).
- [Bộ tài liệu backend](documents/backend/README.md), [quy trình làm việc](documents/backend/VIBE_CODING.md).

Bắt đầu mỗi phiên từ AGENTS.md và đọc checkpoint hiện hành. Không copy template đè ứng dụng, không commit/chia sẻ .env hoặc credentialdemo trong target.
