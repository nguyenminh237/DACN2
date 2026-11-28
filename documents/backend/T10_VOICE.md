# T10 — Voice adapter và stub rõ trạng thái

Checkpoint T10 bổ sung Groq (28/11/2026): đã thêm adapter **STT → LLM → bản nháp**, chọn `VOICE_PROVIDER=groq` và API key cục bộ để dùng; mặc định vẫn `stub`503. Giữ contract1.1.0/WAV PCM16 mono16kHz/30giây/10MiB. Test HTTP upstream giả đã PASS; **chưa gọi Groq Cloud thật/Android/staging**. Xem [T10_GROQ.md](T10_GROQ.md), [T10_GROQ_VERIFICATION.md](T10_GROQ_VERIFICATION.md) và STATE.md. Các checkpoint stub trước là lịch sử. Không làm T11.

Backend `backend_app/`, contract1.1.0. Người dùng xác nhận28/11/2026: **adapter + stub503, provider giả chỉ trong test**, định dạng đầu tiên WAV PCM16-bit mono16kHz tối đa30giây/10MiB. Chưa có STT/NLP/LLM thật, chưa nhận diện tiếng Việt từ bản ghi. API bình thường không giả transcript hoặc READY. Xem [bằng chứng](T10_VERIFICATION.md) và [STATE](STATE.md).

## API và cách hiểu

`POST /api/v1/voice/parse`, Bearer JWT, body **multipart/form-data**:

| Part | Bắt buộc | Ý nghĩa |
|---|---|---|
| audio | Có | File RIFF/WAVE PCM16 little-endian, mono,16000Hz,<=30giây,<=10485760bytes |
| walletId | Không | ID ví active thuộc user, hint cho INCOME/EXPENSE; không thay hai ví của TRANSFER |

MIME cho phép `audio/wav`, `audio/x-wav`, `audio/wave` (không phân biệt hoa thường); không nhận MP3/M4A/AAC/OGG hoặc application/octet-stream ở phiên này. Đuôi filename không quyết định format. Parser kiểm RIFF size/chunk boundaries/padding, một fmt PCM format-tag1 (16bytes hoặc18bytes/cbSize0), một data chunk không rỗng/chia hết frame2bytes, channels/sample rate/byte rate/block align/bit depth. Không nhận WAVE_FORMAT_EXTENSIBLE hoặc RIFF big-endian trong subset đầu tiên. Thời lượng tính từ data PCM32000bytes/giây, không tin thông tin do mobile gửi.

Không gửi JSON body, transcript/userId/ngày tự chọn hoặc params trên query string. Không cần Idempotency-Key; endpoint không tạo ledger/idempotency record. Một lần parse thành công qua provider tương lai sẽ là một draft ID mới, không phải ghi tiền.

Mặc định **503 VOICE_UNAVAILABLE** sau khi validate input/hint: provider chưa tích hợp. Đó là trạng thái đúng, không phải lỗi database hoặc token. Không có config bật mock trả200 trong app thường ngày; Mockito provider chỉ tồn tại trong src/test.

| Kết quả | Điều kiện |
|---|---|
| 400 INVALID_REQUEST | thiếu/empty audio, unknown/duplicate parts/query, hint sai dạng hoặc audio dài hơn30giây |
| 401 | thiếu/hết JWT/phiên không hợp lệ |
| 404 RESOURCE_NOT_FOUND | hint không tồn tại/không thuộc user |
| 400 INVALID_REQUEST | hint là ví đã đóng, không chọn làm ví active được |
| 413 AUDIO_TOO_LARGE | file>10MiB hoặc request>11MiB |
| 415 UNSUPPORTED_AUDIO_FORMAT | sai MIME/nội dung WAV/codec hoặc không phải multipart |
| 503 VOICE_UNAVAILABLE | default provider stub chưa tích hợp |
| 200 VoiceDraft | Chỉ được chứng minh bằng mock provider trong tests, chưa có AI thật |
| 502 AI_PROVIDER_ERROR | provider exception/JSON hoặc schema sai |
| 504 AI_TIMEOUT | quá deadline provider |
| 429 RATE_LIMITED +Retry-After | gateway đã dùng hết slot xử lý; không phải limiter login |

## Test bằng Swagger từng bước

1. Mở Docker Desktop, chờ engine sẵn sàng; khởi động lại app để nạp code/spec:

