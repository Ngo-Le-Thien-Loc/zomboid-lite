# Zomboid Lite - RPG Survival

Game bắn zombie sinh tồn 2D góc nhìn từ trên xuống (Top-Down), viết bằng Python và Pygame. Toàn bộ đồ họa và hiệu ứng đều được vẽ trực tiếp bằng code.

## Tính năng chính
- **Bản đồ rừng mở rộng (2400×1800)** với camera bám theo nhân vật và hiệu ứng rung màn hình.
- **3 loại Zombie theo thời gian sống sót:** Zombie thường, Runner chạy nhanh (sau 60 giây) và Spitter bắn axit tầm xa (sau 120 giây).
- **Hệ thống lên cấp & 10 nâng cấp (RPG):** Gồm 6 nâng cấp chỉ số và 4 Perk đặc biệt (*Piercing Rounds*, *Bouncy Bullets*, *Multishot*, *Whirlwind*).
- **Vật phẩm hỗ trợ:** Hộp hồi máu và bom nổ diện rộng xuất hiện định kỳ trên bản đồ.

## Phím điều khiển
- `W`, `A`, `S`, `D`: Di chuyển
- `Chuột trái`: Bắn súng theo hướng trỏ chuột / Chọn thẻ nâng cấp khi lên cấp
- `Space`: Bắt đầu game (ở Menu) / Chém dao cận chiến (trong game)
- `E`: Ném bom tại vị trí trỏ chuột
- `R`: Chơi lại khi Game Over

## Cách cài đặt và chạy game
1. Cài đặt thư viện:
   ```bash
   pip install -r requirements.txt
   ```
2. Chạy game:
   ```bash
   python main.py
   ```