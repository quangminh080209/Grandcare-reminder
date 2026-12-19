# Sao chép file này thành cau_hinh.py rồi điền giá trị thật.
# KHÔNG chia sẻ cau_hinh.py, vì trong đó có token của bot.

TOKEN = "dien_token_cua_bot_vao_day"
CHAT_ID = "-1001234567890"

# Lịch hằng ngày của ông: giờ -> các việc cần làm vào giờ đó.
# Giờ viết đúng dạng "HH:MM". Mỗi giờ chỉ cần một chữ "xong" để xác nhận cả lượt.
# Các việc được nhắc theo đúng thứ tự viết ở đây.
# ĐÂY LÀ LỊCH MẪU: sửa giờ, tên thuốc và liều theo đúng đơn của bác sĩ.
LICH_THUOC = {
    "08:00": [
        "Đo huyết áp, gửi kết quả dạng: ha 135/80",
        "Thuốc huyết áp (tên, liều)",
        "Thuốc đích (tên, liều)",
    ],
    "18:00": [
        "Thử đường huyết TRƯỚC khi tiêm, gửi kết quả dạng: dh 7.5",
        "Tiêm insulin buổi tối (loại, số đơn vị)",
    ],
}

# Ngưỡng cảnh báo cho các chỉ số. Điền ĐÚNG THEO LỜI BÁC SĨ.
# Mỗi chỉ số có [thấp nhất, cao nhất]. Để None nếu không cần cảnh báo phía đó.
# Đường huyết tính bằng mmol/L, huyết áp bằng mmHg, SpO2 bằng %.
NGUONG = {
    "tam_thu": [None, None],      # huyết áp tâm thu (số trên)
    "tam_truong": [None, None],   # huyết áp tâm trương (số dưới)
    "duong_huyet": [None, None],
    "spo2": [None, None],         # SpO2 không đo hằng ngày, chỉ đo khi cần
}

PHUT_NHAC_LAI = 10   # sau bao nhiêu phút chưa ai trả lời thì nhắc lại
PHUT_CHOT_SO = 20    # sau bao nhiêu phút thì ghi "chưa ai xác nhận"
GIAY_KIEM_TRA = 30   # bao nhiêu giây kiểm tra một lần
