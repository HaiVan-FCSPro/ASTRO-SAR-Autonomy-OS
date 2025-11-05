# filename: audio_alert_module.py
# =========================================================================
# MODULE "GIỌNG NÓI" (AUDIO ALERT) v1.0
# MỤC ĐÍCH: Tải và phát tệp âm thanh cảnh báo qua loa
#            khi nhận được tín hiệu từ AeroEyes.
# =========================================================================
try:
    import pygame
except ImportError:
    print("[LỖI] Yêu cầu thư viện 'pygame'.")
    print("Vui lòng chạy lệnh: pip install pygame")
    exit()

import time

class AudioAlert:
    """
    Lớp điều khiển "Giọng nói", phát âm thanh cảnh báo SAR.
    """
    def __init__(self, audio_file="sar_alert_vietnamese.mp3"):
        print(f"[AudioAlert] Đang khởi tạo module âm thanh...")
        try:
            pygame.mixer.init() # Khởi tạo bộ trộn âm thanh
            pygame.mixer.music.load(audio_file)
            print(f"-> Đã tải thành công tệp âm thanh: '{audio_file}'")
            print("-> [AudioAlert] Đã sẵn sàng.")
        except Exception as e:
            print(f"[LỖI] Không thể tải tệp âm thanh '{audio_file}'. Lỗi: {e}")
            print("-> Bạn đã chạy 'create_audio_assets.py' chưa?")
            
    def play_alert(self):
        """
        Phát âm thanh cảnh báo.
        Bao gồm logic chống spam (không phát lặp lại nếu đang phát).
        """
        try:
            # Kiểm tra xem có đang phát âm thanh không
            if not pygame.mixer.music.get_busy():
                print("[AudioAlert] KÍCH HOẠT GIỌNG NÓI! (Đang phát cảnh báo...)")
                pygame.mixer.music.play()
        except Exception as e:
            print(f"[Lỗi AudioAlert] Không thể phát âm thanh: {e}")
