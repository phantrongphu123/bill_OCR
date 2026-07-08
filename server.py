import os
from fastapi import FastAPI, File, UploadFile
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import shutil

# Import pipeline functions
from ocr_pipeline import run_model_1_easyocr, run_model_2_qwen_logic

app = FastAPI(title="OCR Pipeline API")

# Ensure temp directory exists
TEMP_DIR = "temp_uploads"
if not os.path.exists(TEMP_DIR):
    os.makedirs(TEMP_DIR)

@app.get("/", response_class=HTMLResponse)
async def read_root():
    with open("index.html", "r", encoding="utf-8") as f:
        return f.read()

@app.post("/api/upload")
async def upload_invoice(file: UploadFile = File(...)):
    # Save the uploaded file temporarily
    file_path = os.path.join(TEMP_DIR, file.filename)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    try:
        # Giai đoạn 1: OCR
        raw_text = run_model_1_easyocr(file_path)
        if not raw_text:
            return {"status": "error", "message": "Không thể trích xuất chữ từ ảnh (EasyOCR thất bại)."}
        
        # Giai đoạn 2: Bóc tách bằng LLM
        final_json = run_model_2_qwen_logic(raw_text)
        if not final_json:
            return {"status": "error", "message": "Lỗi khi xử lý bằng LM Studio."}
            
        return {
            "status": "success",
            "raw_text": raw_text,
            "extracted_data": final_json
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}
    finally:
        # Dọn dẹp file tạm
        if os.path.exists(file_path):
            os.remove(file_path)

if __name__ == "__main__":
    import uvicorn
    # Chạy server ở port 8000
    uvicorn.run(app, host="127.0.0.1", port=8000)
