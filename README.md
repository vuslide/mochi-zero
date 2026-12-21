# Mochi Zero

Thú cưng để bàn tự làm (DIY) bằng ESP32-C3: 95 biểu cảm, âm thanh riêng cho từng cảm xúc, tâm trạng, hộp bất ngờ khi chạm, lim dim / tự tỉnh, menu cài đặt bằng cảm ứng. Chạy hoàn toàn offline.

> Dự án DIY, lấy cảm hứng từ Dasai Mochi. **Không liên kết với Dasai.**

Video trên kênh YouTube [VU SLIDE](https://www.youtube.com/@vuslide).

## Phạm vi bản này: v1A

- **Bản 1A**: cắm USB-C, chạy trên breadboard. Đã kiểm chứng trên phần cứng: chạy liên tục 8 giờ 28 phút qua đêm, không lỗi, không khởi động lại.
- **Bản chạy pin (1B) + vỏ in 3D**: sẽ cập nhật cùng video 1B. Firmware có sẵn tùy chọn `CO_CUM_NGUON` cho bản pin nhưng **chưa được kiểm chứng**, không khuyến khích tự làm bản pin trước khi có hướng dẫn.

## Thư mục

| Thư mục | Nội dung |
| --- | --- |
| `firmware/MochiZero_FW/` | Firmware Arduino (`MochiZero_FW.ino`, `gif_table.h`) + `data/` (95 GIF đơn sắc 128×64, nạp bằng LittleFS) |
| `am_thanh/the_nho/01/` | 102 file âm thanh `001.mp3` … `102.mp3`: chép nguyên thư mục `01` vào thẻ microSD của DFPlayer |
| `so_do/` | Sơ đồ đấu nối bản 1A |
| `cong_cu/tao_gif/` | Công cụ Python vẽ lại / tạo thêm GIF (tùy chọn) |
| `cong_cu/tao_am_thanh/` | Công cụ Python tạo lại / chỉnh âm thanh (tùy chọn), xem `HUONG_DAN.md` trong thư mục |
| `HUONG_DAN_NAP.md` | Hướng dẫn nạp firmware, GIF, âm thanh |
| `NGUON_GOC.md` | Ghi nguồn và giấy phép |

## Sơ đồ đấu nối bản 1A (cắm USB)

![Sơ đồ đấu nối Mochi Zero 1A](so_do/MochiZero_1A_so_do_dau_noi.png)

## Bảng chân (ESP32-C3 SuperMini)

Nguồn 5V USB-C cắm thẳng vào ESP32 (củ sạc / cáp ≥ 1A). 3.3V và GND lấy từ chân 3.3 / G của ESP32 chia ra các module.

| Module | Chân module | Nối tới | Ghi chú |
| --- | --- | --- | --- |
| OLED 0.96" SSD1306 SPI | VCC / GND | 3.3V / GND | |
| | D0 (SCK) | GPIO4 | Dây ≤ 10 cm |
| | D1 (MOSI) | GPIO6 | Dây ≤ 10 cm |
| | RES | GPIO8 | |
| | DC | GPIO2 | |
| | CS | GPIO7 | |
| DFPlayer Mini | VCC / GND | 3.3V / GND | **Bắt buộc** tụ 220µF + tụ 104 sát VCC–GND |
| | TX | GPIO3 | ESP32 nhận |
| | RX | GPIO9 | ESP32 gửi |
| | SPK1 / SPK2 | Loa 8Ω 1W | |
| TTP223 | VCC / GND / I/O | 3.3V / GND / GPIO1 | |
| LED 3 mm | Chân dài (+) | GPIO10 qua điện trở 100Ω | Chân ngắn (−) về GND |

## Linh kiện (giá tham khảo 12/2026)

| Linh kiện | Giá |
| --- | --- |
| ESP32-C3 SuperMini | ~65.000đ |
| OLED 0.96" SSD1306 SPI 7 chân 128x64 | ~54.000đ |
| DFPlayer Mini | ~34.000đ |
| Loa 8Ω 1W | ~13.000đ |
| Thẻ microSD 2GB (FAT32) | ~62.000đ (dùng thẻ cũ được) |
| Cảm biến chạm TTP223 | ~3.000đ |
| LED 3 mm xanh dương, điện trở 100Ω, tụ 220µF + tụ 104 | ~26.000đ (mua theo gói) |
| Breadboard + dây cắm | chưa tính |

## Cài đặt nhanh

| Mục | Chọn |
| --- | --- |
| Board | ESP32C3 Dev Module |
| USB CDC On Boot | Enabled |
| Partition Scheme | No OTA (2MB APP/2MB SPIFFS) |
| Thư viện (Library Manager) | U8g2, AnimatedGIF, DFRobotDFPlayerMini |
| Nạp hình | Plugin [arduino-littlefs-upload](https://github.com/earlephilhower/arduino-littlefs-upload) của earlephilhower: **không có trong Library Manager**, tải file `.vsix` ở trang Releases, chép vào thư mục `plugins` của Arduino IDE 2. Upload LittleFS trước, sau đó mới Upload code |

Chi tiết từng bước: [HUONG_DAN_NAP.md](HUONG_DAN_NAP.md).

## Lỗi hay gặp

| Hiện tượng | Cách xử lý |
| --- | --- |
| Có tiếng mà màn đen | Kiểm tra dây TX của DFPlayer có cắm nhầm hàng với DC của OLED không (TX → GPIO3, DC → GPIO2) |
| Nạp hình lỗi | Thư mục dự án không để đường dẫn có dấu tiếng Việt; Partition chọn đúng No OTA (2MB APP/2MB SPIFFS) |
| Màn báo "CHUA NAP GIF!" | Upload LittleFS trước rồi mới Upload code |
| Loa rè, chập chờn | Thiếu tụ 220µF + 104 sát DFPlayer, hoặc nguồn USB yếu (< 1A) |

Làm việc với mạch điện luôn có rủi ro, hãy kiểm tra kỹ điện áp và chân cắm trước khi cấp nguồn.

## Giấy phép

- **Mã nguồn** (firmware, công cụ): **MIT**, xem [LICENSE](LICENSE).
- **GIF, âm thanh, sơ đồ**: **CC BY-NC 4.0** (ghi nguồn VU SLIDE, không dùng thương mại), xem [LICENSE_TAI_NGUYEN.md](LICENSE_TAI_NGUYEN.md).
- Thư viện bên thứ ba **không kèm trong repo** (cài qua Arduino Library Manager / pip), mỗi thư viện theo giấy phép riêng, xem [NGUON_GOC.md](NGUON_GOC.md).
