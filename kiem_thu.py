# KIỂM THỬ
# Chạy: python kiem_thu.py
# Mỗi hàm được thử với 3 loại dữ liệu:
#   - bình thường: dữ liệu hay gặp
#   - biên: giá trị nằm sát ranh giới đúng/sai
#   - sai: dữ liệu không hợp lệ
# Nếu một phép thử sai, chương trình dừng và báo dòng bị lỗi.
# Kiểm thử này không cần cau_hinh.py, không dùng mạng.

from tien_ich import (gio_hop_le, ra_phut, den_gio_nhac, tao_tin_nhac,
                      la_tin_xong, chon_luot_cho_lau_nhat, tinh_phan_tram,
                      la_tin_chi_so, doc_chi_so, kiem_tra_nguong)
from bao_cao import tao_bao_cao, tao_bao_cao_chi_so


def kiem_thu_gio_hop_le():
    # Bình thường
    assert gio_hop_le("08:00") == True
    assert gio_hop_le("19:30") == True
    # Biên
    assert gio_hop_le("00:00") == True
    assert gio_hop_le("23:59") == True
    assert gio_hop_le("24:00") == False
    assert gio_hop_le("12:60") == False
    # Sai
    assert gio_hop_le("8:00") == False
    assert gio_hop_le("08-00") == False
    assert gio_hop_le("ab:cd") == False
    assert gio_hop_le("") == False
    print("gio_hop_le: đạt")


def kiem_thu_ra_phut():
    assert ra_phut("00:00") == 0
    assert ra_phut("08:30") == 510
    assert ra_phut("23:59") == 1439
    print("ra_phut: đạt")


def kiem_thu_den_gio_nhac():
    # Giờ hẹn 08:00 = phút 480, chốt sổ sau 20 phút
    assert den_gio_nhac("08:00", 479, 20) == False  # biên: còn 1 phút nữa mới đến giờ
    assert den_gio_nhac("08:00", 480, 20) == True   # biên: đúng giờ
    assert den_gio_nhac("08:00", 490, 20) == True   # bình thường: trễ 10 phút
    assert den_gio_nhac("08:00", 499, 20) == True   # biên: phút cuối cùng còn nhắc
    assert den_gio_nhac("08:00", 500, 20) == False  # biên: đã quá 20 phút
    print("den_gio_nhac: đạt")


def kiem_thu_tao_tin_nhac():
    tin = tao_tin_nhac("08:00", ["Thuốc A, 1 viên", "Thuốc C, 1 viên"])
    assert "08:00" in tin
    assert "- Thuốc A, 1 viên" in tin
    assert "- Thuốc C, 1 viên" in tin
    assert "xong" in tin
    print("tao_tin_nhac: đạt")


def kiem_thu_la_tin_xong():
    assert la_tin_xong("xong") == True
    assert la_tin_xong(" XONG ") == True   # hoa thường, dấu cách thừa
    assert la_tin_xong("Xong") == True
    assert la_tin_xong("ok") == False
    assert la_tin_xong("xong rồi") == False
    assert la_tin_xong("") == False
    print("la_tin_xong: đạt")


def kiem_thu_chon_luot_cho_lau_nhat():
    assert chon_luot_cho_lau_nhat({}) is None  # không có lượt nào
    dang_cho = {
        "20:00": {"luc_nhac": 2000},
        "08:00": {"luc_nhac": 1000},  # được nhắc sớm hơn
    }
    assert chon_luot_cho_lau_nhat(dang_cho) == "08:00"
    assert chon_luot_cho_lau_nhat({"20:00": {"luc_nhac": 2000}}) == "20:00"
    print("chon_luot_cho_lau_nhat: đạt")


def kiem_thu_tinh_phan_tram():
    assert tinh_phan_tram(8, 10) == 80
    assert tinh_phan_tram(1, 3) == 33
    assert tinh_phan_tram(2, 3) == 67   # làm tròn lên
    assert tinh_phan_tram(0, 0) == 0    # không chia cho 0
    print("tinh_phan_tram: đạt")


def kiem_thu_bao_cao():
    bao_cao = tao_bao_cao("nhat_ky_mau.csv", "2026-11-06")
    cac_dong = bao_cao.split("\n")
    assert "Tổng số lượt thuốc: 10" in cac_dong
    assert "Đã xác nhận: 8 (80%)" in cac_dong
    assert "Trễ trung bình so với giờ hẹn: 8 phút" in cac_dong
    assert "Người xác nhận: Mẹ 4, Bố 2, Dì 1, Cậu 1" in cac_dong
    assert "  2026-11-04 08:00: Thuốc A, 1 viên; Thuốc C, 1 viên" in cac_dong
    assert len(cac_dong) == 8  # 6 dòng chính + 2 lượt chưa xác nhận
    # Khoảng ngày không có dữ liệu
    bao_cao_rong = tao_bao_cao("nhat_ky_mau.csv", "2026-01-01")
    assert "Tổng số lượt thuốc: 0" in bao_cao_rong
    # File nhật ký chưa có (trước lượt thuốc đầu tiên)
    assert tao_bao_cao("khong_co_file.csv", "2026-11-06") == "Nhật ký: chưa có lượt thuốc nào."
    print("tao_bao_cao: đạt")


