# Mochi Zero

Thú ảo để bàn tự làm bằng ESP32-C3: 95 biểu cảm, có giọng nói, có tính cách, chạy hoàn toàn offline.
Bản tự làm, lấy cảm hứng từ Dasai Mochi, không liên kết với Dasai.

Video trên kênh YouTube [VU SLIDE](https://www.youtube.com/@vuslide).

## Sơ đồ đấu nối bản 1A (cắm USB)

![Sơ đồ đấu nối Mochi Zero 1A](MochiZero_1A_so_do_dau_noi.png)

Bấm vào ảnh để xem cỡ lớn hoặc tải về.

## Bảng chân (ESP32-C3 SuperMini)

Nguồn 5V USB-C cắm thẳng vào ESP32. 3.3V và GND lấy từ chân 3.3 / G của ESP32 chia ra các module.

| Module | Chân module | Nối tới | Ghi chú |
| --- | --- | --- | --- |
| OLED 0.96" SSD1306 SPI | VCC / GND | 3.3V / GND | |
| | D0 (SCK) | GPIO4 | Dây ≤ 10 cm |
| | D1 (MOSI) | GPIO6 | Dây ≤ 10 cm |
| | RES | GPIO8 | |
| | DC | GPIO2 | |
| | CS | GPIO7 | |
| DFPlayer Mini | VCC / GND | 3.3V / GND | Tụ 220µF + tụ 104 sát VCC–GND |
| | TX | GPIO3 | ESP32 nhận |
| | RX | GPIO9 | ESP32 gửi |
| | SPK1 / SPK2 | Loa 8Ω 1W | |
| TTP223 | VCC / GND / I/O | 3.3V / GND / GPIO1 | |
| LED 3 mm | Chân dài (+) | GPIO10 qua điện trở 100Ω | Chân ngắn (−) về GND |

Thẻ microSD cắm trong DFPlayer: thư mục `01`, file `001.mp3` … `102.mp3`.

## Linh kiện (giá tham khảo 12/2026)

| Linh kiện | Giá |
| --- | --- |
| ESP32-C3 SuperMini | ~65.000đ |
| OLED 0.96" SSD1306 SPI 7 chân 128x64 | ~54.000đ |
| DFPlayer Mini | ~34.000đ |
| Loa 8Ω 1W | ~13.000đ |
| Thẻ microSD 2GB | ~62.000đ (dùng thẻ cũ được) |
| Cảm biến chạm TTP223 | ~3.000đ |
| LED 3 mm xanh dương + điện trở 100Ω | ~3.000đ + combo điện trở |
| Tụ 220µF + tụ 104 | vài nghìn đồng |
| Breadboard + dây cắm | chưa tính |

## Cài đặt Arduino IDE

| Mục | Chọn |
| --- | --- |
| Board | ESP32C3 Dev Module |
| USB CDC On Boot | Enabled |
| Partition Scheme | No OTA (2MB APP/2MB SPIFFS) |
| Thư viện | U8g2, AnimatedGIF, DFRobotDFPlayerMini |
| Nạp hình | Plugin Upload LittleFS trước, sau đó mới Upload code |

## Ghi chú

Firmware, bộ biểu cảm và file vỏ in 3D chưa công khai. Nếu nhiều bạn muốn tự làm, mình sẽ đưa lên repo này.

Làm việc với mạch điện luôn có rủi ro, hãy kiểm tra kỹ điện áp và chân cắm trước khi cấp nguồn.
## Giấy phép

Sơ đồ và tài liệu: [CC BY-NC 4.0](LICENSE) – ghi nguồn VU SLIDE, không dùng thương mại.
