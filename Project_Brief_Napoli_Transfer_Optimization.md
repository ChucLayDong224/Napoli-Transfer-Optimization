**PROJECT BRIEF**

Tối ưu hóa chiến lược  
chuyển nhượng cầu thủ

*Trường hợp nghiên cứu: SSC Napoli – kỳ chuyển nhượng hè 2024*

| **Thông tin**                    | **Giá trị đã thống nhất**               |
|----------------------------------|-----------------------------------------|
| Câu lạc bộ                       | SSC Napoli – Italy                      |
| Mùa dữ liệu chuyên môn           | 2023–2024                               |
| Kỳ chuyển nhượng mô phỏng        | Hè 2024                                 |
| Thời điểm ra quyết định giả định | 01/07/2024                              |
| Phương pháp dự kiến              | Mixed-Integer Linear Programming (MILP) |
| Công cụ                          | Python, Pandas, Gurobi                  |

*Lưu ý: Tài liệu ghi lại các quyết định và giả định hiện tại. Các dữ
liệu cầu thủ cần được kiểm chứng trước khi dùng chính thức.*

# 1. Giới thiệu và mục tiêu bài toán

Trong một kỳ chuyển nhượng, câu lạc bộ phải đồng thời quyết định cầu thủ
nào nên được giữ lại, cầu thủ nào nên bán và cầu thủ nào nên mua. Các
quyết định này ảnh hưởng đến chất lượng chuyên môn của đội hình, ngân
sách chuyển nhượng và quỹ lương hằng năm.

Mục tiêu của dự án là xây dựng mô hình tối ưu hóa hỗ trợ SSC Napoli lựa
chọn tổ hợp mua – bán – giữ cầu thủ phù hợp, nhằm tối đa hóa tổng điểm
chuyên môn của đội hình sau chuyển nhượng trong khi đáp ứng các giới hạn
tài chính và cơ cấu đội hình đã đặt ra.

# 2. Phạm vi và giả định đã chốt

| **Thông số**            | **Giá trị**      | **Ghi chú**                                               |
|-------------------------|------------------|-----------------------------------------------------------|
| Câu lạc bộ              | SSC Napoli       | CLB nghiên cứu                                            |
| Mùa giải dữ liệu        | 2023–2024        | Dữ liệu chuyên môn                                        |
| Kỳ chuyển nhượng        | Hè 2024          | Một kỳ chuyển nhượng                                      |
| Ngày ra quyết định      | 01/07/2024       | Không dùng thông tin tương lai để giả lập quyết định      |
| Đội hình ban đầu        | 27 cầu thủ       | Danh sách sơ bộ, cần kiểm chứng quyền sở hữu/hợp đồng     |
| Ứng viên mua            | 30–50 cầu thủ    | Chưa thu thập/chưa chốt tên                               |
| Ngân sách chuyển nhượng | 120 triệu EUR    | Giả định của nhóm, không phải ngân sách chính thức Napoli |
| Quỹ lương tối đa        | 75 triệu EUR/năm | Giả định của nhóm; phải thống nhất gross/net              |
| Quy mô đội hình cuối    | 23–25 cầu thủ    | Giả định mô hình                                          |

# 3. Danh sách sơ bộ 27 cầu thủ hiện tại

Danh sách dưới đây được nhóm thống nhất làm tập cầu thủ hiện tại ban
đầu. Trước khi đưa vào mô hình, phải kiểm tra lại tình trạng hợp đồng,
quyền sở hữu và cho mượn đúng tại ngày 01/07/2024. Không được mặc định
toàn bộ danh sách đã được xác minh.

| **Nhóm vị trí** | **Cầu thủ**                                                                                                                                                   | **Số lượng** |
|-----------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------|--------------|
| GK – Thủ môn    | Alex Meret; Nikita Contini; Elia Caprile                                                                                                                      | 3            |
| DEF – Hậu vệ    | Giovanni Di Lorenzo; Amir Rrahmani; Leo Østigård; Natan; Juan Jesus; Mário Rui; Mathías Olivera; Pasquale Mazzocchi; Alessandro Zanoli                        | 9            |
| MID – Tiền vệ   | Stanislav Lobotka; André-Frank Zambo Anguissa; Jens Cajuste; Jesper Lindstrøm; Gianluca Gaetano; Michael Folorunsho                                           | 6            |
| FW – Tiền đạo   | Victor Osimhen; Khvicha Kvaratskhelia; Matteo Politano; Giacomo Raspadori; Giovanni Simeone; Cyril Ngonge; Alessio Zerbin; Walid Cheddira; Giuseppe Ambrosino | 9            |

