# Công cụ tạo âm thanh MOCHI ZERO

Toàn bộ 102 file âm thanh trong `am_thanh/the_nho/01/` được tạo bằng các file trong thư mục này: giọng robot, hiệu ứng và lớp cảm xúc **tổng hợp bằng mã**; riêng **5 câu tiếng Nhật** dùng giọng Gemini TTS (giọng Leda, Google AI Studio) đã xử lý thêm — thư mục `giong_gemini/`.

## Cách tạo lại

Cần: Python 3, ffmpeg (có rubberband), và:
```
pip install numpy scipy pillow pyfxr
```

```
python build.py          # 001–095.mp3 (theo từng GIF)
python tao_tieng_phu.py  # 096–102.mp3 (tiếng phụ, menu)
```
Kết quả ra `../../am_thanh/the_nho/01/`. Chạy lại cho ra đúng y hệt.

Giọng đã có sẵn trong `giong_robot/` và `giong_gemini/`. Muốn tạo lại giọng robot (vd sau khi sửa công thức): `python giong_robot_mochi.py`. Muốn xử lý lại 5 câu Gemini từ file nguồn `giong_gemini/nguon/`: `python toi_uu_gemini.py`.

## Các phần

| File | Việc |
|---|---|
| `giong_robot_mochi.py` | 25 tiếng giọng robot theo cảm xúc (chào, cười, khóc, giận, sợ, ngáp, ngáy, hắt xì… và 5 câu tiếng Nhật "hát" theo âm tiết), mỗi tiếng 4 biến thể |
| `toi_uu_gemini.py` | Xử lý 5 câu tiếng Nhật Gemini: rút khoảng lặng, cân âm sắc loa nhỏ, +1,5 cung (giữ âm sắc), chút "máy", 4 biến thể → `giong_gemini/` |
| `cam_xuc.py` | Lớp cảm xúc: chữ ký 8-bit theo cảm xúc, tiếng nhấn khớp chuyển động GIF, hiệu ứng pyfxr, tiếng khởi động / tắt máy |
| `recipes.py`, `petsynth.py` | Hiệu ứng cho từng GIF (ting, chuông, bíp, xe, mưa…) |
| `ai_map.py` | Tiếng giọng nào đặt vào GIF nào, ở giây thứ mấy |
| `build.py`, `tao_tieng_phu.py` | Ghép tất cả theo đúng thời lượng GIF, chống chồng tiếng, chỉnh cho loa nhỏ 8Ω |
| `hoan_thien.py` | Nén nhẹ + đẩy độ to cho loa nhỏ (mặc định -11.5 LUFS, chỉnh bằng `MOCHI_LUFS`) |
| `danh_sach_gif.csv` | Số file ↔ tên GIF (khớp `gif_table.h` trong firmware) |

## Tuỳ chọn

- `MOCHI_CAM_XUC=0` — tắt lớp cảm xúc.
- `MOCHI_GEMINI=0` — bỏ giọng Gemini, 5 câu tiếng Nhật dùng giọng robot (bộ 100% tổng hợp bằng mã).
- `MOCHI_AI_DIR=<thư mục>` — dùng bộ giọng khác (tên file `v_<tiếng> (1..4).mp3`, `t_<câu> (1..4).mp3`).
- `MOCHI_OUT=<thư mục>` — xuất ra chỗ khác để thử.
- `MOCHI_LUFS=-10` — to hơn nữa (`-14` nhỏ hơn, `0` tắt bước đẩy độ to).

Giấy phép: mã MIT (xem `LICENSE`), âm thanh tạo ra CC BY-NC 4.0 (xem `LICENSE_TAI_NGUYEN.md`). Thư viện dùng tới: xem `NGUON_GOC.md`.
