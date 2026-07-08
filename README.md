# 🧾 Hóa Đơn OCR (AI 2 Mô Hình) - Phiên Bản CPU

Đây là hệ thống trích xuất thông tin Hóa Đơn hoàn toàn tự động, được thiết kế tối ưu riêng cho các máy tính cá nhân (8GB RAM, không cần Card đồ họa rời VRAM). Hệ thống sử dụng kiến trúc AI 2 Mô hình chuyên biệt:

1. **Model Quét ảnh (EasyOCR - PyTorch Core):** Siêu nhẹ, siêu ổn định, chuyên trích xuất toàn bộ văn bản thô từ hình ảnh hóa đơn.
2. **Model Não bộ (Qwen 2.5 1.5B qua LM Studio):** Đọc, hiểu và tự động phân loại hóa đơn vào các Danh mục chi tiêu chuẩn (Category), xuất thẳng ra chuỗi JSON.

---

## 🛠️ Công Nghệ Sử Dụng
- **Backend:** FastAPI, Uvicorn, Python
- **AI / OCR:** EasyOCR (PyTorch), LM Studio (OpenAI API Compatible)
- **Frontend:** Vanilla HTML/CSS (Hiệu ứng Glassmorphism)

---

## 🚀 Hướng Dẫn Cài Đặt và Khởi Chạy

### 1. Chuẩn Bị AI (Não bộ)
1. Cài đặt và mở **LM Studio**.
2. Tải và Load model **Qwen 2.5 (1.5B)**.
3. Mở tính năng **Local Server** và ấn nút **Start** (Đảm bảo nó chạy ở cổng `1234`).

### 2. Cài Đặt Thư Viện Python
Mở Terminal/Command Prompt và chạy lệnh sau để cài các gói thư viện cần thiết:
```bash
pip install fastapi uvicorn python-multipart easyocr requests Pillow
```

### 3. Chạy Máy Chủ Backend (API)
Mở Terminal tại thư mục chứa code và chạy lệnh:
```bash
python server.py
```
*(Server sẽ bắt đầu lắng nghe tại địa chỉ `http://127.0.0.1:8000`)*

### 4. Sử Dụng Giao Diện
- Mở trình duyệt Web của bạn (Chrome, Edge,...).
- Truy cập vào địa chỉ: 👉 **http://127.0.0.1:8000**
- Kéo thả ảnh hóa đơn của bạn vào ô tải lên và ấn "Bắt đầu Trích Xuất".

---

## ⚙️ Tùy Chỉnh Danh Mục (Category)
Mặc định AI sẽ tự suy luận hóa đơn thuộc các danh mục sau: `["Cà phê & Đồ uống", "Ăn uống nhà hàng", "Siêu thị & Tạp hóa", "Mua sắm quần áo", "Giải trí", "Y tế & Sức khỏe", "Đi lại & Xăng xe", "Khác"]`.

Nếu bạn muốn thay đổi hoặc thêm bớt các danh mục này, chỉ cần mở file `ocr_pipeline.py`, tìm đến biến `system_prompt` và chỉnh sửa lại danh sách mảng trên theo ý muốn!
