# T10 — Bằng chứng adapter/stub và giới hạn

28/11/2026, backend `backend_app/`, Boot3.2.3/Java21/Wrapper3.9.16/MySQL8.0.36. Người dùng xác nhận stub503/provider giả chỉ trong test và WAV PCM16 mono16kHz/30giây/10MiB. Không có AI thật; mock không chứng minh nhận diện lời nói. Không Git repo nên git status không lấy được diff/commit.

## Các lượt chạy và lỗi đã xử lý

1. Compile PASS. `mvnw.cmd -Dit.test=VoiceFlowIT,VoiceStubIT verify` đầu dừng vì Docker Desktop không chạy:12unit PASS (gồm6WAV), smoke MySQL lỗi khởi tạo, chưa chạy IT. Log target/t10-voice-verify.log. Đã mở Docker Desktop, xác minh engine28.3.2; không reset/ghi fixture vào volume dev.
2. Retry khi Docker sẵn sàng:16unit/smoke PASS, default VoiceStubIT PASS,15VoiceFlowIT có1error ở request quá lớn. Server log413 nhưng client bị reset trước khi đọc xong JSON do aborted upload drain mặc định. Log target/t10-voice-verify-retry.log. Cấu hình Tomcat max-swallow-size12MiB bounded, giữ file10MiB/request11MiB. Không đổi test sang mock upload hoặc bỏ case lỗi.
3. Lượt voice sau sửa drain và bổ sung test log: **BUILD SUCCESS16unit/smoke+17IT=33tests**,0failures/errors/skipped,1phút14giây. VoiceFlowIT16 dùng mock provider; VoiceStubIT1 dùng default provider thật của app (unavailable stub, không mock). Log target/t10-voice-verify-final.log. HTTP>10MiB file và>11MiB request đều trả ApiError413 tới client thành công.
4. Runtime checker sau đó chỉ ra closed-wallet hint409 không có trong contract voice. Đã đổi thành400 INVALID_REQUEST, giữ frozen statuses. Đồng thời kiểm chặt `unsupported` của provider phải là JSON boolean, không coercion string. Không thêm status/schema/version. Sau full verify, chạy lại2IT voice để xác nhận hành vi cuối và tái ghi evidence HTTP thực; không sửa JSON mẫu bằng tay. Kết quả hiện hành tại checkpoint STATE.md.

## Lệnh kiểm tra

```powershell
cd D:\Workspace\DACN2\backend_app
.\mvnw.cmd '-Dit.test=VoiceFlowIT,VoiceStubIT' verify
.\mvnw.cmd verify
```

Tests có ý nghĩa:

- WaveAudioValidatorTest6: exactly30seconds/one frame quá30, MIME aliases, spoofed fmt/codec/rate/channels/align/bits, truncated/RIFF size/unsigned oversizedchunk/missingchunks, ancillary odd padding/duplicate data, empty/mime/filecap. Synthetic silence fixture, không audio người dùng.
- VoiceFlowIT16: READYexpense/ownedhint/context tối thiểu; không auto firstwallet ngay cả1ví; transfer mơ hồ/hint không thay endpoints; transferready vẫn0writes; samewallet/foreign modelIDs bịxóa; unknown/unsupported; inactive/wrongtype category/datefuture editable; sparse fields; invalidJSON/schema/duplicate/oversize/type/payloadcontradiction502; exception502/timeout504;2slot saturation429/Retry-After/recovery; hintforeign/missing404/closed400; auth/multipart cardinality/unknownfields/query/mime/duration; real HTTP file/request413; NEVER caller transaction/no wallet lock held while provider waits; log không filename/transcript/exception marker.
- VoiceStubIT1: **không MockBean**, default UnavailableVoiceParserClient, valid WAV upload→503 VOICE_UNAVAILABLE, không draft và không transaction/transfer/goal/entry/wallet/idempotency mới. Tạo `target/t10-silence.wav`1giây cho người dùng test Swagger.
- Full hồi quy giữ auth/profile/wallet/category/thu chi/transfer/activity/goal/archive/restore/reports.6probe JSON voice cũ đổi403→415 vì controller đã tồn tại; không nới JWT/security.

```powershell
cd D:\Workspace\DACN2\documents\backend\contracts
npm.cmd run generate
npm.cmd run check
npm.cmd run check:voice-runtime
npm.cmd run check:voice-stub-runtime
npm.cmd run check:report-runtime
npm.cmd run check:saving-runtime
npm.cmd run check:transfer-runtime
npm.cmd run check:transaction-runtime
npm.cmd run check:wallet-runtime
npm.cmd run check:auth-runtime
```

OpenAPI1.1.0 giữ31operations/66schemas,606validations/27invalid probes; generated TS/tsc và structural compatibility1.0.0. T10 chỉ descriptions/status/deferred-decision metadata thay đổi theo xác nhận user; shape/request/response/status/security không đổi. `target/t10-frozen-shape-check.txt` so1.1.0 trước/sau. Snapshot1.0.0 không sửa. Status implemented-t10-stub phân biệt route tồn tại với provider chưa tích hợp.

Evidence `target/t10-http-examples.json` là **mock-provider HTTP trong test**; `target/t10-stub-http-examples.json` là **default stub503 HTTP**. Không authresponse/bearer/audio request trong samples; transcript trong samples chỉ là fixture/sentinel tổng hợp của test. Không quảng cáo mock200 là productionprovider đã có. ZIP/JAR kiểm spec bằng source và không application-test.properties hoặc mockprovider class trong artifact runtime; không nghĩa app dev đã restart.

Từ root: `python documents/backend/validate_docs.py` chỉ Markdown/link/UTF8/POM/fixtures, không thay backend/OpenAPI/TypeScript/MySQL tests. Số tests/HTTP samples cuối và các lệnh đã PASS ở [STATE.md](STATE.md).

## Các giới hạn

Chưa STT tiếng Việt, NLP/rule/LLM thật, đào tạo model hoặc HTTP transport/provider credentials; chưa độ chính xác nhận diện/latency production/provider timeout native/billing. Gateway timeout cancel cooperative,2slots bounded0queue một JVM; chưa multi-replica/load. Không audio từ recorder Android thật, click Swagger, staging/máy thứ hai hoặc temp-file cleanup audit hệ điều hành. Servlet multipart có thể dùng file tạm, application không lưu audio/draft lâu dài.

Hạn mức drain12MiB chỉ bảo đảm đường thử rejected request vừa quá11MiB nhận JSON413; upload lớn hơn drain có thể bị reset. Không cấu hình unlimited. D15 staging/deadline vẫn OPEN, format đầu tiên đã CONFIRMED chứ không hứa nhận mọi WAV/codec hoặc MP3/M4A. Real provider tích hợp riêng sau theo yêu cầu người dùng, không tự làm T11.

Hướng dẫn Swagger và từng file: [T10_VOICE.md](T10_VOICE.md). Không ghi fixture lên MySQL dev, không đọc/hiển thị .env/secret, không đổi migrations/pom/engine/Boot hoặc writer tài chính.

## Kết quả cuối

Full verify199tests=16unit/smoke+183IT PASS,0failures/errors/skipped; sau sửa hintclosed/booleanstrict chạy lại2voiceIT17case+16unit/smoke PASS trêncodecuối (target/t10-contract-verify.log). XMLtổng199/0/0/0. Runtime mock72samples và defaultstub1sample PASS; hồi quy report153/saving344/transfer252/transaction239/wallet128/auth113 PASS. OpenAPI/types/structural/JAR/docs checks PASS, chi tiết STATE.md.
