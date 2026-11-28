# Clone GitHub và chạy backend cho frontend

Repository đích: https://github.com/nguyenminh237/DACN2. Backend thực tế `backend_app/`. ReactNative có thể được phát triển ở `mobile_app/` khi bạn frontend khởi tạo; hiện chưa tạo ứng dụng mobile trong repo. Mỗi người chạy backend/database local riêng, không cần deploy trả phí để bắt đầu.

## File đưa lên GitHub

- `backend_app/src`, `pom.xml`, MavenWrapper và `.mvn`: source, tests, migrations, dependency và công cụ build.
- `compose.yml`, `start-local.ps1`, `initialize-auth-secret.ps1`, `.env.example`: chạy dev bằng MySQLDocker, tạo cấu hình/secret riêng trên máy mới.
- `Dockerfile`, `.dockerignore`, `compose.demo.yml`, `.env.demo.example`, `tools`: demo local riêng, smoke và kiểm bộfile chia sẻ.
- `backend.postman_collection.json`, `documents/backend/contracts`:31request không credential, OpenAPI1.1.0, TypeScript DTO, fixtures và tooling.
- `documents`, README, AGENTS và source tạo tài liệu: hướng dẫn, bằng chứng đã kiểm chứng, quy tắc nghiệp vụ; PDF/mockup một ví là lịch sử.

`.gitignore` ở root loại `.env`/`.env.demo`, target (gồm credential/evidence local), node_modules, cache, .pdf-tools, IDE settings, privatekey/audio cá nhân và ZIP cũ. **Không gửi mật khẩu/root/JWT signingsecret/Groqkey cho frontend.** GitHub không tự chạy backend hoặc sao chép Docker volume; `.env` trên máy mới do người clone tạo.

## Máy frontend cần có

Git, Java21 và DockerDesktop với Linuxengine sẵn sàng. MavenWrapper có trongrepo; lần đầu cần mạng tải Maven/dependencies/MySQLimage. Node/npm chỉ cần khi kiểmcontract/types hoặc làm ReactNative; Python cần cho scripts demo tùy chọn, không bắt buộc để chạy backenddev.

## Clone và khởi động lần đầu trên Windows

```powershell
git clone https://github.com/nguyenminh237/DACN2.git
cd DACN2\backend_app
java -version
docker info
```

Tạo `.env` **chỉ khi chưa có**, tránh ghi đè file local:

```powershell
if (-not (Test-Path -LiteralPath .env)) { Copy-Item .env.example .env }
```

Mở `.env` bằng editor. Điền `MYSQL_ROOT_PASSWORD` và `DB_PASSWORD` bằng giá trị riêng của máy bạn. Giữ DB_NAME/DB_USERNAME/DB_URL/DB_PORT của mẫu nếu chưa có nhu cầu đổi. `VOICE_PROVIDER=stub`, `GROQ_API_KEY` để trống: vẫn chạy được các API tài chính, voice trả503 rõ trạng thái. Không cần điền mọi biến mặc định hoặc nhận secret của người backend.

Tạo JWTsecret local không in giá trị, rồi khởi động:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\initialize-auth-secret.ps1
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\start-local.ps1 -Port 8081
```

Script nạp `.env`, đợi MySQL healthy, chạy backend. Flyway tạo bảng/seed danh mục, không tạo tài khoản/ví của người backend. DBvolume local mới có credential theo lần khởi tạo đầu; thay password trong.env sau đó không tự đổi password trong MySQL. Không xóa volume để xử lý lỗi thông thường.

Ở terminal khác kiểm:

```powershell
Invoke-RestMethod http://localhost:8081/actuator/health
```

Mong đợi200/UP. Mở http://localhost:8081/swagger-ui/index.html →registertài khoản riêng→login→Authorize→tạo ví và thử API. ImportPostmancollection nếu muốn, đặt baseUrl=http://localhost:8081, điền token/ID/version cục bộ. Không exportcollection đã cósecret; sourcecollection trongrepo đểtrốngcredentials.

## Nối ReactNative

- AndroidEmulator trên cùng máy chạybackend: BASE_URL=http://10.0.2.2:8081. Đây là alias hostloopback của AndroidEmulator theo [Androiddocs](https://developer.android.com/studio/run/emulator-networking-address).
- Điệnthoạithật cùngLAN: dùngIPv4LAN của máyfrontend đangchạybackend và cổng8081; kiểm tra kết nối/firewall nếu cần. localhost trên điệnthoại là điệnthoại, không phải laptop.
- Với debugHTTP có thể cần cấu hình networksecurity phíaAndroid; [quy tắc Android](https://developer.android.com/privacy-and-security/security-config). Chưa cósource/thiếtbị nên chưa kiểmchứng manifest/recorder.
- Tiền/ID làstring; owner lấy từJWT; giữIdempotency-Key khi retrycùnglệnh, giữversion khi sửa, singleflightrefresh và refetch sauwrite. Chi tiết tại [MOBILE_HANDOFF.md](MOBILE_HANDOFF.md).
- Voice: dùngstub để làm UI/lỗi trước. Khi cần Groqthật, tựđặtkey trong.env backendlocal theo [T10_GROQ.md](T10_GROQ.md). WAVPCM16mono16kHz/30giây/10MiB; người dùng xácnhận draft rồi mớighi tài chính.

## Làm việc nhóm

Mỗi ngườitạobranch từmain, ví dụ backend/ten-cong-viec hoặc mobile/ten-man-hinh, rồi pushbranch và tạoPullRequest. Backend thực tế giữbackend_app/, mobile có thể tạo ởmobile_app/; chưa tựkhởi tạoReactNative trongphiênchuẩnbịGit này. Pullcode mới trước khi làm; migrationmới áp khi khởi động lại backend, không sửa migration đã áp.

Testbackend từbackend_app: `.\mvnw.cmd verify` (cầnDocker). Contract từdocuments/backend/contracts: `npm.cmd ci --ignore-scripts` rồi `npm.cmd run check`. Kiểm file trước commit từroot: `python backend_app/tools/check_shareable.py`; sau stage thêm `--staged`. Script kiểm pattern và giátrịcredentiallocal, không phải chứngnhận bảo mật toàn diện.

Chạy demoDocker riêng/tạo2user và smoke63responses theo [T11_HANDOFF.md](T11_HANDOFF.md). Không cần sửdụng database/email/password của máybackend. Không commit target hoặc filecredential được script sinh.

## Giới hạn bàn giao

215backendtests và demoDockerlocal đãPASS ởT11. Clone mới/máyfrontend/Android/GroqCloud thật chưa được xácnhận chỉ bằng việc pushsource. Trạngtháipush/commit cụthể tại STATE.md; T11 còn thiếu nghiệmthuAndroid/URLdùngchung và không tựđánh dấuDONE vì đã cóGitHub.

Source đã pushmain; clone sạch trên máybackend đã PASS215tests và npmcontract/TS/Postman. [Bằng chứng GitHub](GITHUB_VERIFICATION.md) ghi phạmvi kiểmtra; máyfrontend vàAndroid cần tựchạy theo hướngdẫn, khôngcopysecretlocal.
