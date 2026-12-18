import pygame
import math
from settings import *

class Tree(pygame.sprite.Sprite):
    def __init__(self, x, y, groups):
        super().__init__(groups)
        self.image = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
        pygame.draw.circle(self.image, TREE_TRUNK, (20, 20), 8)        # Gốc cây ở tâm ô (20, 20)
        pygame.draw.circle(self.image, TREE_LEAVES, (20, 20), 18)      # Tán lá chính bán kính 18
        pygame.draw.circle(self.image, (40, 100, 40), (16, 16), 10)    # Tán lá phụ lệch góc trên trái tạo khối 3D
        self.rect = self.image.get_rect(topleft=(x, y))                # Khung va chạm vừa khít ô lưới 40x40

class Utility(pygame.sprite.Sprite):
    def __init__(self, x, y, item_type, groups):
        super().__init__(groups)
        self.item_type = item_type # Nhận giá trị 'health' hoặc 'bomb'
        self.image = pygame.Surface((30, 30), pygame.SRCALPHA)
        
        if self.item_type == 'health':
            pygame.draw.rect(self.image, WHITE, (5, 5, 20, 20), border_radius=4) # Vỏ hộp trắng bo góc
            pygame.draw.rect(self.image, RED, (13, 8, 4, 14)) # Nét dọc chữ thập đỏ
            pygame.draw.rect(self.image, RED, (8, 13, 14, 4)) # Nét ngang chữ thập đỏ
        elif self.item_type == 'bomb':
            pygame.draw.circle(self.image, (30, 60, 30), (15, 17), 10)          # Thân lựu đạn tròn
            pygame.draw.rect(self.image, (200, 200, 200), (12, 4, 6, 6))        # Chốt mìn màu bạc
            pygame.draw.line(self.image, (255, 200, 0), (9, 16), (21, 16), 3)   # Đai vàng ngang thân
            
        # Đặt tâm vật phẩm (30x30) vào đúng tâm của ô lưới (40x40)
        self.rect = self.image.get_rect(center=(x + TILE_SIZE//2, y + TILE_SIZE//2))

class Bullet(pygame.sprite.Sprite):
    def __init__(self, pos, direction, speed, damage, is_piercing, is_bouncy, groups):
        super().__init__(groups)
        self.image = pygame.Surface((14, 6), pygame.SRCALPHA)
        # Đạn chuyển sang màu tím hồng nếu sở hữu Perk xuyên thấu hoặc nảy tường
        color = (255, 100, 255) if is_piercing or is_bouncy else (255, 200, 0)
        pygame.draw.rect(self.image, color, (0, 0, 14, 6), border_radius=3)
        
        # Tính góc xoay của viên đạn dựa trên vector hướng bay
        angle = math.degrees(math.atan2(-direction.y, direction.x))
        self.image = pygame.transform.rotate(self.image, angle)
        self.rect = self.image.get_rect(center=pos)
        self.pos = pygame.math.Vector2(self.rect.center) # Lưu tọa độ số thực để tính bước nhảy chính xác
        
        self.direction = direction
        self.speed = speed 
        self.damage = damage 
        self.is_piercing = is_piercing
        self.is_bouncy = is_bouncy
        
        # Danh sách lưu các con Zombie đã bị viên đạn này xuyên qua
        self.pierced_enemies = [] 
        # Số lần nảy tường còn lại (3 lần nếu có perk_bouncy, 0 nếu không có)
        self.bounces_left = 3 if self.is_bouncy else 0

    def update(self, dt, world_mouse_pos=None):
        self.pos += self.direction * self.speed * dt
        self.rect.center = self.pos
        # Tự xóa khi bay vượt quá ranh giới bản đồ 50 pixel để giải phóng RAM
        if (self.rect.x < -50 or self.rect.x > MAP_WIDTH + 50 or 
            self.rect.y < -50 or self.rect.y > MAP_HEIGHT + 50):
            self.kill()

class AcidBullet(pygame.sprite.Sprite):
    def __init__(self, pos, direction, groups):
        super().__init__(groups)
        self.image = pygame.Surface((12, 12), pygame.SRCALPHA)
        pygame.draw.circle(self.image, (150, 255, 50), (6, 6), 6) # Viên axit tròn màu xanh chuối
        self.rect = self.image.get_rect(center=pos)
        self.pos = pygame.math.Vector2(self.rect.center)
        self.direction = direction
        self.speed = 250 # Bay chậm hơn đạn súng (600) để người chơi kịp nhìn và né
        self.damage = 15

    def update(self, dt, world_mouse_pos=None):
        self.pos += self.direction * self.speed * dt
        self.rect.center = self.pos
        if (self.rect.x < -50 or self.rect.x > MAP_WIDTH + 50 or 
            self.rect.y < -50 or self.rect.y > MAP_HEIGHT + 50):
            self.kill()