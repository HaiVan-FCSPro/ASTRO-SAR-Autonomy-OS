# filename: data_link_module.py
# =========================================================================
# MODULE "DÂY THẦN KINH KẾT NỐI" (DATA LINK) v1.0
# MỤC ĐÍCH: Chạy trên 1 luồng riêng biệt, nhận cảnh báo từ
#            AeroEyes & CollisionAvoider qua Queue và gửi
#            JSON qua 4G/5G (HTTP POST) về Trung tâm Chỉ huy.
# =========================================================================
import requests
import json
import queue
import threading
import time

# --- CẤU HÌNH ---
# URL của Trung tâm Chỉ huy (sẽ được thay thế bằng IP Public)
COMMAND_CENTER_URL = "http://127.0.0.1:5000/api/alert"

# Hàng đợi (Queue) an toàn cho luồng
alert_queue = queue.Queue()

class DataLinkTransmitter(threading.Thread):
    """
    Luồng (thread) này chạy nền, liên tục kiểm tra hàng đợi
    và gửi bất kỳ cảnh báo nào đi.
    """
    def __init__(self, url):
        super().__init__()
        self.command_center_url = url
        self.daemon = True # Tự động tắt khi chương trình chính tắt
        print(f"[DataLink] Đã kích hoạt. Sẵn sàng gửi cảnh báo đến: {url}")

    def run(self):
        """Vòng lặp chính của luồng."""
        while True:
            try:
                # Lấy cảnh báo từ hàng đợi (sẽ block cho đến khi có)
                alert_data = alert_queue.get()
                
                print(f"[DataLink] Đã nhận cảnh báo. Đang gửi: {json.dumps(alert_data)}")
                
                # Gửi (POST) gói tin JSON
                # Chúng ta sẽ mô phỏng việc gửi qua SIMCOM 4G/5G
                response = requests.post(
                    self.command_center_url, 
                    json=alert_data,
                    timeout=5 # Đặt timeout 5 giây
                )
                
                if response.status_code == 200:
                    print(f"[DataLink] Trung tâm Chỉ huy ĐÃ NHẬN cảnh báo.")
                else:
                    print(f"[DataLink] Lỗi! Trung tâm Chỉ huy báo lỗi: {response.status_code}")
                
                alert_queue.task_done()
                
            except requests.exceptions.RequestException as e:
                print(f"[DataLink] LỖI MẠNG! Không thể gửi cảnh báo: {e}")
                time.sleep(5) # Chờ 5 giây trước khi thử lại
            except Exception as e:
                print(f"[DataLink] Lỗi không xác định: {e}")

def start_data_link():
    """Hàm khởi động luồng 'Dây thần kinh'."""
    transmitter_thread = DataLinkTransmitter(COMMAND_CENTER_URL)
    transmitter_thread.start()
    print("[DataLink] Luồng gửi dữ liệu đã khởi động (chạy song song).")
    return transmitter_thread

def send_victim_alert(lat, lon, count):
    """
    (API cho AeroEyes) Gửi cảnh báo VICTIM vào hàng đợi.
    """
    data = {
        "timestamp": int(time.time()),
        "alert": "VICTIM_DETECTED",
        "lat": lat,
        "lon": lon,
        "count": count
    }
    alert_queue.put(data)

def send_obstacle_alert(distance, lat, lon):
    """
    (API cho CollisionAvoider) Gửi cảnh báo OBSTACLE vào hàng đợi.
    """
    data = {
        "timestamp": int(time.time()),
        "alert": "OBSTACLE_DETECTED",
        "dist_m": round(distance, 2),
        "lat": lat,
        "lon": lon
    }
    alert_queue.put(data)
