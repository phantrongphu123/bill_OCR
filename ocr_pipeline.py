import os
import sys

# Khắc phục lỗi in tiếng Việt (UnicodeEncodeError) trên Windows Terminal
sys.stdout.reconfigure(encoding='utf-8')

import json
import requests

# Cấu hình trước ở đây, đưa ra file config sau
LM_STUDIO_API_URL = "http://localhost:1234/v1/chat/completions"
# Trong LM Studio, tên model thường là "local-model" hoặc tên file đang load
LM_STUDIO_MODEL_ID = "local-model" 

import easyocr

def run_model_1_easyocr(image_path):
    """
    Model 1 (OCR Chuyên dụng): Sử dụng EasyOCR thay cho PaddleOCR.
    Lý do: Phiên bản PaddlePaddle mới nhất trên Windows bị lỗi core C++ (oneDNN). EasyOCR dùng PyTorch ổn định hơn rất nhiều.
    """
    print("[Model 1] Đang khởi tạo EasyOCR (Lần đầu chạy sẽ tải file ngôn ngữ tiếng Việt)...")
    
    # Khởi tạo EasyOCR (tiếng Việt và tiếng Anh), ép chạy trên CPU
    reader = easyocr.Reader(['vi', 'en'], gpu=False, verbose=False)
    
    print(f"[Model 1] Đang đọc ảnh: {image_path} ...")
    try:
        # Nhận diện chữ, detail=0 chỉ lấy text, không lấy tọa độ
        result = reader.readtext(image_path, detail=0)
    except Exception as e:
        print(f"[LỖI] Không thể đọc ảnh: {e}")
        return None

    # Nối mảng chữ thành văn bản thô
    extracted_text = "\n".join(result)
    
    print("[Model 1] Hoàn thành trích xuất chữ!\n")
    return extracted_text.strip()


def run_model_2_qwen_logic(raw_text):
    """
    Model 2 (Text LLM): Gửi Text thô cho Qwen qua API của LM Studio
    """
    print(f"[Model 2] Đang gửi dữ liệu tới LM Studio ({LM_STUDIO_MODEL_ID})...")
    
    #Để tạm system_promt ở đây
    system_prompt = """Bạn là một chuyên gia xử lý dữ liệu và AI.
Nhiệm vụ của bạn là đọc đoạn văn bản được trích xuất từ hóa đơn bằng OCR. Đoạn văn bản này có thể bị lỗi chính tả hoặc sắp xếp lộn xộn, bị đứt đoạn dòng.
Hãy sử dụng logic để đọc hiểu, sửa các lỗi chính tả (nếu có) và bóc tách chính xác các thông tin sau:
1. "category": Phân loại danh mục chi tiêu của hóa đơn này. BẠN CHỈ ĐƯỢC PHÉP CHỌN MỘT TRONG CÁC DANH MỤC SAU ĐÂY: ["Cà phê & Đồ uống", "Ăn uống nhà hàng", "Siêu thị & Tạp hóa", "Mua sắm quần áo", "Giải trí", "Y tế & Sức khỏe", "Đi lại & Xăng xe", "Khác"]. Dựa vào các mặt hàng được mua trong hóa đơn để tự động suy luận danh mục. Tuyệt đối không tự bịa ra danh mục ngoài danh sách này.
2. "tong_tien": Tổng số tiền thanh toán cuối cùng (Chỉ xuất dạng số viết liền, ví dụ: 500000).
3. "ngay_thang": Ngày xuất hóa đơn (Định dạng DD/MM/YYYY).

YÊU CẦU BẮT BUỘC: 
- Chỉ trả về duy nhất MỘT chuỗi JSON hợp lệ. 
- Không được giải thích, không được thêm bất kỳ từ ngữ nào ở đầu hoặc cuối.
- Không dùng code block markdown (```json)."""

    user_prompt = f"--- BẮT ĐẦU VĂN BẢN HÓA ĐƠN ---\n{raw_text}\n--- KẾT THÚC VĂN BẢN ---\n\nKẾT QUẢ JSON:"
    
    payload = {
        "model": LM_STUDIO_MODEL_ID,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        "temperature": 0.0,
        "stream": False
    }
    
    try:
        # Gọi API chuẩn của LM Studio (giống hệt OpenAI API)
        response = requests.post(LM_STUDIO_API_URL, json=payload)
        response.raise_for_status() 
        
        # Bóc tách kết quả trả về từ cấu trúc của LM Studio
        result_json_str = response.json().get("choices", [{}])[0].get("message", {}).get("content", "")
        print("[Model 2] Xử lý thành công!\n")
        
        # Tiền xử lý: LLM đôi khi vẫn ngoan cố sinh ra block markdown, ta cần tự động gọt bỏ nó
        clean_json_str = result_json_str.strip()
        if clean_json_str.startswith("```json"):
            clean_json_str = clean_json_str[7:]
        elif clean_json_str.startswith("```"):
            clean_json_str = clean_json_str[3:]
        if clean_json_str.endswith("```"):
            clean_json_str = clean_json_str[:-3]
        clean_json_str = clean_json_str.strip()
        
        try:
            extracted_data = json.loads(clean_json_str)
            return extracted_data
        except json.JSONDecodeError:
            print("[Cảnh báo] Model 2 trả về không đúng định dạng JSON. Dưới đây là kết quả gốc:")
            return result_json_str
            
    except requests.exceptions.ConnectionError:
        print("\n[LỖI] Không thể kết nối tới LM Studio!")
        print("Vui lòng bật LM Studio, chọn tab 'Local Server' (hình con chip) và bấm nút 'Start Server'.")
        print("Đảm bảo Port đang chạy là 1234.")
        return None


if __name__ == "__main__":
    # ĐỂ CHẠY ĐƯỢC CODE NÀY:
    # 1. Bạn cần chuẩn bị một ảnh hóa đơn đổi tên thành 'hoa_don.jpg' và để cùng thư mục với file code này
    IMAGE_PATH = "hoa_don.jpg"
    
    print("="*60)
    print("PIPELINE OCR 2 MODEL: EASYOCR (CPU) + QWEN 2.5 (LM STUDIO)")
    print("="*60)
    
    if not os.path.exists(IMAGE_PATH):
        print(f"Chưa tìm thấy ảnh! Vui lòng copy 1 ảnh hóa đơn, đặt tên là '{IMAGE_PATH}' vào thư mục này.")
    else:
        # --- GIAI ĐOẠN 1: ĐỌC ẢNH BẰNG EASYOCR ---
        raw_ocr_text = run_model_1_easyocr(IMAGE_PATH)
        
        if raw_ocr_text:
            print("KẾT QUẢ TEXT THÔ TỪ MODEL 1 (EASYOCR) >>>>>")
            print(raw_ocr_text)
            
            # --- GIAI ĐOẠN 2: BÓC TÁCH BẰNG TEXT LLM ---
            final_json = run_model_2_qwen_logic(raw_ocr_text)
            
            if final_json:
                print("DỮ LIỆU JSON ĐÃ ĐƯỢC BÓC TÁCH (QWEN) >>>>>")
                print(json.dumps(final_json, indent=4, ensure_ascii=False))
                print("\n")
                print(" Sẵn sàng lưu vào Database!")
