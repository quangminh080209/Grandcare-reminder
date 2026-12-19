# CÁC HÀM TIỆN ÍCH
# Những hàm ở đây không dùng mạng, không đọc ghi file, nên mình kiểm thử
# chúng dễ dàng trong kiem_thu.py.


def gio_hop_le(gio):
    """Kiểm tra giờ có đúng dạng HH:MM không, ví dụ "08:00"."""
    if len(gio) != 5:
        return False
    if gio[2] != ":":
        return False
    hh = gio[0:2]
    mm = gio[3:5]
    if not hh.isdigit() or not mm.isdigit():
        return False
    if int(hh) > 23 or int(mm) > 59:
        return False
    return True


def ra_phut(gio):
    """Đổi giờ "HH:MM" ra số phút tính từ 0 giờ. Ví dụ "08:30" -> 510."""
    return int(gio[0:2]) * 60 + int(gio[3:5])


def den_gio_nhac(gio_hen, phut_hien_tai, phut_chot_so):
    """Trả về True nếu đã đến giờ hẹn nhưng chưa quá phut_chot_so phút.
    phut_hien_tai là số phút tính từ 0 giờ của lúc này."""
    so_phut_tre = phut_hien_tai - ra_phut(gio_hen)
    return so_phut_tre >= 0 and so_phut_tre < phut_chot_so


def tao_tin_nhac(gio, danh_sach_thuoc):
    """Tạo nội dung tin nhắc, liệt kê tất cả việc cần làm vào giờ này."""
    tin = f"Đến giờ chăm ông ({gio}):\n"
    for viec in danh_sach_thuoc:
        tin = tin + f"- {viec}\n"
    tin = tin + "Làm xong tất cả thì trả lời: xong"
    return tin


def la_tin_xong(chu):
    """Trả về True nếu tin nhắn là "xong" (không phân biệt hoa thường, bỏ dấu cách thừa)."""
    return chu.strip().lower() == "xong"


def chon_luot_cho_lau_nhat(dang_cho):
    """dang_cho là từ điển: giờ thuốc -> thông tin lượt (có "luc_nhac").
    Trả về giờ thuốc của lượt được nhắc sớm nhất, hoặc None nếu không có lượt nào."""
    gio_chon = None
    for gio in dang_cho:
        if gio_chon is None:
            gio_chon = gio
        elif dang_cho[gio]["luc_nhac"] < dang_cho[gio_chon]["luc_nhac"]:
            gio_chon = gio
    return gio_chon


def tinh_phan_tram(so, tong):
    """Tính phần trăm, làm tròn đến số nguyên. Nếu tong bằng 0 thì trả về 0."""
    if tong == 0:
        return 0
    return int(so * 100 / tong + 0.5)


# ---------- Chỉ số sức khỏe ----------
# Người nhà gõ vào nhóm, ví dụ: "ha 135/80", "dh 6.5", "spo2 92"

CAC_LOAI_CHI_SO = ["ha", "dh", "spo2"]

TEN_HIEN_THI = {
    "huyet_ap": "huyết áp",
    "duong_huyet": "đường huyết",
    "spo2": "SpO2",
    "tam_thu": "huyết áp tâm thu",
    "tam_truong": "huyết áp tâm trương",
}


def la_tin_chi_so(chu):
    """Trả về True nếu tin nhắn bắt đầu bằng ha, dh hoặc spo2."""
    cac_phan = chu.strip().lower().split()
    return len(cac_phan) > 0 and cac_phan[0] in CAC_LOAI_CHI_SO


def doc_so(chu):
    """Đổi chuỗi thành số thực, chấp nhận cả dấu phẩy (6,5). Sai thì trả về None."""
    try:
        return float(chu.replace(",", "."))
    except ValueError:
        return None


def doc_chi_so(chu):
    """Đọc tin nhắn chỉ số. Trả về từ điển gồm:
         "loai":    "huyet_ap", "duong_huyet" hoặc "spo2"
         "hien_thi": giá trị để in ra, ví dụ "135/80"
         "cac_so":  các con số để so với ngưỡng, ví dụ {"tam_thu": 135, "tam_truong": 80}
    Trả về None nếu tin nhắn sai dạng hoặc con số vô lý."""
    cac_phan = chu.strip().lower().split()
    if len(cac_phan) != 2:
        return None
    ten = cac_phan[0]
    gia_tri = cac_phan[1]

    if ten == "ha":
        if gia_tri.count("/") != 1:
            return None
        tren, duoi = gia_tri.split("/")
        if not tren.isdigit() or not duoi.isdigit():
            return None
        tam_thu = int(tren)
        tam_truong = int(duoi)
        if tam_thu < 50 or tam_thu > 300 or tam_truong < 30 or tam_truong >= tam_thu:
            return None
        return {"loai": "huyet_ap", "hien_thi": f"{tam_thu}/{tam_truong}",
                "cac_so": {"tam_thu": tam_thu, "tam_truong": tam_truong}}

    if ten == "dh":
        so = doc_so(gia_tri)
        if so is None or so < 1 or so > 40:   # máy đo đường huyết tính mmol/L
            return None
        return {"loai": "duong_huyet", "hien_thi": str(so), "cac_so": {"duong_huyet": so}}

    if ten == "spo2":
        so = doc_so(gia_tri.replace("%", ""))
        if so is None or so < 50 or so > 100:
            return None
        return {"loai": "spo2", "hien_thi": f"{int(so)}%", "cac_so": {"spo2": so}}

    return None


def kiem_tra_nguong(cac_so, nguong):
    """So các con số với ngưỡng. Trả về danh sách câu cảnh báo (rỗng nếu không có gì)."""
    canh_bao = []
    for ten in cac_so:
        so = cac_so[ten]
        thap_nhat = nguong[ten][0]
        cao_nhat = nguong[ten][1]
        if thap_nhat is not None and so < thap_nhat:
            canh_bao.append(f"{TEN_HIEN_THI[ten]} {so:g} THẤP hơn ngưỡng {thap_nhat:g}")
        if cao_nhat is not None and so > cao_nhat:
            canh_bao.append(f"{TEN_HIEN_THI[ten]} {so:g} CAO hơn ngưỡng {cao_nhat:g}")
    return canh_bao
