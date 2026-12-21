# Nguồn gốc & ghi nguồn

## Thư viện mã nguồn mở (không kèm trong repo — tự cài qua Arduino IDE)
| Thư viện | Tác giả | Link | Giấy phép |
|---|---|---|---|
| U8g2 | Oliver Kraus | https://github.com/olikraus/u8g2 | BSD 2-Clause |
| AnimatedGIF | Larry Bank / BitBank Software | https://github.com/bitbank2/AnimatedGIF | Apache-2.0 |
| DFRobotDFPlayerMini | DFRobot | https://github.com/DFRobot/DFRobotDFPlayerMini | GNU LGPL |
| Arduino core cho ESP32 (gồm LittleFS, Preferences) | Espressif Systems | https://github.com/espressif/arduino-esp32 | LGPL-2.1 |

## GIF
- 95 GIF **vẽ bằng mã** (`cong_cu/tao_gif`). Danh sách biểu cảm, tên và nhịp của 74 GIF tham khảo từ một gói GIF Mochi chia sẻ trong cộng đồng (**chưa rõ tác giả**); hình vẽ lại hoàn toàn, không dùng lại khung hình của gói đó. Bộ ZERO (robot) và 12 GIF trạng thái là thiết kế riêng.
- Phong cách biểu cảm lấy cảm hứng từ **Dasai Mochi** (https://dasai.com.au). Dự án **không liên kết với Dasai**.

## Âm thanh
- 102 file tạo bằng công cụ trong `cong_cu/tao_am_thanh`: giọng robot Mochi, hiệu ứng, lớp cảm xúc — **tổng hợp bằng mã**, không dùng mẫu âm thanh của người khác.
- **Riêng 5 câu tiếng Nhật** ("Mochi!", "Konnichiwa!", "Ganbare!", "Oishii!", "Ikuzo!"): giọng **Gemini TTS (giọng "Leda") tạo trên Google AI Studio**, sau đó xử lý thêm (rút khoảng lặng, +1,5 cung, chút "máy"). Theo Điều khoản bổ sung Gemini API, Google không nhận quyền sở hữu nội dung tạo ra. File nguồn: `cong_cu/tao_am_thanh/giong_gemini/nguon/`. Dùng ở các file: 009, 046, 052, 058, 060, 067, 068, 070.
- Thư viện Python dùng để tạo (không kèm trong repo, cài qua pip):

| Thư viện | Dùng cho | Link | Giấy phép |
|---|---|---|---|
| NumPy, SciPy | Tổng hợp, lọc | https://numpy.org · https://scipy.org | BSD-3-Clause |
| pyfxr | Hiệu ứng kiểu sfxr (pop, zap, power-up…) | https://github.com/lordmauve/pyfxr | BSD-3-Clause |
| Pillow | Đọc khung hình GIF để khớp chuyển động | https://python-pillow.org | MIT-CMU |
| ffmpeg (có rubberband) | Chuyển định dạng, co giãn thời gian | https://ffmpeg.org | LGPL / GPL (công cụ) |

## Sơ đồ
- Tự vẽ.
