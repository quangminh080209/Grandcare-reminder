# BÁO CÁO 7 NGÀY
# Đọc file nhật ký và in ra báo cáo.
#
# Chạy: python bao_cao.py                 (đọc nhat_ky.csv và chi_so.csv, 7 ngày đến hôm nay)
#       python bao_cao.py mau 2026-11-06  (đọc file mẫu, 7 ngày đến ngày này)

import csv
import os
import sys
from datetime import datetime, timedelta

from tien_ich import ra_phut, tinh_phan_tram, TEN_HIEN_THI


def tinh_tu_ngay(den_ngay):
    """Ngày đầu của khoảng 7 ngày kết thúc ở den_ngay."""
    ngay_cuoi = datetime.strptime(den_ngay, "%Y-%m-%d")
    return (ngay_cuoi - timedelta(days=6)).strftime("%Y-%m-%d")


def tao_bao_cao(duong_dan, den_ngay):
    """Trả về báo cáo (dạng chuỗi) cho 7 ngày kết thúc ở den_ngay, tính cả ngày đó."""
    tu_ngay = tinh_tu_ngay(den_ngay)
    if not os.path.exists(duong_dan):
        return "Nhật ký: chưa có lượt thuốc nào."

    tong = 0
    da_xac_nhan = 0
    tong_phut_tre = 0
    dem_nguoi = {}       # tên người -> số lần xác nhận
    chua_xac_nhan = []   # các lượt chưa ai xác nhận

    with open(duong_dan, encoding="utf-8-sig", newline="") as f:
        for luot in csv.DictReader(f):
            # Ngày dạng YYYY-MM-DD so sánh như chuỗi vẫn đúng thứ tự
            if luot["ngay"] < tu_ngay or luot["ngay"] > den_ngay:
                continue
            tong = tong + 1
            if luot["trang_thai"] == "da_xac_nhan":
                da_xac_nhan = da_xac_nhan + 1
                tong_phut_tre = tong_phut_tre + ra_phut(luot["gio_xac_nhan"]) - ra_phut(luot["gio_hen"])
                ten = luot["nguoi_xac_nhan"]
                if ten in dem_nguoi:
                    dem_nguoi[ten] = dem_nguoi[ten] + 1
                else:
                    dem_nguoi[ten] = 1
            else:
                chua_xac_nhan.append(f"  {luot['ngay']} {luot['gio_hen']}: {luot['thuoc']}")

    phut_tre_tb = 0
    if da_xac_nhan > 0:
        phut_tre_tb = int(tong_phut_tre / da_xac_nhan + 0.5)

    # Xếp người xác nhận theo số lần, nhiều nhất đứng trước
    danh_sach_nguoi = []
    for ten in sorted(dem_nguoi, key=dem_nguoi.get, reverse=True):
        danh_sach_nguoi.append(f"{ten} {dem_nguoi[ten]}")

    bao_cao = f"Báo cáo 7 ngày: {tu_ngay} đến {den_ngay}\n"
    bao_cao += f"Tổng số lượt thuốc: {tong}\n"
    bao_cao += f"Đã xác nhận: {da_xac_nhan} ({tinh_phan_tram(da_xac_nhan, tong)}%)\n"
    bao_cao += f"Trễ trung bình so với giờ hẹn: {phut_tre_tb} phút\n"
    bao_cao += "Người xác nhận: " + ", ".join(danh_sach_nguoi) + "\n"
    bao_cao += "Chưa ai xác nhận:"
    for dong in chua_xac_nhan:
        bao_cao += "\n" + dong
    return bao_cao


def tao_bao_cao_chi_so(duong_dan, den_ngay):
    """Liệt kê các lần đo trong 7 ngày, xếp theo từng loại chỉ số."""
    tu_ngay = tinh_tu_ngay(den_ngay)
    if not os.path.exists(duong_dan):
        return "Chỉ số: chưa có lần đo nào."

    # Mỗi loại chỉ số một danh sách các dòng
    theo_loai = {"huyet_ap": [], "duong_huyet": [], "spo2": []}
    with open(duong_dan, encoding="utf-8-sig", newline="") as f:
        for lan_do in csv.DictReader(f):
            if lan_do["ngay"] < tu_ngay or lan_do["ngay"] > den_ngay:
                continue
            dong = f"  {lan_do['ngay']} {lan_do['gio']}  {lan_do['gia_tri']}  ({lan_do['nguoi_do']})"
            theo_loai[lan_do["loai"]].append(dong)

    bao_cao = "Chỉ số:"
    for loai in theo_loai:
        ten = TEN_HIEN_THI[loai]
        ten = ten[0].upper() + ten[1:]   # viết hoa chữ cái đầu
        bao_cao += f"\n{ten} ({len(theo_loai[loai])} lần):"
        for dong in theo_loai[loai]:
            bao_cao += "\n" + dong
    return bao_cao


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    file_nhat_ky = "nhat_ky.csv"
    file_chi_so = "chi_so.csv"
    den_ngay = datetime.now().strftime("%Y-%m-%d")
    if len(sys.argv) > 1 and sys.argv[1] == "mau":
        file_nhat_ky = "nhat_ky_mau.csv"
        file_chi_so = "chi_so_mau.csv"
    if len(sys.argv) > 2:
        den_ngay = sys.argv[2]
    print(tao_bao_cao(file_nhat_ky, den_ngay))
    print()
    print(tao_bao_cao_chi_so(file_chi_so, den_ngay))
