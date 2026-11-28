from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent / '.pdf-tools'))
from reportlab.pdfgen import canvas
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle, Spacer, PageBreak, KeepTogether
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from xml.sax.saxutils import escape

ROOT = Path(__file__).parent
OUT = ROOT / 'documents'
OUT.mkdir(exist_ok=True)
pdfmetrics.registerFont(TTFont('Arial', 'C:/Windows/Fonts/arial.ttf'))
pdfmetrics.registerFont(TTFont('Arial-Bold', 'C:/Windows/Fonts/arialbd.ttf'))
pdfmetrics.registerFontFamily('Arial', normal='Arial', bold='Arial-Bold', italic='Arial', boldItalic='Arial-Bold')
NAVY = colors.HexColor('#14324D')
TEAL = colors.HexColor('#087E8B')
styles = {
 'title': ParagraphStyle('title', fontName='Arial-Bold', fontSize=21, leading=27, textColor=NAVY, spaceAfter=10),
 'sub': ParagraphStyle('sub', fontName='Arial-Bold', fontSize=12, leading=16, textColor=TEAL, spaceAfter=8),
 'body': ParagraphStyle('body', fontName='Arial', fontSize=10, leading=14, spaceAfter=8),
 'cell': ParagraphStyle('cell', fontName='Arial', fontSize=9, leading=12),
 'head': ParagraphStyle('head', fontName='Arial-Bold', fontSize=9, leading=12, textColor=colors.white),
 'small': ParagraphStyle('small', fontName='Arial', fontSize=9, leading=12, spaceAfter=6),
}
def p(s, style='body'):
    return Paragraph(escape(s).replace('\n','<br/>'), styles[style])

class NumberedCanvas(canvas.Canvas):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.states=[]
    def showPage(self):
        self.states.append(dict(self.__dict__))
        self._startPage()
    def save(self):
        count=len(self.states)
        for state in self.states:
            self.__dict__.update(state)
            w,h=self._pagesize
            self.setStrokeColor(colors.HexColor('#D6E0E8'))
            self.line(32,30,w-32,30)
            self.setFont('Arial',8)
            self.setFillColor(NAVY)
            self.drawString(32,18,'KẾ HOẠCH MVP • QUẢN LÝ TÀI CHÍNH CÁ NHÂN • 12/11/2026')
            self.drawRightString(w-32,18,f'{self._pageNumber} / {count}')
            super().showPage()
        super().save()

def table(headers, rows, widths):
    data=[[p(x,'head') for x in headers]]+[[p(str(x),'cell') for x in row] for row in rows]
    t=Table(data,colWidths=widths,repeatRows=1,hAlign='LEFT')
    t.setStyle(TableStyle([
      ('BACKGROUND',(0,0),(-1,0),NAVY),('VALIGN',(0,0),(-1,-1),'TOP'),
      ('LEFTPADDING',(0,0),(-1,-1),8),('RIGHTPADDING',(0,0),(-1,-1),8),
      ('TOPPADDING',(0,0),(-1,-1),9),('BOTTOMPADDING',(0,0),(-1,-1),9),
      ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#F0F5F9')]),
      ('LINEBELOW',(0,0),(-1,0),1,TEAL),
      ('INNERGRID',(0,1),(-1,-1),0.3,colors.HexColor('#D6E0E8')),
      ('BOX',(0,0),(-1,-1),0.4,colors.HexColor('#D6E0E8')),
    ]))
    return t

