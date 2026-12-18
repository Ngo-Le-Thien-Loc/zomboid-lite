import pygame
import math
import random
from settings import *

class MeleeSlash(pygame.sprite.Sprite):
    def __init__(self, player, groups):
        super().__init__(groups) # Đưa hiệu ứng vào CameraGroup để vẽ lên màn hình
        self.player = player     # Giữ tham chiếu tới Player để vệt chém đi theo khi nhân vật di chuyển
        self.facing_angle = player.facing_angle # Lưu góc nhìn lúc bắt đầu vung dao
        
        radius = player.melee_radius # Lấy bán kính chém hiện tại của Player (mặc định 110px)
        # Tạo bề mặt ảnh vuông (220x220) hỗ trợ kênh trong suốt (SRCALPHA)
        self.image = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        
        # Khởi tạo danh sách đỉnh đa giác, bắt đầu từ tâm của bề mặt ảnh
        points = [(radius, radius)]
        
        # Nếu có perk Whirlwind thì quét từ -180 đến 180 độ, ngược lại quét từ -70 đến 70 độ (140 độ)
        scan_range = 180 if player.perk_whirlwind else 70
        for angle in range(-scan_range, scan_range + 1, 5): # Bước nhảy 5 độ giúp đường cong mượt
            rad = math.radians(angle) # Đổi từ Độ sang Radian để dùng hàm lượng giác
            x = radius + math.cos(rad) * radius # Hoành độ điểm trên cung tròn
            y = radius + math.sin(rad) * radius # Tung độ điểm trên cung tròn
            points.append((x, y)) # Đưa điểm vừa tính vào danh sách đỉnh
            
        # Nối tất cả các điểm thành hình quạt màu vàng (255, 255, 0) với độ đục 150/255
        pygame.draw.polygon(self.image, (255, 255, 0, 150), points)
        # Xoay bề mặt hình quạt theo hướng nhân vật đang nhìn
        self.image = pygame.transform.rotate(self.image, self.facing_angle)
        self.rect = self.image.get_rect()
        self.spawn_time = pygame.time.get_ticks() # Ghi nhận mốc thời gian sinh ra

    def update(self, dt, world_mouse_pos=None):
        # Đẩy tâm hình quạt nhô ra phía trước mặt nhân vật 35 pixel
        offset_x = math.cos(math.radians(self.facing_angle)) * 35
        offset_y = -math.sin(math.radians(self.facing_angle)) * 35
        self.rect.center = (self.player.hitbox.centerx + offset_x, self.player.hitbox.centery + offset_y)
        
        # Tự hủy sau 150 mili-giây (0.15 giây)
        if pygame.time.get_ticks() - self.spawn_time > 150:
            self.kill()

class Explosion(pygame.sprite.Sprite):
    def __init__(self, pos, groups):
        super().__init__(groups)
        self.image = pygame.Surface((240, 240), pygame.SRCALPHA)
        # Vẽ 3 hình tròn đồng tâm tại tọa độ (120, 120) với bán kính giảm dần tạo hiệu ứng tâm chấn
        pygame.draw.circle(self.image, (200, 50, 0, 100), (120, 120), 120)   # Vòng ngoài đỏ mờ
        pygame.draw.circle(self.image, (255, 120, 0, 180), (120, 120), 80)   # Vòng giữa cam
        pygame.draw.circle(self.image, (255, 255, 200, 255), (120, 120), 40) # Lõi trắng sáng
        self.rect = self.image.get_rect(center=pos) # Đặt tâm vụ nổ tại vị trí trỏ chuột
        self.spawn_time = pygame.time.get_ticks()

    def update(self, dt, world_mouse_pos=None):
        if pygame.time.get_ticks() - self.spawn_time > 300: # Tồn tại 0.3 giây rồi biến mất
            self.kill()

class Particle(pygame.sprite.Sprite):
    def __init__(self, pos, color, groups):
        super().__init__(groups)
        self.image = pygame.Surface((4, 4)) # Hạt máu kích thước 4x4 pixel
        self.image.fill(color)
        self.rect = self.image.get_rect(center=pos)
        self.pos = pygame.math.Vector2(pos)
        
        # Sinh vector hướng bay ngẫu nhiên 360 độ
        dir_x, dir_y = random.uniform(-1, 1), random.uniform(-1, 1)
        self.velocity = pygame.math.Vector2(dir_x, dir_y)
        if self.velocity.magnitude() != 0: 
            self.velocity = self.velocity.normalize() # Chuẩn hóa độ dài vector về 1
        
        self.speed = random.randint(100, 300)    # Tốc độ văng ngẫu nhiên
        self.lifetime = random.randint(150, 300) # Thời gian tồn tại ngẫu nhiên từ 0.15s đến 0.3s
        self.spawn_time = pygame.time.get_ticks()

    def update(self, dt, world_mouse_pos=None):
        self.pos += self.velocity * self.speed * dt # Cập nhật vị trí hạt theo thời gian thực
        self.rect.center = self.pos
        if pygame.time.get_ticks() - self.spawn_time > self.lifetime:
            self.kill()