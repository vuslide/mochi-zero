/*
  ======================================================================
   MOCHI ZERO — FIRMWARE (bản 1: OLED 128x64, ESP32-C3)
  ======================================================================
  Dùng thư mục "data" (95 GIF, nạp bằng LittleFS) và gif_table.h.
  Mochi là đồ chơi / đồ trang trí: KHÔNG có chế độ ngủ. Bật công tắc / cắm điện là chạy, tắt là tắt.
  Các biểu cảm ngủ (ngáp, buồn ngủ) vẫn có, chỉ là biểu cảm.

  NẠP:
    - Tools: Board "ESP32C3 Dev Module", USB CDC On Boot "Enabled",
             Partition "No OTA (2MB APP/2MB SPIFFS)", Erase All Flash "Disabled".
    - Lần đầu: Upload LittleFS (nạp 95 GIF) rồi mới Upload code. Lần sau chỉ cần Upload code.

  CHỨC NĂNG:
    1. Tự sống, 2 tầng:
       - Cử động nhỏ mỗi 8–15 giây: liếc trái/phải, nhìn xuống, nheo mắt — KHÔNG tiếng.
       - Biểu cảm lớn mỗi 20–60 giây: GIF có tiếng theo tâm trạng, thỉnh thoảng biểu cảm hiếm.
    2. Chạm: 1 lần = "HỘP BẤT NGỜ": mỗi lần ra 1 GIF khác nhau (xáo bài 54 GIF vui/hay/hiếm, hết mới xáo lại;
       ZERO: 16 GIF robot) | 2 lần = giật mình | giữ lâu = giu_lau | gõ dồn dập (8 lần trong 5 giây) -> giận.
    3. Tâm trạng: chỉ số vui 0–100, tăng khi được chơi, giảm dần khi bị bỏ mặc (đang thức);
       lúc lim dim (đang nghỉ) thì hồi dần về 50 — Mochi buồn khi bị bỏ rơi nhưng không buồn mãi.
    4. Không ai chơi: 5 phút -> buồn chán; 20 phút -> ngáp (có tiếng) rồi "lim dim" (mặt buồn ngủ, màn dịu bớt
       cho đỡ hại OLED; các lần ngáp sau trong lúc lim dim KHÔNG có tiếng).
    4b. TỰ TỈNH: lim dim 20–40 phút thì tự dậy CÓ TIẾNG (buoi_sang / ZERO: gd_khoi_dong), TỰ CHƠI 8–10 phút
       (biểu cảm lớn có tiếng, cử động nhỏ, thỉnh thoảng tự mở hộp bất ngờ) rồi lim dim lại.
       4 lần liền không ai chơi thì thôi tự tỉnh tới khi
       được chạm (bảo vệ màn OLED + pin khi đi vắng / quên tắt). Tắt hẳn: lệnh Serial `tutinh`. Chạm là giật mình tỉnh táo lại. Máy vẫn chạy bình thường, không ngủ thật.
    5. Chế độ ZERO: bộ biểu cảm robot.
    6b. MENU CÀI ĐẶT (không cần máy tính): GIỮ TAY ~4 GIÂY trên cảm biến -> vào menu.
          Chạm 1 lần = sang mục kế  |  Giữ ~1.5 giây = đổi giá trị  |  Chạm 2 lần = lưu & thoát
          (để yên 20 giây cũng tự lưu & thoát). Mục: Âm thanh BẬT/TẮT, Âm lượng, Đèn LED, Chế độ MOCHI/ZERO.
          Cài đặt được LƯU vào chip, rút điện không mất.
    6. Đèn LED đầu ăng-ten (GPIO10): thở chậm khi chờ, nháy theo tiếng, chớp khi được chạm,
       ZERO = đèn hiệu chớp mỗi 2 giây, lúc lim dim thì mờ. Chưa gắn LED vẫn chạy bình thường.
    7. Bản 1B (CO_CUM_NGUON = 1): pin yếu, cắm sạc, sạc đầy; pin cạn -> tắt để bảo vệ pin (cắm sạc là bật lại).

  TIẾNG PHỤ (thẻ nhớ DFPlayer, thư mục 01, file 096–102 — có sẵn trong am_thanh/the_nho/01 của repo):
    giat_minh / buoi_sang / giu_lau có 2–3 bản tiếng, phát ngẫu nhiên; menu có tiếng "tích" và "ting".
    Thiếu file 096–102 thì lần phát đó bị câm, không hỏng gì.

  LỆNH SERIAL (115200, "New Line") — chỉ để thử khi cắm máy tính:
    1..95 / tên GIF   phát ngay          all       phát cả 95
    info              xem trạng thái      zero      bật/tắt chế độ ZERO
    vol N             âm lượng 0–30       mood N    đặt chỉ số vui 0–100
    led N             độ sáng LED 0–255 (0 = tắt đèn)
    mute              bật/tắt tiếng       menu      mở menu cài đặt
    reset             trả cài đặt về mặc định
    tutinh            bật/tắt tự tỉnh     limdim    vào lim dim ngay (để thử / quay phim)
    wake              đang lim dim -> tự tỉnh ngay (để thử)
    hop               như chạm 1 lần (rút 1 lá hộp bất ngờ) — để quay phim
    gian              phản ứng giận thật (như gõ 8 lần trong 5 giây) — để quay phim
    am N              chỉ phát tiếng file N (1–255) trên thẻ, không hình — để kiểm tra thẻ nhớ (vd am 101)
    amall             phát lần lượt tiếng 001–102 (mỗi file cách 4 giây) — kiểm tra đủ 102 file
    (vol / led / zero / mute cũng được lưu như trong menu)
    log               bật/tắt dòng [HB] tự in mỗi 60 giây (mặc định BẬT) — để kiểm tra chạy ổn định lâu dài

  LOG KIỂM TRA ỔN ĐỊNH: lúc khởi động in "[BOOT] ly do reset=..." (POWERON = cắm điện bình thường;
  PANIC / WDT / BROWNOUT = bị treo / sụt áp rồi tự khởi động lại). Mỗi 60 giây in 1 dòng [HB]:
  thời gian chạy, RAM trống, RAM trống thấp nhất, khối RAM lớn nhất, số biểu cảm lớn / nhỏ / lần chạm.
*/
#include <U8g2lib.h>
#include <SPI.h>
#include <LittleFS.h>
#include <AnimatedGIF.h>
#include <DFRobotDFPlayerMini.h>
#include <Preferences.h>
#include "esp_sleep.h"
#include "esp_system.h"
// Bản 1B: pin cạn -> ngủ sâu bảo vệ pin, cắm sạc (GPIO5) hoặc chạm là thức.
// Tên hàm đánh thức bằng GPIO đổi theo phiên bản thư viện ESP32 -> khai báo "yếu" cả tên cũ lẫn mới.
extern "C" esp_err_t mochi_wake_cu(uint64_t mask, int mode) __asm__("esp_deep_sleep_enable_gpio_wakeup") __attribute__((weak));
extern "C" esp_err_t mochi_wake_moi(uint64_t mask, int mode) __asm__("esp_sleep_enable_gpio_wakeup_on_hp_periph_powerdown") __attribute__((weak));
extern "C" esp_err_t mochi_wake_chan(int gpio, int intr) __asm__("gpio_deep_sleep_wakeup_enable") __attribute__((weak));
#define MOCHI_WAKE_HIGH 1     // = ESP_GPIO_WAKEUP_GPIO_HIGH
#include "esp_arduino_version.h"
#include "gif_table.h"