STACK='React Native + TypeScript • Spring Boot 3 + Java 21 • Spring Data JPA/Hibernate • MySQL • Spring Security • Flyway'
summary=[
('01','Tài khoản','Đăng ký, đăng nhập, đăng xuất; mỗi người chỉ truy cập dữ liệu của mình.'),
('02','Quản lý tiền','Một ví mặc định, sử dụng VND; hiển thị số dư và tiền còn khả dụng.'),
('03','Quản lý thu chi','Thêm, sửa, xóa giao dịch; chọn danh mục, ngày, ghi chú; lọc lịch sử.'),
('04','Nhập bằng giọng nói','Nói một giao dịch tiếng Việt; AI điền bản nháp; người dùng kiểm tra, sửa và xác nhận trước khi lưu.'),
('05','Mục tiêu tiết kiệm','Tạo mục tiêu, đặt số tiền và thời hạn; phân bổ/rút tiền; theo dõi tiến độ.'),
('06','Thống kê','Tổng thu, tổng chi theo tháng; biểu đồ chi tiêu theo danh mục.'),
('07','Trải nghiệm và bảo vệ dữ liệu','Thông báo lỗi rõ ràng, chống lưu trùng và kiểm tra quyền truy cập.'),
('08','Bàn giao','APK Android, backend triển khai, mã nguồn, tài liệu và kết quả kiểm thử.'),
]
story=[p('KẾ HOẠCH TÓM TẮT','title'),p('Ứng dụng quản lý tài chính cá nhân tích hợp nhập liệu bằng giọng nói','sub'),
 p('Phạm vi: MVP Android • Nhóm 2 người • Thời gian dự kiến: 14 ngày'),p(STACK,'small'),Spacer(1,6),
 table(['STT','Chức năng','Nội dung chính'],summary,[34,125,A4[0]-64-159]),Spacer(1,14),
 p('Giới hạn phạm vi','sub'),p('Chưa triển khai: liên kết ngân hàng, nhiều ví, đa tiền tệ, OCR hóa đơn, chatbot tư vấn, đồng bộ offline và nhiều giao dịch trong một lần nói.','small'),
 p('Nguyên tắc triển khai','sub'),p('AI chỉ tạo bản nháp. Backend kiểm tra tính hợp lệ. Chỉ lưu giao dịch sau khi người dùng xác nhận. Tiết kiệm là phân bổ tiền đang có, không phải khoản chi mới.','small')]
SimpleDocTemplate(str(OUT/'Ke_hoach_tom_tat.pdf'),pagesize=A4,rightMargin=32,leftMargin=32,topMargin=32,bottomMargin=44,title='Kế hoạch tóm tắt - Ứng dụng quản lý tài chính cá nhân',author='Nhóm dự án').build(story,canvasmaker=NumberedCanvas)

