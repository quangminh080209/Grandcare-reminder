# CHƯƠNG TRÌNH NHẮC ÔNG UỐNG THUỐC QUA TELEGRAM
#
# Cách hoạt động: chương trình chạy một vòng lặp mãi mãi.
# Mỗi vòng (cách nhau GIAY_KIEM_TRA giây) làm 3 việc:
#   1. Đến giờ (uống thuốc, tiêm, đo chỉ số) thì nhắn vào nhóm gia đình.
#   2. Đọc tin mới. Ai gõ "xong" thì ghi lượt thuốc đang chờ lâu nhất là đã uống.
#   3. Lượt nào chờ lâu: nhắc lại một lần, quá lâu thì ghi "chưa ai xác nhận" và báo vào nhóm.
# Ngoài ra, ai gõ chỉ số (ví dụ "ha 135/80", "dh 6.5", "spo2 92") thì ghi vào chi_so.csv
# và cảnh báo nếu vượt ngưỡng bác sĩ dặn.
#
# Chạy:      python nhac_thuoc.py
# Chạy thử:  python nhac_thuoc.py --thu   (chỉ in ra màn hình, không gửi Telegram)

import csv
import os
import sys
import time
from datetime import datetime

import requests

from cau_hinh import TOKEN, CHAT_ID, LICH_THUOC, NGUONG, PHUT_NHAC_LAI, PHUT_CHOT_SO, GIAY_KIEM_TRA
from tien_ich import (gio_hop_le, den_gio_nhac, tao_tin_nhac, la_tin_xong, chon_luot_cho_lau_nhat,
                      la_tin_chi_so, doc_chi_so, kiem_tra_nguong, TEN_HIEN_THI)

# ---------- Hằng số ----------
URL = "https://api.telegram.org/bot" + TOKEN + "/"
FILE_NHAT_KY = "nhat_ky.csv"
FILE_CHI_SO = "chi_so.csv"
CHAY_THU = "--thu" in sys.argv

# ---------- Trạng thái của chương trình ----------
hom_nay = datetime.now().strftime("%Y-%m-%d")
luc_khoi_dong = time.time()  # tin nhắn gửi trước lúc này thì bỏ qua
da_nhac = []                 # các giờ thuốc hôm nay đã nhắc, ví dụ ["08:00"]
dang_cho = {}                # các lượt đang chờ trả lời: giờ thuốc -> thông tin lượt
offset = 0                   # số thứ tự tin tiếp theo cần đọc từ Telegram


# ---------- Telegram ----------

def gui_tin(noi_dung):
    """Gửi tin vào nhóm gia đình. Trả về True nếu gửi được."""
    if CHAY_THU:
        print("[THỬ]", noi_dung)
        return True
    try:
        tra_loi = requests.post(URL + "sendMessage",
                                data={"chat_id": CHAT_ID, "text": noi_dung}, timeout=10)
        return tra_loi.json()["ok"]
    except Exception:
        # Không in chi tiết lỗi, vì trong đó có URL chứa token
        print("Không gửi được tin (lỗi mạng).")
        return False


def doc_tin_moi():
    """Lấy các tin nhắn mới trong nhóm gia đình."""
    global offset
    if CHAY_THU:
        return []
    try:
        tra_loi = requests.post(URL + "getUpdates", data={"offset": offset}, timeout=10)
        cac_cap_nhat = tra_loi.json()["result"]
    except Exception:
        print("Không đọc được tin (lỗi mạng).")
        return []

    cac_tin = []
    for cap_nhat in cac_cap_nhat:
        offset = cap_nhat["update_id"] + 1  # lần sau Telegram chỉ gửi tin mới hơn
        if "message" not in cap_nhat:
            continue
        tin = cap_nhat["message"]
        if str(tin["chat"]["id"]) != str(CHAT_ID) or "text" not in tin:
            continue  # chỉ lấy tin có chữ, trong đúng nhóm gia đình
        cac_tin.append({"chu": tin["text"], "ten": tin["from"]["first_name"], "luc": tin["date"]})
    return cac_tin


