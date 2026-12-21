# Hướng dẫn nạp

## 1. Cài đặt (1 lần)
1. Arduino IDE 2.x + gói board **esp32** (Espressif) trong Boards Manager.
2. Library Manager: **U8g2**, **AnimatedGIF**, **DFRobotDFPlayerMini**.
3. Plugin **arduino-littlefs-upload** (để nạp thư mục `data`).
4. Đặt thư mục dự án ở **đường dẫn không dấu tiếng Việt** (công cụ nạp LittleFS báo lỗi với đường dẫn có dấu).

## 2. Tools
- Board: **ESP32C3 Dev Module** · USB CDC On Boot: **Enabled**
- Partition Scheme: **No OTA (2MB APP/2MB SPIFFS)** (không chọn mục FATFS)
- Erase All Flash: **Disabled** (để giữ GIF và cài đặt)

## 3. Nạp
1. Mở `firmware/MochiZero_FW/MochiZero_FW.ino`.
2. Đóng Serial Monitor → Ctrl+Shift+P → **Upload LittleFS** (nạp 95 GIF trong `data/`). Chỉ cần làm lần đầu hoặc khi đổi GIF.
3. Bấm **Upload** (nạp code).
4. Thẻ microSD (FAT32): chép nguyên thư mục `am_thanh/the_nho/01` vào gốc thẻ → cắm vào DFPlayer.
5. Serial Monitor 115200, chế độ "New Line": thấy `[BOOT] ...`, Mochi chạy intro có hình + tiếng.

Màn báo **"CHUA NAP GIF!"** = chưa làm bước 2.

## 4. Lệnh Serial
`1..95` / tên GIF · `all` · `info` · `zero` · `vol N` · `mood N` · `led N` · `mute` · `menu` · `reset` · `tutinh` · `limdim` · `wake` · `hop` · `gian` · `am N` · `amall` · `log` — mô tả ở đầu file `MochiZero_FW.ino`.

## 5. Bản chạy pin
Đặt `#define CO_CUM_NGUON 1` khi có cụm nguồn pin (đo pin ở GPIO0, báo sạc ở GPIO5). Bản này chưa được kiểm chứng đầy đủ trên phần cứng.