#define FW_PHIEN_BAN  "15/12/2026"   // ngày bản firmware (in lúc khởi động và lệnh info)
// ======================= CÀI ĐẶT (sửa số ở đây) =======================
#define CO_CUM_NGUON      0     // 0 = BẢN 1A cắm USB | 1 = BẢN 1B chạy pin (đã hàn cụm nguồn, chạy T5)
#define AM_THANH_BAT      1     // mặc định lần đầu: 1 = có tiếng, 0 = im lặng (đổi sau trong menu)
#define VOLUME_MAC_DINH   20    // 0–30 (mặc định lần đầu)
#define MENU_GIU_MS       4000  // giữ tay bao lâu thì vào menu cài đặt
#define MENU_TU_THOAT_S   20    // trong menu để yên ... giây -> tự lưu & thoát
#define TU_DONG_MIN_S     20    // biểu cảm LỚN (có tiếng): cách nhau ngẫu nhiên từ ... giây
#define TU_DONG_MAX_S     60    // ... đến ... giây
#define NHO_MIN_S         8     // cử động NHỎ (không tiếng): cách nhau ngẫu nhiên từ ... giây
#define NHO_MAX_S         15    // ... đến ... giây
#define TI_LE_HIEM        15    // % khả năng là biểu cảm hiếm
#define GIAN_SO_CHAM      8     // gõ dồn dập: số lần chạm ...
#define GIAN_TRONG_MS     5000  // ... trong bao nhiêu ms thì nổi giận (chạm từng cái xem GIF thì không giận)
#define TU_TINH_MAC_DINH  1     // tự tỉnh: 1 = bật (tắt bằng lệnh Serial `tutinh`, có lưu)
#define TU_TINH_MIN_PH    20    // lim dim bao lâu thì tự tỉnh: ngẫu nhiên từ ... phút
#define TU_TINH_MAX_PH    40    // ... đến ... phút
#define TU_CHOI_MIN_S     480   // tự tỉnh rồi TỰ CHƠI bao lâu: ngẫu nhiên từ ... giây (8 phút)
#define TU_CHOI_MAX_S     600   // ... đến ... giây (10 phút), rồi lim dim lại
#define TU_CHOI_HOP_PCT   30    // lúc tự chơi: % biểu cảm lớn là "tự mở hộp bất ngờ"
#define TU_TINH_TOI_DA    4     // số lần tự tỉnh liền không ai chơi -> thôi, chờ được chạm
#define DICH_ANH_PHUT     3     // chống lưu ảnh OLED: cứ ... phút dịch hình 1 điểm ảnh (tối đa ±2)
#define VUI_NGHI          50    // lúc lim dim, tâm trạng hồi dần (1 điểm/phút) về mức này
#define CHAN_SAU_S        300   // không ai chơi 5 phút -> buồn chán
#define LIM_DIM_SAU_S     1200  // không ai chơi 20 phút -> lim dim (biểu cảm buồn ngủ, màn dịu)
#define DO_SANG_MAN       255   // độ sáng OLED bình thường 0–255
#define DO_SANG_LIM_DIM   40    // độ sáng OLED lúc lim dim
#define PIN_YEU_PCT       15    // % pin yếu -> nhắc
#define PIN_CAN_V         3.40  // V: pin cạn -> tắt để bảo vệ pin
#define SAC_DAY_V         4.15  // V: đang sạc mà pin >= mức này -> coi là đầy
#define CO_LED            1     // 1 = có LED ở đầu ăng-ten (GPIO10) | 0 = không dùng
#define LED_SANG          140   // độ sáng tối đa LED 0–255 (mặc định lần đầu)

// ======================= CHÂN =======================
#define PIN_BAT    0    // cầu chia đo pin (bản 1B)
#define PIN_TOUCH  1    // TTP223
#define PIN_DF_RX  3    // nối TX của DFPlayer
#define PIN_SAC    5    // cầu chia nhận biết sạc (bản 1B)
#define PIN_DF_TX  9    // nối RX của DFPlayer
#define PIN_LED    10   // LED ăng-ten: GPIO10 — điện trở 100Ω (LED trắng/xanh; đỏ/vàng: 220Ω) — chân dài LED; chân ngắn -> GND

U8G2_SSD1306_128X64_NONAME_F_4W_HW_SPI u8g2(U8G2_R0, 7, 2, 8);
AnimatedGIF gif;
HardwareSerial dfSerial(1);
DFRobotDFPlayerMini df;
Preferences luuTru;

int vui = 60;
bool cheDoZero = false;
int volumeNgay = VOLUME_MAC_DINH;
int ledSang = LED_SANG;
bool amThanh = AM_THANH_BAT;      // tắt/bật tiếng (đổi trong menu, được lưu)
bool tuTinh = TU_TINH_MAC_DINH;   // tự tỉnh khi lim dim lâu (lệnh `tutinh`, được lưu)

// ======================= TRẠNG THÁI =======================
enum SuKien { SK_KHONG = 0, SK_CHAM1, SK_CHAM2, SK_GIU, SK_MENU };
// "túi xáo bài" (khai báo kiểu ở đây, trước mọi hàm, để Arduino tự chèn prototype không bị lỗi)
struct TuiBai {
  const char *const *ds; int n; const char *khoa; const char *khoaVT;
  uint8_t bai[64]; uint8_t vt;
};
volatile int lenhSerial = -1;     // GIF được gõ từ Serial
SuKien suKienCham = SK_KHONG;
uint32_t tLanCuoiChoi = 0;        // lần cuối có người tương tác
uint32_t tBieuCamTiep = 0;        // lúc làm biểu cảm LỚN tiếp theo
uint32_t tNhoTiep = 0;            // lúc làm cử động NHỎ tiếp theo
uint32_t tDaChan = 0;             // đã phát buồn chán chưa (0 = chưa)
uint32_t tGiamVui = 0;
uint32_t tBaoPinYeu = 0;
uint32_t chamGanDay[12];          // mốc thời gian các lần chạm gần nhất
int soChamGanDay = 0;
int gifTruoc = -1;
bool dangSacTruoc = false;
bool daBaoSacDay = false;
bool limDim = false;              // đang lim dim (biểu cảm buồn ngủ, máy vẫn chạy)
bool dangTuTinh = false;          // đang trong lượt tự tỉnh, tự chơi
uint32_t tTuTinhTiep = 0, tHetTuTinh = 0;
int soTuTinh = 0;                 // số lần tự tỉnh liền mà không ai chơi
bool logHB = true;                // in dòng [HB] mỗi 60 giây
uint32_t tHB = 0, demLon = 0, demNho = 0, demCham = 0, demLoiGif = 0;

// ======================= ÂM THANH =======================
uint32_t tLenhDf = 0;
void dfCho() { uint32_t d = millis() - tLenhDf; if (d < 120) delay(120 - d); tLenhDf = millis(); }
void phatAm(int stt) { if (!amThanh) return; dfCho(); df.playFolder(1, stt); }
void datVolume(int v) { dfCho(); df.volume(constrain(v, 0, 30)); }

