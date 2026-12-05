# SAO_FAKE_DON-T_DOWNLOAD — Bảng Phân Công Nhiệm Vụ

> **Định hướng game:** RPG 2D lấy cảm hứng từ **Sword Art Online (SAO)** kết hợp cơ chế **Roguelike + Gacha**:
> - **Chết mất sạch (Permadeath):** Khi `HP <= 0`, mất toàn bộ trang bị, vật phẩm, vàng (`Gold`) và cấp độ (`Level`) của lượt chơi hiện tại.
> - **Lưu vĩnh viễn (Meta Gacha):** Giữ nguyên `Gems` và bộ sưu tập **Charm** đã quay trúng (tối đa gắn 3 Charm cùng lúc).
> - **Thế giới 3 khu vực:** Làng an toàn (`map_town`) $\rightarrow$ Rừng farm quái (`map_forest`) $\rightarrow$ Dungeon & Phòng Boss (`map_dungeon_01`).

---

## Mảng A — Lõi Gameplay, Chiến Đấu, Gacha & Dữ Liệu (`src/core/`, `src/entities/`, `data/`)
**Phụ trách:** `@diabluuuu`

| Mã | Nhiệm vụ | Mô tả & File liên quan | Nhánh Git | Trạng thái |
| :--- | :--- | :--- | :--- | :--- |
| **A1** | Khung game & Lưu/Tải 2 lớp | Vòng lặp chính, trạng thái (`MENU`, `PLAYING`, `PAUSE`, `GAMEOVER`), Fullscreen `F11`; lưu tách 2 lớp trong `data/save.json`: `"meta"` (Gems, Charms - giữ vĩnh viễn) và `"run"` (vị trí, đồ, level - tự xóa sạch khi chết) (`src/core/game.py`, `src/settings.py`) | `a1-khung-game` | [ ] Đang làm |
| **A2** | Nhân vật, Chỉ số & Charm | Chỉ số `HP, MP, ATK, DEF, Level, EXP, Gold`, túi đồ và hàm kích hoạt buff từ tối đa 3 Charm đang gắn (`src/entities/player.py`) | `a2-nhan-vat` | [ ] Chưa xong |
| **A3** | Chiến đấu (Kiếm kỹ SAO) | Đánh thường cận chiến theo hướng nhìn, kỹ năng Sword Skill tiêu hao MP, tính sát thương, hồi chiêu và i-frame (`src/entities/player.py`) | `a3-chien-dau` | [ ] Chưa xong |
| **A4** | Quái Bãi Farm & Boss Tầng | AI quái thường ở khu rừng (tuần tra, đuổi theo, rớt Gold & EXP) và Floor Boss trong Dungeon có 2 giai đoạn đánh, rớt Gems (`src/entities/enemy.py`) | `a4-quai-boss` | [ ] Chưa xong |
| **A5** | Hệ thống Gacha & Dữ liệu | Logic quay Gacha Charm theo tỷ lệ hiếm (R/SR/SSR) bằng Gems; file dữ liệu cân bằng (`data/items.json`, `data/enemies.json`, `data/charms.json`) | `a5-gacha-du-lieu` | [ ] Chưa xong |

---

## Mảng B — Làng, Rừng Farm, Dungeon, Giao Diện & Kiểm Thử (`src/world/`, `src/ui/`, `assets/`)
**Phụ trách:** Thành viên B

| Mã | Nhiệm vụ | Mô tả & File liên quan | Nhánh Git | Trạng thái |
| :--- | :--- | :--- | :--- | :--- |
| **B1** | Map Làng, Rừng & Dungeon | Thiết kế map Làng an toàn (`data/map_town.json`), Khu rừng farm quái (`data/map_forest.json`) và các tầng Dungeon (`data/map_dungeon_01.json`); cổng dịch chuyển giữa các khu vực (`src/world/tilemap.py`) | `b1-ban-do` | [ ] Chưa xong |
| **B2** | NPC Làng & Trụ Gacha | Đặt NPC thương nhân trong Làng (mua bán đồ bằng Gold trong trận) và NPC/Trụ Gacha (dùng Gems quay & gắn tối đa 3 Charm) (`src/world/npc.py`) | `b2-npc-gacha` | [ ] Chưa xong |
| **B3** | Giao diện HUD & Bảng Charm | Vẽ thanh `HP/MP/EXP`, số `Gold`, `Gems` và **3 ô Charm** đang gắn; bảng túi đồ (`I`/`Tab`) và màn hình Menu/GameOver (`src/ui/hud.py`) | `b3-giao-dien` | [ ] Chưa xong |
| **B4** | Sprite & Âm thanh chủ đề SAO | Ảnh pixel nhân vật, quái rừng, Boss, gạch nền Làng/Rừng/Dungeon vào `assets/sprites/`, animation chém kiếm và nhạc nền/SFX (`assets/`) | `b4-sprite-am-thanh` | [ ] Chưa xong |
| **B5** | Kiểm thử & Ghép bản | Test toàn bộ vòng lặp (Làng $\rightarrow$ Rừng farm $\rightarrow$ Dungeon hạ Boss $\rightarrow$ chết mất đồ $\rightarrow$ quay Gacha Charm $\rightarrow$ chơi lại), báo bug qua GitHub Issues | `b5-kiem-thu` | [ ] Chưa xong |
