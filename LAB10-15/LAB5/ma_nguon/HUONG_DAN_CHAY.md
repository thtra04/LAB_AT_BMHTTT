# Cách chạy LAB5_HamBam

Yêu cầu: JDK 17+, Microsoft SQL Server (TCP port 14333, Mixed Mode).

1. Trong SSMS (Windows Authentication), chạy lần lượt `03_SQL_SERVER/01_TAO_CSDL.sql` và `03_SQL_SERVER/02_TAO_TAI_KHOAN.sql`. Dùng `03_SQL_SERVER/03_KIEM_TRA.sql` để kiểm tra dữ liệu trên 3 bảng.
2. Trong thư mục `LAB5_HamBam`, biên dịch (PowerShell):

   ```powershell
   New-Item -ItemType Directory -Force -Path target\classes | Out-Null
   javac -encoding UTF-8 --release 17 -cp "lib\*" -d target\classes (Get-ChildItem src\main\java\week_05\*.java).FullName
   ```

3. Chạy `run.bat` để mở `frm_Menu`.