// ---- tiếng phụ: GIF có nhiều bản tiếng, chọn ngẫu nhiên (không lặp đúng bản vừa phát) ----
#define AM_MENU_TICH  101
#define AM_MENU_LUU   102
struct TiengPhu { const char *ten; uint8_t so[3]; uint8_t n; uint8_t truoc; };
TiengPhu TIENG_PHU[] = {
  {"giat_minh", {85, 96, 97}, 3, 255},
  {"buoi_sang", {93, 98, 99}, 3, 255},
  {"giu_lau",   {86, 100, 0}, 2, 255},
};
int soAmCho(const char *ten, int sttGoc) {
  for (auto &t : TIENG_PHU) {
    if (strcmp(ten, t.ten) != 0) continue;
    uint8_t k = random(t.n);
    if (t.n > 1 && k == t.truoc) k = (k + 1 + random(t.n - 1)) % t.n;
    t.truoc = k;
    return t.so[k];
  }
  return sttGoc;
}

// ======================= LƯU CÀI ĐẶT (bộ nhớ NVS của chip, rút điện không mất) =======================
void docCaiDat() {
  luuTru.begin("mochi", true);
  amThanh    = luuTru.getBool("am", AM_THANH_BAT);
  volumeNgay = constrain((int)luuTru.getInt("vol", VOLUME_MAC_DINH), 0, 30);
  ledSang    = constrain((int)luuTru.getInt("led", LED_SANG), 0, 255);
  cheDoZero  = luuTru.getBool("zero", false);
  tuTinh     = luuTru.getBool("tutinh", TU_TINH_MAC_DINH);
  luuTru.end();
}
void luuCaiDat() {
  luuTru.begin("mochi", false);
  luuTru.putBool("am", amThanh);
  luuTru.putInt("vol", volumeNgay);
  luuTru.putInt("led", ledSang);
  luuTru.putBool("zero", cheDoZero);
  luuTru.putBool("tutinh", tuTinh);
  luuTru.end();
  Serial.printf("Da luu: Am=%d Vol=%d LED=%d ZERO=%d TuTinh=%d\n", amThanh, volumeNgay, ledSang, cheDoZero, tuTinh);
}
void xoaCaiDat() {
  luuTru.begin("mochi", false); luuTru.clear(); luuTru.end();
  amThanh = AM_THANH_BAT; volumeNgay = VOLUME_MAC_DINH; ledSang = LED_SANG; cheDoZero = false; tuTinh = TU_TINH_MAC_DINH;
  datVolume(volumeNgay);
  Serial.println("Da tra cai dat ve mac dinh");
}

// ======================= PIN / SẠC (bản 1B) =======================
float dienApPin() {
  if (!CO_CUM_NGUON) return -1;
  uint32_t mv = 0;
  for (int i = 0; i < 16; i++) mv += analogReadMilliVolts(PIN_BAT);
  return (mv / 16.0f) * 2.0f / 1000.0f;
}
int phanTramPin(float v) {
  if (v < 0) return -1;
  const float V[] = {3.30, 3.50, 3.60, 3.70, 3.75, 3.80, 3.90, 4.00, 4.10, 4.20};
  const int   P[] = {   0,    5,   12,   25,   40,   50,   65,   80,   92,  100};
  if (v <= V[0]) return 0;
  for (int i = 1; i < 10; i++)
    if (v <= V[i]) return P[i - 1] + (int)((v - V[i - 1]) / (V[i] - V[i - 1]) * (P[i] - P[i - 1]));
  return 100;
}
bool dangSac() { return CO_CUM_NGUON && digitalRead(PIN_SAC) == HIGH; }

// ======================= TÌM GIF =======================
int timTen(const char *ten) {
  for (int i = 0; i < GIF_COUNT; i++) if (strcmp(ten, GIF_TABLE[i].ten) == 0) return i;
  return -1;
}
int timSo(int stt) {
  for (int i = 0; i < GIF_COUNT; i++) if (GIF_TABLE[i].stt == stt) return i;
  return -1;
}
int chonNgauNhien(const char *const *ds, int n) {   // không lặp lại GIF vừa phát
  for (int lan = 0; lan < 6; lan++) {
    int i = timTen(ds[random(n)]);
    if (i >= 0 && i != gifTruoc) return i;
  }
  return timTen(ds[0]);
}
#define chon(ds) chonNgauNhien(ds, (int)(sizeof(ds) / sizeof(ds[0])))

// ---- các nhóm biểu cảm ----
static const char *const NH_GIAN[]    = {"angry", "gian_du", "xi_khoi", "angry2", "angry3", "xi_lua", "devil_2", "devil_eyes"};
static const char *const NH_VUI[]     = {"smile", "hehe", "cuoi", "happy_2", "UwU", "love2", "smirk", "cuoi_khinh_bi"};
static const char *const NH_THUONG[]  = {"nhin_ben_phai", "nhin_ben_trai", "nhin_xuong", "squint", "nheo_mat",
                                         "distracted", "up_size_down", "smile", "ngac_nhien"};
static const char *const NH_BUON[]    = {"nhin_xuong", "rain", "cry2", "ngap", "squint", "scared", "cry", "khoc"};
static const char *const NH_HIEM[]    = {"sakura", "star", "rainbow", "music", "den_pha", "turbo", "speed", "wheels",
  "police", "bee", "bong_ban", "sushi", "egg", "robot_zero", "neon", "mochi", "thong_long", "samurai", "hand_some",
  "keep_it_up", "yakura", "sung_nuoc", "chong_mat", "thu_nho", "leu_leu", "viet_chu", "yatta", "mochidoo",
  "noname", "den_giao_thong", "toc_do", "speed_ex", "den_pha_ex", "glitch", "devil", "chem_kiem",
  "hat_xi", "hat_xi_2", "gam_khong_lo", "sung_nuoc_2"};
static const char *const NH_NHO[]       = {"nhin_ben_phai", "nhin_ben_trai", "nhin_xuong", "squint"};   // cử động nhỏ, ngắn ~2–3 giây
static const char *const NH_NHO_BUON[]  = {"nhin_xuong", "squint"};
// "Hộp bất ngờ" khi chạm 1 lần: GIF vui / hay / hiếm (không có GIF hệ thống, giận, buồn, cử động nhỏ, gd_*)
static const char *const NH_CHAM[] = {"vuot_ve", "smile", "cuoi", "cuoi_khinh_bi", "hehe", "happy_2", "love", "love2",
  "UwU", "keep_it_up", "sung_nuoc", "sung_nuoc_2", "devil", "ngac_nhien", "distracted", "chong_mat", "glitch",
  "nheo_mat", "leu_leu", "smirk", "hat_xi", "hat_xi_2", "rainbow", "sakura", "star", "neon", "speed", "speed_ex",
  "turbo", "toc_do", "thong_long", "bong_ban", "wheels", "den_giao_thong", "den_pha", "den_pha_ex", "police", "music",
  "bee", "egg", "sushi", "robot_zero", "samurai", "chem_kiem", "gam_khong_lo", "yakura", "hand_some", "viet_chu", "yatta",
  "mochi", "mochidoo", "noname", "up_size_down", "thu_nho"};
// ZERO: hộp bất ngờ kiểu robot
static const char *const NH_CHAM_ZERO[] = {"gd_vui", "gd_khoa_muc_tieu", "gd_qua_nhiet", "gd_trung_dan", "glitch",
  "speed", "speed_ex", "turbo", "toc_do", "den_pha", "den_pha_ex", "police", "neon", "robot_zero", "wheels", "den_giao_thong"};