# ---------- Nhật ký ----------

def ghi_nhat_ky(ngay, gio, trang_thai, nguoi_xac_nhan="", gio_xac_nhan=""):
    """Thêm một dòng vào cuối file nhật ký. Nếu file chưa có thì tạo mới kèm tiêu đề."""
    file_moi = not os.path.exists(FILE_NHAT_KY)
    with open(FILE_NHAT_KY, "a", encoding="utf-8-sig", newline="") as f:
        viet = csv.writer(f)
        if file_moi:
            viet.writerow(["ngay", "gio_hen", "thuoc", "trang_thai", "nguoi_xac_nhan", "gio_xac_nhan"])
        thuoc = "; ".join(LICH_THUOC[gio])
        viet.writerow([ngay, gio, thuoc, trang_thai, nguoi_xac_nhan, gio_xac_nhan])


def doc_gio_da_ghi(ngay):
    """Trả về danh sách giờ thuốc của ngày này đã có trong nhật ký.
    Dùng khi khởi động lại, để không nhắc lại lượt đã ghi sổ."""
    cac_gio = []
    if not os.path.exists(FILE_NHAT_KY):
        return cac_gio
    with open(FILE_NHAT_KY, encoding="utf-8-sig", newline="") as f:
        for hang in csv.DictReader(f):
            if hang["ngay"] == ngay:
                cac_gio.append(hang["gio_hen"])
    return cac_gio


def ghi_chi_so(ngay, gio, chi_so, nguoi_do):
    """Thêm một dòng vào cuối file chi_so.csv."""
    file_moi = not os.path.exists(FILE_CHI_SO)
    with open(FILE_CHI_SO, "a", encoding="utf-8-sig", newline="") as f:
        viet = csv.writer(f)
        if file_moi:
            viet.writerow(["ngay", "gio", "loai", "gia_tri", "nguoi_do"])
        viet.writerow([ngay, gio, chi_so["loai"], chi_so["hien_thi"], nguoi_do])


# ---------- Ba việc của mỗi vòng ----------

def nhac_khi_den_gio():
    """Việc 1: gửi tin nhắc cho các giờ thuốc vừa đến mà chưa nhắc."""
    bay_gio = datetime.now()
    phut_hien_tai = bay_gio.hour * 60 + bay_gio.minute
    for gio in LICH_THUOC:
        if gio in da_nhac:
            continue
        if den_gio_nhac(gio, phut_hien_tai, PHUT_CHOT_SO):
            if gui_tin(tao_tin_nhac(gio, LICH_THUOC[gio])):  # gửi lỗi thì vòng sau thử lại
                da_nhac.append(gio)
                dang_cho[gio] = {"ngay": hom_nay, "luc_nhac": time.time(), "da_nhac_lai": False}


def xu_ly_tin(tin):
    """Việc 2: xử lý một tin nhắn trong nhóm."""
    if la_tin_xong(tin["chu"]):
        xu_ly_xong(tin)
    elif la_tin_chi_so(tin["chu"]):
        xu_ly_chi_so(tin)
    # tin nhắn khác thì bỏ qua


def xu_ly_xong(tin):
    """Xác nhận lượt đang chờ lâu nhất."""
    gio = chon_luot_cho_lau_nhat(dang_cho)
    if gio is None:
        gui_tin("Hiện không có lượt thuốc nào đang chờ xác nhận.")
        return
    gio_xac_nhan = datetime.fromtimestamp(tin["luc"]).strftime("%H:%M")
    ghi_nhat_ky(dang_cho[gio]["ngay"], gio, "da_xac_nhan", tin["ten"], gio_xac_nhan)
    gui_tin(f"Đã ghi: {tin['ten']} đã làm xong lượt {gio} lúc {gio_xac_nhan}. Không cần làm lại.")
    del dang_cho[gio]


