import pygame
import random
from settings import *
from items import Tree, Utility
from enemies import NormalZombie, RunnerZombie, SpitterZombie
from player import Player

class Spawner:
    def __init__(self, groups, callbacks):
        # Giải nén từ điển các nhóm Sprite và hàm Callback từ main.py
        self.visible = groups['visible']
        self.obstacles = groups['obstacle']
        self.utilities = groups['utility']
        self.zombies = groups['zombie']
        self.callbacks = callbacks
        self.player = None
        
        self.last_zombie_spawn = 0
        self.last_health_spawn = 0
        self.last_bomb_spawn = 0

    def reset_timers(self, current_time):
        # Đồng bộ lại toàn bộ đồng hồ đếm giờ khi người chơi nhấn Restart
        self.last_zombie_spawn = current_time
        self.last_health_spawn = current_time
        self.last_bomb_spawn = current_time

    def get_empty_position(self):
        # Vòng lặp thử - sai tìm ô đất trống không bị cây đè lên
        while True:
            col = random.randint(1, (MAP_WIDTH // TILE_SIZE) - 2)
            row = random.randint(1, (MAP_HEIGHT // TILE_SIZE) - 2)
            x, y = col * TILE_SIZE, row * TILE_SIZE
            test_rect = pygame.Rect(x, y, TILE_SIZE, TILE_SIZE)
            hit_wall = False
            for wall in self.obstacles:
                if wall.rect.colliderect(test_rect):
                    hit_wall = True
                    break
            if not hit_wall: 
                return x, y

    def create_map(self):
        cols, rows = MAP_WIDTH // TILE_SIZE, MAP_HEIGHT // TILE_SIZE
        p_col, p_row = cols // 2, rows // 2 # Tọa độ ô chính giữa bản đồ
        
        # Khởi tạo Player tại tâm bản đồ
        self.player = Player(p_col * TILE_SIZE, p_row * TILE_SIZE, [self.visible], self.obstacles, self.callbacks)

        for row in range(rows):
            for col in range(cols):
                x, y = col * TILE_SIZE, row * TILE_SIZE
                # Trồng cây kín 4 cạnh viền bản đồ để chặn người chơi đi ra ngoài
                if row == 0 or row == rows - 1 or col == 0 or col == cols - 1:
                    Tree(x, y, [self.visible, self.obstacles])
                    continue 
                # Chừa vùng trống an toàn 3x3 ô xung quanh vị trí xuất phát của Player
                if abs(row - p_row) <= 1 and abs(col - p_col) <= 1:
                    continue 
                
                # Rải ngẫu nhiên 8% cây cối và 1% Zombie khởi đầu
                rand_val = random.random()
                if rand_val < 0.08: 
                    Tree(x, y, [self.visible, self.obstacles])
                elif rand_val < 0.09: 
                    NormalZombie(x, y, [self.visible, self.zombies], self.obstacles, self.player)
        
        return self.player

    def spawn_entities_over_time(self, current_time, start_time):
        survive_time = (current_time - start_time) // 1000 # Số giây đã sống sót
        
        # Công thức ép độ khó: Khởi đầu 2500ms/con, mỗi giây giảm 25ms, chạm đáy ở 400ms/con
        zombie_spawn_delay = max(400, 2500 - (survive_time * 25))
        if current_time - self.last_zombie_spawn >= zombie_spawn_delay:
            self.last_zombie_spawn = current_time
            x, y = self.get_empty_position()
            chance = random.random()
            
            # Giai đoạn 1 (dưới 60 giây): Chỉ sinh Zombie thường
            if survive_time < 60: 
                NormalZombie(x, y, [self.visible, self.zombies], self.obstacles, self.player)
            # Giai đoạn 2 (60 đến 120 giây): 70% Thường, 30% Runner
            elif survive_time < 120: 
                if chance < 0.7: NormalZombie(x, y, [self.visible, self.zombies], self.obstacles, self.player)
                else: RunnerZombie(x, y, [self.visible, self.zombies], self.obstacles, self.player)
            # Giai đoạn 3 (trên 120 giây): 50% Thường, 30% Runner, 20% Spitter
            else: 
                if chance < 0.5: NormalZombie(x, y, [self.visible, self.zombies], self.obstacles, self.player)
                elif chance < 0.8: RunnerZombie(x, y, [self.visible, self.zombies], self.obstacles, self.player)
                else: SpitterZombie(x, y, [self.visible, self.zombies], self.obstacles, self.player, self.callbacks)

        # Sinh hộp máu cố định mỗi 15.000ms (15 giây)
        if current_time - self.last_health_spawn >= 15000:
            self.last_health_spawn = current_time
            x, y = self.get_empty_position()
            Utility(x, y, 'health', [self.visible, self.utilities])

        # Sinh bom cố định mỗi 25.000ms (25 giây)
        if current_time - self.last_bomb_spawn >= 25000:
            self.last_bomb_spawn = current_time
            x, y = self.get_empty_position()
            Utility(x, y, 'bomb', [self.visible, self.utilities])