// "XÁO BÀI": phát lần lượt hết cả nhóm theo thứ tự ngẫu nhiên rồi mới xáo lại -> GIF nào cũng được ra,
// không cái nào bị quên. Thứ tự + vị trí lưu trong chip (NVS), rút điện không mất.
TuiBai tuiHiem     = {NH_HIEM, (int)(sizeof(NH_HIEM) / sizeof(NH_HIEM[0])), "bai", "baipos", {0}, 255};
TuiBai tuiCham     = {NH_CHAM, (int)(sizeof(NH_CHAM) / sizeof(NH_CHAM[0])), "cham", "champos", {0}, 255};
TuiBai tuiChamZero = {NH_CHAM_ZERO, (int)(sizeof(NH_CHAM_ZERO) / sizeof(NH_CHAM_ZERO[0])), "chamz", "chamzpos", {0}, 255};
void xaoTui(TuiBai &t) {
  for (int i = 0; i < t.n; i++) t.bai[i] = i;
  for (int i = t.n - 1; i > 0; i--) { int j = random(i + 1); uint8_t x = t.bai[i]; t.bai[i] = t.bai[j]; t.bai[j] = x; }
  if (t.n > 1 && gifTruoc >= 0 && timTen(t.ds[t.bai[0]]) == gifTruoc) { uint8_t x = t.bai[0]; t.bai[0] = t.bai[1]; t.bai[1] = x; }
  t.vt = 0;
}
void docTui(TuiBai &t) {
  luuTru.begin("mochi", true);
  if ((int)luuTru.getBytesLength(t.khoa) == t.n) { luuTru.getBytes(t.khoa, t.bai, t.n); t.vt = luuTru.getUChar(t.khoaVT, 255); }
  else t.vt = 255;                                     // chưa có hoặc số GIF trong nhóm đã đổi -> xáo mới
  luuTru.end();
}
void luuTui(TuiBai &t) {
  luuTru.begin("mochi", false);
  luuTru.putBytes(t.khoa, t.bai, t.n);
  luuTru.putUChar(t.khoaVT, t.vt);
  luuTru.end();
}
int rutTui(TuiBai &t) {
  if (t.vt >= t.n) xaoTui(t);
  int idx = timTen(t.ds[t.bai[t.vt++]]);
  luuTui(t);
  return idx;
}
int viTri(TuiBai &t) { return t.vt >= t.n ? 0 : (int)t.vt; }
static const char *const NH_LIM_DIM[]   = {"ngap", "sleepy"};        // lúc lim dim thỉnh thoảng ngáp
static const char *const NH_ZERO[]      = {"gd_quet_radar", "gd_san_sang", "gd_vui", "gd_khoa_muc_tieu"};
static const char *const NH_ZERO_HIEM[] = {"gd_qua_nhiet", "gd_khoa_muc_tieu", "robot_zero"};

// ======================= ĐÈN LED ĂNG-TEN =======================
#if ESP_ARDUINO_VERSION_MAJOR >= 3
  #define DEN_INIT() ledcAttach(PIN_LED, 5000, 8)
  #define DEN_GHI(d) ledcWrite(PIN_LED, (d))
#else
  #define DEN_INIT() do { ledcSetup(0, 5000, 8); ledcAttachPin(PIN_LED, 0); } while (0)
  #define DEN_GHI(d) ledcWrite(0, (d))
#endif
enum DenKieu { DEN_TAT = 0, DEN_THO, DEN_NOI };
DenKieu denKieu = DEN_THO;
uint32_t tDenChopHet = 0;          // > millis(): đang chớp vì vừa được chạm

void denCapNhat() {
#if CO_LED
  uint32_t now = millis();
  int maxD = limDim ? ledSang / 5 : ledSang;
  int d = 0;
  if ((int32_t)(tDenChopHet - now) > 0) {                 // vừa được chạm: chớp nhanh 3 lần
    d = ((tDenChopHet - now) / 70) % 2 ? ledSang : 0;
  } else if (denKieu == DEN_NOI) {                        // đang phát tiếng: nháy theo nhịp nói
    static uint32_t tDoi = 0; static int muc = 0;
    if (now - tDoi > 60) { tDoi = now; muc = random(maxD / 4, maxD + 1); }
    d = muc;
  } else if (denKieu == DEN_THO) {
    if (cheDoZero && !limDim) d = (now % 2000) < 120 ? maxD : 0;   // ZERO: đèn hiệu chớp mỗi 2 giây
    else {                                                // thở (lim dim: rất chậm; đang sạc: nhanh)
      uint32_t chuKy = limDim ? 6000 : (dangSac() ? 1500 : 4000);
      float s = (1.0f - cosf(2.0f * PI * (now % chuKy) / chuKy)) / 2.0f;
      d = maxD / 12 + (int)(s * s * (maxD - maxD / 12));
    }
  }
  DEN_GHI(d);
#endif
}
void denTat() {
#if CO_LED
  DEN_GHI(0);
#endif
}

// ======================= GIF (đọc cả file vào RAM) =======================
// Bộ đệm cấp 1 LẦN lúc khởi động, đủ cho file GIF lớn nhất -> không cấp/giải phóng liên tục,
// RAM không bị phân mảnh khi chạy nhiều ngày.
static uint8_t *gifBuf = nullptr;
static size_t gifCap = 0, gifLen = 0;
void capBoDemGif() {
  size_t lonNhat = 0; const char *tenLon = "";
  char path[40];
  for (int i = 0; i < GIF_COUNT; i++) {
    snprintf(path, sizeof(path), "/%s.gif", GIF_TABLE[i].ten);
    File f = LittleFS.open(path, "r");
    if (f) { if (f.size() > lonNhat) { lonNhat = f.size(); tenLon = GIF_TABLE[i].ten; } f.close(); }
  }
  gifCap = lonNhat + 64;
  gifBuf = (uint8_t *)malloc(gifCap);
  if (!gifBuf) gifCap = 0;
  Serial.printf("[BOOT] bo dem GIF=%lu byte (file lon nhat: %s)%s\n", (unsigned long)gifCap, tenLon, gifBuf ? "" : " -> THIEU RAM!");
}
bool napGif(const char *path) {
  File f = LittleFS.open(path, "r");
  if (!f) { Serial.printf("Khong mo duoc %s\n", path); return false; }
  size_t n = f.size();
  if (!gifBuf || n > gifCap) { f.close(); Serial.printf("GIF qua lon / thieu bo dem: %s\n", path); return false; }
  gifLen = f.read(gifBuf, n);
  f.close();
  return gifLen == n;
}
// ---- chống lưu ảnh OLED: dịch toàn bộ hình 1 điểm ảnh mỗi DICH_ANH_PHUT phút (đi ngẫu nhiên trong ±2) ----
int dichX = 0, dichY = 0;
uint32_t tDichAnh = 0;
void capNhatDichAnh() {          // chỉ gọi lúc bắt đầu 1 GIF (trước clearBuffer) để không để lại vệt
  if (millis() - tDichAnh < DICH_ANH_PHUT * 60000UL) return;
  tDichAnh = millis();
  if (random(2)) dichX = constrain(dichX + (random(2) ? 1 : -1), -2, 2);
  else           dichY = constrain(dichY + (random(2) ? 1 : -1), -2, 2);
}
void gifDraw(GIFDRAW *d) {
  uint8_t *s = d->pPixels;
  uint16_t *pal = d->pPalette;
  int y = d->iY + d->y + dichY;
  if (y < 0 || y >= 64) return;
  for (int x = 0; x < d->iWidth; x++) {
    int X = d->iX + x + dichX;
    if (X < 0 || X >= 128) continue;
    uint8_t c = s[x];
    if (d->ucHasTransparency && c == d->ucTransparent) continue;
    u8g2.setDrawColor(pal[c] ? 1 : 0);
    u8g2.drawPixel(X, y);
  }
  u8g2.setDrawColor(1);
}

