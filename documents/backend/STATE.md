# Trạng thái thực tế — đọc trước khi tiếp tục

## Bàn giao GitHub — source đã push và đối chiếu remote

- Theo yêu cầu người dùng, source đã push lên https://github.com/nguyenminh237/DACN2, branchmain trackingorigin/main. Repo hiệnpublic; không đổi visibility. Người dùng đã đăng nhập trực tiếp qua GitCredentialManager, không cung cấp token quachat. Pushsourcecommit `98283073fd6b48ae2f76d73ab9149183a6f8a29d` thành công; gitls-remote đối chiếu bằnglocalHEAD trước khi ghi checkpoint này. Bản cập nhật tài liệu kiểm chứng được commit riêng cùng nhánh.
- Bộ chia sẻ ban đầu261files:188backend_app/68documents/5filegốc. Sau thêm [GITHUB_VERIFICATION.md](GITHUB_VERIFICATION.md), tổng262files. Source/tests/migrations/MavenWrapper/configmẫu/tools/Postman và tài liệu được theo dõi; .env/credentialdemo/target/cache/node_modules/.pdf-tools/IDEsettings/audio/privatekeys/identity-service.zip không được track. ZIPcũ giữlocal. Chỉ .env.example/.env.demo.example có placeholder được share.
- Root.gitignore/.gitattributes mới, MavenWrapper mode100755/LF, PS/CMDCRLF; bytesSQLmigrations giữ nguyên. tools/check_shareable.py kiểm working/index với pattern và đối chiếu credentiallocal không in giá trị; PASS. Đây là kiểm tra giới hạn, không thay thế ràsecret toàn diện.
- Đã clone sạch từcommitlocal vào target/github-handoff-check, không copy.env/target/node_modules. Clone verify **215tests PASS (30Surefire+185Failsafe,0lỗi/skip),3phút57giây**; npmci --ignore-scripts +npmcheck/OpenAPI/TS +checkPostman PASS. SQLmigrations bằng từngbyte; không dùng.env hoặcvolumeDBdev. Testclone trên cùngmáyWindows/cachetoolchain hiện có, chưa phải máyfrontend/Linux/Android/GroqCloud.
- [GITHUB_HANDOFF.md](GITHUB_HANDOFF.md) hướng dẫn clone→tạo.env/JWTlocal→MySQLDocker→Swagger→ReactNative, mặcđịnhvoice stub để không cầnGroqkey. README/MOBILE_HANDOFF/TASKS/DECISIONS đồng bộ. Chưa tự tạo mobile_app, không thayAPI/tiền/pom/migrations. Cấu hình Gitglobal không đổi; metadataGittrốngtạo banđầu bởi sandbox được giữbackup ởtarget, repo hoạtđộng dướiuserWindows bìnhthường.
- Người dùng hiện chưa muốn phíhosting; GitHubclone để mỗi người chạybackendlocal là cách bàn giao trước. **T11 vẫnIN_PROGRESS**: GitHublàsourcecode, chưa làURLAPIdeploy hoặc bằng chứngReactNativeAndroid. D15staging/Android cònmở, khôngtự chuyển task.

Cập nhật 28/11/2026: **T11 IN_PROGRESS — kiểm chứng backend/demo local hoàn tất; chưa deploy công khai và chưa smoke Android.** Backend thực tế `backend_app/`, contract1.1.0. Đây là checkpoint hiện hành; các phần T10 trở về trước bên dưới là lịch sử.

## T11 — phần đã kiểm chứng

- Đọc AGENTS và ngữ cảnh, đối chiếu code/tests/config. Người dùng yêu cầu chỉ T11; khi hỏi môi trường, người dùng chưa hiểu deploy/chưa chọn nền tảng và xác nhận chưa có Android sẵn. Đã giải thích deploy so với local/LAN; không tự xem đó là xác nhận bỏ tiêu chí URL/Android. D15 còn OPEN.
- Baseline full verify214tests PASS (target/t11-verify.log). Smoke packaged demo phát hiện đăng ký bị tính hai lượt limiter/request, request3 trả429. Sửa AuthService.register bỏ một lần gọi trùng, thêm AuthFlowIT.registrationCountsEachRequestOnceAndResetsAfterTheConfiguredWindow. Không nới limit; 5 request201, request6→429/Retry-After60, qua61giây đăng ký lại được.
- Full verify trên code cuối **BUILD SUCCESS215tests =30Surefire +185Failsafe,0failures/errors/skipped**,3phút55giây. AuthFlowIT14; migration33/wallet16/transaction25/transfer25/saving37/report17/voice16/stub1/GroqFlow1;30unit/smoke gồm14Groqtransport. target/t11-verify-final.log, XML đã cộng lại khớp. Không đổi Boot3.2.3/Java21/MySQL8.0.36/pom/migrations/publicAPIshape.
- Thêm Dockerfile chạy verifiedJAR/JRE21/user10001; .dockerignore chỉ nhận Dockerfile/JAR. Compose.demo.yml tách MySQL/app/volume, chỉ publishapp loopback8082 mặc định, chờ DB/app healthy, filesystemread-only +tmpfs, không đưa rootpassword tớiapp. .env.demo.example/.gitignore giữ file private; tools/init_demo.py tạo env riêng không in secret/không ghi đè. Không đọc/sửa .env dev/Compose dev/start-local.ps1 hoặc volume dev trong T11.
- tools/demo_smoke.py tạo hai tài khoản mới và dữ liệu qua API, kiểm tất cả31operation/63responses, schema PASS. Đầu1000000; cuối balance950000/allocated30000/available920000, expense50000/net-50000; transfer100000 và goalentries không tính thu/chi. Kiểm replay/khácpayload/stale/overspend/close/archive/restore/foreign404/refreshreuse/logout. Password chỉ trong target/t11-demo/<run>/credentials.json, tokens/transcript bị che trong evidence, không audio/bodypassword.
- Lượt smoke đầu run7a2383e932f9 FAILED do doublecount, được giữ lại làm evidence. Rebuildimage rồi run82e05f1402cc PASS63. QA projectdacn2-t11-check/cổng18082/volume riêng; stop cảapp+MySQL rồi uphealthy/login/overview lại đúng. Runtime checks PASS UID10001/read-only/noDBpublishedport/no.envinapp/noMYSQLrootpassinapp/hashJARkhớp/Swagger+contract. target/t11-runtime-check.json. Đã stop stackQA sau kiểm chứng, giữvolume/evidence/privateconfig; không dừng app người dùng.
- npmcheck PASS31operation/66schema/606valid/27invalid/generatedtypes/tsc; Postman31request từspec, schema/path/method/security/requiredparams PASS (chưa chạy PostmanUI). Demo63samples phủ31operation khớp1.1.0; hồi quy120auth/128wallet/239transaction/252transfer/344saving/153report/72voicepolicy/1stub/5Groqadapter PASS. Contract/types không đổi; API_CHANGELOG ghi bugfix hành vi đăng ký.
- Tài liệu mới [T11_HANDOFF.md](T11_HANDOFF.md) giải thích deploy, cách chạy cũ8081/demoDocker8082, demoaccounts/resetkhôngxóavolume, Postman/Android checklist; [T11_VERIFICATION.md](T11_VERIFICATION.md) chứa lệnh/P0matrix/lỗi/giới hạn. MOBILE_HANDOFF/README/SETUP/TEST_PLAN/PROJECT_CONTEXT/TASKS/DECISIONS đồng bộ. Không có Git repo nên không diff/commit.

## T11 — chưa nghiệm thu

Kiểm tra tài liệu cuối: validate_docs.py PASS41Markdown/link/UTF8/POM/fixtures. JAR chứa đúng contract, không chứa testconfig/testclasses. Hai container QA đã ở trạng thái exited; volume vẫn giữ.

- Chưa URLHTTPS/staging/nền tảng/owner vận hành; D15OPEN. Không publishInternet, không chỉnh firewall hoặc chọn dịch vụ trả phí.
- Chưa ReactNative/Android/emulator/securestorage/refreshclient/recorder; người dùng xác nhận chưa có Android sẵn, workspace không có source mobile. Python/Swagger backend không thay được kiểm thử từ app.
- Chưa gọi GroqCloud thật/key/quota/audio có lời nói; demo phiên này stub503, 5sampleGroq dùng upstreamHTTPgiả. Không có bằng chứng STT nghe đúng/LLM hiểu đúng.
- Chưa PostmanUI/máythứhai/backup-restore/crashDB/multiinstance/loadSLA. Stop/start giữ dữ liệu không thay cho backup/restore.
- **T11 giữ IN_PROGRESS**, không đánh dấu toàn bộ DONE hoặc chuyển task khác. Bước còn lại trong chính T11: nhóm chọn cách dùng chung backend, có Android thì chạy checklist và ghi kết quả thực.

## Lịch sử trước T11

Cập nhật28/11/2026: **T10 bổ sung Groq adapter đã triển khai, verify214tests PASS; Groq Cloud thật chưa kiểm chứng**. Checkpoint dưới đây thay trạng thái “chưa có clientprovider” của T10 stub. Backend thực tế backend_app/, contract1.1.0. Không làm T11.

## T10 bổ sung Groq — code/kiểm thử local DONE, chờ smoke bằng key/audio thật

