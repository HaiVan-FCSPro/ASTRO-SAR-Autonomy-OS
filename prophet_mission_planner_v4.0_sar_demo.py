# filename: prophet_mission_planner_v4.0_sar_demo.py
# =========================================================================
# MODULE "TIÊN TRI" v4.0 (SAR EDITION DEMO)
# MỤC ĐÍCH: Nâng cấp Bằng chứng #3 cho nhiệm vụ SAR.
#            1. Tăng ngưỡng chịu đựng (Gió 15 m/s).
#            2. Thêm kịch bản mô phỏng Cảnh báo Bão (Alert) và Sét (Lightning).
# =========================================================================
import json
import time
from datetime import datetime

# --- NGƯỠNG AN TOÀN SAR (ĐÃ CẬP NHẬT) ---
MAX_WIND_SPEED_MPS = 15.0   # (ĐÃ TĂNG từ 10.0 lên 15.0)
MIN_VISIBILITY_METERS = 500 # (Giảm từ 1000 xuống 500)
MAX_RAIN_PROBABILITY = 0.6  # (Tăng từ 0.3 lên 0.6)
MISSION_DURATION_HOURS = 2  # Giả định nhiệm vụ SAR ngắn hơn, 2 giờ

# Mã thời tiết cho dông sét (Khoảng 200-232)
MIN_THUNDERSTORM_ID = 200
MAX_THUNDERSTORM_ID = 232

def load_mock_data(filename):
    """Tải dữ liệu từ tệp JSON giả lập."""
    try:
        with open(filename, 'r') as f:
            data = json.load(f)
        return data
    except FileNotFoundError:
        print(f"[LỖI HỆ THỐNG] Không tìm thấy tệp giả lập: {filename}")
        return None
    except json.JSONDecodeError:
        print(f"[LỖI HỆ THỐNG] Tệp {filename} không phải là JSON hợp lệ.")
        return None

def check_sar_mission_conditions(data):
    """
    (NÂNG CẤP v4.0) Thực thi logic 2 bước trên DỮ LIỆU GIẢ LẬP SAR.
    """
    if not data:
        print("-> Không có dữ liệu đầu vào. Hủy nhiệm vụ.")
        return False

    # -----------------------------------------------------------------
    # BƯỚC 1: KIỂM TRA CẢNH BÁO THỜI TIẾT CỰC ĐOAN (BÃO...)
    # -----------------------------------------------------------------
    print("\n--- [BƯỚC 1] KIỂM TRA CẢNH BÁO CỰC ĐOAN (ALERTS) ---")
    if 'alerts' in data and data['alerts']:
        print(f"❌ CẢNH BÁO NGHIÊM TRỌNG ĐANG HOẠT ĐỘNG:")
        for alert in data['alerts']:
            print(f"    - SỰ KIỆN: {alert['event']}")
            print(f"    - NGUỒN: {alert['sender_name']}")
            print(f"    - MÔ TẢ: {alert['description']}")
        print("-> QUYẾT ĐỊNH: [HỦY NHIỆM VỤ] (NO-GO) - ƯU TIÊN HÀNG ĐẦU")
        return False
    else:
        print("✅ Không có cảnh báo cực đoan nào đang hoạt động.")

    # -----------------------------------------------------------------
    # BƯỚC 2: KIỂM TRA DỰ BÁO CHI TIẾT (GIÓ, MƯA, TẦM NHÌN, SÉT)
    # -----------------------------------------------------------------
    print(f"\n--- [BƯỚC 2] KIỂM TRA DỰ BÁO CHI TIẾT ({MISSION_DURATION_HOURS} GIỜ TỚI) ---")
    
    if 'hourly' not in data:
        print("-> Thiếu dữ liệu dự báo theo giờ. Hủy nhiệm vụ.")
        return False

    periods_to_check = max(1, MISSION_DURATION_HOURS)
    relevant_forecasts = data['hourly'][:periods_to_check]
    
    print(f"-> Phân tích điều kiện an toàn (Ngưỡng gió SAR: {MAX_WIND_SPEED_MPS} m/s).")
    
    all_conditions_met = True
    for i, forecast in enumerate(relevant_forecasts):
        forecast_time_str = datetime.fromtimestamp(forecast['dt']).strftime('%Y-%m-%d %H:%M')
        print(f"  Kiểm tra Mốc dự báo [Giờ thứ {i+1}] (lúc {forecast_time_str}):")
        
        # 1. Kiểm tra GIÓ
        wind_speed = forecast['wind_speed']
        if wind_speed > MAX_WIND_SPEED_MPS:
            print(f"    [VI PHẠM] Tốc độ gió dự báo: {wind_speed:.2f} m/s (Vượt ngưỡng SAR {MAX_WIND_SPEED_MPS} m/s)")
            all_conditions_met = False
        
        # 2. Kiểm tra MƯA (pop)
        rain_prob = forecast.get('pop', 0)
        if rain_prob > MAX_RAIN_PROBABILITY:
            print(f"    [VI PHẠM] Xác suất mưa: {rain_prob*100:.0f}% (Vượt ngưỡng SAR {MAX_RAIN_PROBABILITY*100:.0f}%)")
            all_conditions_met = False
            
        # 3. Kiểm tra TẦM NHÌN
        visibility = forecast.get('visibility', 10000)
        if visibility < MIN_VISIBILITY_METERS:
            print(f"    [VI PHẠM] Tầm nhìn dự báo: {visibility} m (Dưới ngưỡng SAR {MIN_VISIBILITY_METERS} m)")
            all_conditions_met = False

        # 4. (NÂNG CẤP v4.0) Kiểm tra SÉT
        weather_id = forecast['weather'][0]['id']
        if MIN_THUNDERSTORM_ID <= weather_id <= MAX_THUNDERSTORM_ID:
            print(f"    [VI PHẠM] PHÁT HIỆN NGUY CƠ SÉT! (Mã thời tiết: {weather_id})")
            all_conditions_met = False
            
    if all_conditions_met:
        print("-> Dự báo chi tiết trong ngưỡng an toàn SAR.")
    
    return all_conditions_met