void kiemTraCham();
void docSerial();

// phát 1 GIF (+ âm thanh). choNgat = true: chạm / lệnh Serial sẽ cắt ngang GIF
bool phatGif(int idx, bool coAm = true, bool choNgat = true) {
  if (idx < 0) return false;
  char path[40];
  snprintf(path, sizeof(path), "/%s.gif", GIF_TABLE[idx].ten);
  if (!napGif(path)) { demLoiGif++; return false; }
  if (!gif.open(gifBuf, (int)gifLen, gifDraw)) { demLoiGif++; Serial.printf("GIF loi %s\n", path); return false; }
  if (coAm) phatAm(soAmCho(GIF_TABLE[idx].ten, GIF_TABLE[idx].stt));
  denKieu = (coAm && amThanh) ? DEN_NOI : DEN_THO;
  gifTruoc = idx;
  if (coAm) Serial.printf("[%03d] %s\n", GIF_TABLE[idx].stt, GIF_TABLE[idx].ten);   // mặt chờ (không tiếng) không in cho đỡ rối
  capNhatDichAnh();
  u8g2.clearBuffer();
  int ms = 60, rc;
  do {
    rc = gif.playFrame(false, &ms);
    if (rc < 0) break;
    u8g2.sendBuffer();
    uint32_t t0 = millis();
    while (millis() - t0 < (uint32_t)max(ms, 10)) {
      kiemTraCham(); docSerial(); denCapNhat();
      if (choNgat && (suKienCham != SK_KHONG || lenhSerial >= 0)) { gif.close(); denKieu = DEN_THO; return true; }
      delay(2);
    }
  } while (rc > 0);
  gif.close();
  denKieu = DEN_THO;
  return true;
}
bool phat(const char *ten, bool coAm = true, bool choNgat = true) { return phatGif(timTen(ten), coAm, choNgat); }

void hienChu(const char *d1, const char *d2 = nullptr, const char *d3 = nullptr) {
  u8g2.clearBuffer(); u8g2.setFont(u8g2_font_7x14B_tr);
  if (d1) u8g2.drawStr(64 - u8g2.getStrWidth(d1) / 2, 18, d1);
  u8g2.setFont(u8g2_font_6x10_tr);
  if (d2) u8g2.drawStr(64 - u8g2.getStrWidth(d2) / 2, 38, d2);
  if (d3) u8g2.drawStr(64 - u8g2.getStrWidth(d3) / 2, 54, d3);
  u8g2.sendBuffer();
}

// ======================= CẢM BIẾN CHẠM =======================
// ghi mốc thời gian MỖI LẦN chạm thật (chạm 2 lần = 2 mốc) -> đếm chạm dồn dập chính xác
void ghiCham(uint32_t now) {
  if (soChamGanDay == 12) { memmove(chamGanDay, chamGanDay + 1, 11 * sizeof(uint32_t)); soChamGanDay = 11; }
  chamGanDay[soChamGanDay++] = now;
}
void kiemTraCham() {
  static bool truoc = false, daBaoGiu = false, daBaoMenu = false;
  static uint32_t tNhan = 0, tTha = 0;
  static int soLan = 0;
  bool dang = digitalRead(PIN_TOUCH) == HIGH;
  uint32_t now = millis();
  if (dang && !truoc) { tNhan = now; daBaoGiu = false; daBaoMenu = false; }
  if (dang && !daBaoGiu && now - tNhan > 1500) { suKienCham = SK_GIU; daBaoGiu = true; soLan = 0; tDenChopHet = now + 420; ghiCham(now); }
  if (dang && daBaoGiu && !daBaoMenu && now - tNhan > MENU_GIU_MS) { suKienCham = SK_MENU; daBaoMenu = true; tDenChopHet = now + 840; }
  if (!dang && truoc && !daBaoGiu) { soLan++; tTha = now; ghiCham(now); }
  if (!dang && soLan > 0 && now - tTha > 350) { suKienCham = soLan >= 2 ? SK_CHAM2 : SK_CHAM1; soLan = 0; tDenChopHet = now + 420; }
  truoc = dang;
}

// ======================= LIM DIM (chỉ là biểu cảm, máy vẫn chạy) =======================
void henTuTinh() { tTuTinhTiep = millis() + random(TU_TINH_MIN_PH, TU_TINH_MAX_PH + 1) * 60000UL; }
void batLimDim(bool coTieng = true) {
  limDim = true; dangTuTinh = false;
  phat(cheDoZero ? "gd_het_nang_luong" : "ngap", coTieng, true);
  u8g2.setContrast(DO_SANG_LIM_DIM);
  henTuTinh();
  Serial.println("Lim dim (cham de tinh tao)");
}
void hetLimDim() {
  limDim = false;
  u8g2.setContrast(DO_SANG_MAN);
}
// có người tương tác (chạm, menu, lệnh, cắm sạc) -> xóa đếm tự tỉnh
void coNguoiChoi() { tLanCuoiChoi = millis(); tDaChan = 0; soTuTinh = 0; dangTuTinh = false; }
// tự tỉnh: dậy (có tiếng) rồi tự chơi 8–10 phút
void tuTinhDay() {
  hetLimDim();
  dangTuTinh = true;
  tHetTuTinh = millis() + random(TU_CHOI_MIN_S, TU_CHOI_MAX_S + 1) * 1000UL;
  Serial.printf("Tu tinh (lan %d)\n", soTuTinh + 1);
  phat(cheDoZero ? "gd_khoi_dong" : "buoi_sang", true, true);
}

// ======================= PIN CẠN (bản 1B): tắt để bảo vệ pin =======================
bool mochi_deep_gpio_wake(uint64_t mask, int mode) {
  if (mochi_wake_moi) return mochi_wake_moi(mask, mode) == 0;
  if (mochi_wake_cu) return mochi_wake_cu(mask, mode) == 0;
  if (mochi_wake_chan) {
    for (int g = 0; g < 6; g++) if (mask & (1ULL << g)) mochi_wake_chan(g, 5 /* GPIO_INTR_HIGH_LEVEL */);
    return true;
  }
  return false;
}
void tatBaoVePin() {
  phat("pin_yeu", true, false);
  hienChu("HET PIN!", "Cam sac de bat lai");
  delay(3000);
  u8g2.setPowerSave(1);
  denTat();
  dfCho(); df.stop();
  delay(200);
  mochi_deep_gpio_wake((1ULL << PIN_SAC) | (1ULL << PIN_TOUCH), MOCHI_WAKE_HIGH);   // cắm sạc / chạm -> khởi động lại
  esp_deep_sleep_start();
}

