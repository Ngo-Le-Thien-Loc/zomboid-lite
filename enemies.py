import pygame
import math
from settings import *

class BaseEnemy(pygame.sprite.Sprite):
    def __init__(self, x, y, groups, obstacle_sprites, player):
        super().__init__(groups)
        self.obstacle_sprites = obstacle_sprites
        self.player = player # Giữ tham chiếu tới Player để liên tục định vị mục tiêu
        self.pos = pygame.math.Vector2(x, y)
        self.direction = pygame.math.Vector2()
        self.last_attack_time = 0

    def move_with_collision(self, dt):
        # Thuật toán trượt tường (Sliding Collision) dùng chung cho mọi loại Zombie
        self.pos.x += self.direction.x * self.speed * dt
        self.hitbox.centerx = round(self.pos.x)
        for sprite in self.obstacle_sprites:
            if sprite.rect.colliderect(self.hitbox):
                if self.direction.x > 0: self.hitbox.right = sprite.rect.left
                if self.direction.x < 0: self.hitbox.left = sprite.rect.right
                self.pos.x = self.hitbox.centerx

        self.pos.y += self.direction.y * self.speed * dt
        self.hitbox.centery = round(self.pos.y)
        for sprite in self.obstacle_sprites:
            if sprite.rect.colliderect(self.hitbox):
                if self.direction.y > 0: self.hitbox.bottom = sprite.rect.top
                if self.direction.y < 0: self.hitbox.top = sprite.rect.bottom
                self.pos.y = self.hitbox.centery
                
    def rotate_towards_player(self):
        # Xoay hình ảnh Zombie hướng theo vector di chuyển về phía Player
        angle = math.degrees(math.atan2(-self.direction.y, self.direction.x))
        self.image = pygame.transform.rotate(self.base_image, angle)
        self.rect = self.image.get_rect(center=self.hitbox.center)

class NormalZombie(BaseEnemy):
    def __init__(self, x, y, groups, obstacle_sprites, player):
        super().__init__(x, y, groups, obstacle_sprites, player)
        self.base_image = pygame.Surface((40, 40), pygame.SRCALPHA)
        pygame.draw.rect(self.base_image, CLOTHES_RAG, (10, 10, 16, 20), border_radius=4)
        pygame.draw.rect(self.base_image, ZOMBIE_SKIN, (18, 8, 14, 6), border_radius=2)
        pygame.draw.rect(self.base_image, ZOMBIE_SKIN, (18, 26, 14, 6), border_radius=2)
        pygame.draw.circle(self.base_image, ZOMBIE_SKIN, (16, 20), 8)
        self.image = self.base_image.copy()
        
        self.hitbox = pygame.Rect(x, y, 28, 28)
        self.hitbox.center = (x, y)
        self.rect = self.image.get_rect(center=self.hitbox.center)
        
        self.speed = 75
        self.max_health = 100
        self.health = 100
        self.damage = 15
        self.exp_reward = 10 # Lượng kinh nghiệm rơi ra khi bị tiêu diệt

    def update(self, dt, world_mouse_pos=None): 
        enemy_vec = pygame.math.Vector2(self.hitbox.center)
        player_vec = pygame.math.Vector2(self.player.hitbox.center)
        distance = (player_vec - enemy_vec).magnitude() # Khoảng cách Euclid tới Player
        if distance > 0: 
            self.direction = (player_vec - enemy_vec).normalize() 
        if distance > TILE_SIZE / 2: 
            self.move_with_collision(dt)
        self.rotate_towards_player()

class RunnerZombie(BaseEnemy):
    def __init__(self, x, y, groups, obstacle_sprites, player):
        super().__init__(x, y, groups, obstacle_sprites, player)
        self.base_image = pygame.Surface((32, 32), pygame.SRCALPHA)
        pygame.draw.rect(self.base_image, (60, 20, 20), (8, 8, 12, 16), border_radius=3)
        pygame.draw.rect(self.base_image, (200, 50, 50), (14, 6, 10, 4), border_radius=2)
        pygame.draw.rect(self.base_image, (200, 50, 50), (14, 22, 10, 4), border_radius=2)
        pygame.draw.circle(self.base_image, (200, 50, 50), (12, 16), 6)
        self.image = self.base_image.copy()
        
        self.hitbox = pygame.Rect(x, y, 22, 22) # Hitbox nhỏ hơn giúp luồn lách tốt hơn
        self.hitbox.center = (x, y)
        self.rect = self.image.get_rect(center=self.hitbox.center)
        
        self.speed = 150 # Tốc độ gấp đôi Zombie thường
        self.max_health = 40 # Máu giấy
        self.health = 40
        self.damage = 10
        self.exp_reward = 15

    def update(self, dt, world_mouse_pos=None): 
        enemy_vec = pygame.math.Vector2(self.hitbox.center)
        player_vec = pygame.math.Vector2(self.player.hitbox.center)
        distance = (player_vec - enemy_vec).magnitude() 
        if distance > 0: 
            self.direction = (player_vec - enemy_vec).normalize() 
        if distance > TILE_SIZE / 2: 
            self.move_with_collision(dt)
        self.rotate_towards_player()

class SpitterZombie(BaseEnemy):
    def __init__(self, x, y, groups, obstacle_sprites, player, action_callbacks):
        super().__init__(x, y, groups, obstacle_sprites, player)
        self.base_image = pygame.Surface((44, 44), pygame.SRCALPHA)
        pygame.draw.rect(self.base_image, (80, 80, 30), (10, 10, 22, 24), border_radius=8)
        pygame.draw.circle(self.base_image, (150, 255, 50), (18, 22), 10)
        self.image = self.base_image.copy()
        
        self.hitbox = pygame.Rect(x, y, 32, 32)
        self.hitbox.center = (x, y)
        self.rect = self.image.get_rect(center=self.hitbox.center)
        
        self.speed = 40 
        self.max_health = 250 
        self.health = 250
        self.damage = 15 
        self.exp_reward = 30
        
        self.shoot_acid = action_callbacks['enemy_shoot'] # Callback gọi hàm tạo AcidBullet ở main.py
        self.last_shoot_time = 0

    def update(self, dt, world_mouse_pos=None): 
        enemy_vec = pygame.math.Vector2(self.hitbox.center)
        player_vec = pygame.math.Vector2(self.player.hitbox.center)
        distance = (player_vec - enemy_vec).magnitude() 
        if distance > 0: 
            self.direction = (player_vec - enemy_vec).normalize() 
            
        # Nếu ngoài tầm bắn (lớn hơn 250px) thì di chuyển lại gần
        if distance > 250: 
            self.move_with_collision(dt)
        else:
            # Khi đã vào tầm 250px: Đứng yên và bắn axit mỗi 2000ms (2 giây)
            current_time = pygame.time.get_ticks()
            if current_time - self.last_shoot_time > 2000:
                self.last_shoot_time = current_time
                self.shoot_acid(self.hitbox.center, self.direction)
                
        self.rotate_towards_player()