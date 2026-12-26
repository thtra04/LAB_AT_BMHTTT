# Cách chạy LAB 6 – An toàn mạng và Giám sát hệ thống

Yêu cầu: Python 3.12+ (đã kiểm chứng trên Python 3.14.2), Npcap (đã bật WinPcap API-compatible Mode & Loopback), VS Code.

1. Mở thư mục `Lab06` và tạo môi trường ảo:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

2. Chạy kiểm tra môi trường:

   ```powershell
   .\.venv\Scripts\python.exe .\kiem_tra_moi_truong.py
   ```

3. Chạy lần lượt từng bài (dùng 2 Terminal song song cho Bài 01, 03, 04, 05 và Phần 2.A):
   - Bài 01: `.\webserver\webserver_b1.py`, `.\webserver\webserver.py`, `.\webserver\webserver-html.py`
   - Bài 02: `.\netscanner\network_scanner.py`
   - Bài 03: `.\netcapture\network_capture.py`
   - Bài 04: `.\portscanner\port_scanner.py`
   - Bài 05: `.\icmp\icmp_listen.py` và `.\icmp\icmp_change.py`
   - Bài 06: `.\monitor\monitor_b1.py`, `.\monitor\monitor.py`, `.\monitor\monitor-bot-offline.py` (nhánh ngoại tuyến)
   - Mở rộng: `.\mo_rong\port_gui.py` và `.\monitor\monitor-bot-disk.py`
