# Cách chạy LAB1_MaHoaCoDien

Yêu cầu: JDK 17, Microsoft SQL Server (TCP port 14333).

1. Trong SSMS (quyền quản trị), chạy `03_SQL_SERVER/01_Tao_CSDL.sql`, rồi `02_Tao_Login_MAU.sql`. File `03_Kiem_Tra_Du_Lieu.sql` dùng để xem dữ liệu.
2. Trong thư mục `LAB1_MaHoaCoDien`, biên dịch (PowerShell):

   ```powershell
   javac -encoding UTF-8 -cp "lib/*" -d target/classes (Get-ChildItem src/main/java/week_01/*.java).FullName
   ```

3. Chạy `run.bat` để mở `frm_Menu`.