# Columns: step/time, feature, specification, implementation, acceptance, owner.
rows=[
('01\nNgày 1','Phạm vi và thuật ngữ','Một người có một ví VND. Một lần nói là một giao dịch. Tiết kiệm là phân bổ tiền đang có.','Viết docs/product-spec.md: chức năng, màn hình, giới hạn MVP và thuật ngữ. Phân biệt giao dịch thu chi với đóng góp tiết kiệm.','Thống nhất số dư, tiền khả dụng và tiền đã phân bổ; ghi rõ phần ngoài phạm vi.','A + B'),
('02\nNgày 1','Quy tắc tài chính','Số dư = số dư ban đầu + thu − chi. Đã phân bổ = đóng góp − rút. Khả dụng = số dư − đã phân bổ.','Viết docs/business-rules.md. Số dư ban đầu ≥ 0; giao dịch > 0. Chặn thao tác khiến khả dụng âm. Đóng góp không là chi; rút tiết kiệm không là thu.','Có 1 triệu, phân bổ 300 nghìn: số dư 1 triệu, khả dụng 700 nghìn. Chi 100 nghìn: số dư 900 nghìn, khả dụng 600 nghìn.','A + B'),
('03\nNgày 1–2','Thiết kế màn hình','Đăng nhập → thiết lập ví → tổng quan. Có lịch sử, form giao dịch, mục tiêu và bản nháp AI.','Vẽ wireframe. Mô tả trường dữ liệu, nút, điều hướng và loading/empty/error/success. Dùng chung thành phần nhập tiền, ngày, thông báo lỗi.','Có sơ đồ điều hướng và đặc tả màn hình đủ để triển khai không phải tự đoán nghiệp vụ.','A'),
('04\nNgày 1–2','Database','Các bảng: users, wallets, categories, transactions, savings_goals, goal_entries.','Tạo ERD và migration Flyway. Tiền: BigDecimal / DECIMAL(19,0). Giao dịch có INCOME/EXPENSE, tiền, ngày, danh mục, ghi chú, MANUAL/VOICE. Goal entry: ALLOCATE/RELEASE. Thêm khóa ngoại, index, unique một ví/người.','Migration chạy trên database trống, schema khớp entity. Không dùng Hibernate tự sửa schema trên môi trường triển khai.','B'),
('05\nNgày 1–2','Hợp đồng API','Tiền tố /api/v1. Chốt request/response, enum, phân trang, lỗi và kiểu dữ liệu.','Tạo docs/openapi.yaml. Ngày: YYYY-MM-DD; timestamp: UTC. Tiền là chuỗi nguyên, ví dụ "50000". Lỗi: {code, message, fieldErrors}. Chốt API trước khi triển khai song song.','Mobile mock và backend cùng một hợp đồng; đúng kiểu dữ liệu và mã lỗi.','A + B'),
('06\nNgày 2','Khung dự án','Cấu trúc, cấu hình môi trường và cách chạy.','Mobile chia theo tính năng. Backend: auth, wallet, transaction, goal, report, voice; có controller/service/repository/DTO. Thêm .env.example, CORS, CI build/lint/test, README.','Cả hai clone và chạy được theo README. Không commit mật khẩu hoặc khóa AI.','A + B'),
('07\nNgày 2–3','Xác thực và phân quyền','Email/mật khẩu; JWT. MVP yêu cầu đăng nhập lại khi token hết hạn.','Spring Security kiểm tra JWT; BCrypt cho mật khẩu. Token mobile nằm trong secure storage. Lấy userId từ xác thực, không tin userId client. Kiểm tra quyền sở hữu ở mọi thao tác.','A không đọc/sửa/xóa dữ liệu B. Từ chối token sai/hết hạn. Đăng xuất xóa token trên thiết bị.','B: API\nA: UI'),
('08\nNgày 3','Ví và danh mục','Một ví mặc định; số dư ban đầu nhập một lần. Danh mục cố định, tách thu và chi.','API thiết lập/lấy ví, lấy danh mục. Khóa số dư ban đầu sau thiết lập. Tính số dư từ dữ liệu nguồn; MVP chưa lưu số dư cập nhật riêng.','Không tạo trùng ví. Số dư khớp lịch sử. Không chọn danh mục thu cho khoản chi.','B: API\nA: UI'),
('09\nNgày 3–4','CRUD thu chi','Bắt buộc: loại, tiền, ngày, danh mục. Ghi chú tùy chọn. Không nhập ngày tương lai trong MVP.','POST/GET/PATCH/DELETE /transactions. Validate app và server; dùng DTO riêng. Kiểm tra trạng thái tài chính sau thay đổi. Dùng transaction và khóa ví cho mọi thao tác làm thay đổi tiền.','1 triệu → chi 50 nghìn = 950 nghìn; sửa thành 70 nghìn = 930 nghìn; xóa = 1 triệu. Chặn khả dụng âm, rollback khi lỗi.','B: API\nA: UI'),
('10\nNgày 4','Lịch sử và chống trùng','Phân trang; lọc ngày, loại, danh mục; ngày mới nhất trước.','Giữ bộ lọc khi tải trang. Mỗi lần tạo gửi requestId; unique theo người dùng và request. Retry cùng nội dung trả kết quả cũ; cùng ID nhưng khác nội dung báo lỗi.','Bấm hai lần/retry chỉ tạo một bản ghi. Phân trang có thứ tự ổn định, dùng ID để phân xử khi trùng ngày.','A + B'),
('11\nNgày 5–6','Mục tiêu tiết kiệm','Tên, số tiền đích > 0, hạn hoàn thành. Tiến độ dựa trên lịch sử phân bổ/rút.','CRUD mục tiêu; thêm ALLOCATE/RELEASE. Phân bổ ≤ khả dụng, rút ≤ tiền đã góp. Không sửa/xóa lịch sử; điều chỉnh bằng bút toán ngược. Chỉ xóa mục tiêu khi đã phân bổ = 0.','Không tính phân bổ/rút vào chi/thu. Chặn vượt giới hạn. Hết hạn vẫn giữ mục tiêu và hiển thị quá hạn.','B: API\nA: UI'),
('12\nNgày 5–6','Tổng quan và thống kê','Thu/chi theo tháng, chi theo danh mục. Số dư hiện tại độc lập với tháng đang lọc.','Tổng hợp SQL/JPQL ở backend; trả dữ liệu biểu đồ đã tổng hợp. Không tính số dư ban đầu hoặc đóng góp tiết kiệm vào thu/chi.','Khớp bộ dữ liệu tính tay. Tháng trống trả 0 và giao diện trạng thái trống.','B: API\nA: UI'),
('13\nThử ngày 1; hoàn thiện ngày 7','AI trích xuất văn bản','Input: câu đã nhận dạng, ngày tham chiếu, danh mục cho phép. Output: bản nháp chưa lưu.','Viết docs/ai-contract.md và JSON Schema: status, type, amount, date, categoryId, note, missingFields. Status: READY/NEEDS_INPUT/UNSUPPORTED. Thiếu tiền: null; thiếu ngày: ngày tham chiếu; danh mục không rõ: trống. Nhiều giao dịch: UNSUPPORTED. Backend kiểm tra lại đầu ra.','“Ăn sáng 30 nghìn” → chi 30.000. “Ăn sáng hết tiền” → không đoán tiền. Câu có hai giao dịch không được lưu tự động. Có đáp án chuẩn cho câu kiểm thử.','B'),
('14\nNgày 7–8','Ghi âm và Speech-to-Text','Một đoạn tối đa 30 giây. Chốt định dạng và dung lượng phù hợp dịch vụ AI.','Mobile xin quyền micro, ghi/dừng/hủy. POST /voice/parse: file → Speech-to-Text → trích xuất → kiểm tra → transcript + bản nháp. Có timeout/giới hạn file. Xóa file tạm; không log âm thanh/token.','Xử lý từ chối micro, file rỗng, im lặng, mất mạng và AI timeout. Parse không tạo giao dịch.','A: ghi âm\nB: pipeline'),
('15\nNgày 8–9','Xác nhận bản nháp AI','Hiển thị transcript; cho sửa tất cả trường giao dịch.','Dùng lại form nhập tay. Đánh dấu trường thiếu/sai; khóa lưu khi chưa hợp lệ. Xác nhận mới POST /transactions với nguồn VOICE. AI lỗi thì cho nhập tay.','Parse không tự lưu; hủy không tạo dữ liệu. Áp dụng cùng nghiệp vụ và phân quyền với nhập tay.','A + B'),
('16\nNgày 9–11','Kiểm thử nghiệp vụ và AI','Tách lỗi nhận dạng, lỗi trích xuất và lỗi lưu.','Test số dư, phân bổ/rút, quyền, rollback, request trùng. Chuẩn bị 50–100 câu có nhãn; tách tập chỉnh prompt và đánh giá cuối. Đo đúng tiền, đúng trường bắt buộc, thời gian, tỷ lệ phải sửa.','Báo cáo số liệu thực tế. Câu thiếu/mơ hồ phải được người dùng xử lý trước khi lưu. Các test nghiệp vụ trọng yếu đạt.','A + B'),
('17\nNgày 11–12','Tích hợp và triển khai','Thiết bị thật; backend HTTPS; database riêng cho demo.','Tách cấu hình dev/demo, secrets ngoài source; chạy migration khi triển khai. Kiểm tra quyền, lỗi mạng, retry, thao tác đồng thời. Tạo dữ liệu demo giả lập.','Người dùng mới thực hiện trọn luồng từ đăng ký đến nhập giọng nói, xem mục tiêu trên APK.','A + B'),
('18\nNgày 13–14','Bàn giao và dự phòng','Đủ tài liệu để chạy, giải thích và trình diễn.','Hoàn thiện README, ERD, OpenAPI, pipeline, kết quả kiểm thử, hạn chế AI, APK, video demo. Dừng thêm tính năng hết ngày 10; ưu tiên sửa lỗi và tài liệu.','Demo: đăng nhập → thêm thu → chi bằng giọng nói → xác nhận → phân bổ tiết kiệm → thống kê.','A + B'),
]
detail=[]
groups=[(0,4,'01 / Đặc tả và dữ liệu'),(4,8,'02 / Nền tảng và hợp đồng API'),(8,12,'03 / Nghiệp vụ tài chính'),(12,15,'04 / Pipeline AI và xác nhận'),(15,18,'05 / Kiểm thử và bàn giao')]
width=landscape(A4)[0]-64
widths=[55,86,145,245,width-55-86-145-245-56,56]
for index,(start,end,label) in enumerate(groups):
    if index: detail.append(PageBreak())
    detail += [p('KẾ HOẠCH CHI TIẾT','title'),p(label,'sub')]
    if index==0:
        detail += [p('MVP Android • 2 người • 14 ngày. A: Mobile; B: Backend/AI; review chéo.','small'),p(STACK,'small')]
    detail.append(table(['Bước / lịch','Hạng mục','Đặc tả cần chốt','Cách triển khai / đầu vào AI coding','Nghiệm thu','Phụ trách'],rows[start:end],widths))
    detail.append(Spacer(1,10))
    notes=[
      'Phạm vi loại trừ: ngân hàng, nhiều ví, đa tiền tệ, OCR, chatbot, offline và nhiều giao dịch/lần nói. Ước lượng 14 ngày giả định mỗi người có nền tảng lập trình và dành khoảng 5–6 giờ/ngày.',
      'Mốc ngày 4: luồng nhập tay phải hoạt động từ app đến database. App chỉ gọi API; không kết nối trực tiếp MySQL. Khóa AI chỉ nằm trên backend.',
      'Quy tắc xuyên suốt: mọi thao tác thay đổi tiền phải kiểm tra cùng một bộ bất biến tài chính, kể cả sửa/xóa khoản thu và phân bổ/rút tiết kiệm.',
      'Pipeline: ghi âm → Speech-to-Text → trích xuất → kiểm tra backend → bản nháp → xác nhận → lưu. Mốc ngày 8: tạo được bản nháp từ giọng nói.',
      'Mốc ngày 10: khóa phạm vi tính năng. Ngày 13–14 dành cho tài liệu, demo và lỗi còn lại. Không công bố chỉ số AI khi chưa đo trên tập đánh giá riêng.'
    ]
    detail.append(p(notes[index],'small'))

