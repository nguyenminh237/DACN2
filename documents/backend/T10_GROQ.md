# T10 bổ sung — Groq STT → LLM → bản nháp

Ngày28/11/2026, người dùng yêu cầu tích hợp Groq để frontend có luồng ghi âm thật. Đây là phần bổ sung T10, không triển khai T11. Backend thực tế ở `backend_app/`; giữ Spring Boot3.2.3/Java21, contract1.1.0 và WAV PCM16-bit mono16kHz/30giây/10MiB. Xem [STATE](STATE.md) và [kiểm chứng](T10_GROQ_VERIFICATION.md).

## Luồng thực hiện

1. Mobile/Swagger gửi `POST /api/v1/voice/parse`, Bearer JWT, multipart `audio` và `walletId` tùy chọn.
2. Backend kiểm WAV/owner, đọc snapshot ví active/danh mục; kết thúc transaction đọc.
3. Khi `VOICE_PROVIDER=groq`, adapter gửi WAV tới Groq `/openai/v1/audio/transcriptions`, `language=vi`, model mặc định `whisper-large-v3`. Filename gửi cố định `audio.wav`, không gửi tên file gốc hoặc ví/danh mục sang STT.
4. Transcript được đưa cùng referenceDate Việt Nam, timezone, walletHint và danh sách ID/tên ví/code/type/label danh mục tới `/openai/v1/chat/completions`. Model mặc định `openai/gpt-oss-20b`, `response_format=json_schema`, strict=true.
5. Backend gắn transcript STT, kiểm JSON bằng VoiceDraftPolicy hiện có, tự sinh draftId/status/missingFields/warnings. LLM không được thay transcript hoặc tự đánh dấu READY.
6. Frontend hiển thị để người dùng sửa/xác nhận. Chỉ khi xác nhận mới gọi API thu/chi hoặc transfer hiện có. Voice không ghi ledger, idempotency hoặc bản nháp vào DB.

Nếu STT trả text rỗng: không gọi LLM, trả UNKNOWN/NEEDS_INPUT. Điều này chưa đảm bảo nhận diện im lặng hoàn hảo: STT vẫn có thể nhận sai hoặc tạo text không đúng audio. Người dùng phải xem bản nháp.

## Cấu hình cục bộ

