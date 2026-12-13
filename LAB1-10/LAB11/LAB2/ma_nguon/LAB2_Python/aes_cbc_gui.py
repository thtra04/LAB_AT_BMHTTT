"""LAB 2 - Bai nang cao 02: AES-256-CBC bang Python (Tkinter).

Cai thu vien (mot lan):   py -m pip install cryptography
Chay giao dien:           py aes_cbc_gui.py
Tu kiem thu:              py aes_cbc_gui.py --self-test
"""
import base64
import secrets
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from cryptography.hazmat.primitives import padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes


# ------------------------- PHAN XU LY (khong phu thuoc giao dien) -------------------------
def new_key() -> str:
    """Khoa AES-256 ngau nhien: 32 byte, tra ve Base64."""
    return base64.b64encode(secrets.token_bytes(32)).decode("ascii")


def new_iv() -> str:
    """IV cho CBC: 16 byte ngau nhien, tra ve Base64. Moi lan ma hoa nen dung IV moi."""
    return base64.b64encode(secrets.token_bytes(16)).decode("ascii")


def _key_iv(key_b64: str, iv_b64: str):
    try:
        key = base64.b64decode(key_b64.strip(), validate=True)
        iv = base64.b64decode(iv_b64.strip(), validate=True)
    except Exception:
        raise ValueError("Key/IV phai la chuoi Base64 hop le.")
    if len(key) != 32 or len(iv) != 16:
        raise ValueError("Key phai 32 byte va IV phai 16 byte. Bam Generate Key / Generate IV.")
    return key, iv


def encrypt_text(plaintext: str, key_b64: str, iv_b64: str) -> str:
    key, iv = _key_iv(key_b64, iv_b64)
    padder = padding.PKCS7(128).padder()                      # dem PKCS7 cho du boi so 16 byte
    data = padder.update(plaintext.encode("utf-8")) + padder.finalize()
    enc = Cipher(algorithms.AES(key), modes.CBC(iv)).encryptor()
    return base64.b64encode(enc.update(data) + enc.finalize()).decode("ascii")


def decrypt_text(ciphertext_b64: str, key_b64: str, iv_b64: str) -> str:
    key, iv = _key_iv(key_b64, iv_b64)
    try:
        data = base64.b64decode(ciphertext_b64.strip(), validate=True)
    except Exception:
        raise ValueError("Ciphertext phai la Base64.")
    if len(data) == 0 or len(data) % 16 != 0:
        raise ValueError("Do dai ban ma CBC phai la boi so cua 16 byte.")
    dec = Cipher(algorithms.AES(key), modes.CBC(iv)).decryptor()
    padded = dec.update(data) + dec.finalize()
    try:
        unpadder = padding.PKCS7(128).unpadder()
        plain = unpadder.update(padded) + unpadder.finalize()
        return plain.decode("utf-8")
    except Exception:
        raise ValueError("Giai ma that bai: sai Key/IV hoac ban ma bi sua.")


