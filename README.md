# Mô phỏng hệ thống quản lý ô tô kết nối mạng

**Họ và tên:** Nguyễn Mạnh Cường  
**MSSV:** 24100760    
**Chủ đề:** Định danh  
**Ngôn ngữ:** Python 3, HTML, CSS, JavaScript  
**Yêu cầu thư viện:** Không cần cài thư viện ngoài

## 1. Giới thiệu

Chương trình mô phỏng hệ thống quản lý các ô tô kết nối mạng. Mỗi ô tô có một **định danh duy nhất** và không thay đổi trong suốt quá trình hoạt động. Khi ô tô di chuyển giữa các nút mạng, **địa chỉ truy cập** của ô tô thay đổi theo nút mạng hiện tại.

Bài toán thể hiện việc tách **định danh (Identifier)** khỏi **địa chỉ (Address)**: hệ thống biết ô tô là ai thông qua định danh, nhưng vẫn cần một cơ chế để tìm xem ô tô hiện đang ở đâu. Chương trình cài đặt và so sánh các phương pháp tìm kiếm ô tô theo định danh trong không gian tên phẳng.

Toàn bộ hệ thống được mô phỏng trong một chương trình, không yêu cầu triển khai trên nhiều máy tính thật.

## 2. Dữ liệu mô phỏng

Hệ thống gồm 4 nút mạng có định danh:

| Nút mạng | Địa chỉ mô phỏng |
|---|---|
| 3 | 10.0.0.3 |
| 9 | 10.0.0.9 |
| 17 | 10.0.0.17 |
| 25 | 10.0.0.25 |

Hệ thống khởi tạo 4 ô tô:

| Định danh | Biển số | Nút gốc (Home) | Vị trí ban đầu |
|---|---|---|---|
| CAR001 | 30A-10001 | 3 | 3 |
| CAR002 | 30A-10002 | 9 | 9 |
| CAR003 | 30A-10003 | 17 | 17 |
| CAR004 | 30A-10004 | 25 | 25 |

Không gian định danh của Chord sử dụng 5 bit, gồm các giá trị từ 0 đến 31. Định danh ô tô được ánh xạ thành khóa băm, ví dụ `hash(CAR001) = 0` và `successor(0) = 3`, tức là nút 3 quản lý khóa của CAR001.

## 3. Chức năng chính

### 3.1. Quản lý ô tô

- Hiển thị danh sách ô tô, biển số, nút gốc, khóa băm và vị trí hiện tại.
- Mỗi ô tô có định danh duy nhất, không cấp lại cho ô tô khác.
- Địa chỉ truy cập được cập nhật khi ô tô chuyển sang nút mạng khác.

### 3.2. Mô phỏng di chuyển

Ô tô CAR001 được mô phỏng di chuyển qua 3 nút mạng:

```text
3 -> 9 -> 17 -> 25
```

Sau khi di chuyển, định danh vẫn là `CAR001` nhưng địa chỉ truy cập đổi thành:

```text
node-25 (10.0.0.25)
```

Mỗi lần di chuyển, chương trình đồng thời cập nhật:

- Con trỏ chuyển tiếp tại nút cũ.
- Thông tin vị trí hiện tại tại nút gốc.
- Thông tin ánh xạ trong DHT - Chord.
- Thông tin trong hệ thống thư mục phân cấp.

Trên bản web, người dùng có thể tự chọn ô tô và nút đích để di chuyển, hoặc bấm nút chạy demo có sẵn.

## 4. Các phương pháp tìm kiếm

### 4.1. Broadcast / Multicast

Broadcast gửi yêu cầu tìm kiếm tới các nút trong toàn mạng. Nút đang chứa ô tô sẽ phản hồi. Phương pháp này đơn giản nhưng nhiều nút không liên quan vẫn phải tiếp nhận yêu cầu, vì vậy không khả thi trong mạng lớn.

Multicast giới hạn phạm vi tìm kiếm trong một nhóm nút. Trong chương trình, các nút được chia thành hai nhóm: Vùng A gồm nút 3 và 9, Vùng B gồm nút 17 và 25.

### 4.2. Forwarding Pointers

Khi ô tô di chuyển, nút cũ lưu một con trỏ chuyển tiếp trỏ tới nút mới. Ví dụ CAR001 di chuyển 3 -> 9 -> 17 -> 25 sẽ tạo chuỗi:

```text
3 -> 9 -> 17 -> 25
```

Tìm kiếm bắt đầu từ vị trí ban đầu và lần theo chuỗi con trỏ. Chuỗi càng dài thì số bước tìm kiếm càng nhiều và càng dễ bị đứt nếu một nút trung gian gặp sự cố.

### 4.3. Home-based

Mỗi ô tô có một nút gốc (home) lưu thông tin vị trí hiện tại. Khi ô tô di chuyển, thông tin tại nút gốc được cập nhật. Khi cần tìm ô tô, hệ thống hỏi nút gốc trước, sau đó liên hệ nút hiện tại.

Ví dụ: nút gốc của CAR001 là 3. Sau khi CAR001 chuyển tới nút 25, nút 3 lưu thông tin CAR001 đang ở nút 25.

