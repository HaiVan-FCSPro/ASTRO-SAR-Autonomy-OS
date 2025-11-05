# filename: aeroeyes_module.py
# =========================================================================
# MODULE "AEROEYES-SAR" (v1.2 - Module Hóa)
# MỤC ĐÍCH: Tách logic phát hiện YOLO thành một lớp (class) có thể
#            nhập khẩu (import) bởi kịch bản live_streamer.py.
# =========================================================================
import cv2
from ultralytics import YOLO

class AeroEyes:
    """
    Lớp lõi của AeroEyes-SAR.
    Nó tải mô hình và cung cấp một hàm 'process_frame'.
    """
    def __init__(self, model_path='yolov8n.pt'):
        print(f"[AeroEyesModule] Đang tải mô hình từ: {model_path}...")
        self.model = YOLO(model_path)
        self.sar_target_class_id = 0 # Chỉ tìm 'person'
        self.sar_target_class_name = 'VICTIM (person)'
        print("-> [AeroEyesModule] Đã sẵn sàng.")

    def process_frame(self, frame):
        """
        Nhận một khung hình (frame), phát hiện, vẽ hộp, và trả về.
        """
        # Chạy thuật toán YOLO
        results = self.model.predict(frame, classes=[self.sar_target_class_id], verbose=False) 
        result = results[0]
        
        person_count = len(result.boxes)
        
        # Kích hoạt Cảnh báo (vẽ lên khung hình)
        if person_count > 0:
            alert_message = f"[AEROEYES-SAR] WARNING: {person_count} VICTIM(s) DETECTED!"
            
            # In ra terminal (cho debug)
            # print(alert_message) 
            
            # Vẽ cảnh báo lên màn hình
            cv2.putText(frame, alert_message, (10, 30), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

        # Vẽ hộp cho từng nạn nhân
        for box in result.boxes:
            confidence = float(box.conf[0])
            coords = box.xyxy[0] 
            x1, y1, x2, y2 = map(int, coords)
            
            label = f"{self.sar_target_class_name} {confidence:.2f}"
            color = (0, 0, 255) # Màu đỏ
            
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            cv2.putText(frame, label, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
        
        # Trả về khung hình đã được xử lý
        return frame
