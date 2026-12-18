import pygame
import math
from settings import *

class Player(pygame.sprite.Sprite):
    def __init__(self, x, y, groups, obstacle_sprites, action_callbacks):
        super().__init__(groups)
        # Vẽ hình ảnh gốc (base_image) hướng mặt sang phải (góc 0 độ)
        self.base_image = pygame.Surface((40, 40), pygame.SRCALPHA)
        pygame.draw.rect(self.base_image, CLOTHES_BLUE, (10, 10, 16, 20), border_radius=6) # Thân áo
        pygame.draw.rect(self.base_image, GUN_COLOR, (20, 22, 18, 6))                      # Khẩu súng bên tay phải
        pygame.draw.circle(self.base_image, SKIN_COLOR, (24, 12), 4)                       # Bàn tay trái
        pygame.draw.circle(self.base_image, SKIN_COLOR, (28, 25), 4)                       # Bàn tay phải cầm súng
        pygame.draw.circle(self.base_image, SKIN_COLOR, (16, 20), 8)                       # Đầu nhân vật
        pygame.draw.rect(self.base_image, (70, 40, 20), (4, 12, 6, 16), border_radius=3)   # Balo sau lưng
        self.image = self.base_image.copy() # Bề mặt dùng để hiển thị thực tế sau khi xoay
        
        # Tách riêng Hitbox vật lý (28x28) nhỏ hơn ô lưới (40x40) và KHÔNG BAO GIỜ XOAY
        self.hitbox = pygame.Rect(x, y, 28, 28) 
        self.hitbox.center = (x, y)
        # Rect hiển thị luôn bám theo tâm của Hitbox
        self.rect = self.image.get_rect(center=self.hitbox.center) 
        self.pos = pygame.math.Vector2(self.hitbox.center)
        self.direction = pygame.math.Vector2(0, 0)
        self.facing_angle = 0 
        self.obstacle_sprites = obstacle_sprites # Danh sách các gốc cây để kiểm tra va chạm
        
        # Khởi tạo chỉ số gốc
        self.max_health = 100
        self.health = 100
        self.speed = 180 
        self.gun_damage = 35
        self.gun_speed = 600
        self.fire_rate = 350 # Khoảng nghỉ giữa 2 phát bắn (350 mili-giây)
        self.melee_damage = 50
        self.melee_radius = 110
        self.bombs = 1
        
        # Trạng thái các Perk đặc biệt (Mặc định tắt)
        self.perk_piercing = False 
        self.perk_bouncy = False   
        self.perk_multishot = False 
        self.perk_whirlwind = False 

        self.last_action_time = 0 
        # Lưu các hàm điều phối được truyền từ main.py sang
        self.create_bullet = action_callbacks['shoot']
        self.trigger_melee = action_callbacks['melee']
        self.trigger_bomb = action_callbacks['bomb']

    def input(self, world_mouse_pos):
        keys = pygame.key.get_pressed()
        mouse = pygame.mouse.get_pressed()
        
        # Thu nhận hướng đi: Phím D (+1) trừ phím A (-1), Phím S (+1) trừ phím W (-1)
        self.direction.x = int(keys[pygame.K_d]) - int(keys[pygame.K_a])
        self.direction.y = int(keys[pygame.K_s]) - int(keys[pygame.K_w])
        # Chuẩn hóa vector để đi chéo không bị nhanh hơn đi thẳng
        if self.direction.magnitude() != 0: 
            self.direction = self.direction.normalize()

        current_time = pygame.time.get_ticks()
        
        # Xử lý bắn súng (Chuột trái: mouse[0])
        if mouse[0] and current_time - self.last_action_time >= self.fire_rate: 
            self.last_action_time = current_time
            # Tính vị trí đầu nòng súng cách tâm nhân vật 18px theo hướng nhìn
            gun_offset_x = math.cos(math.radians(self.facing_angle)) * 18
            gun_offset_y = -math.sin(math.radians(self.facing_angle)) * 18
            muzzle_pos = (self.rect.centerx + gun_offset_x, self.rect.centery + gun_offset_y)
            
            # Vector hướng đạn từ đầu nòng súng tới vị trí con trỏ chuột trên bản đồ
            bullet_dir = pygame.math.Vector2(world_mouse_pos[0] - muzzle_pos[0], world_mouse_pos[1] - muzzle_pos[1])
            if bullet_dir.magnitude() != 0: 
                bullet_dir = bullet_dir.normalize()
            
            # Nếu có Perk Multishot: Bắn 3 viên lệch nhau 15 độ
            if self.perk_multishot:
                base_angle = math.degrees(math.atan2(-bullet_dir.y, bullet_dir.x))
                for angle_offset in [-15, 0, 15]:
                    new_rad = math.radians(base_angle + angle_offset)
                    new_dir = pygame.math.Vector2(math.cos(new_rad), -math.sin(new_rad))
                    self.create_bullet(muzzle_pos, new_dir, self.gun_speed, self.gun_damage, self.perk_piercing, self.perk_bouncy)
            else:
                self.create_bullet(muzzle_pos, bullet_dir, self.gun_speed, self.gun_damage, self.perk_piercing, self.perk_bouncy)
            
        # Xử lý chém dao (Phím Space, hồi chiêu 500ms)
        elif keys[pygame.K_SPACE] and current_time - self.last_action_time >= 500: 
            self.last_action_time = current_time
            self.trigger_melee(self)
            
        # Xử lý ném bom (Phím E, hồi chiêu 1000ms)
        elif keys[pygame.K_e] and current_time - self.last_action_time >= 1000:
            if self.bombs > 0:
                self.last_action_time = current_time
                self.bombs -= 1
                self.trigger_bomb(world_mouse_pos)

    def move(self, dt):
        # Bước 1: Di chuyển và xử lý va chạm trên trục ngang (X)
        self.pos.x += self.direction.x * self.speed * dt
        self.hitbox.centerx = round(self.pos.x)
        self.collision('horizontal')

        # Bước 2: Di chuyển và xử lý va chạm trên trục dọc (Y)
        self.pos.y += self.direction.y * self.speed * dt
        self.hitbox.centery = round(self.pos.y)
        self.collision('vertical')
        
        # Bước 3: Cập nhật khung vẽ ảnh theo đúng vị trí Hitbox vừa tính xong
        self.rect.center = self.hitbox.center

    def collision(self, direction):
        if direction == 'horizontal':
            for sprite in self.obstacle_sprites:
                if sprite.rect.colliderect(self.hitbox):
                    if self.direction.x > 0: self.hitbox.right = sprite.rect.left # Chạm mặt trái của cây
                    if self.direction.x < 0: self.hitbox.left = sprite.rect.right # Chạm mặt phải của cây
                    self.pos.x = self.hitbox.centerx # Cập nhật lại tọa độ thực
        if direction == 'vertical':
            for sprite in self.obstacle_sprites:
                if sprite.rect.colliderect(self.hitbox):
                    if self.direction.y > 0: self.hitbox.bottom = sprite.rect.top # Chạm mặt trên của cây
                    if self.direction.y < 0: self.hitbox.top = sprite.rect.bottom # Chạm mặt dưới của cây
                    self.pos.y = self.hitbox.centery

    def update(self, dt, world_mouse_pos):
        self.input(world_mouse_pos)
        self.move(dt)
        # Tính góc từ tâm nhân vật đến con trỏ chuột (trục Y thêm dấu âm vì hệ tọa độ màn hình ngược với toán học)
        canh_x = world_mouse_pos[0] - self.rect.centerx
        canh_y = world_mouse_pos[1] - self.rect.centery
        self.facing_angle = math.degrees(math.atan2(-canh_y, canh_x))
        
        # Luôn xoay từ ảnh gốc (base_image) để không bị vỡ hạt ảnh sau nhiều lần xoay
        self.image = pygame.transform.rotate(self.base_image, self.facing_angle)
        self.rect = self.image.get_rect(center=self.hitbox.center)