# ------------------------------------- GIAO DIEN -------------------------------------
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("AES-CBC Python - LAB 2")
        self.resizable(False, False)
        f = ttk.Frame(self, padding=14)
        f.grid()
        ttk.Label(f, text="BAI NANG CAO 02 - AES-256-CBC (PYTHON)", font=("Segoe UI", 14,
            "bold")).grid(row=0, column=0, columnspan=3, sticky="w", pady=(0, 8))
        ttk.Label(f, text="Plaintext:").grid(row=1, column=0, sticky="nw")
        self.txt_plain = tk.Text(f, width=64, height=5, wrap="word")
        self.txt_plain.grid(row=1, column=1, columnspan=2, pady=3)
        ttk.Label(f, text="Key (Base64):").grid(row=2, column=0, sticky="w")
        self.key = tk.StringVar()
        ttk.Entry(f, textvariable=self.key, width=60).grid(row=2, column=1, sticky="w", pady=3)
        ttk.Button(f, text="Generate Key", command=lambda: self.key.set(new_key())).grid(row=2,
            column=2, sticky="ew")
        ttk.Label(f, text="IV (Base64):").grid(row=3, column=0, sticky="w")
        self.iv = tk.StringVar()
        ttk.Entry(f, textvariable=self.iv, width=60).grid(row=3, column=1, sticky="w", pady=3)
        ttk.Button(f, text="Generate IV", command=lambda: self.iv.set(new_iv())).grid(row=3,
            column=2, sticky="ew")
        ttk.Label(f, text="Ciphertext:").grid(row=4, column=0, sticky="nw")
        self.txt_cipher = tk.Text(f, width=64, height=5, wrap="char")
        self.txt_cipher.grid(row=4, column=1, columnspan=2, pady=3)
        b = ttk.Frame(f)
        b.grid(row=5, column=1, columnspan=2, sticky="w", pady=6)
        for text, cmd in [("Encrypt", self.encrypt), ("Decrypt", self.decrypt), ("Save File",
                self.save), ("Open File", self.open)]:
            ttk.Button(b, text=text, command=cmd).pack(side="left", padx=(0, 8))
        self.status = tk.StringVar(value="Bam Generate Key va Generate IV truoc.")
        ttk.Label(f, textvariable=self.status).grid(row=6, column=1, columnspan=2, sticky="w")

    def _get(self, widget):
        return widget.get("1.0", "end-1c")

    def _set(self, widget, value):
        widget.delete("1.0", "end")
        widget.insert("1.0", value)

    def encrypt(self):
        try:
            self._set(self.txt_cipher, encrypt_text(self._get(self.txt_plain), self.key.get(),
                self.iv.get()))
            self.status.set("Da ma hoa AES-CBC.")
        except ValueError as ex:
            messagebox.showerror("Loi", str(ex))

    def decrypt(self):
        try:
            self._set(self.txt_plain, decrypt_text(self._get(self.txt_cipher), self.key.get(),
                self.iv.get()))
            self.status.set("Da giai ma AES-CBC.")
        except ValueError as ex:
            messagebox.showerror("Loi", str(ex))

    def save(self):
        """Luu IV + ban ma (KHONG luu Key)."""
        path = filedialog.asksaveasfilename(defaultextension=".txt",
            initialfile="aes_cbc_ciphertext.txt")
        if path:
            with open(path, "w", encoding="utf-8") as fh:
                fh.write("IV=" + self.iv.get().strip() + "\n" + self._get(self.txt_cipher).strip() + "\n")
            self.status.set("Da luu: " + path)

    def open(self):
        path = filedialog.askopenfilename(filetypes=[("Text file", "*.txt")])
        if path:
            with open(path, encoding="utf-8") as fh:
                lines = fh.read().strip().split("\n", 1)
            if len(lines) < 2 or not lines[0].startswith("IV="):
                messagebox.showerror("Loi", "Tep khong dung dinh dang (dong 1: IV=..., dong 2: ban ma).")
                return
            self.iv.set(lines[0][3:].strip())
            self._set(self.txt_cipher, lines[1].strip())
            self.status.set("Da mo tep. Nhap dung Key roi bam Decrypt.")


def self_test():
    key, iv = new_key(), new_iv()
    long_text = "Van ban dai tieng Viet co dau. " * 200
    for text in ["Xin chao AES-CBC", "", "1234567890123456", long_text]:
        assert decrypt_text(encrypt_text(text, key, iv), key, iv) == text
    c = encrypt_text("abc", key, iv)
    assert len(base64.b64decode(c)) == 16                       # 3 byte + dem = 16 byte
    try:
        decrypt_text(c, new_key(), iv)
        raise AssertionError("sai khoa phai loi")
    except ValueError:
        pass
    print("SELF-TEST OK: 4 thong diep ma hoa/giai ma dung, sai khoa bi phat hien.")


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        self_test()
    else:
        App().mainloop()
