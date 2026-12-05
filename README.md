# SAO_FAKE_DON-T_DOWNLOAD — Bảng Phân Công Nhiệm Vụ

## Mảng A — Lõi Gameplay, Chiến Đấu & Dữ Liệu (`src/core/`, `src/entities/`, `data/`)
**Phụ trách:** `@diabluuuu`

| Mã | Nhiệm vụ | Mô tả & File liên quan | Nhánh Git | Trạng thái |
| :--- | :--- | :--- | :--- | :--- |
| **A1** | Khung game & Lưu/Tải | Vòng lặp chính, trạng thái (`MENU`, `PLAYING`, `PAUSE`, `GAMEOVER`), lưu/tải `data/save.json` (`src/core/game.py`) | `a1-khung-game` | [ ] Chưa xong |
| **A2** | Nhân vật & Chỉ số | Chỉ số `HP, MP, ATK, DEF, Level, EXP, Gold` và túi đồ (`src/entities/player.py`) | `a2-nhan-vat` | [ ] Chưa xong |
| **A3** | Hệ thống Chiến đấu | Đánh thường theo hướng nhìn, kỹ năng, tính sát thương, hồi chiêu (`src/entities/player.py`) | `a3-chien-dau` | [ ] Chưa xong |
| **A4** | Quái vật & Boss | AI quái tuần tra/đuổi theo người chơi, rớt đồ, Boss cuối màn (`src/entities/enemy.py`) | `a4-quai-boss` | [ ] Chưa xong |
| **A5** | Dữ liệu cân bằng | File thông số vật phẩm và quái vật (`data/items.json`, `data/enemies.json`) | `a5-du-lieu` | [ ] Chưa xong |

---

## Mảng B — Bản Đồ, Giao Diện & Kiểm Thử (`src/world/`, `src/ui/`, `assets/`)
**Phụ trách:** Bạn làm chung

| Mã | Nhiệm vụ | Mô tả & File liên quan | Nhánh Git | Trạng thái |
| :--- | :--- | :--- | :--- | :--- |
| **B1** | Bản đồ & Chuyển cảnh | Vẽ các map (`data/map_01.json`, `map_02.json`), cổng qua màn, va chạm (`src/world/tilemap.py`) | `b1-ban-do` | [ ] Chưa xong |
| **B2** | NPC & Cửa hàng | Hội thoại tương tác, nhận nhiệm vụ, mua bán đồ (`src/world/` hoặc `src/entities/npc.py`) | `b2-npc-shop` | [ ] Chưa xong |
| **B3** | Giao diện (HUD & Menu) | Thanh `HP/MP/EXP`, màn hình Menu, Pause, Game Over, bảng túi đồ (`src/ui/hud.py`) | `b3-giao-dien` | [ ] Chưa xong |
| **B4** | Sprite & Âm thanh | Ảnh pixel nhân vật/quái/map, animation đứng/chạy/chém, nhạc nền (`assets/`) | `b4-sprite-am-thanh` | [ ] Chưa xong |
| **B5** | Kiểm thử & Ghép bản | Test toàn bộ luồng chơi từ đầu đến khi hạ Boss, báo bug qua GitHub Issues | `b5-kiem-thu` | [ ] Chưa xong |