// ======================= MENU CÀI ĐẶT (bằng cảm biến chạm) =======================
// Chạm 1 lần = mục kế | Giữ ~1.5s = đổi giá trị | Chạm 2 lần = lưu & thoát | để yên 20s = tự lưu & thoát
const int MUC_LED[] = {0, 40, 140, 255};                 // TẮT / YẾU / VỪA / SÁNG
const char *const TEN_LED[] = {"TAT", "YEU", "VUA", "SANG"};
int mucLedGanNhat() {
  int k = 0;
  for (int i = 1; i < 4; i++) if (abs(ledSang - MUC_LED[i]) < abs(ledSang - MUC_LED[k])) k = i;
  return k;
}
void veMenu(int muc) {
  const int SO_MUC = 4;
  char gt[SO_MUC][16];
  snprintf(gt[0], 16, "%s", amThanh ? "BAT" : "TAT");
  snprintf(gt[1], 16, "%d/30", volumeNgay);
  snprintf(gt[2], 16, "%s", TEN_LED[mucLedGanNhat()]);
  snprintf(gt[3], 16, "%s", cheDoZero ? "ZERO" : "MOCHI");
  const char *ten[SO_MUC] = {"Am thanh", "Am luong", "Den LED", "Che do"};
  u8g2.clearBuffer();
  u8g2.setFont(u8g2_font_6x10_tr);
  u8g2.drawStr(0, 8, "-- CAI DAT --");
  for (int i = 0; i < SO_MUC; i++) {
    int y = 20 + i * 11;
    if (i == muc) { u8g2.drawBox(0, y - 9, 128, 11); u8g2.setDrawColor(0); }
    u8g2.drawStr(4, y, ten[i]);
    u8g2.drawStr(124 - u8g2.getStrWidth(gt[i]), y, gt[i]);
    u8g2.setDrawColor(1);
  }
  u8g2.drawStr(0, 63, "1:muc  giu:doi  2:luu");
  u8g2.sendBuffer();
}
void doiGiaTri(int muc) {
  if (muc == 0) {                                      // âm thanh BẬT/TẮT
    amThanh = !amThanh;
    if (amThanh) phatAm(GIF_TABLE[timTen("hehe") >= 0 ? timTen("hehe") : 0].stt);
    else { dfCho(); df.stop(); }
  } else if (muc == 1) {                               // âm lượng: 5 -> 10 -> ... -> 30 -> 5
    volumeNgay = volumeNgay >= 30 ? 5 : (volumeNgay / 5 + 1) * 5;
    datVolume(volumeNgay);
    if (amThanh) phatAm(GIF_TABLE[timTen("hehe") >= 0 ? timTen("hehe") : 0].stt);   // nghe thử
  } else if (muc == 2) {                               // LED: TẮT -> YẾU -> VỪA -> SÁNG
    ledSang = MUC_LED[(mucLedGanNhat() + 1) % 4];
    tDenChopHet = millis() + 420;                      // chớp cho thấy độ sáng mới
    phatAm(AM_MENU_TICH);
  } else {                                             // MOCHI <-> ZERO
    cheDoZero = !cheDoZero;
    phatAm(AM_MENU_TICH);
  }
}
void chayMenu() {
  if (limDim) hetLimDim();
  Serial.println("Vao menu cai dat");
  int muc = 0;
  uint32_t tCuoi = millis();
  suKienCham = SK_KHONG;
  veMenu(muc);
  while (millis() - tCuoi < MENU_TU_THOAT_S * 1000UL) {
    kiemTraCham(); denCapNhat();
    SuKien sk = suKienCham; suKienCham = SK_KHONG;
    if (sk == SK_KHONG || sk == SK_MENU) { delay(5); continue; }
    tCuoi = millis();
    if (sk == SK_CHAM2) break;                         // lưu & thoát
    if (sk == SK_CHAM1) { muc = (muc + 1) % 4; phatAm(AM_MENU_TICH); }
    if (sk == SK_GIU) doiGiaTri(muc);
    veMenu(muc);
  }
  luuCaiDat();
  phatAm(AM_MENU_LUU);
  hienChu("DA LUU!");
  delay(700);
  soChamGanDay = 0;                                    // chạm trong menu không tính là chạm dồn dập
  coNguoiChoi();
  phat(cheDoZero ? "gd_khoi_dong" : "hehe", false, false);   // tiếng "ting" vừa rồi đã báo lưu
}

// ======================= PHẢN ỨNG KHI CHẠM =======================
void phanUngCham(SuKien sk) {
  if (sk == SK_MENU) {
    if (digitalRead(PIN_TOUCH) == HIGH) vui = constrain(vui + 3, 0, 100);   // vào bằng tay giữ: bù lần "giữ lâu" vừa trừ (lệnh Serial thì không)
    chayMenu(); return;
  }
  uint32_t now = millis();
  if (dangTuTinh) vui = constrain(vui + 5, 0, 100);   // đang tự tỉnh mà có người chơi -> vui
  coNguoiChoi();
  if (limDim) {                                       // đang lim dim: giật mình tỉnh táo lại
    hetLimDim();
    phat(cheDoZero ? "gd_khoi_dong" : "giat_minh");
    return;
  }
  int dem = 0;                                        // số lần chạm thật trong GIAN_TRONG_MS (đã ghi ở kiemTraCham)
  for (int i = 0; i < soChamGanDay; i++) if (now - chamGanDay[i] < GIAN_TRONG_MS) dem++;

  if (cheDoZero) {
    if (dem >= GIAN_SO_CHAM) { phat("gd_noi_gian"); soChamGanDay = 0; }
    else if (sk == SK_CHAM1) phatGif(rutTui(tuiChamZero));      // hộp bất ngờ kiểu robot
    else if (sk == SK_CHAM2) phat("gd_trung_dan");
    else phat("gd_noi_gian");
    vui = constrain(vui + 5, 0, 100);
    return;
  }
  if (dem >= GIAN_SO_CHAM) {                          // gõ dồn dập -> giận
    vui = constrain(vui - 15, 0, 100);
    phatGif(chon(NH_GIAN));
    soChamGanDay = 0;
    return;
  }
  if (sk == SK_CHAM1) {
    vui = constrain(vui + 8, 0, 100);
    phatGif(rutTui(tuiCham));                         // hộp bất ngờ: mỗi lần chạm 1 GIF khác
  } else if (sk == SK_CHAM2) {
    vui = constrain(vui + 3, 0, 100);
    phat("giat_minh");
  } else {
    vui = constrain(vui - 3, 0, 100);
    phat("giu_lau");
  }
}

// ======================= BIỂU CẢM TỰ ĐỘNG =======================
void bieuCamTuDong() {
  if (limDim) { phatGif(cheDoZero ? timTen("gd_het_nang_luong") : chon(NH_LIM_DIM), false); return; }   // lim dim: ngáp im lặng
  if (dangTuTinh && random(100) < TU_CHOI_HOP_PCT) { phatGif(rutTui(cheDoZero ? tuiChamZero : tuiCham)); return; }   // tự mở hộp bất ngờ
  if (cheDoZero) { phatGif(random(100) < TI_LE_HIEM ? chon(NH_ZERO_HIEM) : chon(NH_ZERO)); return; }
  if (random(100) < TI_LE_HIEM) phatGif(rutTui(tuiHiem));
  else if (vui >= 70)           phatGif(chon(NH_VUI));
  else if (vui >= 30)           phatGif(chon(NH_THUONG));
  else                          phatGif(chon(NH_BUON));
}