def xu_ly_chi_so(tin):
    """Ghi chỉ số sức khỏe và cảnh báo nếu vượt ngưỡng."""
    chi_so = doc_chi_so(tin["chu"])
    if chi_so is None:
        gui_tin("Không đọc được chỉ số. Gõ theo mẫu: ha 135/80, dh 6.5 hoặc spo2 92")
        return
    luc_do = datetime.fromtimestamp(tin["luc"])
    ghi_chi_so(luc_do.strftime("%Y-%m-%d"), luc_do.strftime("%H:%M"), chi_so, tin["ten"])

    tra_loi = f"Đã ghi {TEN_HIEN_THI[chi_so['loai']]} {chi_so['hien_thi']} ({tin['ten']}, {luc_do.strftime('%H:%M')})."
    canh_bao = kiem_tra_nguong(chi_so["cac_so"], NGUONG)
    if len(canh_bao) > 0:
        tra_loi = tra_loi + "\nCẢNH BÁO: " + "; ".join(canh_bao) + "."
        tra_loi = tra_loi + "\nLàm theo hướng dẫn của bác sĩ cho trường hợp này."
    gui_tin(tra_loi)


def kiem_tra_qua_han():
    """Việc 3: nhắc lại một lần sau PHUT_NHAC_LAI phút,
    ghi "chưa ai xác nhận" và báo vào nhóm sau PHUT_CHOT_SO phút."""
    for gio in list(dang_cho):  # dùng list() vì có thể xóa phần tử trong lúc lặp
        luot = dang_cho[gio]
        so_phut_da_cho = (time.time() - luot["luc_nhac"]) / 60
        if so_phut_da_cho >= PHUT_CHOT_SO:
            ghi_nhat_ky(luot["ngay"], gio, "chua_ai_xac_nhan")
            del dang_cho[gio]
            # Báo cho cả nhà biết lượt này chưa ai xác nhận
            gui_tin(f"Lượt {gio} đã quá {PHUT_CHOT_SO} phút mà chưa ai xác nhận, đã ghi sổ là CHƯA AI XÁC NHẬN.\n"
                    f"Ai đang chăm ông kiểm tra ngay giúp xem ông đã được uống thuốc/tiêm chưa, "
                    f"rồi nhắn vào nhóm cho cả nhà biết.")
        elif so_phut_da_cho >= PHUT_NHAC_LAI and not luot["da_nhac_lai"]:
            if gui_tin(f"Chưa ai báo đã làm lượt {gio}. Ai ở gần kiểm tra giúp rồi trả lời: xong"):
                luot["da_nhac_lai"] = True


# ---------- Chương trình chính ----------

def main():
    global hom_nay, da_nhac
    sys.stdout.reconfigure(encoding="utf-8")  # để màn hình Windows in được tiếng Việt

    # Kiểm tra lịch thuốc trước khi chạy
    for gio in LICH_THUOC:
        if not gio_hop_le(gio):
            print("Giờ sai trong LICH_THUOC:", gio, "- phải viết dạng HH:MM, ví dụ 08:00")
            return

    # Nhắc nếu chưa điền ngưỡng cảnh báo
    for ten in NGUONG:
        if NGUONG[ten][0] is None and NGUONG[ten][1] is None:
            print("Lưu ý: chưa điền ngưỡng cho", TEN_HIEN_THI[ten], "- sẽ không cảnh báo chỉ số này.")

    da_nhac = doc_gio_da_ghi(hom_nay)
    print("Đang chạy. Nhấn Ctrl+C để dừng.")

    while True:
        ngay = datetime.now().strftime("%Y-%m-%d")
        if ngay != hom_nay:  # qua nửa đêm: sang ngày mới, chưa nhắc lượt nào
            hom_nay = ngay
            da_nhac = []
        try:
            nhac_khi_den_gio()
            for tin in doc_tin_moi():
                if tin["luc"] >= luc_khoi_dong:
                    xu_ly_tin(tin)
            kiem_tra_qua_han()
        except Exception as loi:
            print("Có lỗi trong vòng này:", type(loi).__name__)
        time.sleep(GIAY_KIEM_TRA)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("Đã dừng.")
