# filename: collision_avoider_module.py
# =========================================================================
# MODULE "LÁ CHẮN" (COLLISION AVOIDER) v1.2 (Module Hóa)
# MỤC ĐÍCH: Tái cấu trúc "Lá chắn" thành một lớp (class) có thể
#            nhập khẩu (import) bởi kịch bản demo tích hợp.
# =========================================================================
import time
import random

class MockLidarSensor:
    """Mô phỏng cảm biến LiDAR/ToF. (Đã sửa lỗi logic reset)"""
    def __init__(self, start_distance=10.0):
        self.current_distance = start_distance
        self.safety_threshold = 1.0 # Ngưỡng reset mô phỏng
        print(f"[LiDAR Sim] Cảm biến khởi động. Không có vật cản.")

    def get_distance(self):
        """Mô phỏng việc drone đang tiến lại gần vật cản."""
        if self.current_distance > self.safety_threshold:
            # Nếu còn xa, tiếp tục giảm khoảng cách
            self.current_distance -= (0.5 + random.random() * 0.2)
        else:
            # Nếu đã va chạm (trong mô phỏng), reset lại
            print("[LiDAR Sim] Mô phỏng va chạm. Đang reset lại từ 10m...")
            self.current_distance = 10.0
            time.sleep(1) # Chờ 1 giây
            
        return self.current_distance

class CollisionAvoider:
    """
    Logic "Lá chắn" cốt lõi.
    Cung cấp một hàm 'check' để kiểm tra khoảng cách.
    """
    def __init__(self, sensor, safety_distance=2.0):
        self.sensor = sensor
        self.safety_distance = safety_distance
        self.override_active = False
        print(f"--- [LÁ CHẮN] ĐÃ KÍCH HOẠT ---")
        print(f"-> Ngưỡng an toàn được đặt ở: {self.safety_distance} mét.")

    def check(self):
        """
        Kiểm tra vật cản và trả về trạng thái.
        Returns:
            bool: True nếu có vi phạm, False nếu an toàn.
            float: Khoảng cách hiện tại.
        """
        distance = self.sensor.get_distance()
        
        if distance < self.safety_distance:
            if not self.override_active:
                print(f"\n[!!! OVERRIDE_STOP !!!] VẬT CẢN NGHIÊM TRỌNG ĐƯỢC PHÁT HIỆN!")
                print(f"-> Gửi tín hiệu [DỪNG KHẨN CẤP] đến 'autopilot.py'!")
            self.override_active = True
            return True, distance # Trả về: Có nguy hiểm
        else:
            if self.override_active:
                print(f"\n[LÁ CHẮN] Vật cản đã an toàn (Khoảng cách: {distance:.2f}m). Hủy lệnh Override.")
            self.override_active = False
            return False, distance # Trả về: An toàn
