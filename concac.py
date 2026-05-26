import os
import asyncio
from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse
import uvicorn
from pyrogram import Client
from dotenv import load_dotenv

# Tải cấu hình bảo mật từ file .env
load_dotenv()

API_ID = os.getenv("API_ID")
API_HASH = os.getenv("API_HASH")

if not API_ID or not API_HASH:
    print("❌ LỖI: Chưa cấu hình API_ID hoặc API_HASH trong file .env!")
    exit(1)

# Khởi tạo Userbot (Acc chính)
app_tg = Client("war_web_session", api_id=int(API_ID), api_hash=API_HASH)

# Khởi tạo Web Server FastAPI
app_web = FastAPI()

# Biến kiểm tra trạng thái dừng/chạy war
is_warring = False

@app_web.on_event("startup")
async def start_tg_bot():
    # Tự động kết nối tài khoản Telegram khi bật web lên
    await app_tg.start()
    print("-> Acc chính đã kết nối thành công với Telegram!")

@app_web.on_event("shutdown")
async def stop_tg_bot():
    await app_tg.stop()

# --- GIAO DIỆN WEB HTML (Frontend điều khiển) ---
@app_web.get("/", response_class=HTMLResponse)
async def home():
    html_content = """
    <!DOCTYPE html>
    <html lang="vi">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Bảng Điều Khiển War Bot</title>
        <style>
            body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: #121212; color: #fff; text-align: center; padding: 30px; margin: 0; }
            .box { max-width: 450px; margin: 50px auto; background: #1e1e1e; padding: 25px; border-radius: 12px; box-shadow: 0 4px 15px rgba(0,0,0,0.6); border: 1px solid #333; }
            h2 { color: #e74c3c; margin-bottom: 5px; letter-spacing: 1px; }
            input { width: 90%; padding: 12px; margin: 10px 0; border-radius: 6px; border: 1px solid #444; background: #2a2a2a; color: #fff; font-size: 14px; outline: none; }
            input:focus { border-color: #e74c3c; }
            button { width: 95%; padding: 14px; margin: 10px 0; border: none; border-radius: 6px; font-weight: bold; cursor: pointer; font-size: 16px; transition: 0.2s; }
            .btn-start { background: #e74c3c; color: white; }
            .btn-start:hover { background: #c0392b; }
            .btn-stop { background: #f39c12; color: white; }
            .btn-stop:hover { background: #d35400; }
            iframe { display: none; } /* Chặn không cho web bị chuyển trang sau khi nhấn Submit */
            .footer { margin-top: 15px; font-size: 12px; color: #666; }
        </style>
    </head>
    <body>
        <div class="box">
            <h2>WAR BOT DASHBOARD</h2>
            <p style="color: #888; font-size: 14px; margin-top: 0;">Điều khiển acc chính tấn công mục tiêu</p>
            
            <!-- Form gửi lệnh War -->
            <form action="/start-war" method="post" target="hidden-form">
                <input type="text" name="chat_id" placeholder="ID nhóm (vd: -100xxx) hoặc Username (vd: @group)" required>
                <input type="number" name="count" placeholder="Số lượng tin nhắn cần xả" required>
                <input type="text" name="content" placeholder="Nội dung chửi / spam" required>
                <button type="submit" class="btn-start">🔥 PHÓNG CHIẾN (START)</button>
            </form>

            <!-- Form gửi lệnh Dừng -->
            <form action="/stop-war" method="post" target="hidden-form">
                <button type="submit" class="btn-stop">🛑 DỪNG LẠI NGAY</button>
            </form>
            
            <div class="footer">Hệ thống chạy ngầm qua API Telegram</div>
        </div>

        <!-- Iframe ẩn nhận kết quả ngầm để giữ nguyên giao diện web -->
        <iframe name="hidden-form"></iframe>
    </body>
    </html>
    """
    return html_content

# --- LOGIC XỬ LÝ ĐIỀU KHIỂN BOT ---

@app_web.post("/start-war")
async def start_war(chat_id: str, count: int, content: str):
    global is_warring
    is_warring = True
    
    # Tự động nhận diện ID số hoặc Username chữ
    try:
        target_chat = int(chat_id)
    except ValueError:
        target_chat = chat_id 
        
    print(f"[!] Bắt đầu kích hoạt war tại mục tiêu: {target_chat} | Số lượng: {count}")
    
    for i in range(count):
        if not is_warring:
            print("[!] Cuộc chiến đã bị dừng chủ động từ Web.")
            break
        try:
            await app_tg.send_message(chat_id=target_chat, text=content)
            await asyncio.sleep(0.3) # Tốc độ xả đạn (0.3 giây một tin)
        except Exception as e:
            print(f"[❌] Lỗi khi gửi tin nhắn: {e}")
            break
            
    return {"status": "Success"}

@app_web.post("/stop-war")
async def stop_war():
    global is_warring
    is_warring = False
    print("[!] Đã bấm nút dừng chiến trên Web Dashboard.")
    return {"status": "Stopped"}

if __name__ == "__main__":
    # Chạy Web Server tại Port 8000
    uvicorn.run(app_web, host="0.0.0.0", port=8000)