// cử động nhỏ không tiếng (tầng 1)
void cuDongNho() {
  if (cheDoZero) phat("gd_quet_radar", false);
  else if (vui < 30) phatGif(chon(NH_NHO_BUON), false);
  else phatGif(chon(NH_NHO), false);
}
// ======================= LOG ỔN ĐỊNH =======================
const char *tenReset(esp_reset_reason_t r) {
  switch (r) {
    case ESP_RST_POWERON: return "POWERON (cam dien)";
    case ESP_RST_SW: return "SW (khoi dong lai bang lenh)";
    case ESP_RST_PANIC: return "PANIC (loi chuong trinh!)";
    case ESP_RST_INT_WDT: case ESP_RST_TASK_WDT: case ESP_RST_WDT: return "WDT (bi treo!)";
    case ESP_RST_BROWNOUT: return "BROWNOUT (sut ap nguon!)";
    case ESP_RST_DEEPSLEEP: return "DEEPSLEEP (thuc day)";
    case ESP_RST_EXT: return "EXT (nut RST)";
    default:
      if ((int)r == 11) return "USB (vua nap code / cong USB reset - binh thuong)";   // ESP_RST_USB
      if ((int)r == 12) return "JTAG (vua nap code - binh thuong)";                  // ESP_RST_JTAG
      return "KHAC";
  }
}
void inHB() {
  uint32_t s = millis() / 1000;
  Serial.printf("[HB] %02lu:%02lu:%02lu heap=%lu min=%lu khoi=%lu vui=%d lon=%lu nho=%lu cham=%lu loiGif=%lu limdim=%d zero=%d am=%d tutinh=%d/%d hiem=%d/%d tui=%d/%d\n",
    (unsigned long)(s / 3600), (unsigned long)(s / 60 % 60), (unsigned long)(s % 60),
    (unsigned long)ESP.getFreeHeap(), (unsigned long)ESP.getMinFreeHeap(), (unsigned long)ESP.getMaxAllocHeap(),
    vui, (unsigned long)demLon, (unsigned long)demNho, (unsigned long)demCham, (unsigned long)demLoiGif, limDim, cheDoZero, amThanh, tuTinh, soTuTinh, viTri(tuiHiem), tuiHiem.n,
    cheDoZero ? viTri(tuiChamZero) : viTri(tuiCham), cheDoZero ? tuiChamZero.n : tuiCham.n);
}

void henNho() { tNhoTiep = millis() + random(NHO_MIN_S, NHO_MAX_S + 1) * 1000UL; }

// ======================= LỆNH SERIAL =======================
void inTrangThai() {
  Serial.printf("FW %s %s | ", CO_CUM_NGUON ? "1B" : "1A", FW_PHIEN_BAN);
  float v = dienApPin();
  Serial.printf("Vui=%d  ZERO=%d  Am=%d  Vol=%d  LED=%d  LimDim=%d", vui, cheDoZero, amThanh, volumeNgay, ledSang, limDim);
  if (CO_CUM_NGUON) Serial.printf("  Pin=%.2fV (%d%%)  Sac=%d", v, phanTramPin(v), dangSac());
  else Serial.print("  Pin=khong dung (ban 1A cam USB)");
  Serial.printf("  Khong choi=%lus\n", (unsigned long)((millis() - tLanCuoiChoi) / 1000));
}
// đọc lệnh từng ký tự, không chờ: nhận Enter kiểu "\n" (Arduino Serial Monitor) lẫn "\r" (PuTTY / terminal)
void docSerial() {
  static char buf[32]; static uint8_t n = 0;
  bool du = false;
  while (Serial.available()) {
    char c = (char)Serial.read();
    if (c == '\r' || c == '\n') { if (n > 0) { du = true; break; } continue; }
    if (c == 8 || c == 127) { if (n > 0) n--; continue; }                // phím xóa
    if (n < sizeof(buf) - 1) buf[n++] = c;
  }
  if (!du) return;
  buf[n] = 0; n = 0;
  String s = String(buf); s.trim();
  if (s.length() == 0) return;
  if (s == "info") { inTrangThai(); inHB(); return; }
  if (s == "log") { logHB = !logHB; Serial.printf("Log [HB] = %d\n", logHB); return; }
  if (s == "zero") { cheDoZero = !cheDoZero; luuCaiDat(); lenhSerial = timTen(cheDoZero ? "gd_khoi_dong" : "intro"); return; }
  if (s == "mute") { amThanh = !amThanh; if (!amThanh) { dfCho(); df.stop(); } luuCaiDat(); return; }
  if (s == "menu") { suKienCham = SK_MENU; return; }
  if (s == "reset") { xoaCaiDat(); return; }
  if (s == "tutinh") { tuTinh = !tuTinh; luuCaiDat(); return; }
  if (s == "limdim") { if (!limDim) { tLanCuoiChoi = millis() - LIM_DIM_SAU_S * 1000UL - 1000; tDaChan = 1; } return; }
  if (s == "wake") { if (limDim) tTuTinhTiep = millis(); else Serial.println("Chua lim dim (go limdim truoc)"); return; }
  if (s == "all") { lenhSerial = 1000; return; }
  if (s.startsWith("am ")) { int n = s.substring(3).toInt(); if (n >= 1 && n <= 255) { dfCho(); df.playFolder(1, n); Serial.printf("Phat tieng %03d\n", n); } return; }
  if (s == "amall") {
    for (int n = 1; n <= 102; n++) { Serial.printf("Tieng %03d\n", n); dfCho(); df.playFolder(1, n); uint32_t t0 = millis(); while (millis() - t0 < 4000) { denCapNhat(); delay(10); } }
    Serial.println("Xong 102 tieng"); return;
  }
  if (s == "hop") { suKienCham = SK_CHAM1; return; }                    // quay phim: y như chạm 1 lần
  if (s == "gian") {                                                    // quay phim: y như gõ dồn dập
    if (limDim) hetLimDim();
    for (int i = 0; i < GIAN_SO_CHAM; i++) ghiCham(millis());
    suKienCham = SK_CHAM1; return;
  }
  if (s.startsWith("vol ")) { volumeNgay = constrain(s.substring(4).toInt(), 0, 30); datVolume(volumeNgay); luuCaiDat(); return; }
  if (s.startsWith("led ")) { ledSang = constrain(s.substring(4).toInt(), 0, 255); luuCaiDat(); return; }
  if (s.startsWith("mood ")) { vui = constrain(s.substring(5).toInt(), 0, 100); Serial.printf("Vui=%d\n", vui); return; }
  int idx = (s.toInt() > 0) ? timSo(s.toInt()) : timTen(s.c_str());
  if (idx >= 0) lenhSerial = idx; else Serial.println("Khong hieu lenh");
}

