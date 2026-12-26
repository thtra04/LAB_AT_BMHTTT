# Cách chạy LAB2_MaHoaHienDai

Yêu cầu: JDK 17, Microsoft SQL Server (TCP port 14333).

1. Trong SSMS (quyền quản trị), chạy `sql/00_SETUP_SSMS_chay_1_lan.sql`. File `03_Kiem_Tra_Du_Lieu.sql` dùng để xem dữ liệu.
2. Trong thư mục `LAB2_MaHoaHienDai`, biên dịch (PowerShell):

   ```powershell
   javac -encoding UTF-8 -cp "lib/*" -d target/classes (Get-ChildItem src/main/java/week_02/*.java).FullName
   ```

3. Chạy `run.bat` để mở `frm_Menu`.

Phần Python: `pip install cryptography`, rồi `python LAB2_Python/aes_cbc_gui.py`.