# =========================================================================
# --- PHẦN THỰC THI CHÍNH ---
# =========================================================================
if __name__ == '__main__':
    
    print("--- [MODULE 'TIÊN TRI' v4.0 SAR EDITION DEMO] ---")
    print("----------------------------------------------------------")
    
    choice = input("Bạn muốn thử kịch bản SAR nào? (Nhập 1, 2, hoặc 3):\n  1: Kịch bản An toàn (GO)\n  2: Kịch bản Cảnh báo Bão (NO-GO / Alert)\n  3: Kịch bản Nguy cơ Sét (NO-GO / Lightning)\nLựa chọn của bạn: ")
    
    data_file_to_load = ""
    if choice == '1':
        data_file_to_load = "mock_weather_sar_go.json"
        print(f"\nĐang tải kịch bản 'An toàn' từ '{data_file_to_load}'...")
    elif choice == '2':
        data_file_to_load = "mock_weather_sar_alert.json"
        print(f"\nĐang tải kịch bản 'Cảnh báo Bão' từ '{data_file_to_load}'...")
    elif choice == '3':
        data_file_to_load = "mock_weather_sar_lightning.json"
        print(f"\nĐang tải kịch bản 'Nguy cơ Sét' từ '{data_file_to_load}'...")
    else:
        print("\nLựa chọn không hợp lệ. Thoát.")
        exit()

    time.sleep(1) # Giả lập độ trễ
    
    mock_data = load_mock_data(data_file_to_load)
    is_safe_to_fly = check_sar_mission_conditions(mock_data)
    
    print("\n----------------------------------------------------------")
    if is_safe_to_fly:
        print("✅ QUYẾT ĐỊNH CUỐI CÙNG: [CHO PHÉP CẤT CÁNH] (SAR GO)")
        print("   Không có cảnh báo cực đoan. Dự báo chi tiết nằm trong ngưỡng rủi ro SAR cho phép.")
    else:
        print("❌ QUYẾT ĐỊNH CUỐI CÙNG: [HỦY NHIỆM VỤ] (SAR NO-GO)")
        print("   Nhiệm vụ bị hủy do có Cảnh báo Cực đoan hoặc Dự báo vi phạm ngưỡng an toàn SAR.")
    print("----------------------------------------------------------")