```powershell
cd D:\Workspace\DACN2\backend_app
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\start-local.ps1 -Port 8081
```

2. Health http://localhost:8081/actuator/health →200/UP. Mở http://localhost:8081/swagger-ui/index.html; login và Authorize bằng accessToken như T04. Token cũ hết hạn thì refresh/login lại.
3. Chuẩn bị WAV đúng format. Sau `mvnw.cmd verify`, đã có fixture im lặng1giây tại `backend_app/target/t10-silence.wav`. Nếu chưa chạy tests, từ backend_app tạo fixture local bằng Python chuẩn:

```powershell
python -c "import wave; from pathlib import Path; Path('target').mkdir(exist_ok=True); f=wave.open('target/t10-silence.wav','wb'); f.setnchannels(1); f.setsampwidth(2); f.setframerate(16000); f.writeframes(bytes(32000)); f.close()"
```

Fixture không có lời nói; chỉ kiểm đường upload/validation/stub, không chứng minh STT. Không cần xóa/reset dữ liệu đang có.
4. Mở `POST /api/v1/voice/parse` →Try it out. Chọn file ở ô audio. Bỏ walletId nếu chưa muốn hint; nếu dùng, lấy ID ví active của bạn từ GET wallets, không gửi chuỗi rỗng. Bấm Execute.
5. Mong đợi **503**:

```json
{
  "code": "VOICE_UNAVAILABLE",
  "message": "Voice provider is not integrated yet.",
  "fieldErrors": [],
  "traceId": "server-generated-trace-id"
}
```

6. GET wallets/transactions/activities trước và sau: không thêm thu/chi/chuyển/phân bổ. Chọn MP3 hoặc file text đổi đuôi.wav →415; bỏ audio →400; chọn hint foreign/missing →404; hint ví đóng →400 INVALID_REQUEST theo contract voice không có409. Thời lượng>30giây →400. Không phải mọi file.wav đều hợp lệ: mono16kHz/16bit PCM format-tag1 là subset hiện tại.
7. Không có transcript/draft để nhập từ stub. Nếu muốn dùng thật ngay thì nhập tay qua T06/T07. Không thử chỉnh body để bật mock hoặc tự đổi status503 thành200.

## Luồng khi tích hợp provider sau này

VoiceService không mở transaction ghi. Nó validate WAV, lấy một snapshot chỉ đọc của wallet active/category active rồi **kết thúc read transaction**. Context gửi provider chỉ có audio, MIME chuẩn hóa, referenceDate theo Asia/Ho_Chi_Minh tại lúc xử lý request, timezone, walletHint và optionID/name/code/type/label. Không gửi owner ID, JWT/session, password, balance hoặc JPA entity.

VoiceParserGateway dùng2thread/0queue mặc định, timeout10000ms, cancel(true) khi timeout; saturation429/Retry-After1. Các giá trị đổi bằng VOICE_TIMEOUT_MILLIS (1..60000) và VOICE_MAX_CONCURRENT_REQUESTS (1..16). Gateway và VoiceService đánh dấu NEVER để không gọi provider trong transaction DB của caller. Đây là giới hạn thực thi trong một JVM, không phải limiter phân tán hoặc provider transport policy. Cancel là cooperative; adapter thật vẫn phải có connect/read timeouts và tôn trọng interrupt.

`VoiceParserClient.parse` trả JSON nội bộ **ParsedVoice**, khác response public: actionType,transcript,transaction,transfer,unsupported. Các key bắt buộc, các draft field nullable phải ghi null, không extra/duplicate/coercion; output<=32768characters, transcript<=4000codepoints/note<=255, tiền/ID/date đúng kiểu. Adapter tương lai phải map output nhà cung cấp vào cấu trúc này. Provider malformed/exception không echo nội dung hoặc stack, trả502.

Backend sinh UUID draftId, tự dựng missingFields/status theo đủ field, không tin provider tự đánh dấu READY. UNKNOWN luôn NEEDS_INPUT/UNSUPPORTED và hai payload null. Không tự chọn ví đầu tiên kể cả chỉ có một ví; hint chỉ bổ sung walletId thiếu của thu/chi. Transfer phải có hai ví distinct cùng context; hint không điền thay endpoints. Provider ID ngoài context bị xóa thànhnull/missing và warning an toàn, không echo ID lạ. Category unknown/inactive/sai type hoặc ngày ngoài1900..referenceDate trở thành field cần người dùng chọn; malformed output date/ID/money502. Missing amount/category/date không được bịa.