Hạn chế của phương pháp này là nút gốc có thể trở thành điểm nghẽn và khó mở rộng khi số lượng ô tô lớn.

### 4.4. DHT - Chord

Định danh ô tô được băm thành khóa trong không gian 5 bit. Khóa `k` được quản lý bởi nút đầu tiên có định danh lớn hơn hoặc bằng `k` theo chiều tăng trên vòng Chord, gọi là `successor(k)`. Nếu khóa lớn hơn mọi nút, việc xác định successor quay vòng về nút nhỏ nhất.

Theo yêu cầu bài tập, chương trình chỉ cài đặt tìm kiếm dựa trên Successor, không bắt buộc cài đặt Finger Table.

Ví dụ:

```text
hash(CAR001) = 0
successor(0) = 3
```

Nút 3 quản lý khóa của CAR001 và lưu thông tin CAR001 đang ở nút 25.

### 4.5. Hierarchical

Hệ thống thư mục được tổ chức phân cấp:

```text
Root
├── Vùng A: nút 3, nút 9
└── Vùng B: nút 17, nút 25
```

Khi tìm CAR001 sau khi đã chuyển tới nút 25, quá trình tìm kiếm đi qua thư mục root, thư mục Vùng B và cuối cùng tới nút lá 25. Cấu trúc phân cấp thuộc về hệ thống quản lý vị trí, định danh của ô tô không cần chứa tên vùng hay tên nút hiện tại.

## 5. Kết quả thực nghiệm

Sau khi CAR001 di chuyển 3 -> 9 -> 17 -> 25, cả 5 phương pháp đều tìm đúng địa chỉ hiện tại là `node-25 (10.0.0.25)`. Số nút cần liên hệ trong lần chạy mẫu:

| Phương pháp | Số nút cần liên hệ |
|---|---:|
| Broadcast | 4 |
| Multicast [17, 25] | 2 |
| Forwarding Pointers | 4 |
| Home-based | 2 |
| DHT - Chord | 4 |
| Hierarchical | 3 |

Số nút cần liên hệ phụ thuộc vào vị trí hiện tại của ô tô, lịch sử di chuyển, nhóm multicast và nút gửi yêu cầu tìm kiếm. Vì vậy kết quả trên là kết quả của kịch bản mẫu, không phải chi phí cố định của từng phương pháp trong mọi trường hợp.

## 6. Cách chạy bản Python

Yêu cầu: đã cài Python 3.

```bash
python main.py
```

Chương trình in danh sách ô tô ban đầu, mô phỏng CAR001 di chuyển, hiển thị quá trình tìm kiếm của từng phương pháp và bảng so sánh số nút cần liên hệ.

Muốn dùng menu tương tác, bỏ comment dòng `menu(system)` ở cuối file `main.py`. Menu cho phép xem danh sách ô tô, di chuyển ô tô và tìm kiếm/so sánh các phương pháp.

Kết quả chạy mẫu được lưu trong file `ket_qua.txt`.

## 7. Cách chạy bản web trên 127.0.0.1

Mở terminal trong thư mục chứa `index.html` và `server.py`, sau đó chạy:

```bash
python server.py
```

Mở trình duyệt và truy cập:

```text
http://127.0.0.1:8080
```

Dừng server bằng tổ hợp phím `Ctrl + C`.

Cách khác, không cần dùng `server.py`:

```bash
python -m http.server 8080 --bind 127.0.0.1
```

Bản web chạy hoàn toàn trên máy cá nhân, không cần kết nối Internet. Trên giao diện web, người dùng có thể chọn ô tô, chọn nút đích, cho ô tô di chuyển, chạy demo, đặt lại hệ thống, chạy từng phương pháp tìm kiếm hoặc so sánh tất cả các phương pháp.

Nếu cổng 8080 đã bị chương trình khác sử dụng, có thể đổi cổng trong `server.py` hoặc chạy:

```bash
python -m http.server 8000 --bind 127.0.0.1
```

Khi đó địa chỉ truy cập là `http://127.0.0.1:8000`.

## 8. Cấu trúc thư mục

```text
car_network_sim/
├── main.py        # Mã nguồn Python mô phỏng toàn bộ hệ thống
├── README.md      # Tài liệu hướng dẫn
├── ket_qua.txt    # Kết quả chạy mẫu của bản Python
└── slide.pptx     # Slide trình bày kết quả và so sánh

car_network_web/
├── index.html     # Giao diện và logic mô phỏng trên web
├── server.py      # Server chạy local tại 127.0.0.1:8080
└── README.md      # Tài liệu hướng dẫn
```

## 9. Sản phẩm nộp

- Mã nguồn chương trình trên GitHub.
- Slide trình bày kết quả thực nghiệm và so sánh các phương pháp (`slide.pptx`).

## 10. Kết luận

Việc tách định danh khỏi địa chỉ truy cập giúp ô tô thay đổi vị trí mà vẫn giữ nguyên định danh. Các phương pháp Broadcast/Multicast, Forwarding Pointers, Home-based, DHT - Chord và Hierarchical đều có thể dùng để tìm địa chỉ hiện tại của ô tô, nhưng khác nhau về số nút cần liên hệ, cách cập nhật khi di chuyển và khả năng mở rộng.
