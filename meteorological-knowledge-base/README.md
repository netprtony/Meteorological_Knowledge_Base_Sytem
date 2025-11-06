# Meteorological Knowledge Base

Dự án này là một hệ thống cơ sở tri thức khí tượng và động cơ suy diễn, được xây dựng để cung cấp các dự đoán khí tượng dựa trên các quy tắc và phép suy diễn. Hệ thống sử dụng các quy tắc đơn giản để phân tích các số liệu khí tượng và đưa ra các kết luận.

## Cấu trúc Dự án

Dự án bao gồm các tệp sau:

- **src/main.py**: Chứa logic cốt lõi của cơ sở tri thức khí tượng và động cơ suy diễn. Định nghĩa các quy tắc và chức năng cho phép suy diễn tiến và lùi.
  
- **src/app.py**: Điểm vào cho ứng dụng Streamlit. Khởi tạo giao diện Streamlit và tích hợp các chức năng của cơ sở tri thức khí tượng.

- **src/components/**: Thư mục chứa các thành phần giao diện người dùng.
  - **input_form.py**: Chứa thành phần Streamlit cho đầu vào của người dùng. Cung cấp một biểu mẫu để người dùng nhập các số liệu khí tượng.
  - **results_display.py**: Chịu trách nhiệm hiển thị kết quả của động cơ suy diễn dựa trên đầu vào của người dùng. Hiển thị các sự thật đã suy diễn và dự đoán dễ hiểu.
  - **explanation_view.py**: Cung cấp một chế độ xem để hiển thị các giải thích của quá trình suy diễn, cho thấy các quy tắc đã được áp dụng trong quá trình lý luận.

- **src/utils/**: Thư mục chứa các tiện ích.
  - **translations.py**: Chứa các hàm cho việc địa phương hóa, cụ thể là để dịch giao diện người dùng và thông điệp sang tiếng Việt.

- **src/assets/styles.css**: Chứa các kiểu tùy chỉnh cho ứng dụng Streamlit, cho phép tạo ra một giao diện cá nhân hóa.

- **requirements.txt**: Liệt kê các phụ thuộc cần thiết cho dự án, bao gồm Streamlit và bất kỳ thư viện cần thiết nào khác.

- **.streamlit/config.toml**: Chứa các cài đặt cấu hình cho ứng dụng Streamlit, chẳng hạn như cài đặt máy chủ và tùy chọn chủ đề.

## Hướng dẫn Cài đặt

1. **Cài đặt Python**: Đảm bảo rằng bạn đã cài đặt Python 3.7 trở lên.

2. **Cài đặt các phụ thuộc**: Chạy lệnh sau để cài đặt các thư viện cần thiết:
   ```
   pip install -r requirements.txt
   ```

3. **Chạy ứng dụng**: Sử dụng lệnh sau để khởi động ứng dụng Streamlit:
   ```
   streamlit run src/app.py
   ```

## Sử dụng

Sau khi ứng dụng được khởi động, bạn sẽ thấy giao diện người dùng nơi bạn có thể nhập các số liệu khí tượng. Hệ thống sẽ tự động suy diễn và cung cấp các kết quả cùng với các giải thích cho các kết luận được đưa ra.

## Đóng góp

Nếu bạn muốn đóng góp cho dự án này, hãy tạo một yêu cầu kéo (pull request) hoặc mở một vấn đề (issue) để thảo luận về các thay đổi mà bạn muốn thực hiện.