- Người dùng yêu cầu STT → LLM → bản nháp (D27 CONFIRMED). Tái dùng endpoint/policy/context/validation T10; không tạo app mới, không đổi Boot3.2.3/Java21/pom/migrations/financialwriters. Git không repo nên không diff/commit. Không đọc/sửa .env hoặc dùng volume dev.
- VoiceProviderConfiguration chọn stub(default503/khôngnetwork) hoặc groq; giá trị khác hoặc groqthiếukey/placeholder failstartup bằng thông báo không chứa secret. .env.example có placeholders; người dùng tự đặt key trong editor. Profile test épstub, fakeprovider chỉ trongsrc/test. Pipeline riêng chưa triển khai.
- GroqVoiceParserClient dùng Java21HttpClient gọi GroqHTTPS cố định: audio/transcriptions (whisper-large-v3,languagevi) rồi chat/completions (openai/gpt-oss-20b,strictJSONschema). Models đổi bằng env; modelLLMphảihỗtrợstrict. STT dùngfilenamecốđịnh; LLM chỉ nhậntranscript/date/timezone/hint/activewallets/categories, khôngowner/token/balances. Transcript không doLLM sửa; emptySTTskipLLM→UNKNOWN/NEEDS_INPUT. Publicdraft qua policy/T10, khôngautoledger/financialservice/storage.
- Thêm resources/voice/groq-extraction-schema.json; UnavailableVoiceParserClient dofactorytạothaycomponent, VoiceParserGatewaymapHTTPtimeout504/upstream429gợiýRetryAfter5s/other502safe. Defaultdeadlinechung30s, HTTPmỗibước12s/connect5s,2slots/noqueue; khôngretry/redirect,128KiBresponsecap/context65536chars. HTTPclientđóngkhibeandestroy. WAV PCM16mono16kHz/30s/10MiBkhôngđổi.
- `mvnw.cmd '-Dtest=GroqVoiceParserClientTest' test` PASS14; selectedvoiceverify PASS48=30Surefire+18IT. Full `mvnw.cmd verify` **BUILD SUCCESS214=30Surefire+184Failsafe,0failures/errors/skipped**, 03:58 min. XMLcộnglạikhớp; log target/t10-groq-full-verify.log, summary target/t10-groq-test-summary.json. Dockerpreflightbanđầutắt, mởDesktopengine28.3.2 rồi tests; khôngMavenfailuretronglượtGroq.
- Tests mới14transport/config+1HTTP/MySQLflowthậtvớiupstreamHTTPgiả; kiểm multipart/auth/path/strictschema/context/minimal/noSTTrewrite, empty/invalid/oversized/timeout/401/500/429/redirect/refusal/truncation/startup. Nămrequestbackend→8upstreamcalls/noRetry, READY+NEEDS_INPUT+UNKNOWN+502+429; giữwallet300000/noledger/noidempotencywrite. TestsT10cũowner/locks/413/privacy/vàtoànbộT04–T09PASS.
- Contract31operations/66schemas/version1.1.0giữshape; metadataparseVoiceimplemented-t10/descriptions/deferred +TScommentsregen. So sánhbefore/currentbỏimplementationnotes bằngnhau, snapshot1.0.0giữnguyên. npm generate/check PASS606valid/27invalid/tsc/generated. Runtime5GroqadapterHTTPsamples+72mockprovider+1defaultstubPASS;113auth/128wallet/239transaction/252transfer/344saving/153reportPASS. CácsampleGroqkhôngphảiGroqCloudresponse.
- JAR chứaGroqschema/currentOpenAPI, khôngtestclients/config; validate_docs.py PASS39Markdown/link/UTF8/POM/fixtures. Tài liệubàn giao [T10_GROQ.md](T10_GROQ.md), [T10_GROQ_VERIFICATION.md](T10_GROQ_VERIFICATION.md); cập nhậtTASKS/DECISIONS/API_CHANGELOG/context/setup/Swagger/mobile/architecture/testplan/contractsREADME.
- **Chưa kiểm chứng:** GroqCloud/key/model/quota/mạng/accuracytiếngViệt/audio thật, Swaggerngườidùng/ReactNativeAndroid/máythứhai/staging/latencySLA/chi phí. Code hỗ trợ gọi thật khi ngườidùng cấu hìnhkey, nhưng defaultvẫnstub503; healthUPkhôngchứngminhGroq. Mobilecầnghi/chuyểnWAVđúngsubset, xem/sửabảnnháp rồi xácnhậnquaT06/T07. DừngsauT10bổsung, khôngT11/pipelineselftrain.

