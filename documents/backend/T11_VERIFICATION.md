# T11 — bằng chứng kiểm thử và giới hạn bàn giao

Ngày28/11/2026, backend `backend_app/`. **Backend local/demo Docker đã kiểm chứng; T11 tổng thể IN_PROGRESS vì chưa có URL staging và chưa smoke từ Android.** Người dùng hỏi deploy là gì, chưa chọn máy chủ và xác nhận chưa có Android sẵn. Không tự xem đó là xác nhận bỏ hai tiêu chí này. D15 còn OPEN.

## Đã chạy

| Kiểm tra | Kết quả và bằng chứng |
|---|---|
| Baseline `mvnw.cmd verify` trước sửa | PASS214tests,0failures/errors/skipped,3phút41giây; target/t11-verify.log |
| Sau sửa đăng ký, full `mvnw.cmd verify` | **BUILD SUCCESS215tests =30Surefire +185Failsafe**,0failures/errors/skipped,3phút55giây; target/t11-verify-final.log; XMLcộng lại khớp |
| Regression đăng ký mới | AuthFlowIT14tests gồm registrationCountsEachRequestOnceAndResetsAfterTheConfiguredWindow:5request201, request6→429/Retry-After60, chỉ5user; sau61s đăng ký lại được |
| `npm.cmd run check` | PASS31operations/66schemas,606valid probes,27invalid rejected, generatedTS khớp/tsc; không đổi public OpenAPI1.1.0 |
| `npm.cmd run export:postman` +check:postman | PASS31request đủpath/method/security/requiredparameters; JSONbody sau điền placeholders khớp schema, credential/token rỗng. Chưa import/chạy Postman UI |
| Compose config `--quiet` và build | PASS với env QA riêng ở target/t11.env; image dacn2-backend-demo:local. target/t11-docker-build-final.log |
| `compose up -d --wait` | MySQL/app healthy, JAR chạy thực trong container, migrations+JPAvalidate, health200/Swagger200/spec đúng file contract |
| HTTP smoke đóng gói | **PASS63responses phủ31operations**, real backendHTTP/MySQLcontainer; target/t11-http-examples.json; run82e05f1402cc tại target/t11-demo |
| `check:demo-runtime` | PASS63sanitizedresponses khớp OpenAPI1.1.0; TokenResponse bịchetoken, transcript bịche; không audio/requestpassword |
| Hồi quy runtime theo module | PASS120auth/128wallet/239transaction/252transfer/344saving/153report/72voicepolicy/1defaultstub/5Groqadapter samples |
| Runtime container | UID10001, rootfilesystemread-only, apphealthy, MySQLkhôngpublishport, appkhôngnhậnMYSQL_ROOT_PASSWORD, appkhôngcó.env; SHA256JARtrongcontainer bằngJARđãverify. target/t11-runtime-check.json |
| Init demo | Tạo env riêng không insecret; gọi lại không ghi đè file, hashgiữ nguyên; port0 bị từ chối |
| Tài liệu và gói bàn giao | validate_docs.py PASS41Markdown/link/UTF8/POM/fixtures; JAR chứa đúng OpenAPI hiện hành, không chứa AuthFlowIT/application-test.properties |
| Stop/start demo | Dừng cảapp+MySQL, uphealthy lại; login lại A và overview950000/30000/920000 giữ nguyên; volume không bị xóa |

Tất cả Maven suite chạy với Docker/MySQLTestcontainers thật, không H2/skip. SQLfixture/concurrencyClock riêng; không dùng database dev hoặc đọc `.env` của người dùng. Không có Git repository nên không có Git diff/commit. QA Compose dùng **projectdacn2-t11-check**, port18082, volumedacn2-t11-check_demo_mysql_data; đã stop cảhai container sau kiểm chứng, giữvolume/credential/evidence. Không dừng container/ứng dụng dev của người dùng.

## Lỗi được smoke phát hiện và cách sửa