READY chỉ nghĩa form đã đủ field được hỗ trợ, không có nghĩa đủ tiền hoặc đã xác nhận. Không kiểm/khóa balance khi gọi AI. Owner/active/category/date/available được kiểm tra lại khi người dùng xác nhận qua POST transactions(source=VOICE) hoặc transfers, cùng Idempotency-Key mới. Wallet có thể đổi trạng thái trong lúc parse nên mobile phải xử lý lỗi ở lệnh ghi. Không có DB drafts/audio/history mới; client giữ bản nháp trong bộ nhớ.

## File và vai trò

Đường Java tính từ `backend_app/src/main/java/com/rinminh/backend_app/`:

| File/nhóm | Vai trò |
|---|---|
| voice/controller/VoiceController | multipart cardinality/unknown parts/query, principal, hintparse |
| voice/service/VoiceService | Điều phối upload/context/provider/policy, không transaction ghi |
| voice/service/WaveAudioValidator | MIME + RIFF/PCM/duration/content check, giới hạn đọc bytes |
| voice/service/VoiceContextService | Snapshot đọc wallet/category thông qua public service |
| voice/service/VoiceDraftPolicy | Strict output, missing/status/ID/filter/date/category và UUIDserver |
| voice/client/VoiceParserClient,VoiceParserRequest,ParsedVoice | Adapter boundary/context tối thiểu/structured output nội bộ |
| voice/client/UnavailableVoiceParserClient | Default stub503, không gọi network hoặc giảREADY |
| voice/client/VoiceParserGateway | Bounded executor/timeout/cancel/saturation/error mapping, NEVER |
| voice/dto/response/DraftTransaction,DraftTransfer,VoiceDraft; enums/DraftActionType,DraftStatus | Public JSON đúng schema/nullability; không entity/repository |
| wallet/service/WalletAccessService | Thêm listActive public cho readcontext, không writer mới |
| common/config/SecurityConfig | Chỉ POSTvoice yêu cầu JWT, không publicupload |
| common/exception/GlobalExceptionHandler | ApiError cho multipart/413/415, không rejected content |
| application.properties/.env.example | Gateway limits và bounded Tomcat drain; không thay file/request acceptance cap |
| src/test/.../voice/WaveFixtures,WaveAudioValidatorTest,VoiceFlowIT,VoiceStubIT | Synthetic WAV/unit/content checks; mock provider HTTP và defaultstub độc lập |
|6IT cũ | JSON probe voice đổi403→415 vì route đã có controller; auth/security còn giữ |
| contracts/tooling/docs | implemented-t10-stub/descriptions/regen types/runtime check, không shape/version mới |

Không sửa migration/pom/dependency/.env chứa secret/start-local.ps1 hoặc các writer tiền. Application không tạo storage audio; servlet container có thể dùng file tạm cho multipart và quản lý cleanup theo vòng đời request, không phải lưu âm thanh lâu dài.

## Tài liệu kỹ thuật đã đối chiếu

Quy tắc PCM byte rate/block alignment theo [Microsoft WAVEFORMATEX](https://learn.microsoft.com/en-us/windows/win32/api/mmreg/ns-mmreg-waveformatex). `server.tomcat.max-swallow-size=12MB` là drain **có giới hạn** cho upload bị từ chối, giúp client đọc JSON413; không tăng acceptance10MiB/11MiB. Default drain2MiB có thể làm client không thấy response upload lớn, theo [Tomcat HTTP Connector](https://tomcat.apache.org/tomcat-10.1-doc/config/http.html). Request lớn hơn mức drain vẫn có thể bị đóng kết nối; không đặt unlimited.

## Giới hạn và điểm dừng

Không có STT tiếng Việt/NLP/rule/LLM thật, model train, transport/provider integration, file ghi từ Android/máy thứ hai/staging, độ chính xác nhận diện/latency/SLA hoặc phí provider. Mock chỉ chứng minh adapter/policy/error boundaries và không ghi tài chính, không chứng minh AI hiểu lời nói. Không giữ khóa/transaction khi gọi provider, không lưu bản nháp/âm thanh nghiệp vụ. **Dừng sau T10 stub theo phạm vi đã xác nhận; không làm T11.**