# 4. Cơ cấu đội hình cuối kỳ dự kiến

| **Vị trí** | **Tối thiểu** | **Tối đa** | **Ghi chú**                         |
|------------|---------------|------------|-------------------------------------|
| GK         | 2             | 3          | Thủ môn                             |
| DEF        | 7             | 9          | Hậu vệ                              |
| MID        | 6             | 9          | Tiền vệ                             |
| FW         | 4             | 6          | Tiền đạo                            |
| Tổng       | 23            | 25         | Số lượng đội hình sau chuyển nhượng |

Các giới hạn theo vị trí là đề xuất ban đầu. Cần kiểm tra tổng tính nhất
quán và điều chỉnh nếu dữ liệu hoặc quy tắc đăng ký đội hình cho thấy
cần thiết. Phiên bản đầu tiên dùng một vị trí chính cho mỗi cầu thủ để
đơn giản hóa.

# 5. Các quyết định và mô hình toán dự kiến

Tập cầu thủ hiện tại ký hiệu I; tập cầu thủ tiềm năng ký hiệu J. Các
biến quyết định nhị phân dự kiến:

- kᵢ = 1 nếu giữ cầu thủ hiện tại i; ngược lại bằng 0.

- sᵢ = 1 nếu bán cầu thủ hiện tại i; ngược lại bằng 0.

- bⱼ = 1 nếu mua cầu thủ tiềm năng j; ngược lại bằng 0.

Với cầu thủ hiện tại, ràng buộc logic cơ bản là kᵢ + sᵢ = 1. Mỗi cầu thủ
hiện tại được giữ hoặc bán trong mô hình, không đồng thời cả hai.

## 5.1. Hàm mục tiêu cơ sở

Phiên bản cơ sở dự kiến tối đa hóa tổng điểm chuyên môn của đội hình sau
chuyển nhượng:

**Max Z = Σᵢ Scoreᵢ · kᵢ + Σⱼ Scoreⱼ · bⱼ**

Score là điểm chuyên môn được xây dựng từ dữ liệu cầu thủ. Chi phí tài
chính được kiểm soát thông qua các ràng buộc. Cách kết hợp trực tiếp hai
mục tiêu chuyên môn và tài chính chưa được chốt; không tự ý chuyển thành
hàm mục tiêu đa mục tiêu khi chưa thảo luận.

## 5.2. Các ràng buộc dự kiến

- Logic mua – bán – giữ cầu thủ.

- Ngân sách chuyển nhượng: tổng phí mua trừ khoản thu từ bán cầu thủ
  không vượt quá 120 triệu EUR.

- Quỹ lương: tổng lương hằng năm của cầu thủ được giữ và cầu thủ được
  mua không vượt quá 75 triệu EUR/năm.

- Số lượng đội hình sau chuyển nhượng nằm trong khoảng 23–25 cầu thủ.

- Cơ cấu cầu thủ theo nhóm GK, DEF, MID, FW nằm trong các giới hạn đã đề
  xuất.

- Ràng buộc độ tuổi/cầu thủ trẻ: cần xác định ngưỡng và kiểm tra dữ liệu
  trước khi chính thức hóa.

# 6. Định hướng đóng góp của nhóm

Đóng góp trọng tâm: tích hợp riêng ngân sách chuyển nhượng và quỹ lương
hằng năm vào cùng mô hình, bảo đảm phương án mua – bán – giữ phù hợp cả
khả năng chi trả phí chuyển nhượng và chi phí duy trì đội hình.

Đóng góp tùy chọn: có thể bổ sung ngưỡng chất lượng chuyên môn tối thiểu
theo từng vị trí nếu dữ liệu và thời gian cho phép; không yêu cầu các vị
trí có chất lượng bằng nhau.