Smoke đầu thất bại ở request đăng ký thứ3:429thay vì409duplicateemail. Bằng chứng run7a2383e932f9 (summary.passed=false) và target/t11-demo-smoke.log. AuthService.register gọi `limiter.registration(ip)` hai lần cho mỗi request. Fullsuite214trước đó không phủ ngân sách5request.

Đã bỏ đúng một lần gọi trùng, thêm HTTP/MySQL regression cho5request/6th/reset. Không tănglimit/đổi cấu hình để né lỗi. Rebuildimage rồi smoke lại PASS63; fullsuite cuối215PASS. Không giấu lần smoke thất bại. Những tài khoản được tạo trước lỗi vẫn ở database QA, không tự xóa.

Windows PowerShell có thể bọc stderr tiến độ Docker bằng `NativeCommandError` trong logredirect dù Docker exit0. Build đã được xác nhận bởi exit0, image chạy thật và hashJAR; đây không phải lỗibuild bị bỏ qua. APIkey/password/token không được in trong log/evidence.

## Ma trận P0 backend

Đọc cùng [TEST_PLAN.md](TEST_PLAN.md). Các hàng PASS dưới đây chỉ nói về backend local/MySQL, không thay thế Android hoặc độ đúng AI thật.

| ID | Bằng chứng tiêu biểu | Kết quả |
|---|---|---|
| AUTH01 | AuthFlowIT.registerNormalizesEmailHashesExactPasswordAndDoesNotLoginOrCreateWallet; credentialsErrorsAreUniformAndLoginRateLimitHasRetryAfterAndClockReset; smoke2user/duplicate/badlogin | PASS |
| AUTH02 | invalidSignatureIssuerAudienceAlgorithmAndForeignSessionCannotAuthenticate; accessExpiryAllowsRefreshButAbsoluteSessionExpiryDoesNot | PASS |
| AUTH03 | rotationKeepsAbsoluteExpiryAndReuseCommitsRevocation; twoConcurrentRefreshesOfOneTokenIssueOnceThenRevokeOnReuse; demo reuse→me401 | PASS |
| AUTH04 | logoutRevokesOnlyCurrentSessionAndNeverReturnsABodyOrCookie; demo logout→me401 | PASS |
| AUTH05 | registrationCountsEachRequestOnceAndResetsAfterTheConfiguredWindow, bổ sungT11 | PASS |
| OWN01 | Ownership tests WalletFlowIT/TransactionFlowIT/SavingFlowIT/TransferActivityIT/ReportFlowIT; demo B→ID củaA trả404 | PASS |
| DB01 | DatabaseMigrationIT33cases, migrate trống/chạy lại/seed/FK/CHECK/UTC/JPA | PASS |
| WAL01/WAL02 | WalletFlowIT.threeWalletsSumToOneMillionAndMeFlagChanges; closeRequiresZeroPreservesHistoryAndFiltersClosedWallets; demo1triệu/close409 | PASS |
| TX01/TX02/TX03 | TransactionFlowIT.expenseLifecyclePreservesAllocationAndChangesBalanceExactlyOnce; deletingOrReducingIncomeThatHasBeenSpentRollsBack; movingExpenseChecksBothWalletsAndCanChangeTypeAtomically | PASS |
| TX04/TX05 | concurrentExpensesCannotSpendTheSameAvailableMoney; concurrentSameVersionEditsAndDeleteDoNotOverwrite; demo stale409 | PASS |
| IDEM01/IDEM02/IDEM03 | Wallet/Transaction/Transfer/Saving tests samekeyconcurrent/khácpayload/rollback; demo replay cùngresponse, khácpayload409 | PASS |
| SAV01 | SavingFlowIT.regularWalletRejectedAndNoAutomaticSavingsWalletOrAllocationIsCreated; releaseCannotUseAnotherGoalsMoneyAndErrorDoesNotConsumeKey; updateUsesVersionAndCannotChangeWalletOrAllocatedAmount | PASS |
| SAV02 | allocationAndExpenseUseTheSameWalletLock; allocationAndTransferCannotSpendSameAvailable | PASS |
| SAV03 | completedAndOverdueAreDynamicCompletedTakesPrecedenceAndProgressCanExceed100; archiveRequiresZeroPreservesHistoryAndBlocksNewWrites; demo archive/release/restore | PASS |
| TRF01/TRF02 | TransferActivityIT reverse/rollback/oppositetransfers/sortedlocks/conservation; demo transfer không vào thu/chi | PASS |
| REP01/REP02 | WalletFlowIT.balanceFormulaUsesAllSourcesExcludesDeletedAndDoesNotMultiplyJoins; ReportFlowIT handfixture/monthleap/closed/owner/snapshot/10k | PASS |
| VOI01/VOI03 | VoiceFlowIT16cases READY/thiếuamount/ambiguouswallet/UNKNOWN/TRANSFER, noledger; GroqVoiceFlowIT clientHTTPthật nhưngupstreamgiả | PASS — provider giả trong test |
| VOI02 | WaveAudioValidatorTest6, VoiceFlowIT413/415/timeout504/invalidJSON502/slots429/logprivacy; GroqVoiceParserClientTest14 | PASS — provider giả trong test |

