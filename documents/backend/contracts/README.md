# Contract v1.1.0 — bổ sung khôi phục goal

T11 hiện hành: contract1.1.0 không đổi. `npm.cmd run export:postman` xuất31request khôngcredential, `check:postman` kiểmbodytemplate/path/security/params, `check:demo-runtime` kiểm63response đóng gói sau khi chạy tools/demo_smoke.py. Xem [T11 handoff](../T11_HANDOFF.md) và [bằng chứng](../T11_VERIFICATION.md); chưa Android/staging. Checkpoint cũ bên dưới là lịch sử.

T10 Groq (28/11/2026): metadata implemented-t10, APIshape/version1.1.0 giữ nguyên. `npm.cmd run check:voice-groq-runtime` kiểm5samples của backend + adapter thật gọi upstreamHTTPgiả, không phải bằng chứng Groq Cloud. Xem [hướng dẫn](../T10_GROQ.md) và [bằng chứng](../T10_GROQ_VERIFICATION.md).

OpenAPI3.0.3 tại [openapi.json](openapi.json) là nguồn schema. **1.0.0 đã freeze18/11/2026;1.1.0 bổ sung restore theo yêu cầu28/11/2026**. [Snapshot1.0.0](releases/openapi-1.0.0.json) giữ nguyên; validate kiểm toàn bộ operation/components/security cũ không đổi. Đã có health,5 auth/profile,6 wallet/category,5 transaction,3 transfer/activity,8 saving và2 overview/monthly (30 operation);1voice implemented-t10-stub (default503, chưaAIthật). Chưa staging/Android end-to-end. Shape không đổi, x-implementation-status phản ánh runtime. Xem [T04](../T04_AUTH.md), [T05](../T05_WALLETS.md), [T06](../T06_TRANSACTIONS.md), [T07](../T07_TRANSFERS.md), [T08](../T08_SAVING.md).

## Kiểm tra trên Windows

Cần Node.js >=22.19.0 và npm; không cần Java/MySQL/Docker cho các kiểm tra contract. Tại root dự án:

```powershell
cd D:\Workspace\DACN2\documents\backend\contracts
npm.cmd ci --ignore-scripts --cache .npm-cache
npm.cmd run check
```

Dùng npm.cmd để tránh lỗi PowerShell chặn npm.ps1. package-lock.json pin dependency; .npm-cache và node_modules bị ignore. Không cần cài npm package toàn cục. Dependency Node chỉ phục vụ validate/generate/compile types, không chạy trong Spring Boot.

`check` thực hiện:

1. Swagger Parser kiểm tra OpenAPI 3.0.3 và local references; không tải external ref.
2. Ajv kiểm tra examples ở schemas, request/response, parameter và examples.json; probe payload sai bảo vệ tiền/ID dạng string, unknown fields, PATCH, immutable fields, bản nháp UNKNOWN/READY.
3. Đối chiếu toàn bộ catalog trong API_CONTRACT.md, Bearer/public endpoints, Idempotency-Key, version/path/query, 204 không body, X-Trace-Id và Retry-After cho 429.
4. Sinh types vào thư mục tạm rồi so sánh với openapi.generated.ts để phát hiện types cũ; không ghi đè file đang review.
5. TypeScript strict/noEmit kiểm tra types sinh, aliases và compile probes.

Ví dụ mẫu được kiểm tra nhiều lần khi dùng chung giữa operation; số lượt validation không phải số test backend hoặc số ví dụ độc lập.

## Xem và sửa đặc tả

Swagger UI tại http://localhost:8080/swagger-ui/index.html (hoặc port đã chọn) tải đúng frozen JSON đóng gói từ file này; xem [cách test](../SWAGGER_TEST.md). Voice có route/JWT/default503stub, chưa provider thật dù có trong contract. Không sửa examples thành token thật hoặc chia sẻ ảnh token.

Khi chỉnh contract sau freeze: ghi version/changelog và review ảnh hưởng client trước, sau đó:

```powershell
npm.cmd run generate
npm.cmd run check
```

Sửa openapi.json rồi generate; không sửa tay openapi.generated.ts. Đồng bộ phần giải thích API_CONTRACT.md, fixtures và changelog nếu hợp đồng thay đổi. mobile-contracts.ts chỉ xuất alias từ types sinh; schema mới có thể cần bổ sung alias tiện dụng nhưng không được tự định nghĩa DTO shape thứ hai.

## Dùng trong mobile

Sao chép cả openapi.generated.ts và mobile-contracts.ts vào thư mục contract của mobile, hoặc đóng gói chia sẻ sau khi nhóm thống nhất. Không thêm đường dẫn import từ app mobile tới filesystem máy backend.