Tạo API key trong [Groq Console](https://console.groq.com/keys). Giữ key trong backend, không gửi cho frontend hoặc dán vào Swagger/chat/log. Không cần gửi key cho người hỗ trợ.

Mở **file `.env` đang có bằng editor**, giữ nguyên cấu hình database/JWT và bổ sung/cập nhật mỗi biến một lần:

```dotenv
VOICE_PROVIDER=groq
GROQ_API_KEY=replace_with_your_local_groq_key
GROQ_STT_MODEL=whisper-large-v3
GROQ_LLM_MODEL=openai/gpt-oss-20b
GROQ_REQUEST_TIMEOUT_MILLIS=12000
VOICE_TIMEOUT_MILLIS=30000
VOICE_MAX_CONCURRENT_REQUESTS=2
```

Thay placeholder API key ngay trong editor bằng key của bạn, dạng KEY=value thuần, không dấu nháy. **Không chép `.env.example` đè `.env` đang có.** Script start-local.ps1 nạp `.env`; Spring Boot/Maven thông thường không tự nạp file này. Phải khởi động lại app khi thay cấu hình.

| Biến | Ý nghĩa |
|---|---|
| VOICE_PROVIDER | `stub` mặc định:503, không network; `groq`: gọi thật. Giá trị khác làm startup fail, chưa có `pipeline` |
| GROQ_API_KEY | Bắt buộc khi chọn groq, thiếu/placeholder làm startup fail bằng thông báo không chứa key |
| GROQ_STT_MODEL | Model STT; mặc định whisper-large-v3. Có thể thử whisper-large-v3-turbo khi đo tốc độ/chất lượng |
| GROQ_LLM_MODEL | Model hỗ trợ **strict structured outputs**; đổi model cần kiểm lại tương thích, không tự fallback |
| GROQ_REQUEST_TIMEOUT_MILLIS | Timeout mỗi HTTP request, mặc định12000ms, khoảng1..60000 |
| VOICE_TIMEOUT_MILLIS | Deadline chung của cả STT+LLM, mặc định30000ms, khoảng1..60000. Nếu `.env` cũ có10000, cần cập nhật rõ |
| VOICE_MAX_CONCURRENT_REQUESTS | Slot mỗi JVM, mặc định2, không queue, khoảng1..16 |

Connect timeout5giây; HTTPS Groq cố định, không endpoint tùy ý, không theo redirect, không retry tự động. Response mỗi bước tối đa128KiB, transcript<=4000codepoints, LLM content<=32768chars; context JSON<=65536chars. Giới hạn này bảo vệ bộ nhớ, không phải cam kết token/quota. Khi provider đã xử lý rồi mà kết nối mất, retry từ người dùng có thể phát sinh lượt/chi phí khác; không có idempotency provider.

## Test Swagger từng bước

1. Mở Docker Desktop, chờ engine sẵn sàng; trong terminal chạy:

```powershell
cd D:\Workspace\DACN2\backend_app
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\start-local.ps1 -Port 8081
```

2. Mở http://localhost:8081/actuator/health →200/UP. Health chỉ kiểm ứng dụng/database; không chứng minh Groq key/model/quota hoạt động.
3. Mở http://localhost:8081/swagger-ui/index.html. Login, Authorize bằng accessToken. GET wallets lấy ID ví active, ví dụ BIDV. Token chỉ dùng để gọi backend.
4. Ghi âm câu **“Hôm nay ăn trưa hết năm mươi nghìn”**. Dùng WAV PCM16-bit, mono16000Hz, tối đa30giây. React Native thường ghi M4A/AAC mặc định: frontend phải cấu hình recorder hoặc chuyển đổi sang WAV đúng chuẩn; backend phiên này chưa nhận M4A.
5. Nếu đã cài FFmpeg, chuyển file ghi âm (đường dẫn ví dụ, đổi theo máy):

```powershell
ffmpeg -i .\recording.m4a -ar 16000 -ac 1 -c:a pcm_s16le .\recording.wav
```

FFmpeg là công cụ tùy chọn trên máy, không phải dependency hay lệnh backend tự chạy. File im lặng `target/t10-silence.wav` chỉ thử upload; cần file có lời nói để đánh giá nhận diện.
6. POST voice/parse →Try it out →audio chọn recording.wav →walletId nhập ID ví BIDV →Execute. Mong đợi200 với transcript và draft. Nếu đủ thông tin, actionType=EXPENSE, amount="50000", categoryCode=FOOD, walletId là hint, occurredOn là ngày Việt Nam hiện tại, status=READY. Đây là kỳ vọng kiểm thử, chưa phải kết quả gọi Groq thật đã đo. Model có thể trả NEEDS_INPUT; frontend hiển thị missingFields và cho sửa.
7. GET wallets/transactions trước và sau parse: không đổi số dư, không tự thêm giao dịch.
8. Để xác nhận bản nháp EXPENSE/INCOME, người dùng kiểm tra/sửa form rồi POST transactions với Idempotency-Key UUIDv4 mới:

```json
{
  "walletId": "ID_VI_CUA_BAN",
  "type": "EXPENSE",
  "amount": "50000",
  "categoryCode": "FOOD",
  "occurredOn": "YYYY-MM-DD",
  "note": "Ăn trưa",
  "source": "VOICE"
}
```

Thay ID/ngày bằng giá trị thật từ draft; không gửi draftId/status/missingFields vào API ghi. POST thành công201 mới ghi tiền. TRANSFER dùng POST transfers theo [T07](T07_TRANSFERS.md), không gọi POST transactions và không gửi source nếu contract transfer không nhận.
9. Thử “chuyển một trăm nghìn từ BIDV sang tiền mặt” khi có hai ví: phải là draft TRANSFER với hai ví distinct. Thử câu thiếu số tiền/không rõ ví: cho sửa NEEDS_INPUT; không tự chọn ví đầu tiên. Thử nhiều giao dịch trong một câu: prompt yêu cầu UNKNOWN/UNSUPPORTED, cần kiểm thực tế chất lượng model.

## Đọc lỗi

| HTTP/code | Cách xử lý |
|---|---|
|503 VOICE_UNAVAILABLE|Đang chọn stub; kiểm cấu hình và restart |
|502 AI_PROVIDER_ERROR|Key sai/hết quyền, model không hỗ trợ, upstream5xx, JSON sai/refusal/truncated hoặc vượt giới hạn; backend không echo raw upstream. Kiểm key/model/quota trong Console |
|429 RATE_LIMITED|Backend hết slot hoặc Groq giới hạn. Groq429 dùng Retry-After5giây gợi ý, không phải thời điểm reset quota chính xác; slot đầy dùng1giây |
|504 AI_TIMEOUT|Timeout HTTP hoặc deadline chung; kiểm mạng/hạn mức và cấu hình, không retry vô hạn |
|400/404/413/415|Input/hint/owner/WAV/size theo [T10_VOICE](T10_VOICE.md), chưa gọi Groq nếu validation đầu vào thất bại |
|401|Login/refresh backend; không phải nhập Groq key vào Authorize |

## File và giới hạn

- `voice/client/VoiceProviderConfiguration.java`: chọn một client theo cấu hình; default stub tương thích T10 cũ. `UnavailableVoiceParserClient` chuyển từ component thành object do factory tạo.
- `voice/client/GroqVoiceParserClient.java`: multipart STT → JSON-schema LLM, context tối thiểu, timeout/cancel/response cap, không financial service. Dùng Java21 HttpClient, Jackson có sẵn; không thêm dependency/pom hoặc SDK.
- `src/main/resources/voice/groq-extraction-schema.json`: schema nội bộ LLM, nullable fields, additionalProperties=false; public OpenAPI không đổi shape.
- `VoiceParserGateway`: thêm mapping transport timeout504 và Groq429; lỗi upstream khác safe502.
- `application.properties`/`.env.example`: chọn provider/models/key/limits, không sửa `.env` chứa dữ liệu thật. Profile test ép stub, tránh vô tình gọi Groq từ môi trường máy.
- `GroqVoiceParserClientTest`/`GroqVoiceFlowIT`: HTTP upstream giả chỉ trong test, dùng client Groq thật; không thay thế việc đo Groq thật. Suite T10 cũ vẫn kiểm policy/owner/locks/validation/no-ledger.

Audio gửi sang Groq STT; transcript và ID/tên ví/danh mục gửi Groq LLM. Không gửi password/JWT/owner/balance. Frontend cần giải thích audio được xử lý qua dịch vụ ngoài. Không giữ audio/transcript trong log hoặc DB nghiệp vụ. Servlet có thể có multipart temp file theo vòng đời request như T10.

Chưa xác nhận key/quota/model của tài khoản người dùng, kết nối Groq thật, độ chính xác vùng miền/số tiền, recorder Android, latency/SLA hoặc staging. Không coi test HTTP giả là AI nghe đúng. Phần tiếp theo chỉ thực hiện khi người dùng yêu cầu; không tự làm T11 hoặc pipeline tự train.

Nguồn đã đối chiếu: [Groq STT](https://console.groq.com/docs/speech-to-text), [Structured Outputs](https://console.groq.com/docs/structured-outputs), [Models](https://console.groq.com/docs/models). Model mặc định là lựa chọn triển khai hiện tại, không cam kết miễn phí không giới hạn.