Phạm vi loại trừ: không đưa Financial Fair Play (FFP) hoặc Squad Cost
Ratio (SCR) của UEFA vào đề tài.

# 7. Nguồn dữ liệu dự kiến

| **Nguồn**                       | **Vai trò dự kiến**                                                | **Đường dẫn**                                              |
|---------------------------------|--------------------------------------------------------------------|------------------------------------------------------------|
| Kaggle – Player Scores          | Nguồn dataset chính: cầu thủ, appearances, định giá, chuyển nhượng | https://www.kaggle.com/datasets/davidcariboo/player-scores |
| GitHub – Transfermarkt datasets | Mô tả schema, tải CSV và kiểm tra cập nhật                         | https://github.com/dcaribou/transfermarkt-datasets         |
| FBref                           | Thống kê chuyên môn bổ sung                                        | https://fbref.com/                                         |
| Transfermarkt                   | Giá trị thị trường, hợp đồng, lịch sử chuyển nhượng                | https://www.transfermarkt.com/                             |
| Capology                        | Tham khảo mức lương ước tính                                       | https://www.capology.com/                                  |
| Footy Cap                       | Tham khảo tài chính CLB nếu cần                                    | https://footycap.com/data-feed/                            |

Không phải mọi trường dữ liệu đều có sẵn hoặc có độ tin cậy như nhau.
Cần ghi rõ nguồn, ngày cập nhật, đơn vị tiền tệ và trạng thái thực
tế/ước tính/giả định của từng trường. Không được tự tạo số liệu cầu thủ.

# 8. Trạng thái công việc

| **Giai đoạn**                    | **Trạng thái**             | **Công việc**                                                                                                      |
|----------------------------------|----------------------------|--------------------------------------------------------------------------------------------------------------------|
| 1\. Xác định bài toán và phạm vi | Đã thống nhất phần lớn     | Chốt Napoli, mùa 2023–24, hè 2024, mốc 01/07/2024, 27 cầu thủ sơ bộ, ngân sách và quỹ lương, quy mô đội hình.      |
| 1\. Kiểm chứng danh sách         | Còn thực hiện              | Kiểm tra hợp đồng, quyền sở hữu, cho mượn và vị trí chính của 27 cầu thủ tại 01/07/2024.                           |
| 2\. Thu thập dữ liệu             | Chưa triển khai chính thức | Kiểm tra dataset; tạo bảng 27 cầu thủ; lấy thống kê 2023–24; bổ sung phí chuyển nhượng, lương; tạo 30–50 mục tiêu. |
| 3\. Làm sạch dữ liệu             | Chưa thực hiện             | Xử lý thiếu, trùng, chuẩn hóa ID, vị trí, đơn vị và thời gian.                                                     |
| 4\. Đánh giá cầu thủ             | Chưa thực hiện             | Chọn chỉ số và xây dựng Score theo vị trí.                                                                         |
| 5\. Mô hình hóa MILP             | Chưa thực hiện             | Chốt tập hợp, tham số, biến, hàm mục tiêu, ràng buộc.                                                              |
| 6\. Lập trình và giải            | Chưa thực hiện             | Triển khai Python/Pandas/Gurobi và kiểm tra nghiệm.                                                                |
| 7\. Thực nghiệm và báo cáo       | Chưa thực hiện             | Baseline, phân tích độ nhạy, đánh giá và viết báo cáo.                                                             |

# 9. Nguyên tắc làm việc với AI hỗ trợ lập trình

- Đi từng giai đoạn; không nhảy vào Gurobi khi dữ liệu chưa được kiểm
  tra.

- Kiểm tra workspace và dữ liệu hiện có trước khi tạo hoặc sửa file;
  không xóa/ghi đè tùy tiện.

- Phân biệt dữ liệu thật, dữ liệu ước tính và giả định.

- Giải thích ý nghĩa nghiệp vụ và toán học trước khi viết code.

- Không tự ý đổi CLB, mùa giải, mốc thời gian, ngân sách, quỹ lương hoặc
  phạm vi đã chốt.

- Nếu phát hiện mâu thuẫn hoặc dữ liệu không đủ, báo cáo rõ và đề xuất
  phương án thay vì tự suy diễn.
