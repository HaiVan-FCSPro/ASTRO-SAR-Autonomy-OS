# filename: astro_sar_integration_v3.py
# =========================================================================
# AUTONOMY OS - BẢN DEMO TÍCH HỢP HOÀN CHỈNH (V3 - CÓ ÂM THANH)
# MỤC ĐÍCH: Tích hợp "Bộ ba Cốt lõi" (Mắt, Lá chắn, Dây thần kinh)
#            VỚI "Giọng nói" (AudioAlert).
# =========================================================================
import cv2
import time
import numpy as np
import random

# Nhập "Mắt", "Lá chắn", "Dây thần kinh" VÀ "Giọng nói"
from aeroeyes_module import AeroEyes
from collision_avoider_module import MockLidarSensor, CollisionAvoider
import data_link_module 
from audio_alert_module import AudioAlert # <<< MODULE MỚI

# --- CẤU HÌNH ---
VIDEO_SOURCE = 0
MODEL_PATH = 'yolov8n.pt'
SAFETY_DISTANCE = 2.0
mock_gps_lat = 10.8231
mock_gps_lon = 106.6297

def draw_override_warning(frame, distance):
    """Vẽ cảnh báo [OVERRIDE_STOP] che mờ màn hình."""
    # (Giữ nguyên logic vẽ)
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, 0), (frame.shape[1], frame.shape[0]), (0, 0, 255), -1)
    cv2.addWeighted(overlay, 0.5, frame, 0.5, 0, frame)
    text1 = "[!!! OVERRIDE_STOP !!!]"
    text2 = f"OBSTACLE DETECTED: {distance:.2f}m"
    cv2.putText(frame, text1, (50, frame.shape[0] // 2 - 30), 
                cv2.FONT_HERSHEY_DUPLEX, 1.5, (255, 255, 255), 3)
    cv2.putText(frame, text2, (50, frame.shape[0] // 2 + 20), 
                cv2.FONT_HERSHEY_DUPLEX, 1.0, (255, 255, 255), 2)
    return frame

def run_full_integration_demo():
    
    global mock_gps_lat, mock_gps_lon

    # 1. KHỞI ĐỘNG "DÂY THẦN KINH" (DATA LINK)
    data_link_module.start_data_link()
    
    # 2. KHỞI ĐỘNG "GIỌNG NÓI" (AUDIO ALERT)
    audio_alert = AudioAlert(audio_file="sar_alert_vietnamese.mp3")
    
    # 3. Khởi tạo "Lá chắn" (Phản xạ)
    lidar = MockLidarSensor()
    avoider = CollisionAvoider(lidar, SAFETY_DISTANCE)
    
    # 4. Khởi tạo "Mắt" (Nhận diện)
    detector = AeroEyes(model_path=MODEL_PATH)

    # 5. Khởi tạo Nguồn Video
    cap = cv2.VideoCapture(VIDEO_SOURCE)
    if not cap.isOpened():
        print(f"[LỖI] Không thể mở nguồn video: {VIDEO_SOURCE}")
        return

    print("\n--- [DEMO TÍCH HỢP HOÀN CHỈNH V3 - CÓ ÂM THANH] ĐÃ BẮT ĐẦU ---")
    print("-> Hệ thống đang chạy với 'Mắt', 'Lá chắn', 'Dây thần kinh' và 'Giọng nói'.")
    print("Nhấn 'q' để thoát.")

    last_victim_alert_time = 0
    last_obstacle_alert_time = 0

    while True:
        success, frame = cap.read()
        if not success: break

        mock_gps_lat += (random.random() - 0.5) * 0.00001
        mock_gps_lon += (random.random() - 0.5) * 0.00001

        # --- LOGIC ƯU TIÊN CỐT LÕI ---

        # ƯU TIÊN 1: KIỂM TRA PHẢN XẠ (LÁ CHẮN)
        is_override, distance = avoider.check()
        
        if is_override:
            # Nếu "Lá chắn" kích hoạt:
            processed_frame = draw_override_warning(frame, distance)
            
            # Gửi Cảnh báo Vật cản (chỉ 1 lần mỗi 3 giây)
            if time.time() - last_obstacle_alert_time > 3:
                data_link_module.send_obstacle_alert(distance, mock_gps_lat, mock_gps_lon)
                last_obstacle_alert_time = time.time()
        
        else:
            # ƯU TIÊN 2: KIỂM TRA NHẬN DIỆN (MẮT)
            
            # Xử lý khung hình
            processed_frame = detector.process_frame(frame) 
            
            # Đếm số lượng nạn nhân (để quyết định có báo động không)
            results = detector.model.predict(frame, classes=[0], verbose=False)
            person_count = len(results[0].boxes)
            
            if person_count > 0:
                # Nếu phát hiện nạn nhân
                # Gửi Cảnh báo Nạn nhân (chỉ 1 lần mỗi 5 giây)
                if time.time() - last_victim_alert_time > 5:
                    # 1. Gửi dữ liệu JSON về Trung tâm Chỉ huy
                    data_link_module.send_victim_alert(mock_gps_lat, mock_gps_lon, person_count)
                    # 2. (NÂNG CẤP V3) Phát âm thanh cảnh báo qua loa
                    audio_alert.play_alert()
                    
                    last_victim_alert_time = time.time()

        # Hiển thị kết quả cuối cùng
        cv2.imshow("Autonomy OS - Full Integration Demo (v3 Audio)", processed_frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
            
        time.sleep(0.05) 

    cap.release()
    cv2.destroyAllWindows()
    print("--- [DEMO TÍCH HỢP V3] ĐÃ KẾT THÚC ---")

# =========================================================================
# --- PHẦN THỰC THI CHÍNH ---
# =========================================================================
if __name__ == '__main__':
    # Kiểm tra cài đặt thư viện
    try:
        import flask
        import requests
        import ultralytics
        import cv2
        import pygame
        import gtts
    except ImportError as e:
        print(f"[LỖI] Thiếu thư viện: {e}")
        print("Vui lòng chạy lệnh: pip install flask requests ultralytics opencv-python pygame gTTS")
        exit()
        
    run_full_integration_demo()