READY không có nghĩa đủ số dư; kiểm tra available chỉ xảy ra khi người dùng xác nhận qua writer tài chính. Các test không chứng minh STT nghe đúng số tiền/tên ví hoặc LLM hiểu đúng audio thật.

## Chưa chạy và phần còn lại của T11

| Tiêu chí | Trạng thái |
|---|---|
| URLHTTPSdeploy/staging, nền tảng, owner vận hành | NOT_RUN — chưa chọn môi trường, D15OPEN; không publish image/server hoặc thayfirewall |
| ReactNativeAndroid thật/emulator, securestorage, refreshsingleflight, retry/UI/refetch | NOT_RUN — người dùng xác nhận chưa có Android sẵn; không cósource mobile trongworkspace |
| GroqCloud thật/key/quota/model + file có lời nói | NOT_RUN — demo phiên này providerstub; 5Groqsamples dùngHTTPgiả |
| Import/chạy PostmanUI, người dùng tự bấmSwagger | NOT_RUN — chỉ kiểmJSON/template/schema; HTTPsmoke thực hiện bằngPython |
| Backup/restore, crashDB, multiinstance, p95/load/productionSLA | NOT_RUN; không suy ra từ stop/start hoặc fixture10k |

Tài khoản demo được sinh ởdatabaseQA riêng, không hardcodepassword hoặc seeduser vàoFlyway. Chưa có tài khoản/URLstaging để bàn giao thật. Bước tiếp theo trong **chính T11** là nhóm chọn cách kết nối dùng chung và chạy Android checklist tại [T11_HANDOFF.md](T11_HANDOFF.md); không tự chuyển task hoặc đánh dấu T11DONE.

## File thay đổi và vai trò

- AuthService.java: sửa doublecount đăng ký. AuthFlowIT.java: regressionHTTP/MySQL.
- Dockerfile/.dockerignore/compose.demo.yml/.env.demo.example/.gitignore: đóng gói JRE21nonroot, tách môi trường/credential/volume, healthcheck, giới hạn buildcontext; không đổi compose.yml/start-local.ps1/.env dev.
- tools/init_demo.py: sinh credentialcấu hình demo riêng; tools/demo_smoke.py: seedhaiuserquaAPI, assertluồng thực, lưu sanitizedevidence và privatecredential local.
- backend.postman_collection.json:31requests không credential; contracts/export-postman.mjs/validate-postman.mjs/package.json: xuất và kiểm bộrequest. validate-runtime-examples.mjs: thêm --demo phủ31operation.
- STATE/TASKS/DECISIONS/API_CHANGELOG/TEST_PLAN/PROJECT_CONTEXT/SETUP/MOBILE_HANDOFF/README vàT11docs: checkpoint, P0evidence, cách chạy và mụcchưa nghiệmthu. Không đổi OpenAPI/generatedtypes/pom/migrations hoặc quy tắc tiền.
