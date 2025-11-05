# Dự án "AeroEyes-SAR" (Autonomy OS)
**Bài dự thi Zalo AI Challenge 2025: Tìm kiếm và Cứu nạn bằng Drone AI**

---

## 1. Bài toán (The Problem)

> "Tưởng tượng bối cảnh một khu vực bị sạt lở do mưa lớn, địa hình hiểm trở... làm sao để đẩy nhanh công tác cứu hộ?"

Trong bối cảnh thảm họa, việc ra quyết định là quan trọng nhất. Một chiếc drone cứu hộ (SAR) không chỉ cần "nhìn thấy" nạn nhân, mà còn phải:
1.  **Tự bảo vệ:** Nó có đủ thông minh để biết khi nào *không nên* cất cánh (ví dụ: bão, sét)?
2.  **Sống sót:** Nó có thể tự "phản xạ" để tránh các vật cản bất ngờ (cây đổ, dây điện) không?
3.  **Ưu tiên:** Nó có biết ưu tiên sự sống còn của chính nó lên trên nhiệm vụ không?
4.  **Báo cáo:** Nó có thể gửi cảnh báo `VICTIM_DETECTED` về trung tâm chỉ huy ngay lập tức không?

Dự án này trình bày **Autonomy OS**, một nền tảng phần mềm "não-mắt-lá chắn" hoàn chỉnh để giải quyết chính xác bài toán này.



## 2. Giải pháp: "Bộ tứ" Cốt lõi của Autonomy OS

Chúng tôi đã xây dựng và tích hợp 4 module phần mềm cốt lõi (và 1 module tương tác) chạy song song:

### 1. (PLAN) Module "Tiên tri" (Prophet)
* **Mã nguồn:** `prophet_mission_planner_v4.0_sar_demo.py`
* **Chức năng:** Đây là "bộ não" lập kế hoạch, ra quyết định "GO / NO-GO" trước khi cất cánh.
* **Logic 2 Bước:**
    1.  **Kiểm tra Cảnh báo:** Quét các cảnh báo cực đoan (Bão, Lốc xoáy) trước. Nếu có, lập tức `[HỦY NHIỆM VỤ]`.
    2.  **Kiểm tra Dự báo:** Nếu an toàn, tiếp tục phân tích dự báo chi tiết (Gió, Mưa, Tầm nhìn, Sét) và tăng ngưỡng chịu đựng rủi ro cho nhiệm vụ SAR.

### 2. (SEE) Module "Đôi mắt" (AeroEyes)
* **Mã nguồn:** `aeroeyes_module.py`
* **Chức năng:** Sử dụng mô hình YOLOv8 (`yolov8n.pt`) để liên tục quét luồng video, phát hiện và đếm số lượng `person` (nạn nhân).

### 3. (REACT) Module "Lá chắn" (Collision Avoider)
* **Mã nguồn:** `collision_avoider_module.py`
* **Chức năng:** Mô phỏng cảm biến LiDAR/ToF. Nếu phát hiện vật cản vi phạm "vùng an toàn" (ví dụ: < 2.0m), nó sẽ ngay lập tức kích hoạt tín hiệu `[!!! OVERRIDE_STOP !!!]`.
* **Logic Ưu tiên:** Đây là logic cốt lõi. Tín hiệu "Phản xạ" (React) này luôn được ưu tiên cao hơn "Nhận diện" (See), buộc drone phải ưu tiên "Sống sót" trước khi tiếp tục "Nhiệm vụ".

### 4. (REPORT) Module "Dây thần kinh" (DataLink)
* **Mã nguồn:** `data_link_module.py`
* **Chức năng:** Chạy trên một luồng riêng biệt. Khi "Mắt" hoặc "Lá chắn" kích hoạt, nó ngay lập tức đóng gói một cảnh báo JSON (ví dụ: `{"alert": "VICTIM_DETECTED", ...}`) và gửi qua mạng (mô phỏng 4G/5G) về Trung tâm Chỉ huy.

### 5. (INTERACT) Module "Giọng nói" (Audio Alert)
* **Mã nguồn:** `audio_alert_module.py`
* **Chức năng:** Khi "Mắt" phát hiện nạn nhân, module này sẽ phát một tệp âm thanh trấn an (ví dụ: "Chúng tôi thấy bạn! Cứu hộ đang đến!") qua loa của drone.

---

## 3. Cách chạy Bản demo Tích hợp Hoàn chỉnh

Bản demo này cho thấy **Mắt, Lá chắn, Dây thần kinh, và Giọng nói** hoạt động cùng nhau.

### Bước 1: Cài đặt Môi trường
*(Yêu cầu Python 3.10+, pip, và webcam)*
```bash
# Tạo môi trường ảo
python3 -m venv fcs_pro_ai_env
source fcs_pro_ai_env/bin/activate

# Cài đặt toàn bộ thư viện cần thiết
pip install -r requirements.txt