detail += [PageBreak(),p('HƯỚNG DẪN GIAO VIỆC CHO AI','title'),p('Phụ lục thực thi • Dùng mỗi bước trong bảng làm một task','sub')]
detail.append(p('Tài liệu trong repository là nguồn thống nhất. Chốt thay đổi bằng cách cập nhật tài liệu trước, sau đó sửa code và kiểm thử liên quan. Không giao cả ứng dụng trong một prompt.'))
prompt_rows=[
('Task','Mã bước + tên chức năng + mục tiêu cụ thể.'),
('Đọc trước','docs/product-spec.md; docs/business-rules.md; docs/openapi.yaml; docs/ai-contract.md nếu liên quan đến AI; quy ước code hiện có.'),
('Phạm vi','Liệt kê chức năng cần làm, module/file được phép thay đổi và phần ngoài phạm vi.'),
('Hợp đồng','Ghi endpoint, input/output, enum, mã lỗi, quyền truy cập và quy tắc nghiệp vụ. Không tự thay đổi API/schema hoặc thêm dependency ngoài task.'),
('Nghiệm thu','Nêu ví dụ đầu vào → kết quả mong muốn. Bao gồm luồng thành công, dữ liệu sai, thiếu quyền và retry nếu có ghi dữ liệu.'),
('Khi chưa rõ','Nếu tài liệu mâu thuẫn hoặc thiếu quyết định ảnh hưởng nghiệp vụ, liệt kê điểm chưa rõ trước khi triển khai; không tự suy diễn quy tắc tài chính.'),
('Báo cáo kết quả','Tóm tắt file đã thay đổi, kiểm thử đã chạy, kết quả và phần còn thiếu. Không khẳng định đã kiểm thử khi chưa chạy.'),
]
detail.append(table(['Mục trong prompt','Nội dung cần cung cấp'],prompt_rows,[125,width-125]))
detail += [Spacer(1,12),p('Ví dụ nghiệm thu cho task sửa giao dịch','sub'),p('Ví có 1.000.000 đồng, chưa phân bổ tiết kiệm. Tạo khoản chi 50.000 → số dư 950.000. Sửa khoản chi thành 70.000 → số dư 930.000. Tài khoản khác sửa giao dịch này phải bị từ chối. Nếu cập nhật lỗi giữa chừng, dữ liệu phải giữ nguyên.','small')]
SimpleDocTemplate(str(OUT/'Ke_hoach_chi_tiet.pdf'),pagesize=landscape(A4),rightMargin=32,leftMargin=32,topMargin=28,bottomMargin=44,title='Kế hoạch chi tiết - Ứng dụng quản lý tài chính cá nhân',author='Nhóm dự án').build(detail,canvasmaker=NumberedCanvas)
print('Created:', *(str(x) for x in OUT.glob('*.pdf')), sep='\n')