```typescript
import type { TransactionInput, VoiceDraft, operations } from './mobile-contracts';

const body: TransactionInput = {
  walletId: '1',
  type: 'EXPENSE',
  amount: '50000',
  categoryCode: 'FOOD',
  occurredOn: '2026-11-15',
  source: 'MANUAL',
}; // note tùy chọn khi tạo

type CreateExpenseResult =
  operations['createTransaction']['responses'][201]['content']['application/json'];
```

Types không tự kiểm tra JSON ở runtime và không tạo HTTP client. Không dùng Number để cộng tiền; không coi TypeScript string là đã kiểm tra regex/range. UNKNOWN không thể READY; bản nháp READY vẫn cần người dùng xác nhận riêng trước lệnh ghi tiền.

## Giới hạn cố ý

- Tiền nhập tối đa 15 chữ số; tiền phản hồi tối đa 19 chữ số; net có thể âm. ID là chuỗi decimal, version là integer không âm theo dự thảo.
- Request không nhận owner/computed fields. note optional ở create, required nullable ở PATCH và response.
- OpenAPI không tự thực thi kiểm tra ownership, đủ tiền, khóa/rollback/idempotency, date <= hôm nay, mật khẩu tối đa 72 byte UTF-8 hoặc đọc nội dung file audio. Các yêu cầu này được mô tả để triển khai/test ở task sau.
- binary example là placeholder string; không chứng minh upload audio thực. MIME/duration subset WAV PCM16mono16kHz/30giây đã chốt D26; recorder mobile chưa kiểm chứng. Khi chưa có provider, dự kiến trả 503 VOICE_UNAVAILABLE, không giả READY.
- MVC/security và wallet/category/transaction/transfer/activity dùng ApiError. Error goal/entries/overview/monthly/voice còn là hợp đồng đích vì endpoint chưa triển khai.

Sau khi chạy mvnw.cmd verify tại backend_app, chạy `npm.cmd run check:auth-runtime` ở đây để kiểm tra response HTTP của AuthFlowIT so với schema frozen. Mẫu ở backend_app/target/t04-http-examples.json đã che access/refresh tokens; script yêu cầu đủ 5 operation auth/profile. Đây là kiểm tra response đã ghi, không tạo server hoặc thay thế tests session/ownership.

Nguồn công cụ: [OpenAPI 3.0.3](https://spec.openapis.org/oas/v3.0.3.html), [Swagger Parser](https://apidevtools.com/swagger-parser/), [openapi-typescript](https://openapi-ts.dev/cli).

T05: sau verify chạy thêm `npm.cmd run check:wallet-runtime`. Script đối chiếu target/t05-http-examples.json với frozen schemas, yêu cầu đủ6 operation wallet/category. Evidence không chứa response đăng nhập/đăng ký hoặc bearer headers;128 samples PASS ở checkpoint hiện tại. Các kiểm tra runtime đọc artifact do IT tạo, không tự gọi DBdev/server.

T06: chạy `npm.cmd run check:transaction-runtime` sau full verify. Script yêu cầu đủ5 operation thu/chi, kiểm239 HTTP samples ở checkpoint hiện tại; gồm201/200/204/400/401/403/404/409/422/500 khi scenario tương ứng. 204 phải không body. Mẫu T06 không chứa auth responses hoặc bearer headers; các kiểm tra này không thay thế invariant/row lock/rollback tests hoặc Android.

T07: chạy `npm.cmd run check:transfer-runtime` sau verify. Script yêu cầu đủ createTransfer/listTransfers/listActivities, kiểm254 samples ở checkpoint hiện tại và kind=record.type trong transaction activities, bên cạnh schema oneOf. Evidence target/t07-http-examples.json không auth response/token headers; cần cả schema và MySQL concurrency/rollback tests, không coi typecheck là runtime đã chạy.

T08: sau `mvnw.cmd verify`, chạy `npm.cmd run check:saving-runtime` để validate HTTP samples từ SavingFlowIT (8 operation). Không phải Android/staging hoặc schema request runtime đầy đủ.

T09: `npm.cmd run check:report-runtime` sau verify;2 operation report dùng contract1.1.0 cũ, không payload thay đổi. Recent5toàn lịch sử theo D24, balance hiện tại.

T10 runtime: `check:voice-runtime` validate mock-provider HTTP test, `check:voice-stub-runtime` validate default503HTTP (không MockBean). Cần phân biệt hai bằng chứng, không suy mock200 là AIproduction. WAV giới hạn/status theo T10_VOICE.md, shape vẫn1.1.0.
