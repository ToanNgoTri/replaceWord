import tkinter as tk
from tkinter import messagebox
from docxtpl import DocxTemplate
import psycopg2
import os
import sys

# ================== TẠO HỒ SƠ ==================
def create_docs():
    CCCD = entry_cccd.get().strip()
    if not CCCD:
        messagebox.showwarning("Thiếu thông tin", "Vui lòng nhập số CCCD!")
        return

    try:
        conn = psycopg2.connect(
            host="db.cppilyhbusukcmrwpvfc.supabase.co",
            database="postgres",
            user="postgres",
            password="Reymysterio109"
        )
        cur = conn.cursor()

        cur.execute('SELECT * FROM public.population WHERE "CCCD"=%s;', (CCCD,))
        row = cur.fetchone()

        if not row:
            messagebox.showerror("Lỗi", f"Không tìm thấy CCCD {CCCD}")
            return

        # ===== DỮ LIỆU DATABASE =====
        HOTEN = row[1]
        DIACHI = (
            row[6].lower()
            .replace('hàng gòn', 'Hàng Gòn')
            .replace('tân phong', 'Tân Phong')
            .replace('nông doanh', 'Nông Doanh')
            .replace('xuân tân', 'Xuân Tân')
            .replace('cẩm tân', 'Cẩm Tân')
            .replace('kp', 'KP')
            + ', phường Hàng Gòn, thành phố Đồng Nai'
        )

        # ===== NOIOHIENNAY LOGIC =====
        if noio_same.get():
            NOIOHIENNAY = DIACHI
        else:
            NOIOHIENNAY = entry_noio.get().strip()

        os.makedirs("output", exist_ok=True)

        data_dict = {
            "HOTEN": HOTEN,
            "TENKHAC": entry_tenkhac.get().strip(),

            "NGAYSINH": row[2].split('/')[0],
            "THANGSINH": row[2].split('/')[1],
            "NAMSINH": row[2].split('/')[2],
            "GIOITINH": "Nam" if row[3] else "Nữ",
            "CCCD": row[4],
            "DIACHI": DIACHI,
            "NOIOHIENNAY": NOIOHIENNAY,

            "TENCHA": row[7],
            "TENME": row[8],
            "DANTOC": row[9].capitalize(),
            "TONGIAO": row[10].capitalize(),

            "NOISINH": entry_noisinh.get(),
            "TRINHDO": entry_tdhv.get(),
            "SDT": entry_sdt.get(),
            "NGHENGHIEP": entry_nghenghiep.get(),
            "QUEQUAN": entry_quequan.get(),
            "NGAYCAP": entry_ngaycap.get(),
            "THANGCAP": entry_thangcap.get(),
            "NAMCAP": entry_namcap.get(),
            "NOICAP": entry_noicap.get(),
        }


        messagebox.showinfo("Thành công", "Đã tạo hồ sơ!")

        if getattr(sys, 'frozen', False):
    # Khi chạy file .exe
            base_dir = os.path.dirname(sys.executable)
        else:
            # Khi chạy file .py
            base_dir = os.path.dirname(os.path.abspath(__file__))

        output_dir = os.path.join(base_dir, "output")
        os.makedirs(output_dir, exist_ok=True)
        os.makedirs(output_dir, exist_ok=True)

        templates = [
            ("LLCN PY.doc", "LY LICH CA NHAN.doc"),
            ("BBGLK PY.doc", "BIEN BAN GHI LOI KHAI.doc"),
            ("BBTN PY.doc", "BIEN BAN TIEP NHAN.doc"),
            ("LLCN MT PY.doc", "LY LICH CA NHAN MAU 3.doc"),
            ("PXNMT PY.doc", "PHIEU XET NGHIEM MA TUY.doc")
        ]

        for tpl, out_name in templates:
            tpl_path = os.path.join(base_dir, tpl)
            out_path = os.path.join(output_dir, out_name)

            doc = DocxTemplate(tpl_path)
            doc.render(data_dict)
            doc.save(out_path)


        # Mở file chính
        os.startfile(os.path.join(output_dir, "LY LICH CA NHAN.doc"))
        os.startfile(os.path.join(output_dir, "BIEN BAN GHI LOI KHAI.doc"))

        cur.close()
        conn.close()

    except Exception as e:
        messagebox.showerror("Lỗi", f"Đã xảy ra lỗi: {str(e)}")
        return


# ================== GUI ==================
root = tk.Tk()
root.title("Tạo Hồ Sơ Công Dân")
root.geometry("360x780")
root.resizable(False, False)

def label(text):
    tk.Label(root, text=text, font=("Arial", 11)).pack()

def entry():
    e = tk.Entry(root, width=30, font=("Arial", 11))
    e.pack(pady=3)
    return e

label("Số CCCD")
entry_cccd = entry()

label("Tên khác")
entry_tenkhac = entry()

label("Nơi sinh")
entry_noisinh = entry()

label("Trình độ học vấn")
entry_tdhv = entry()

label("Số điện thoại")
entry_sdt = entry()

label("Nghề nghiệp")
entry_nghenghiep = entry()

label("Quê quán")
entry_quequan = entry()

label("Nơi ở hiện nay")
entry_noio = entry()

noio_same = tk.BooleanVar()
def toggle_noio():
    if noio_same.get():
        entry_noio.delete(0, tk.END)
        entry_noio.config(state="disabled")
    else:
        entry_noio.config(state="normal")

tk.Checkbutton(
    root,
    text="Nơi ở hiện nay là Nơi thường trú",
    variable=noio_same,
    command=toggle_noio
).pack()

label("Ngày cấp")
entry_ngaycap = entry()

label("Tháng cấp")
entry_thangcap = entry()

label("Năm cấp")
entry_namcap = entry()

label("Nơi cấp")
entry_noicap = entry()

tk.Button(
    root,
    text="🚀 Tạo hồ sơ",
    bg="#007AFF",
    fg="white",
    font=("Arial", 11),
    width=15,
    command=create_docs
).pack(pady=15)

root.bind("<Return>", lambda e: create_docs())
root.mainloop()