// ======================= SETUP =======================
void setup() {
  Serial.begin(115200);
  delay(300);
  Serial.printf("\n[BOOT] Mochi FW %s %s\n", CO_CUM_NGUON ? "1B" : "1A", FW_PHIEN_BAN);
  Serial.printf("[BOOT] ly do reset=%s (ma %d)\n", tenReset(esp_reset_reason()), (int)esp_reset_reason());
  pinMode(PIN_TOUCH, INPUT);
  if (CO_CUM_NGUON) { pinMode(PIN_SAC, INPUT); analogReadResolution(12); }
  randomSeed(esp_random());
  docCaiDat();                           // âm thanh / âm lượng / LED / ZERO đã lưu lần trước
  docTui(tuiHiem); docTui(tuiCham); docTui(tuiChamZero);   // thứ tự "xáo bài" đang phát dở

  SPI.begin(4, -1, 6, 7);
  u8g2.begin();
  u8g2.setPowerSave(0);
  u8g2.setContrast(DO_SANG_MAN);
  if (!LittleFS.begin() || !LittleFS.exists("/0.gif")) {
    hienChu("CHUA NAP GIF!", "Upload LittleFS", "roi bam RST");
    Serial.println("CHUA CO GIF: Upload LittleFS (partition No OTA 2MB APP/2MB SPIFFS)");
    while (true) delay(1000);
  }
  capBoDemGif();
  dfSerial.begin(9600, SERIAL_8N1, PIN_DF_RX, PIN_DF_TX);
  if (esp_sleep_get_wakeup_cause() == ESP_SLEEP_WAKEUP_UNDEFINED) {   // vừa bật: reset DFPlayer
    delay(1500);                         // chip MH2024K cần thời gian khởi động
    df.begin(dfSerial, false, true);
    delay(800);
  } else {                               // bản 1B: bật lại sau khi tắt vì hết pin -> DFPlayer vẫn chạy, không reset
    df.begin(dfSerial, false, false);
    delay(200);
  }
  gif.begin(GIF_PALETTE_RGB565_LE);
#if CO_LED
  DEN_INIT();
  DEN_GHI(0);
#endif

  dangSacTruoc = dangSac();
  tLanCuoiChoi = millis();
  tBieuCamTiep = millis() + 8000;
  tNhoTiep = millis() + 15000;
  datVolume(volumeNgay);
  if (dangSac() && esp_sleep_get_wakeup_cause() != ESP_SLEEP_WAKEUP_UNDEFINED) phat("cam_sac", true, false);
  phat(cheDoZero ? "gd_khoi_dong" : "intro", true, false);
  inTrangThai();
}

// ======================= LOOP =======================
void loop() {
  uint32_t now = millis();
  kiemTraCham();
  docSerial();
  denCapNhat();
  if (logHB && now - tHB >= 60000UL) { tHB = now; inHB(); }

  // ---- ưu tiên 1: pin cạn (bản 1B) ----
  if (CO_CUM_NGUON && !dangSac()) {
    float v = dienApPin();
    if (v > 2.5 && v < PIN_CAN_V) tatBaoVePin();
  }

  // ---- lệnh Serial ----
  if (lenhSerial >= 0) {
    int l = lenhSerial; lenhSerial = -1;
    if (limDim) hetLimDim();
    coNguoiChoi();
    if (l == 1000) { for (int i = 0; i < GIF_COUNT; i++) { phatGif(i, true, false); delay(300); } }
    else phatGif(l);
    tLanCuoiChoi = millis();
    return;
  }

  // ---- ưu tiên 2: chạm ----
  if (suKienCham != SK_KHONG) {
    SuKien sk = suKienCham; suKienCham = SK_KHONG;
    demCham++;
    phanUngCham(sk);
    tBieuCamTiep = millis() + random(TU_DONG_MIN_S, TU_DONG_MAX_S) * 1000UL;
    henNho();
    return;
  }

  // ---- ưu tiên 3: sạc (bản 1B) ----
  bool sac = dangSac();
  if (sac && !dangSacTruoc) { if (limDim) hetLimDim(); coNguoiChoi(); phat("cam_sac"); daBaoSacDay = false; }
  if (!sac && dangSacTruoc) { daBaoSacDay = false; }
  if (sac && !daBaoSacDay && dienApPin() >= SAC_DAY_V) { daBaoSacDay = true; phat("sac_day"); }
  dangSacTruoc = sac;

  // ---- pin yếu (bản 1B): nhắc mỗi 10 phút ----
  if (CO_CUM_NGUON && !sac) {
    int pct = phanTramPin(dienApPin());
    if (pct >= 0 && pct < PIN_YEU_PCT && (tBaoPinYeu == 0 || now - tBaoPinYeu > 600000UL)) {
      tBaoPinYeu = now; phat(cheDoZero ? "gd_het_nang_luong" : "pin_yeu"); return;
    }
  }

  // ---- ưu tiên 4: tâm trạng / buồn chán / lim dim ----
  uint32_t khongChoi = now - tLanCuoiChoi;
  if (now - tGiamVui > 60000UL) {                 // mỗi phút
    tGiamVui = now;
    if (limDim) { if (vui < VUI_NGHI) vui++; else if (vui > VUI_NGHI) vui--; }   // đang nghỉ: hồi dần về mức trung bình
    else if (!dangTuTinh && khongChoi > 60000UL) vui = max(0, vui - 1);      // đang thức mà bị bỏ mặc: buồn dần
  }
  // ---- tự tỉnh ----
  if (limDim && tuTinh && soTuTinh < TU_TINH_TOI_DA && (int32_t)(now - tTuTinhTiep) > 0) {
    tuTinhDay(); henNho(); tBieuCamTiep = millis() + random(10, 25) * 1000UL; return;   // tự chơi: biểu cảm lớn sớm
  }
  if (dangTuTinh) {
    if ((int32_t)(now - tHetTuTinh) > 0) {             // tự chơi xong, không ai chơi -> lim dim lại (im lặng)
      soTuTinh++;
      batLimDim(false);
      tBieuCamTiep = millis() + random(60, 180) * 1000UL;
      return;
    }
  } else if (!limDim && khongChoi > LIM_DIM_SAU_S * 1000UL) { batLimDim(); tBieuCamTiep = millis() + random(60, 180) * 1000UL; return; }
  if (!limDim && !dangTuTinh && khongChoi > CHAN_SAU_S * 1000UL && tDaChan == 0) {
    tDaChan = now; vui = max(0, vui - 10);
    phat(cheDoZero ? "gd_quet_radar" : "buon_chan"); return;
  }

  // ---- ưu tiên 5: biểu cảm LỚN tự động (có tiếng) ----
  if ((int32_t)(now - tBieuCamTiep) > 0) {
    demLon++;
    bieuCamTuDong();
    uint32_t gian = random(TU_DONG_MIN_S, TU_DONG_MAX_S) * 1000UL;
    if (sac || limDim) gian *= 3;                // đang sạc / lim dim: thưa hơn, đỡ lưu ảnh màn OLED
    tBieuCamTiep = millis() + gian;
    henNho();                                    // cử động nhỏ không chen sát ngay sau
    return;
  }

  // ---- ưu tiên 6: cử động NHỎ (không tiếng) — lim dim thì không ----
  if (!limDim && (int32_t)(now - tNhoTiep) > 0) {
    demNho++;
    cuDongNho();
    henNho();
    return;
  }

  // mặt chờ (không âm thanh): lim dim thì mặt buồn ngủ
  if (limDim) phat(cheDoZero ? "gd_quet_radar" : "sleepy", false);
  else        phat(cheDoZero ? "gd_san_sang" : "0", false);
}