Cập nhật28/11/2026: checkpoint T10 adapter/stub dưới đây hiện hành; contract1.1.0/verify199tests. Backend thực tế **backend_app/**. Chưa AI provider thật; T01–T09 bên dưới là lịch sử.

## T10 — DONE (adapter/stub backend local; chưa provider AI thật)

- Đọc AGENTS/ngữ cảnh/quyết định/STATE/TASKS/architecture/API/spec/testplan/code. Voice chưa tồn tại, chỉ endpoint planned; repo không mobile/provider. Người dùng xác nhận D25 adapter+stub503/mock chỉ test và D26 WAV PCM16mono16kHz/30giây/10MiB. Git không repo nên không diff/commit. Không tự triển khai T11 hoặc provider thật.
- POST /api/v1/voice/parse JWT, multipart audio +walletId hintoptional, strict parts/query/count/empty/ID/owner/closedhint. Nội dung RIFF/WAVE PCMformat1/mono16000Hz/16bit/byterate32000/blockalign2, duration từdatachunk<=30s,10MiBfile/11MiBrequest; MIMEwav/x-wav/wave. Default stub **503 VOICE_UNAVAILABLE**, không fakeREADY/transcript, không network/STT/NLP/LLM.
- VoiceService/Gateway NEVER; snapshotread wallet/category kết thúc trước provider, không giữ financiallocks. Context tối thiểu không owner/token/balances/entities; backend tự tạo draftUUID/status/missing, sanitize foreign/closed/samewallet/category/date, khôngauto firstwallet. Transferhint không thay endpoints. READY vẫnconfirm qua APIfinancial, không validationfunds/ledgerwrite ở voice. Bounded2slots/0queue/default10stimeout,504/502/429safe và cooperativecancel. Không có repository/entity/storagevoice.
- Filemới voice/controller/VoiceController; service VoiceService/WaveAudioValidator/VoiceContextService/VoiceDraftPolicy; client VoiceParserClient/VoiceParserRequest/ParsedVoice/UnavailableVoiceParserClient/VoiceParserGateway; DTO3/enums2. WalletAccessService.listActive thêmreadonly public, SecurityConfig mởPOSTJWT, GlobalExceptionHandler mappingmultipart/413/415safe; properties/.env.example thêmgatewaylimits và Tomcatdrain12MiB. .env/pom/Compose/migrations/helper vàfinancialwriters giữnguyên.
- Tests mới WaveFixtures/WaveAudioValidatorTest6/VoiceFlowIT16(mockprovider)/VoiceStubIT1(defaultprovider khôngMockBean).6ITtrước chỉ đổivoiceJSONprobe403→415. Compile/WAVunitPASS; lượt đầu Docker tắt nên smokeMySQLfail/ITchưa chạy. MởDesktopengine28.3.2; retry có1HTTPuploadIOerror (server413 nhưngclientreset) đã sửa boundeddrain12MiB, không nới acceptance10/11MiB; lượt voice sauđó PASS16unit/smoke+17IT33tests. Log target/t10-voice-verify*.log.
- Fullverify **BUILD SUCCESS199tests=16unit/smoke+183IT,0failures/errors/skipped**; IT13auth+33migration+17report+37saving+25transaction+25transfer/activity+16voice+1stub+16wallet; XMLcộnglạikhớp. Log target/t10-verify-final.log. Sau runtimechecker chỉra closedhint409chưacótrong spec, sửa400INVALID_REQUEST vàcheckJSONbooleanstrict; chạy lại2voiceIT17case+16unit/smoke PASS trêncodecuối, log target/t10-contract-verify.log. Không dùng skip để che lỗi.
- RuntimePASS72mock-providerHTTPsamples và1default503HTTPsamples, đủparseVoice. Hồi quy153report/344saving/252transfer/239transaction/128wallet/113auth PASS1.1.0. Mocksamples chỉ synthetictranscript/sentinel, khôngaudio/JWTheaders/authresponses. Logcapture PASS khôngfilename/transcript/providerexception; 413wirelimits,timeout504,providerinvalid502,saturation429/noledger/NEVER/renamewalletwhilewaiting đềuPASS.
- Full verify199tests hoàn tất3phút29giây. Lượt voice trên code cuối sau sửa contract/boolean hoàn tất1phút15giây,33tests PASS. `python documents/backend/validate_docs.py` PASS37Markdown/link/UTF8/template/fixtures; không thay backend/MySQL/OpenAPI/TypeScript checks. File WAV fixture32044bytes là im lặng1giây, không bản ghi người dùng.
- npm generate/check PASS31operations/66schemas/606validations/27invalid/generated/tsc. Contract1.1.0 request/response/status/security giữnguyên, implemented-t10-stub/description/deferredmetadata cập nhậtuserconfirmation; target/t10-frozen-shape-check.txt vàcompatibility1.0.0PASS. ZIPJARspecbằngsource, khôngtestconfig/mockclasses. validate_docs.pyPASS (khôngthaybackendtests).
- Thêm T10_VOICE.md/T10_VERIFICATION.md, cập nhật STATE/TASKS/DECISIONS/API_CHANGELOG/API_CONTRACT/BUSINESS_RULES/PROJECT_CONTEXT/ARCHITECTURE/DATABASE/TEST_PLAN/SETUP/SWAGGER_TEST/MOBILE_HANDOFF/README/contractsREADME. D15staging/deadline cònOPEN; MIME/durationOPENtrướcđãchốtsubsetD26. 30operationtrướcT10+1voiceSTUB, không quảng cáo31APIAIđầyđủ.
- Chưa STT/NLP/LLM/providertransportthật/độchínhxác/SLA, chưa recorderAndroid/Swaggerclick/staging/máy2/multi-replica/load/tempcleanupOSaudit. ChỉMySQLTestcontainersbiệt lập, khôngfixturedevvolume hoặc đọc/hiểnthị.env. HướngdẫntestWAV503ởT10_VOICE.md, fixture target/t10-silence.wav. **DừngsauT10stubtheophạmviuserxácnhận; khôngT11.**


## T09 — DONE (backend local: overview/monthly/category reports)

- Đọc AGENTS/ngữ cảnh/quyết định/state/task/business/architecture/database/API/testplan/setup/vibe/code. Backend_app giữ stack/main/package; report mới có activity, thiếu2API T09. Git status thất bại vì không Git repo; không có Git diff/commit. Chỉ triển khai T09.
- Người dùng xác nhận D24: recentTransactions là5thu/chi mới nhất toàn lịch sử, không chỉ tháng chọn. Thêm GET /api/v1/overview và GET /api/v1/reports/monthly, month bắt buộcYYYY-MM, monthly walletId optional/owned404; GET cần JWT/session. Tổng30implemented/1voice planned, contract1.1.0 không đổi shape. Mã lỗi400/401/404/500 cũ, không mã mới.
- ReportService đọc REPEATABLE_READ ngoài cùng, WalletService.list(owner,true) và TransactionQueryService.recent tham gia snapshot; totals hiện tại, monthSummary theo occurredOn; recent live5 sort occurredOn DESC,id DESC. Monthly SUM và GROUP BY cùng snapshot, categoriesinactive vẫn cólabel/history. Không đưa opening/transfer/goalentries hoặc deletedtx vào thu/chi, không join nhân tiền; không cộng allocation vào tài sản. BigDecimal/string19digits/signednet, percentage HALF_UP2, không division0. Aggregate vượt contractprecision trả500an toàn.
- Files mới ReportController/ReportService/ReportRepository,5DTOresponse và ReportFlowIT17. TransactionQueryService/Repository thêm recent service/public SQL lấylabels trong1query; SecurityConfig mở2GET.5IT cũ đổi probe deny sang POSTvoice T10. Không sửa writer tiền/entity/migration/pom/properties/helper/Compose/.env. Contracts2status/descriptions/generated/comments và check:report-runtime, validator giữ structuralcompatibility khi bỏmetadata implementation.
- Lượt đầu10unit/smoke PASS nhưng15report errors ở setup Mockito generic cast Object[], trướccase; đã sửa target typed. Retry BUILD SUCCESS10+17,0lỗi/skip; log target/t09-report-verify-retry.log. Sau đó fixture10k nạp TransactionTemplate test-only thay10kautocommit; fullverify cuối **BUILD SUCCESS176tests=10unit/smoke+166IT,0failures/errors/skipped**, XML cộng lại khớp. IT13auth+33migration+17report+37saving+25transaction+25transfer/activity+16wallet. Log target/t09-verify-final.log; không dùng skip để tuyên bốpass.
- PASS fixture tính tay balance1070000/allocated120000/available950000, income/expense tháng11=100000/100000 và FOOD70%/TRANSPORT30%; empty/closed/owner/monthleap/year/UTC-calendar/recentnumeric/precision/overflow/rounding/update/delete. Hai latch tests xác nhận overview và monthly giữ snapshot khi income/expense/renamewallet commit giữaqueries, request sau thấy mới.
- Với10ktransactions/10wallets: sum5000/5000/net0, recent5, NamedJDBCreads overview=3,monthly=2 không tăng theoitem (không tính JPA/auth). HTTP đơn lẻ overview=47.88ms/monthly=30.79ms, không p95/SLA; target/t09-query-evidence.json lưu SQLactual/EXPLAIN. Các tổng hợp toànowner/recent có ALL/temporary/filesort; balance subquery dùng wallet_deleted_date/transfers indexes. Giữ indexes hiện có; chưa đủ evidence production để thêmmigration. RowsEXPLAIN làước lượng, actual count10000.
- Full verify176tests hoàn tất3phút07giây. Checker runtime lần đầu fail vì test normalizer chưa thay goalId bằng{id} trong path goalentries; đã sửa testhelper, không sửa JSONevidence/schema bằng tay. Lượt chọn cuối `mvnw.cmd -Dit.test=ReportFlowIT verify` PASS10unit/smoke+17IT,0lỗi/skip,1phút15giây, log target/t09-evidence-verify.log. ReportFlowIT tái ghi samples HTTP thực, checker report cuối PASS153samples/2operation. Các XML suite cộng lại vẫn176/0/0/0; lỗi trung gian ghi đầy đủ trong T09_VERIFICATION.md.
- npm generate/check PASS31operations/66schemas/606validations/27invalid rejected/generated/tsc, snapshot1.0.0compatibility và semantic1.1.0before/after PASS. RuntimeHTTP PASS153T09 samples/2API; hồi quy344saving/252transfer/239transaction/128wallet/113auth. ZIP/JARspec bằngsource, không testconfig; validate_docs.py PASS sau cập nhật (không thay thế backendtests).
- Thêm T09_REPORTS.md/T09_VERIFICATION.md, cập nhật STATE/TASKS/DECISIONS/API_CHANGELOG/API_CONTRACT/PROJECT_CONTEXT/ARCHITECTURE/DATABASE/TEST_PLAN/SETUP/SWAGGER_TEST/MOBILE_HANDOFF/README/contractsREADME. Không sửa snapshot1.0.0.
- Giới hạn: chưa clickSwagger/devflow/Android/staging/máy2, chưa EXPLAIN ANALYZE/nhiềuowners/tháng/productionload/percentiles/multi-replica/crashDB. D15/audioT10 vàgiới hạnchưachốt giữnguyên. **Dừng sau T09, không triển khai T10/voice hoặc T11.**


## T08 bổ sung — DONE: khôi phục mục tiêu theo yêu cầu người dùng (28/11/2026)

- Người dùng xác nhận bổ sung restore sau khi thảo luận việc bấm archive nhầm (D23). POST `/api/v1/goals/{id}/restore` nhận body version, JWT/owner, ví SAVINGS phải active; khóa wallet trước goal trong READ_COMMITTED, clear archivedAt, tăng version khi thay đổi. Giữ ID/wallet/deadline/lịch sử/tiền; không tạo goal hoặc tự ALLOCATE. Quá hạn vẫn restore và trả OVERDUE theo Clock. Already-active/current-version no-op200; stale409; foreign/missing404; closed-wallet409; invalid400.
- Java thêm RestoreGoalRequest, route GoalController, method GoalWriteService.restore/SavingsGoal.restore, SecurityConfig đúng route. SavingFlowIT thêm6tests (tổng37). IT auth/wallet/transaction/transfer chỉ đổi evidence version1.1.0. Không migration/pom/properties/.env/Compose/helper hoặc module T09.
- Contract1.1.0 thêm restoreGoal dùng schema VersionInput/GoalResponse cũ; tổng31operation,28implemented/3planned. Giữ snapshot nguyên1.0.0 ở contracts/releases/openapi-1.0.0.json. Validator kiểm toàn bộ operation/components/security1.0.0 giữ nguyên; TS/manifest/lock/fixtures/runtime checker đồng bộ1.1.0. Không thay shape cũ. Cập nhật DECISIONS/API_CHANGELOG/API_CONTRACT/BUSINESS_RULES/TASKS và tài liệu liên quan; mới [T08_RESTORE.md](T08_RESTORE.md) hướng dẫn Swagger/file/giới hạn.
- `mvnw.cmd verify` **BUILD SUCCESS159 tests=10unit/smoke+149IT,0failures/errors/skipped**,2phút56giây; XML cộng lại khớp. IT13auth+33migration+37saving+25transaction+25transfer/activity+16wallet. Log backend_app/target/t08-restore-verify.log. PASS restore giữ lịch sử/tiền/allocate lại/no-op/stale/overdue/owner/closed/strictinput, concurrent same-version một200/một409 và restore-vs-allocation không ghi khi còn archive. Không có build/test thất bại trong lượt bổ sung restore.
- `npm.cmd run generate/check` PASS31operations/66schemas/606validations/27invalid rejected, compatibility1.0.0/generated/tsc. Runtime PASS345saving samples đủ8operation,253transfer/activity+239transaction+128wallet+113auth trên contract1.1.0. ZIP/JAR spec bằng source, không chứa application-test.properties. `python documents/backend/validate_docs.py` PASS33Markdown/links/UTF8/template/fixtures. Một lần npm check gọi nhầm root thiếu package.json; đã chạy lại đúng contracts PASS, không phải test nghiệp vụ thất bại.
- Chỉ HTTP/MySQL Testcontainers biệt lập; chưa click Swagger/Android/staging/máy thứ hai, chưa ghi volume dev/benchmark/multi-replica/crash DB. Git status vẫn thất bại do không Git repo, không có diff/commit. Người dùng tự restart và test T08_RESTORE.md; giữ D15/audio/các giới hạn chưa xác nhận. **Dừng sau bổ sung T08, không làm T09.**

## T08 — DONE (backend local: goals/entries, allocate/release/archive và status động)

- Đọc lại AGENTS → PROJECT_CONTEXT → DECISIONS → STATE → TASKS và architecture/business/database/API/test plan/setup/code. Đối chiếu thực tế saving mới có entity/enums; T07 hoàn tất. D06/D11/frozen v1 đã CONFIRMED, không có quyết định nghiệp vụ mới cần hỏi. Không có Git repository để lấy diff; giữ stack/main/package/code có sẵn, không tạo lại app.
- Thêm7 operation: POST/GET goals, GET/PATCH goals/{id}, POST goals/{id}/archive, POST/GET goals/{id}/entries. Tổng27 implemented,3 planned (overview/monthly/voice). Owner lấy principal, ID/tiền JSON string. Goal gắn một SAVINGS wallet active, walletId bất biến; target không giới hạn bởi balance. ALLOCATE/RELEASE chỉ thay allocated/available, không balance/thu chi/transfer/activity.
- GoalService facade → GoalWriteService READ_COMMITTED: replay/reserve → khóa wallet trước goal → kiểm available/net riêng goal/archive → ghi/flush/snapshot/complete cùng commit. Collision rollback trước replay. PATCH/archive version metadata; entries append-only không đổi version metadata, vẫn khóa wallet/goal. Không sửa/xóa entry hoặc unarchive. RELEASE không vượt net của goal; ALLOCATE không vượt available dù goal khác/expense/transfer ghi đồng thời. Không lưu balance/current/status trùng.
- Query REPEATABLE_READ, batch goals/wallets và SUM riêng, không query theo từng item; entries count/items cùng snapshot, sort createdAt DESC,id DESC. Current/remaining/progress/status tính động theo Clock/ngày Việt Nam, BigDecimal HALF_UP2, completed ưu tiên overdue, tiến độ có thể>100. archivedAt độc lập status. Deadline hôm nay..2100-12-31; foreign/missing404; malformed400; kind/range sai400; state409 bằng mã lỗi v1 đã có. Archive net0 cho phép khi ví đã đóng, repeated current-version no-op200; ví đóng chặn create/PATCH/entry. Lịch sử/replay vẫn đọc được.

### File T08

- Mới saving/controller GoalController/GoalEntryController; dto/request CreateGoalRequest/UpdateGoalRequest/ArchiveGoalRequest/CreateGoalEntryRequest; dto/response GoalResponse/GoalListResponse/GoalEntryResponse/GoalEntryPageResponse; enums GoalStatus.
- Mới saving/service GoalService/GoalWriteService/GoalQueryService/GoalEntryService; repository GoalRepository/GoalEntryRepository/GoalQueryRepository. SavingsGoal thêm replace/archive, không đổi mapping/walletId. WalletRepository/WalletAccessService thêm ownedMany theo lô; SecurityConfig mở đúng7 route.
- SavingFlowIT31 mới; 4 IT auth/wallet/transaction/transfer chuyển probe deny sang overview T09. Contract chỉ7 implementation statuses/descriptions/types comments và tooling check:saving-runtime; không shape/version mới, semantic comparison PASS.
- Thêm [T08_SAVING.md](T08_SAVING.md) hướng dẫn từng API/file/khóa, [T08_VERIFICATION.md](T08_VERIFICATION.md) bằng chứng. Cập nhật TASKS/DECISIONS/PROJECT_CONTEXT/ARCHITECTURE/DATABASE/TEST_PLAN/API_CONTRACT/API_CHANGELOG/SETUP/SWAGGER_TEST/MOBILE_HANDOFF/README/contracts README.

### Kiểm tra đã chạy T08

- Docker28.3.2 sẵn sàng. Lượt chọn SavingFlowIT đầu BUILD SUCCESS10unit/smoke+25IT. Sau bổ sung6case, full `mvnw.cmd verify` **BUILD SUCCESS153 tests=10unit/smoke+143IT,0failures/errors/skipped**,2phút36giây. IT13auth+33migration+16wallet+25transaction+25transfer/activity+31saving. XML đã cộng lại; log target/t08-saving-verify.log và target/t08-verify-final.log.
- PASS ví1triệu/khẩn cấp200k/500k40%/laptop400k/20triệu2%/available400k; status/completion/overdue/release; owner/input/date/Unicode/version/closed/archive/history. PASS key replay/concurrent same/different payload/scope owner/path/goal, rollback sau goal/entry insert rồi retry. PASS cạnh tranh allocations/releases, allocation-vs-expense/transfer/delete-income/archive, create-vs-close và stale metadata edits. Không thành thu/chi/activity, không đổi tổng tiền.
- npm generate/check PASS30operations/66schemas/583validations/27invalid rejected/generated/tsc. Runtime PASS286 T08 samples đủ7operation,253transfer/activity+239transaction+128wallet+113auth. Packaged frozen OpenAPI bằng source, không test config trong JAR. Semantic comparison target/t08-frozen-shape-check.txt PASS.
- Wrapper ban đầu không chạy trong sandbox; chạy quyền môi trường phù hợp thành công. Một compile trung gian lỗi helper trùng đã sửa; không có test assertion thất bại. Không che lỗi bằng skip test; chi tiết trong T08_VERIFICATION.md.
- Sau chỉnh mô tả Swagger cuối: regenerate/check và `mvnw.cmd -DskipTests package` PASS, chỉ packaging không cộng test; ZIP spec bằng source/frozen shape vẫn PASS. `python documents/backend/validate_docs.py` PASS32 Markdown sau cập nhật; chỉ kiểm tài liệu/link/UTF8/template/fixtures.

### Giới hạn và điểm dừng T08

- Chỉ HTTP/MySQL Testcontainers biệt lập, không đọc .env/ghi fixture lên volume dev hoặc tự click Swagger. Chưa Android/staging/máy thứ hai/benchmark/EXPLAIN/multi-replica/crash DB. Người dùng tự khởi động lại source `start-local.ps1 -Port 8081`, kiểm health và theo T08_SAVING.md; không cần reset DB.
- Không sửa migrations V1–V4/pom/properties/Compose/helper/.env, không áp giới hạn100goals/50ví chưa xác nhận. D15/audio T10 vẫn OPEN. Không triển khai report overview/monthly T09 hoặc voice T10. **Dừng sau T08 để người dùng tự chạy và hiểu.**

## T07 — DONE (backend local: transfer nguyên tử/list và activity timeline)

- Theo yêu cầu chỉ T07, đọc AGENTS/ngữ cảnh/task/spec/business/architecture/database/test plan và source. T06 đã có wallet locks/balances/idempotency/thu chi; transfer mới có entity. D07/D11/D21 đã CONFIRMED nên không cần chốt lại nghiệp vụ. Git status thất bại vì workspace chưa là Git repository; không có Git diff/commit, không tạo lại app.
- Thêm3 operation: POST/GET `/api/v1/transfers`, GET `/api/v1/activities`; tổng20 operation hiện có. Không thêm transfer detail/PATCH/DELETE hoặc goal/overview/monthly/voice. Giữ Boot3.2.3/Java21/MySQL8.0.36/V1–V4/contract1.0.0, helper -Port và .env/Compose hiện có.
- TransferService facade và TransferWriteService READ_COMMITTED giữ reserve/khóa hai ví theo ID tăng/check delta/insert một Transfer/complete snapshot cùng commit. Hai ví khác nhau/cùng principal/active/VND, chỉ available nguồn, không phí. Không ghi income/expense hoặc balance trùng. Rollback transfer/key làm cả hai số dư giữ nguyên; unique conflict kết thúc transaction lỗi trước replay. Cùng key/body trả201 gốc; đổi payload/path409; lỗi không chiếm key. Reverse transfer là row mới, không sửa/xóa row cũ.
- GET transfer filter page/size/from/to/walletId (match nguồn OR đích), sort occurredOn DESC,id DESC. GET activity gộp UNION ALL live transactions và transfers; mỗi transfer một item, bỏ soft-deleted/goal entries. Kind INCOME/EXPENSE bằng record.type, TRANSFER dùng TransferResponse; DTO sealed bảo vệ hai shape. Timeline sort occurredOn DESC,createdAt DESC,kind ASC,recordId DESC (ID numeric); không thêm bảng activity. SQL kiểm owner cả nguồn và đích, bind params, count/items cùng REPEATABLE_READ snapshot; không N+1 service theo item.
- Input/output đúng frozen schema: ID/tiền string, amount1–15digits, note optional/null<=255codepoints, occurredOn1900..today Việt Nam/Clock, timestamps UTC. Same wallet400 INVALID_REQUEST; foreign/missing404; closed/overflow409 CONCURRENT_MODIFICATION; thiếu available409 INSUFFICIENT_AVAILABLE_BALANCE; malformed date400 INVALID_DATE_FORMAT; future422 FUTURE_TRANSACTION_DATE. Không thêm mã lỗi mới hoặc tự áp giới hạn50ví.

### File T07

- Mới: transfer/controller/TransferController; dto/request/CreateTransferRequest; dto/response/TransferResponse/TransferPageResponse; service/TransferService/TransferWriteService/TransferQueryService; repository/TransferRepository/TransferQueryRepository. Transfer entity hiện có giữ nguyên.
- Mới trong report: ActivityController/ActivityService/ActivityRepository, ActivityKind, ActivityResponse sealed/TransactionActivityResponse/TransferActivityResponse/ActivityPageResponse. Chỉ read model T07, không report T09. Common.util.LedgerQuery parse2 list routes; SecurityConfig mở đúng3 operation.
- TransferActivityIT25 mới; AuthFlowIT/WalletFlowIT/TransactionFlowIT đổi probe deny sang goals T08. Không sửa service financial T05/T06, migrations/pom/properties/helper startup. Contracts thêm check:transfer-runtime,3 metadata statuses/descriptions và types regenerate; semantic JSON khác bằng source T06 (target/t07-frozen-shape-check.txt).
- Thêm [T07_TRANSFERS.md](T07_TRANSFERS.md), [T07_VERIFICATION.md](T07_VERIFICATION.md); cập nhật TASKS/DECISIONS/API_CHANGELOG/API_CONTRACT/PROJECT_CONTEXT/ARCHITECTURE/DATABASE/TEST_PLAN/SETUP/SWAGGER_TEST/MOBILE_HANDOFF/README/contracts README.

### Kiểm tra đã chạy T07

- Compile PASS, không tính test. Docker daemon28.3.2 sẵn sàng trước IT. Lượt chọn TransferActivityIT đầu BUILD SUCCESS10 unit/smoke+24 IT,0 lỗi/skip, log target/t07-transfer-verify.log. Sau đó thêm case input max15digits chuyển đủ tiền không làm tròn.
- Full `mvnw.cmd verify`: **BUILD SUCCESS,10 unit/smoke+112 IT=122 tests,0 failures/errors/skipped**,2phút14giây. Surefire5limiter+1config+4smoke; IT13auth+33migration+25transaction+16wallet+25transfer/activity. Log target/t07-verify-final.log và XML surefire/failsafe. Không có lượt Maven test thất bại trong T07.
- PASS tổng1triệu không đổi khi chuyển100k; allocated không đổi/không chuyển quáavailable; owner/closed/validation/Unicode/date/precision; không income/expense rows. PASS same-key concurrent, khác payload/path, retry/snapshot/null note, rollback sau insert và retry; transfers cạnh tranh, transfer-vs-expense, A→B/B→A không khóa ngược, close destination race. PASS filters/either wallet, timeline một transfer/loại deleted/allocation, đủ4sort keys/trùng timestamp/overlap IDs/page không lặp.
- npm generate/check PASS:30operations/66schemas,583 validation hợp lệ/27 payload sai bị từ chối, generated types khớp/tsc. Runtime sau verify PASS254 HTTP samples T07 đủ3 operation+kind/type invariant;239 T06,128 wallet,113 auth. Samples target/t07-http-examples.json không auth response/bearer headers. ZIP/JAR PASS frozen spec bằng source, không chứa test properties.

- `python documents/backend/validate_docs.py` PASS30 Markdown/relative links/UTF8/POM/fixtures sau cập nhật tài liệu; không thay thế Maven/OpenAPI/TypeScript/MySQL tests.

### Giới hạn và điểm dừng T07

- Chỉ Testcontainers biệt lập, không đọc .env/ghi thử hoặc reset volume dev; chưa app T07 trên dev, click Swagger, Android/staging/máy thứ hai. Người dùng tự khởi động lại source và test theo T07_TRANSFERS.md; helper -Port8081 vẫn dùng với cú pháp `-Port 8081`.
- Chưa benchmark/EXPLAIN dataset lớn/multi-replica hoặc crash DB tại commit. Allocation là SQL fixture test để bảo vệ available và loại khỏi timeline, không module T08. Monthly report T09 chưa có API để kiểm; T07 chứng minh transfer không tạo income/expense và không xuất hiện trong activity INCOME/EXPENSE.
- D15 staging/deadline, audio T10 và giới hạn ví/goals còn như trước. **Dừng sau T07; không tự làm T08 hoặc T09**.

## Hỗ trợ khởi động/Swagger — 27/11/2026

- Người dùng gửi log app thất bại vì `Port 8080 was already in use`. Log cho thấy Hikari kết nối MySQL, Flyway validate4 migrations và schema version4 up-to-date; lỗi HTTP port xảy ra sau đó. Không phải lỗi mật khẩu/migration. Probe đọc localhost8080 trong phiên hỗ trợ không có health; không tự dừng tiến trình khác hoặc reset volume.
- start-local.ps1 thêm -Port (1..65535), mặc định8080/honor SERVER_PORT khi không truyền -Port. Kiểm cổng bằng .NET TCP listeners trước Compose/Maven, thông báo Ctrl+C/đổi cổng khi bận, forward --server.port đúng giá trị và in URL Swagger. -DatabaseOnly giữ hành vi cũ. Không đổi Java/pom/contract/migration/.env.
- Đã chạy5 kiểm tra ở target/port-startup-smoke.ps1 trong fixture riêng: socket cổng bận bị chặn trước Docker/Maven; DatabaseOnly không kiểm HTTP; -Port ghi đè SERVER_PORT đang bận; SERVER_PORT dùng khi không có -Port; port0 bị từ chối trước Docker. Tất cả PASS. Docker/Maven là stub nên không coi đây là app/DBdev đã khởi động thành công.
- SETUP và SWAGGER_TEST cập nhật lệnh -Port8081, URL tương ứng, bảng lỗi và walkthrough đủ17 operation đến T06 với body/ID/version/key/số dư mong đợi. Cần dùng cú pháp `-Port 8081` (có khoảng trắng). Chưa click browser hoặc chạy lại97 test/backend thật ở lượt sửa script;97 tests/HTTP schemas PASS là bằng chứng T06 trước đó.

## T06 — DONE (backend local: thu/chi CRUD, filter/paging, locks/invariants/idempotency)

- Chỉ triển khai T06 theo yêu cầu, đọc lại AGENTS/ngữ cảnh/task/business/schema/architecture/frozen contract và source thực tế. T05 đã có wallet/category/locks/balances/idempotency, transaction mới có entity/enums; chưa có controller/service/repository thu/chi. Không có Git repository để lấy diff; giữ main/pom/Wrapper/Compose/properties/.env và migrations V1–V4.
- Thêm5 operation: POST/GET `/api/v1/transactions`, GET/PATCH/DELETE `/api/v1/transactions/{id}`. Tổng17 operation đã có runtime gồm health/auth/profile/wallet/category/transaction; transfer/saving/report/voice còn deny/planned. Owner từ principal, foreign/missing/deleted404, thiếu JWT401. ID/tiền string, note nullable luôn có trong response, labels và UTC timestamps, totalElements string. Không trả JPA entity hoặc Spring Page.
- Create amount nguyên1–15 chữ số, INCOME/EXPENSE và source MANUAL/VOICE; không có UNKNOWN. Ngày1900..hôm nay Việt Nam theo Clock, malformed400 INVALID_DATE_FORMAT/future422 FUTURE_TRANSACTION_DATE. Category active/phù hợp type422. PATCH đủ form gồm note required nullable, source bất biến/version integer; DELETE query version/no body,204/xóa mềm, gọi lần hai404. Ví đóng không ghi/sửa/xóa lịch sử (409 CONCURRENT_MODIFICATION), vẫn đọc được.
- TransactionService facade đứng ngoài write proxy để đọc replay sau rollback unique conflict. TransactionWriteService READ_COMMITTED: reserve idempotency, khóa wallet, kiểm final balance/allocated/available, insert và complete response cùng commit. Cùng key/body trả201 snapshot gốc kể cả sau sửa/xóa/đóng ví; khác payload/path409. Lỗi sau insert rollback cả ledger/key, retry được. Không TTL hoặc commit riêng từng bước.
- Update/delete đọc walletId bằng scalar projection scope owner (không cache entity stale), khóa mọi ví theo ID tăng dần rồi khóa transaction, kiểm lại walletId/version. Đổi ví khi edit kiểm cả hai ví; pointer khác khi chờ trả409 STALE_RESOURCE, không khóa thêm sai thứ tự. Delta bỏ ảnh hưởng cũ/thêm ảnh hưởng mới hoặc đảo khi delete; từ chối nếu available âm hay vượt DECIMAL19 trước ghi. Không ghi balance trùng vào wallets.
- GET list/detail dùng read-only REPEATABLE_READ; joins owner/labels trong một query items, count cùng snapshot. Sort occurredOn DESC,id DESC; filter from/to inclusive, walletId/type/categoryCode, page0/size20 mặc định, size<=100. Unknown/duplicate/sort tùy ý/date range sai bị400; wallet filter foreign404. History category inactive vẫn đọc/filter được; categoryCode không khớp trả list rỗng. Không N+1 label/wallet theo từng item; chưa benchmark lớn.

### File T06

- Mới: transaction/controller/TransactionController; dto/request CreateTransactionRequest/UpdateTransactionRequest, dto/response TransactionResponse/TransactionPageResponse; service TransactionService/TransactionWriteService/TransactionQueryService; repository TransactionRepository/TransactionQueryRepository; common/util/DateValues; test transaction/TransactionFlowIT.
- Sửa: FinancialTransaction thêm replace/softDelete giữ source immutable; WalletAccessService thêm lockActiveOwned theo ID; WalletBalanceService.checkChanges kiểm delta; CategoryService/CategoryRepository thêm lookup active/type. RequestValues thêm parse nonnegative, SecurityConfig mở5 route, IdempotencyService chỉ chỉnh comment DTO; AuthFlowIT/WalletFlowIT đổi probe deny sang transfers T07.
- Contract1.0.0 chỉ5 implementation statuses và descriptions đổi, semantic JSON khác giữ nguyên; evidence target/t06-frozen-shape-check.txt. Types regenerate; tooling check:transaction-runtime mới. Thêm [T06_TRANSACTIONS.md](T06_TRANSACTIONS.md) và [T06_VERIFICATION.md](T06_VERIFICATION.md); cập nhật TASKS/DECISIONS/API_CHANGELOG/API_CONTRACT/PROJECT_CONTEXT/ARCHITECTURE/DATABASE/TEST_PLAN/SETUP/SWAGGER_TEST/MOBILE_HANDOFF/README/contracts README.

### Kiểm tra đã chạy T06

- Docker daemon28.3.2 đang hoạt động. Compile PASS (không tính test). Lượt chọn TransactionFlowIT đầu PASS10 unit/smoke+23 IT,0 lỗi/skip, log target/t06-transaction-verify.log. Sau đó bổ sung2 test race close/delete-expense và delete-income/create-expense.
- `mvnw.cmd verify` cuối **BUILD SUCCESS: 10 unit/smoke +87 IT =97 tests,0 failures/errors/skipped**,1phút52giây, log target/t06-verify-final.log. Surefire:5 limiter+1config+4smoke. Failsafe:13auth+33migration+16wallet+25transaction. MySQL8.0.36 thật trong container riêng. Không có lượt test thất bại trong phiên T06.
- PASS lifecycle/số dư/allocated/owner/closed/softdelete, input/date Việt Nam/Unicode/note/source/version, filters/paging/sort/labels. PASS đồng thời cùng key (1row/2response201), khác payload/path409, expenses150k với available200k chỉ một thành công, stale edits, đổi ví ngược chiều, pointer recheck sau chờ, hai race thu/chi/close mới. Injected failure sau insert rollback ledger/key và retry; overflow trước ghi được chặn.
- npm generate/check PASS:30operations/66schemas,583 validation hợp lệ/27 payload sai bị từ chối, generated types khớp/tsc. Runtime checks cuối PASS239 HTTP samples đủ5 T06,128 đủ6 T05,113 đủ5 T04. T06 evidence không có auth response hoặc bearer headers. ZIP/JAR check PASS spec bằng source và không chứa application-test.properties.

- `python documents/backend/validate_docs.py` PASS28 Markdown/relative links/UTF8/template/fixtures sau khi cập nhật docs; đây không thay thế Maven/contract/runtime checks.

### Giới hạn và điểm dừng T06

- Hoàn tất backend local; tiêu chí **mobile nhập tay end-to-end chưa được chạy**, chưa Android/staging/máy thứ hai hoặc click Swagger browser trong phiên. Người dùng đã tự chạy T05 theo hội thoại, nhưng phiên T06 không truy cập/ghi thử vào volume dev và không reset dữ liệu. Tự khởi động lại và test theo T06_TRANSACTIONS.md.
- Chưa benchmark dataset lớn/EXPLAIN/latency/multi-replica hoặc fault injection chết DB giữa commit. Allocation trong test là fixture để kiểm tra khả dụng, không có endpoint T08. Không coi cạnh tranh thu/chi đã PASS là transfer/goal writer đã có.
- Không migration mới, không đổi stack/hợp đồng/quy tắc tiền. D15 staging/deadline, audio T10 và giới hạn số ví/goals còn như trước. **Dừng sau T06, không bắt đầu T07** nếu người dùng chưa yêu cầu.

## T05 — DONE (ví/danh mục, ownership/version/balance/idempotency)

- Đã đọc lại AGENTS → PROJECT_CONTEXT → DECISIONS → STATE → TASKS và tài liệu/code liên quan sau compact. Trước sửa, code có auth/profile, schema/entity ví/danh mục và WalletSetupService, chưa có wallet CRUD/idempotency. Workspace không có Git repository nên không có diff để xác định baseline người dùng; giữ main/pom/Wrapper/V1–V4, không tạo lại app.
- Người dùng đã xác nhận READ_COMMITTED, tạo ví khóa user, rename/close khóa ví và version chống ghi đè; ghi D11 CONFIRMED trong DECISIONS. Không hỏi lại; không áp giới hạn 50 ví còn là đề xuất.
- Đã triển khai6 operation: POST/GET `/api/v1/wallets`, GET/PATCH `/api/v1/wallets/{id}`, POST `/api/v1/wallets/{id}/close`, GET `/api/v1/categories`. Tổng12 operation đã có runtime gồm health/auth/profile. Principal quyết định owner, foreign/missing resource404, thiếu token401; API task sau vẫn deny. `/me` đổi walletSetupRequired sau tạo ví qua API, không tự tạo ví khi register.
- Tên trim1–80 codepoints, unique theo owner/collation kể cả ví đóng. OpeningBalance input string0–15 chữ số, kind REGULAR/SAVINGS chỉ nhập khi tạo; JSON unknown/duplicate/coercion bị từ chối. Money/ID response string, version integer. Currency serverVND. Rename/close khóa owner-wallet và kiểm version; ví có tiền/phân bổ không đóng, lịch sử không xóa. Close lại bằng version hiện tại là no-op200; stale409.
- BalanceRepository chỉ đọc các bảng nguồn, SUM riêng không nhân dòng; bỏ deleted transactions, tính transfer và net goal entries. List/detail dùng snapshot REPEATABLE_READ. Không có balance lưu trùng hoặc endpoint ghi ledger của T06–T08. Dữ liệu bị sửa trực tiếp vi phạm bất biến/precision trả500 an toàn.
- Tạo ví: transaction READ_COMMITTED, khóa user trước insert FK idempotency tránh nâng shared-lock deadlock, reserve/insert/response snapshot/complete cùng commit. Key UUIDv4 lowercase theo owner; SHA256 method/path/normalized DTO, thứ tự JSON không ảnh hưởng. Retry trả201/snapshot gốc kể cả ví đã sửa sau đó; khác payload/path409. Unique collision rollback rồi mới đọc replay; lỗi sau insert rollback cả ví và placeholder. Không TTL key hoặc tự retry vô hạn.

### File và tài liệu T05

- wallet controller/DTO/WalletService/WalletCreationService/WalletAccessService/WalletBalanceService/WalletBalanceRepository, mở rộng WalletRepository/entity. category controller/DTO/service/repository đọc active seed. common.idempotency repository/service/collision và entity.complete. UserService/UserRepository thêm public method khóa user, không inject repository liên module.
- common.util RequestValues/VersionDeserializer, SecurityConfig mở đúng sáu operation, JsonConfig từ chối enum số, GlobalExceptionHandler ánh xạ lock/unique an toàn. AuthFlowIT chuyển probe deny sang transactions; thêm WalletFlowIT16. Không sửa pom/properties/Compose/.env/migration.
- OpenAPI1.0.0 đổi6 x-implementation-status sang implemented-t05 và mô tả info/tag cho đúng trạng thái runtime. So JSON trước/sau bỏ description/x-implementation-status thì mọi node còn lại bằng nhau, evidence target/t05-frozen-shape-check.txt. Types generate/check PASS; thêm check:wallet-runtime. Hướng dẫn [T05_WALLETS.md](T05_WALLETS.md), bằng chứng [T05_VERIFICATION.md](T05_VERIFICATION.md); cập nhật TASKS/DECISIONS/DATABASE/ARCHITECTURE/PROJECT_CONTEXT/API_CONTRACT/API_CHANGELOG/SETUP/SWAGGER_TEST/MOBILE_HANDOFF/README/TEST_PLAN/contracts README.

### Kiểm tra T05 đã chạy

- Compile/test-compile PASS. Verify đầu dừng vì Docker tắt, không coi IT đã chạy; đã mở Docker Desktop, daemon28.3.2. Lần kế tiếp có2 test errors do Mockito spy qua proxy MANDATORY; sửa test gắn spy target, không nới transaction. Ghi cả lần lỗi tại T05_VERIFICATION.md.
- `mvnw.cmd verify` cuối **BUILD SUCCESS: 10 unit/smoke +62 IT=72 tests, 0 failures/errors/skipped**. IT gồm AuthFlowIT13 +DatabaseMigrationIT33 +WalletFlowIT16. MySQL8.0.36 container biệt lập. Log target/t05-verify-final.log, XML reports surefire/failsafe.
- PASS ba ví tổng1triệu, /me flag, owner/auth404/401, Unicode/strictinput/query/version/immutable fields, case-insensitive unique, category11/7/4/active, close/lịch sử/listincludeClosed, stale rename đồng thời. PASS cùng key song song chỉ1 ví/snapshot, khác payload/path409, key scope owner, rollback sau insert và retry; common unique collision hai transaction rollback rồi replay. Close chờ khóa ví và thấy ledger vừa commit. Formula multi-source/softdelete/allocation và fail-closed overflow/negative PASS.
- `npm.cmd run generate` và `npm.cmd run check` PASS: frozen OpenAPI30 operations/66 schemas,583 lượt hợp lệ/27 payload sai bị từ chối, generated types khớp và tsc PASS. `check:wallet-runtime` PASS128 HTTP samples đủ6 T05 operations; `check:auth-runtime` PASS113 samples đủ5 T04 operations. Evidence T05 không chứa auth response hoặc token headers.
- Sau cập nhật implementation metadata, `mvnw.cmd -Dtest=IdentityServiceApplicationTests package` PASS4 smoke (health/security/Swagger/frozen spec) và đóng gói JAR thành công, log target/t05-swagger-package.log. python validate_docs.py PASS26 Markdown/link/UTF8/template/fixtures; không thay thế Maven/runtime checks.
- Description Swagger cuối cùng được đóng gói lại bằng -DskipTests package PASS (chỉ packaging, không tính test); kiểm tra ZIP xác nhận frozen spec trong JAR bằng source, không có test config trong runtime JAR. Log target/t05-package-docs.log.

### Giới hạn và điểm dừng T05

- Chưa tự chạy luồng T05 trên database/volume dev hoặc tạo ví demo; không xóa/reset volume. Testcontainers độc lập, không đọc .env. Người dùng tự khởi động lại source và thử Swagger theo T05_WALLETS.md. Chưa tự click browser, chưa Android/staging/máy thứ hai hoặc benchmark lớn.
- D11 xác nhận và tests T05 không thay thế cạnh tranh expense/transfer/allocation ở T06–T08. Các API đó cùng report/voice chưa triển khai. D15 và MIME/duration T10 còn OPEN. Không áp giới hạn 50 ví.
- Dừng sau T05 để người dùng tự chạy và hiểu. **Không bắt đầu T06**; chỉ tiếp tục khi người dùng yêu cầu.

## Hỗ trợ test Swagger — 18/11/2026

- Theo yêu cầu người dùng test bằng Swagger, thêm springdoc-openapi-starter-webmvc-ui2.5.0 trong pom, giữ Boot3.2.3/Java21 và API v1.0.0. Maven resources đóng gói nguyên file contract frozen vào META-INF/resources/openapi.json; không tạo spec JSON bản sao sửa tay.
- Swagger UI `/swagger-ui/index.html` dùng `/openapi.json`; persistAuthorization=false, tắt default Petstore/external validator. Security chỉ mở GET trang/assets/spec/config Swagger, giữ Bearer/session ở API; `/v3/api-docs` suy ra từ controller vẫn bị chặn để không nhầm với contract frozen.
- Thêm smoke test Swagger HTML/JS/config/spec equality/Bearer scheme, giữ kiểm tra các đường dẫn tài chính bị chặn. Hướng dẫn từng bước register/login/Authorize/me/refresh/logout ở SWAGGER_TEST.md. Không làm T05 hoặc đổi API payload/migration.
- Kiểm tra mvnw.cmd verify PASS: 10 unit/smoke +46 IT=56, 0 failures/errors/skipped; Swagger smoke tải HTML/JS/config/frozen spec thành công. Log target/swagger-verify.log; chưa tự click/render UI trong browser hoặc tạo tài khoản lên volume dev. Xem SWAGGER_TEST.md.

## T04 — DONE (auth/profile, JWT/session/errors/rate limit)

- Chỉ thực hiện T04 theo yêu cầu. Đã đọc ngữ cảnh/schema/frozen contract và source T03; giữ Boot3.2.3/Java21/MySQL8.0.36/V1–V4. Người dùng xác nhận D12/defaults: access15 phút, session7 ngày không gia hạn, JWTskew30 giây, BCrypt12, login5 failures/phút/IP+email, refresh30/phút/session. Ghi D12/D22 trong DECISIONS.
- Đã triển khai register/login/refresh/logout/me. Register chuẩn hóa email/displayName, password giữ nguyên và kiểm tra Unicode/UTF8bytes, lưu BCrypt hash, không tạo token/ví. Login tạo session và raw refresh32byte, DB chỉ lưuSHA256hash; JWT HS256 qua Nimbus/Spring Security và env secret bắt buộc.
- Refresh tìm pointer rồi khóa session trước token, rotate nguyên tử. Reuse COMMIT revoke trước khi facade ném401; logout revoke đúng session. JWT kiểm chữ ký/algorithm/claims/time bằng Clock, mỗi request kiểm tra session DB. /me lấy principal, đọc trạng thái có ví qua public service tối thiểu; chưa làm wallet CRUD T05.
- JSON strict (unknown/duplicate/wrong-type/trailing payload), ApiError MVC/security thống nhất, X-Trace-Id tương ứng. Rate limiter Clock fixed-window60s trong một JVM, quota/size configurable, Retry-After. Stateless Bearer, không cookie, no-store. MVC INFO/DTO toString redacted tránh credential trong log.

### File và cấu hình T04

- pom thêm starter-oauth2-resource-server theo Boot BOM, không JJWT hoặc đổi version. auth controller/dto/service/repository; UserService/UserProfileService/UserRepository/UserResponse/UserController; WalletSetupService/WalletRepository chỉ đọc exists.
- common/config AuthConfig/JsonConfig/SecurityConfig, common/security principal/error handler, common/exception ApiError/ApiException/ApiErrors/GlobalExceptionHandler. AuthSession/RefreshToken thêm thao tác revoke/consume/markUsed, không đổi cột/migration.
- application.properties/.env.example/start-local.ps1 và initialize-auth-secret.ps1: bắt buộc keyJWT, defaults và script generate keylocal kín. Đã tạo key trong .env nếu thiếu và chạy lại giữ nguyên; không hiển thị giá trị. Không chạy app T04 hoặc ghi demo account trên volume DBdev trong phiên này.
- Tests AuthConfigTest/AuthRateLimiterTest/AuthFlowIT/MutableClock/application-test.properties. Smoke T01 cập nhật expectation401 đúng T04; T03IT kích hoạt profiletest, schema tests giữ nguyên. Test key không nằm trong runtime JAR, BCrypt testcost4 riêng; defaults production12.
- Contract OpenAPI vẫn1.0.0 frozen: chỉ đổi implementation metadata/descriptions cho5 operation; types regenerate. Thêm check:auth-runtime với samples đã che token. AUTH/SETUP/PROJECT_CONTEXT/API_CONTRACT/MOBILE_HANDOFF/README/TEST_PLAN/DECISIONS/TASKS/API_CHANGELOG cập nhật, thêm T04_AUTH.md/T04_VERIFICATION.md.

### Kiểm tra T04 đã chạy

- Compile/package -DskipTests PASS nhưng không tính test. Docker engine lúc đầu tắt, đã khởi động Desktop và chạy MySQL Testcontainers8.0.36 thành công. Wrapper chạy ngoài sandbox cho cache/Docker.
- Verify đầu có5 auth test lỗi ở test HttpURLConnection khi POST401; đổi sang JDK HttpClient, không đổi API401. Lần sau còn1 lỗi log capture gom clientMap request; đã tách phạm vi server/tắt DEBUG client test. Tiếp tục bổ sung bảo vệ MVCINFO và probe request validation/JSON lỗi để không log rejected credentials. Chi tiết và logs trong T04_VERIFICATION.md.
- Verify cuối **BUILD SUCCESS: 9 unit/smoke +46 IT=55, 0 failures/errors/skipped**. AuthFlowIT13 (HTTP thật), DatabaseMigrationIT33, AuthRateLimiterTest5, AuthConfigTest1, smoke3. Log target/t04-verify-delivery.log và reports surefire/failsafe. Session deadline căn DATETIME(6), probe Clock nanosecond xác nhận sessionExpiresAt không đổi sau refresh.
- PASS register/hash/Unicode72byte/name100codepoints/duplicate, JSONerrors/no leaks, JWTwrong signature/alg/iss/aud/foreignsession, expiry/skew/absolute session, rotation/reuse commit/logout riêng, simultaneous refresh, rate windows/RetryAfter/bounded memory/reset, walletSetup flag và log server không password/raw tokens.
- npm.cmd run generate/check PASS cho frozen schema/types; npm.cmd run check:auth-runtime PASS cho 113 response HTTP đã che token của cả5 operation. Samples target/t04-http-examples.json; không chứa token thật.
- python documents/backend/validate_docs.py PASS; git status vẫn thất bại vì workspace không phải Git repository, không có diff/commit. Không sửa migrations đã áp.

### Giới hạn và điểm dừng T04

- Chưa chạy application T04 với volume dev, chưa Android/staging/máy thứ hai. Hướng dẫn tự chạy/key/register/login/me/refresh/logout tại T04_AUTH.md. Khi user chạy start-local.ps1, Flyway có thể áp migration T03 còn thiếu; phiên này không tự làm việc đó.
- Chưa benchmark BCrypt12 (testcost4), tải lớn, multiple replicas/trusted proxy; limiter hiện theo JVM, quota mất khi restart. Không log payload DEBUG/TRACE như cấu hình bàn giao.
- Các endpoint ví/tài chính/voice vẫn planned/deny, chưa có ownership resource tài chính hoặc idempotency/row-lock money tests. /me read-only không đồng nghĩa T05 đã triển khai.
- Contract v1.0.0 không đổishape; D15 staging/deadline và MIME/duration T10 vẫn OPEN. Dừng sau T04 để người dùng tự chạy/hiểu, không tự chuyển T05.

## T03 — DONE (migration và JPA mapping trên MySQL biệt lập)

- Theo yêu cầu trực tiếp, chỉ làm T03. Đã đối chiếu source thực tế (Boot 3.2.3/Java 21/pom/health/tests) với DATABASE, ARCHITECTURE, contract v1.0.0 frozen và quyết định đã xác nhận. Trước T03 chưa có migration hoặc entity.
- V1–V4 trong backend_app/src/main/resources/db/migration tạo 10 bảng, 11 FK RESTRICT, CHECK/unique/index và 11 danh mục hệ thống. Không seed user/credential hoặc dữ liệu tài chính demo; không có balance/available/currentAmount lưu trùng. Migration sau khi áp là bất biến.
- Đã có 10 entity trong module sở hữu, 5 enums và 3 common/entity mapped superclass. Liên module scalar ID, không cascade; BigDecimal DECIMAL(19,0), Instant/UTC, LocalDate, enum VARCHAR, CHAR và JSON mapping rõ ràng. @Version cho user/wallet/transaction/goal; @Digits ngăn JPA ghi VND lẻ.
- pom chỉ thêm Maven Failsafe để chạy DatabaseMigrationIT ở verify, không đổi dependency/Boot/Java/MySQL. Chưa thêm repository/service/controller/DTO nghiệp vụ hoặc module rỗng. Main/config/security/Compose/.env không sửa.

### Kiểm tra T03 đã chạy

- Docker engine ban đầu chưa chạy; đã khởi động Docker Desktop và docker info thành công (28.3.2). Maven Wrapper chạy bằng quyền ngoài sandbox để truy cập cache/Docker.
- Verify lần đầu: 3 smoke PASS, 30 IT có 22 failure do assertion nhầm số FK và wrapper exception của MySQL CHECK. Migration/Hibernate validate/roundtrip chạy được. Đã sửa tests kiểm tra mã SQLException cụ thể, không nới ràng buộc hoặc sửa migration đã áp.
- Verify cuối: **BUILD SUCCESS; 3 smoke +33 IT, 0 failures/errors/skipped**, MySQL Testcontainers 8.0.36 biệt lập. Empty DB migrate V1–V4, migrate lần hai 0 thay đổi/history checksum giữ nguyên; 11 categories không seed trùng. Hibernate validate đủ 10 entity, FK/CHECK/unique/index/DECIMAL/JSON/date/UTC và optimistic stale writer PASS.
- Log: backend_app/target/t03-verify.log và t03-verify-final.log; surefire-reports (3 tests) và failsafe-reports (33 tests). Xem T03_VERIFICATION.md cho lệnh và giới hạn.
- npm.cmd run check trong contracts: PASS, contract frozen v1.0.0/583 lượt hợp lệ/27 payload sai/types khớp/tsc PASS. API không thay đổi.
- python documents/backend/validate_docs.py: PASS; kiểm tra tài liệu/link/UTF-8/template/fixtures, không thay thế test backend.
- git status --short thất bại vì chưa có Git repository; không có Git diff/commit. Không hiển thị giá trị secret.

### File và tài liệu

- Mới: migration V1–V4; auth/user/wallet/category/transaction/transfer/saving/common.idempotency entity và module enums; common/entity; common/persistence/DatabaseMigrationIT.
- Sửa pom (Failsafe); STATE/TASKS/DATABASE/DECISIONS/ARCHITECTURE/SETUP/PROJECT_CONTEXT/README/TEST_PLAN/API_CHANGELOG. Thêm T03_DATABASE.md giải thích từng bước và T03_VERIFICATION.md bằng chứng.
- Lựa chọn kỹ thuật được ghi: VARCHAR enum thay native ENUM ngầm, scalar IDs, DB-generated technical timestamp UTC, collation tên/email case-insensitive nhưng accent-sensitive, placeholder idempotency hai response fields cùng nullable. Không tự xác nhận D11/D12.

### Giới hạn và điểm dừng T03

- Chỉ chạy migration trên Testcontainers, **chưa tự áp lên database dev/volume người dùng**. Khi người dùng chạy start-local.ps1 với source T03, Flyway sẽ áp V1–V4 còn thiếu và Hibernate validate. Hướng dẫn query bảng/history tại T03_DATABASE.md.
- Chưa có đăng nhập/JWT hoặc API ghi tiền. CHECK/FK chưa bảo đảm cùng owner, ví SAVINGS active, đủ tiền, release limit, idempotency/rollback nhiều bước hoặc ngày hợp lệ theo hôm nay. Các phần đó thuộc service/tests T04–T09; không đánh dấu chúng đã đạt.
- Chưa chạy máy thứ hai, staging/Android; chưa có benchmark/query thực. Kiểm tra @Version không thay thế test concurrent expenses/row locks sau này.
- D15 staging/deadline và MIME/duration T10 vẫn OPEN. Contract v1.0.0 giữ nguyên, không thay API_CHANGELOG version.
- Dừng sau T03 để người dùng tự chạy và hiểu. Không tự chuyển sang T04.

## T02 — DONE, contract v1.0.0 FROZEN

- Yêu cầu: chỉ T02, đối chiếu code hiện có; chưa triển khai T03 hoặc endpoint nghiệp vụ. Ngày 18/11/2026, sau khi xem kết quả, người dùng đại diện nhóm chọn “Xác nhận bản review, freeze thành v1.0.0”. Giữ X-Trace-Id, ghi x-freeze-approval và release-status=frozen trong spec.
- Đã tạo contracts/openapi.json chuẩn OpenAPI 3.0.3: 21 path/30 operation (29 nghiệp vụ dự kiến + health T01), 66 schema, required/nullability, parameters, Bearer/public security, Idempotency-Key UUID v4, response/lỗi/headers và examples.
- contracts/openapi.generated.ts được sinh lại bằng openapi-typescript sau freeze; mobile-contracts.ts chỉ xuất alias từ types sinh. Spec/package/lockfile/fixture metadata đồng bộ 1.0.0; examples.json gắn nhãn FROZEN_CONTRACT_MOCK_ONLY, không chứa token hoặc credential thật. Shape request/response và endpoint giữ nguyên so với rc.1 đã review.
- Tooling Node riêng tại documents/backend/contracts: package.json/package-lock.json, validate-contract.mjs, check-generated.mjs, tsconfig.json, contract-types.test.ts và .gitignore. Không phải dependency backend; không thêm npm dependency vào Maven hay thay version Boot/Java.
- API_CONTRACT, MOBILE_HANDOFF, SETUP, PROJECT_CONTEXT, README, DECISIONS, API_CHANGELOG, TASKS đã đồng bộ; thêm contracts/README, T02_REVIEW và T02_VERIFICATION. validate_docs.py bỏ qua node_modules/cache và ghi rõ giới hạn của script.

### Kiểm tra T02

- Node 22.20.0, npm 10.9.3, TypeScript 5.9.3; dùng npm.cmd vì npm.ps1 bị PowerShell chặn. npm install với lockfile và --ignore-scripts đã thành công.
- Đã chạy lại đúng lệnh bàn giao npm.cmd ci --ignore-scripts --cache .npm-cache, rồi generate/check: tất cả PASS; không cần Docker cho contract checks.
- npm.cmd run check: PASS (exit 0). Swagger Parser validate OpenAPI/local references; 30 operation khớp catalog, security/header/idempotency/path/query; Ajv chạy 583 lượt validation examples/probes hợp lệ và từ chối 27 payload sai; types regenerate khớp file và TypeScript strict/noEmit PASS.
- python documents/backend/validate_docs.py: PASS; chỉ kiểm tra tài liệu/template/fixtures, không thay thế npm check hoặc test backend.
- Đã đọc code SecurityConfig, RequestLoggingFilter, GlobalExceptionHandler, pom và báo cáo 3 test T01; không có thay đổi Java/resources/pom/Compose/.env trong T02. Không chạy lại Maven/MySQL vì T02 chỉ thay contract/tooling/docs. Báo cáo T01 không phải bằng chứng backend tests mới của T02.
- git status --short: thất bại vì workspace không phải Git repository; không có diff/commit Git để báo cáo. Bằng chứng chi tiết tại T02_VERIFICATION.md.

### Giới hạn và điểm dừng

- Schema/TS không chứng minh runtime tuân thủ contract. Chỉ health đã triển khai; các đường dẫn khác hiện bị T01 chặn. ProblemDetail/security response T01 chưa dùng ApiError; auth/JWT/JSON errors thuộc T04. Không có Swagger UI/staging hoặc request Android thật.
- Ownership, số dư, lock/rollback/idempotency, ngày theo hôm nay, mật khẩu tối đa 72 byte và audio nội dung/duration cần service tests ở task tương ứng; MIME/duration voice chưa chốt tại T10.
- D13 CONFIRMED theo freeze; transfer append-only và sort occurredOn DESC,id DESC đã xác nhận. Giới hạn số ví/goals và TTL/rate-limit vẫn là đề xuất/cấu hình, không bị tự xác nhận hoặc đóng đinh vào schema.
- Đã regenerate và chạy npm.cmd run check sau freeze: PASS (583 lượt hợp lệ, 27 payload sai bị từ chối; types khớp và tsc PASS). python validate_docs.py PASS. Hồ sơ xác nhận ở T02_REVIEW.md; dừng sau T02, không tự bắt đầu T03.

## T01 DONE trên máy hiện tại

- Tiếp nối ứng dụng người dùng đã tạo, giữ Spring Boot 3.2.3, Java 21, package com.rinminh.backend_app, main BackendAppApplication, artifact identity-service, Maven Wrapper 3.9.16. Không tạo lại ứng dụng hoặc chép đè template.
- Bật JPA/MySQL driver; thêm Validation, Security, Actuator, Flyway và Testcontainers trong pom hiện có. Cấu hình env trong application.properties, Hibernate validate, tắt open-in-view, JDBC/Hibernate/session UTC, health chỉ status.
- Compose MySQL 8.0.36 với user ứng dụng riêng, named volume, healthcheck SELECT 1, loopback port 3307. Đã tạo container/volume dev; giữ dữ liệu. File .env cục bộ chứa credential ngẫu nhiên, bị gitignore, không đưa secret vào tài liệu.
- common/config: SecurityConfig chỉ cho GET health, chặn phần còn lại; RequestLoggingFilter sinh trace ID và log method/status/thời lượng, không log URL/header/body. common/exception là fallback kỹ thuật, chưa phải contract lỗi nghiệp vụ.
- Test context có sẵn đã mở rộng thành 3 smoke tests với MySQL thật, HTTP, UTC, health tối giản, trace header và chặn request khác.
- start-local.ps1 nạp .env vào process (không eval), đợi Compose healthy và chạy app; SETUP.md hướng dẫn khởi động/health/dừng và máy mới.

## Kiểm tra đã chạy

- Java 21.0.8; Maven Wrapper 3.9.16; Docker daemon 28.3.2. Wrapper/Docker bị access denied trong sandbox, chạy thành công khi được cấp quyền ngoài sandbox.
- mvnw.cmd verify cuối cùng: **BUILD SUCCESS, 3 tests, 0 failures, 0 errors, 0 skipped**, MySQL Testcontainers 8.0.36. Log target/t01-verify-final.log; báo cáo target/surefire-reports/.
- start-local.ps1 -DatabaseOnly: exit 0, Compose MySQL healthy. Chạy JAR kết nối Compose DB; GET http://localhost:8080/actuator/health trả HTTP 200 với status UP.
- Đã chạy đúng start-local.ps1 (không chỉ DatabaseOnly): app khởi động, HTTP health 200/status UP và có X-Trace-Id; đã dừng app smoke để người dùng tự chạy.
- Một lần verify trung gian thất bại ở repackage vì tiến trình smoke giữ JAR trên Windows; tests đã pass. Đã dừng đúng app smoke và chạy lại thành công. Không che lỗi này bằng skip test.
- python documents/backend/validate_docs.py: PASS cho tài liệu/link/UTF-8/XML template/JSON fixtures. Đây không phải thay thế backend test.
- git status --short tại root và backend_app: thất bại vì chưa có Git repository; không có diff/commit hoặc bằng chứng file nào do người dùng sửa. Đã đọc code thực tế, giữ main/Wrapper và metadata hiện có.
- Xem T01_VERIFICATION.md cho bằng chứng và giới hạn đầy đủ.

## File thay đổi và quyết định

- Code/config: backend_app/pom.xml, application.properties, .gitignore, .env.example, compose.yml, start-local.ps1, common/config/SecurityConfig.java, RequestLoggingFilter.java, common/exception/GlobalExceptionHandler.java, IdentityServiceApplicationTests.java. .env và target là cục bộ, không versioned.
- Docs: AGENTS.md, PROJECT_CONTEXT, DECISIONS, ARCHITECTURE, SETUP, VIBE_CODING, STATE, TASKS, API_CHANGELOG, TEST_PLAN, README, T01_VERIFICATION và chú thích template pom.
- D17: người dùng xác nhận backend_app là backend thực tế, backend/ chỉ là dự kiến. Giữ package/artifact/Wrapper theo code hiện có là lựa chọn kỹ thuật tiếp nối, không đổi API nghiệp vụ.
- API kỹ thuật mới: GET /actuator/health; API nghiệp vụ vẫn 0.1-draft. Không tạo schema/migration nghiệp vụ, không triển khai module auth/user/wallet/category/transaction/transfer/saving/report/voice.

## Còn thiếu / chưa kiểm chứng

- Chưa chạy trên máy thứ hai hoặc mobile/staging. Tài liệu máy mới đã viết; không coi là đã kiểm chứng máy thứ hai.
- Flyway chưa có migration (cảnh báo dự kiến ở T01), Hibernate chưa có entity nghiệp vụ để validate. DB có thể có bảng lịch sử Flyway kỹ thuật; T03 chưa thực hiện.
- Chưa có OpenAPI freeze/Swagger, JWT/auth, API nghiệp vụ, server staging hoặc model AI. T02–T11 chưa triển khai.
- Java 21 có cảnh báo agent Mockito/Byte Buddy tải động, không làm test thất bại.
- D15 deadline/staging còn OPEN. Không có mâu thuẫn nghiệp vụ/API cần quyết định trong phạm vi T01.

## Các task tài liệu trước đó

- DOC-ARCH-01: đổi D08 sang module chức năng và đồng bộ tài liệu ngày 16/11/2026.
- DOC-SAV-01: làm rõ SAVINGS là nhãn ví, người dùng tự phân bổ vào goal; không cộng goal vào tổng tài sản, không tự chia số dư. T08 chưa triển khai.
- Những kiểm tra trước đó chỉ có validate_docs.py; bằng chứng backend mới là kết quả T01 ở trên.

## Điểm dừng lịch sử T01

Dừng sau T01 theo yêu cầu để người dùng tự chạy và hiểu ứng dụng. App smoke đã dừng, MySQL dev được giữ. T02 là task kế tiếp khi người dùng yêu cầu; chưa tự bắt đầu.
