# filename: command_center_mock.py
# =========================================================================
# TRUNG TÂM CHỈ HUY (MÁY CHỦ GIẢ LẬP) - (ĐÃ SỬA LỖI JSON)
# =========================================================================
from flask import Flask, request, jsonify
import logging
from datetime import datetime
import json  # <<< SỬA LỖI: Thêm dòng này

# Tắt bớt log mặc định của Flask
log = logging.getLogger('werkzeug')
log.setLevel(logging.ERROR)

app = Flask(__name__)

@app.route('/api/alert', methods=['POST'])
def receive_alert():
    """
    API endpoint để nhận cảnh báo từ drone.
    """
    data = request.json
    
    # In cảnh báo ra terminal của Trung tâm Chỉ huy
    print("----------------------------------------------------------")
    print(f"!!! CẢNH BÁO KHẨN TỪ DRONE VÀO LÚC: {datetime.now()} !!!")
    print(json.dumps(data, indent=2)) # <-- Dòng này bây giờ sẽ hoạt động
    print("----------------------------------------------------------\n")
    
    # Trả về tín hiệu "Đã nhận"
    return jsonify({"status": "received", "data": data}), 200

if __name__ == '__main__':
    print("====================================================")
    print("== [TRUNG TÂM CHỈ HUY - MOCK SERVER] ĐANG HOẠT ĐỘNG ==")
    print("== Đang lắng nghe cảnh báo tại: http://127.0.0.1:5000/api/alert ==")
    print("====================================================")
    # Chạy máy chủ
    app.run(host='127.0.0.1', port=5000)