def kiem_thu_doc_chi_so():
    # Bình thường
    assert doc_chi_so("ha 135/80") == {"loai": "huyet_ap", "hien_thi": "135/80",
                                       "cac_so": {"tam_thu": 135, "tam_truong": 80}}
    assert doc_chi_so("dh 6.5")["cac_so"] == {"duong_huyet": 6.5}
    assert doc_chi_so("dh 6,5")["cac_so"] == {"duong_huyet": 6.5}   # dấu phẩy kiểu Việt Nam
    assert doc_chi_so("SpO2 92")["hien_thi"] == "92%"
    assert doc_chi_so("spo2 92%")["cac_so"] == {"spo2": 92}
    # Biên
    assert doc_chi_so("spo2 100") is not None
    assert doc_chi_so("spo2 101") is None
    assert doc_chi_so("dh 1") is not None
    assert doc_chi_so("dh 0.5") is None
    # Sai
    assert doc_chi_so("ha 135") is None         # thiếu số dưới
    assert doc_chi_so("ha 80/135") is None      # đảo ngược hai số
    assert doc_chi_so("dh 126") is None         # có lẽ máy đo đơn vị mg/dL
    assert doc_chi_so("dh abc") is None
    assert doc_chi_so("ha") is None
    assert doc_chi_so("xong") is None
    print("doc_chi_so: đạt")


def kiem_thu_la_tin_chi_so():
    assert la_tin_chi_so("ha 135/80") == True
    assert la_tin_chi_so("DH 6.5") == True
    assert la_tin_chi_so("ha") == True          # sai dạng nhưng vẫn là tin chỉ số, để bot nhắc cách gõ
    assert la_tin_chi_so("hôm nay ông ăn ngon") == False
    assert la_tin_chi_so("") == False
    print("la_tin_chi_so: đạt")


def kiem_thu_kiem_tra_nguong():
    nguong = {"tam_thu": [90, 160], "tam_truong": [None, None],
              "duong_huyet": [4, 15], "spo2": [88, None]}
    assert kiem_tra_nguong({"tam_thu": 135, "tam_truong": 80}, nguong) == []   # bình thường
    assert kiem_tra_nguong({"duong_huyet": 4}, nguong) == []                   # biên: đúng bằng ngưỡng
    assert len(kiem_tra_nguong({"duong_huyet": 3.9}, nguong)) == 1             # biên: thấp hơn một chút
    assert "THẤP" in kiem_tra_nguong({"spo2": 85}, nguong)[0]
    assert "CAO" in kiem_tra_nguong({"tam_thu": 170, "tam_truong": 95}, nguong)[0]
    # Chưa điền ngưỡng thì không cảnh báo
    chua_dien = {"tam_thu": [None, None], "tam_truong": [None, None],
                 "duong_huyet": [None, None], "spo2": [None, None]}
    assert kiem_tra_nguong({"duong_huyet": 2}, chua_dien) == []
    print("kiem_tra_nguong: đạt")


def kiem_thu_bao_cao_chi_so():
    bao_cao = tao_bao_cao_chi_so("chi_so_mau.csv", "2026-11-06")
    cac_dong = bao_cao.split("\n")
    assert "Huyết áp (5 lần):" in cac_dong
    assert "Đường huyết (5 lần):" in cac_dong
    assert "SpO2 (1 lần):" in cac_dong
    assert "  2026-11-04 21:15  91%  (Mẹ)" in cac_dong
    assert tao_bao_cao_chi_so("khong_co_file.csv", "2026-11-06") == "Chỉ số: chưa có lần đo nào."
    print("tao_bao_cao_chi_so: đạt")


kiem_thu_gio_hop_le()
kiem_thu_ra_phut()
kiem_thu_den_gio_nhac()
kiem_thu_tao_tin_nhac()
kiem_thu_la_tin_xong()
kiem_thu_chon_luot_cho_lau_nhat()
kiem_thu_tinh_phan_tram()
kiem_thu_bao_cao()
kiem_thu_doc_chi_so()
kiem_thu_la_tin_chi_so()
kiem_thu_kiem_tra_nguong()
kiem_thu_bao_cao_chi_so()
print("Tất cả kiểm thử đều đạt.")
