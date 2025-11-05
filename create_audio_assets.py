# filename: create_audio_assets.py
# =========================================================================
# MỤC ĐÍCH: Tạo tệp âm thanh (MP3) dùng cho cảnh báo SAR.
# =========================================================================
try:
    from gtts import gTTS
except ImportError:
    print("[LỖI] Yêu cầu thư viện 'gTTS'.")
    print("Vui lòng chạy lệnh: pip install gTTS")
    exit()

import os

# --- NỘI DUNG CẢNH BÁO (Tiếng Việt) ---
alert_text_vi = "Chúng tôi thấy bạn! Cứu hộ đang đến! Vui lòng ở yên tại chỗ!"
output_filename = "sar_alert_vietnamese.mp3"

print(f"Đang tạo tệp âm thanh cảnh báo: '{output_filename}'...")

try:
    # Tạo đối tượng tts
    tts = gTTS(text=alert_text_vi, lang='vi', slow=False)
    
    # Lưu tệp
    tts.save(output_filename)
    
    print(f"-> Đã tạo thành công '{output_filename}'.")
    print("Module 'Giọng nói' đã sẵn sàng.")

except Exception as e:
    print(f"[LỖI] Không thể tạo tệp âm thanh. Lỗi: {e}")
    print("Vui lòng kiểm tra lại kết nối Internet.")
