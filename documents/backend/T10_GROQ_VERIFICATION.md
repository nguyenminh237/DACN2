# Kiểm chứng T10 bổ sung — Groq adapter

Ngày28/11/2026. Backend `backend_app/`, Boot3.2.3/Java21, MySQL8.0.36 Testcontainers. Đây là tích hợp transport thật vào code; upstream trong tests là HTTP server giả cục bộ. **Chưa gọi Groq Cloud thật, chưa kiểm chứng chất lượng nhận diện tiếng Việt.** Không đọc/ghi `.env` hoặc ghi thử lên database dev. Không có Git repository nên không có Git diff/commit.

## Lệnh và kết quả

- `./mvnw.cmd -q -DskipTests compile`: PASS, chỉ chứng minh compile.
- `./mvnw.cmd '-Dtest=GroqVoiceParserClientTest' test`: PASS14tests,0failures/errors/skipped; log `backend_app/target/t10-groq-unit.log`.
- `./mvnw.cmd '-Dit.test=VoiceFlowIT,VoiceStubIT,GroqVoiceFlowIT' verify`: BUILD SUCCESS,30Surefire +18Failsafe =48tests,0failures/errors/skipped,1phút30giây; log `backend_app/target/t10-groq-verify.log`.
- Full `./mvnw.cmd verify`: **BUILD SUCCESS214tests =30Surefire +184Failsafe,0failures/errors/skipped**, 03:58 min; log `backend_app/target/t10-groq-full-verify.log`, XMLcộnglạikhớp, summary `target/t10-groq-test-summary.json`.
- `npm.cmd run generate` và `npm.cmd run check` tại contracts: PASS OpenAPI3.0.3/31operations/66schemas,606valid probes,27invalid rejected, generated TS khớp, tsc strict/noEmit.
- `npm.cmd run check:voice-groq-runtime`: PASS5samples từ real backend HTTP + real adapter + synthetic upstream. Không phải response nhận từ Groq Cloud.
- So sánh toàn bộ OpenAPI trước/sau, bỏ duy nhất description/x-implementation-status/x-deferred-decisions: shape bằng nhau, version1.1.0. Snapshot1.0.0 giữ nguyên. Tooling kiểm tương thích snapshot cũng PASS.

Docker ban đầu chưa bật: `docker info` trả lỗi missing dockerDesktopLinuxEngine pipe. Đã mở Docker Desktop hidden, engine28.3.2 sẵn sàng; các tests sau đó dùng database biệt lập. Đây là preflight chưa sẵn sàng, không có lần Maven verify thất bại bị bỏ qua trong lượt Groq này. Không reset volume hoặc dừng app khác.

## Bằng chứng hành vi

`GroqVoiceParserClientTest`14tests sử dụng HttpServer127.0.0.1 cổng ngẫu nhiên và synthetic key:

- Multipart STT model/language=vi/audio; POSTchat với strict json_schema và context tối thiểu; transcriptSTT giữ nguyên, JSON qua VoiceDraftPolicy tạo READY bằng hint.
- Empty speech không gọi LLM; thiếu/sai kiểu/JSON transcript, transcript4001characters, response>128KiB bị từ chối.
- STT401 và LLM500 →safe502; không echo upstream body/key. Upstream429 ở mỗi bước →429/RATE_LIMITED, Retry-After5giây gợi ý. Không tự retry.
- Completion bị cắt (finish_reason=length), refusal, choices rỗng, code fence/malformed JSON, transcript do LLM giả mạo bị từ chối.
- Không theo redirect, transport timeout →504, không chạy LLM sau lỗi STT.
- Factory chọnstubmặcđịnh/groqexplicit, unknownprovider/thiếukey/placeholder fail bằng thông báo không chứa giá trị key. Context tự đóng HTTP client.

`GroqVoiceFlowIT`1test HTTP/MySQL thực, primary Groq client gọi server giả qua transportHTTP:

- Register/login/tạo vífixture300000; uploadWAV+ownedhint →200READY/amount50000/transcript tiếng Việt.
- Không hint →200NEEDS_INPUT, không tự chọn ví duy nhất; STT rỗng →UNKNOWN/NEEDS_INPUT.
- LLM401 →502safe, STT429 →429. Tổng8upstreamcalls cho5requestbackend, không retry.
- Sau mọi parse/error: không transaction/transfer/goal/entry, không thêm idempotency, số dư300000 giữ nguyên. Ghi5sanitizedsamples tại `target/t10-groq-http-examples.json` (không audio/key/token).

T10 cũ VoiceFlowIT16/VoiceStubIT1 và6WAVunit vẫn PASS: owner/hint/strictmultipart/413/415/content/duration, NEEDS_INPUT/UNSUPPORTED/TRANSFER/missing/category/date/foreignIDs, malformedprovider, timeout, slots/recovery, khôngfinancialwrites/khônggiữtransaction, privacylog. Tests profile épstub để môi trường local không vô tình chọn provider thật; provider giả chỉ nằm trong src/test.

## Giới hạn nghiệm thu

- Không có real Groq key/model/quota/network smoke trong phiên này; chưa chứng minh số tiền/tên ví/ngày được nghe và suy luận đúng trên audio thật. Test giả đảm bảo wiring/schema/error/no-ledger, không đảm bảo khả năng AI.
- Chưa test recorder React Native/Android hoặc người dùng tự bấm Swagger, staging/máy thứ hai, benchmark latency/accuracy/quota/cost. Model khác phải hỗ trợ strict structured outputs; chưa có fallback JSON mode.
- WAV subset giữ nguyên; nhiều recorder mặc địnhM4A phải cấu hình/chuyển trước. Audio/transcript/context ví được gửi Groq khi bật provider thật; backend không log/lưu chúng trong DB nghiệp vụ.
- Timeout chungcancel interrupt, HTTP request/connect timeout và shutdown client; không phải cam kết provider ngừng tính phí khi backend timeout.
- Không migration/pom/dependency mới, không tự đổi financialcontract hoặc ghi tiền khi parse. Không làm T11/pipeline tự train.

Hướng dẫn người dùng tự cấu hình/test: [T10_GROQ.md](T10_GROQ.md).

Kiểm tra bổ sung cuối: runtime72voicepolicy/1defaultstub/5Groqadapter và hồi quy113auth/128wallet/239transaction/252transfer/344saving/153report khớp contract1.1.0. JARchứa OpenAPI hiện hành +schema Groq, không testclients/config. validate_docs.py PASS39Markdown/link/UTF8/POM/fixtures; không thay thế Maven/npm hoặc smoke GroqCloud.
