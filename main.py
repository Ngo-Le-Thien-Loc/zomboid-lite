import pygame
import sys
import random
import math
from settings import *
from upgrades import ALL_UPGRADES
from items import Bullet, AcidBullet
from vfx import MeleeSlash, Explosion, Particle
from spawner import Spawner

class CameraGroup(pygame.sprite.Group):
    def __init__(self):
        super().__init__()
        self.display_surface = pygame.display.get_surface()
        self.offset = pygame.math.Vector2()
        self.shake_duration = 0
        self.shake_intensity = 0

    def screen_shake(self, duration, intensity):
        self.shake_duration = duration   # Số khung hình bị rung
        self.shake_intensity = intensity # Biên độ lệch pixel tối đa khi rung

    def custom_draw(self, player):
        # Tính độ lệch Camera sao cho Player luôn nằm giữa cửa sổ (WIDTH//2, HEIGHT//2)
        self.offset.x = player.hitbox.centerx - (WIDTH // 2)
        self.offset.y = player.hitbox.centery - (HEIGHT // 2)

        shake_x, shake_y = 0, 0
        if self.shake_duration > 0:
            shake_x = random.randint(-self.shake_intensity, self.shake_intensity)
            shake_y = random.randint(-self.shake_intensity, self.shake_intensity)
            self.shake_duration -= 1 

        self.display_surface.fill(FOREST_GRASS) 
        
        # Chỉ vẽ các bụi cỏ nằm trong phạm vi khung nhìn màn hình để tối ưu FPS (Frustum Culling)
        for x in range(0, MAP_WIDTH, 80):
            for y in range(0, MAP_HEIGHT, 80):
                grass_x, grass_y = x - self.offset.x + shake_x, y - self.offset.y + shake_y
                if 0 <= grass_x <= WIDTH and 0 <= grass_y <= HEIGHT:
                    pygame.draw.line(self.display_surface, GRASS_DETAIL, (grass_x, grass_y), (grass_x-5, grass_y-8), 2)
                    pygame.draw.line(self.display_surface, GRASS_DETAIL, (grass_x, grass_y), (grass_x+5, grass_y-8), 2)

        # Vẽ từng thực thể đã trừ đi độ lệch Camera và cộng thêm độ rung màn hình
        for sprite in self.sprites():
            offset_pos = sprite.rect.topleft - self.offset + pygame.math.Vector2(shake_x, shake_y)
            self.display_surface.blit(sprite.image, offset_pos)

            # Kiểm tra đối tượng nào có thuộc tính máu (trừ Player) thì vẽ thanh máu nhỏ trên đầu
            if hasattr(sprite, 'health') and hasattr(sprite, 'max_health') and sprite != player:
                health_ratio = sprite.health / sprite.max_health
                bar_w, bar_h = sprite.rect.width * 0.8, 4
                bar_x, bar_y = offset_pos.x + (sprite.rect.width - bar_w)/2, offset_pos.y - 6 
                pygame.draw.rect(self.display_surface, RED, (bar_x, bar_y, bar_w, bar_h))
                pygame.draw.rect(self.display_surface, GREEN, (bar_x, bar_y, bar_w * health_ratio, bar_h))

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Zomboid Lite - RPG Survival")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("Arial", 20, bold=True)
        self.title_font = pygame.font.SysFont("Arial", 60, bold=True)
        
        self.state = 'MENU' 
        self.reset_game()

    def reset_game(self):
        self.start_time = pygame.time.get_ticks()
        self.score, self.level, self.exp, self.exp_needed = 0, 1, 0, 50
        self.available_upgrades = ALL_UPGRADES.copy() 
        self.current_choices = [] 

        self.visible_sprites = CameraGroup()   
        self.obstacle_sprites = pygame.sprite.Group()  
        self.utility_sprites = pygame.sprite.Group()
        self.bullet_sprites = pygame.sprite.Group() 
        self.enemy_bullet_sprites = pygame.sprite.Group() 
        self.zombie_sprites = pygame.sprite.Group() 
        
        groups = {'visible': self.visible_sprites, 'obstacle': self.obstacle_sprites, 'utility': self.utility_sprites, 'zombie': self.zombie_sprites}
        callbacks = {'shoot': self.create_bullet, 'melee': self.execute_melee, 'bomb': self.execute_bomb, 'enemy_shoot': self.create_enemy_bullet}
        
        self.spawner = Spawner(groups, callbacks)
        self.player = self.spawner.create_map()
        self.spawner.reset_timers(self.start_time)

    def create_bullet(self, pos, direction, speed, damage, is_piercing, is_bouncy):
        Bullet(pos, direction, speed, damage, is_piercing, is_bouncy, [self.visible_sprites, self.bullet_sprites])
        
    def create_enemy_bullet(self, pos, direction):
        AcidBullet(pos, direction, [self.visible_sprites, self.enemy_bullet_sprites])

    def execute_melee(self, player):
        MeleeSlash(player, [self.visible_sprites])
        scan_angle = 180 if player.perk_whirlwind else 70 
        
        for zombie in self.zombie_sprites:
            dist = (pygame.math.Vector2(zombie.hitbox.center) - pygame.math.Vector2(player.hitbox.center)).magnitude()
            if dist <= player.melee_radius: # Lọc bước 1: Trong bán kính tầm chém
                dx, dy = zombie.hitbox.centerx - player.hitbox.centerx, zombie.hitbox.centery - player.hitbox.centery
                angle_to_zom = math.degrees(math.atan2(-dy, dx))
                # Chuẩn hóa độ lệch góc về đoạn [-180, 180]
                diff = (angle_to_zom - player.facing_angle + 180) % 360 - 180
                
                if abs(diff) <= scan_angle: # Lọc bước 2: Nằm trong góc quét trước mặt
                    zombie.health -= player.melee_damage
                    kb_dir = pygame.math.Vector2(dx, dy)
                    if kb_dir.magnitude() != 0: kb_dir = kb_dir.normalize()
                    zombie.pos += kb_dir * 40 # Đẩy lùi Zombie 40px
                    zombie.hitbox.center = round(zombie.pos.x), round(zombie.pos.y)
                    for _ in range(5): Particle(zombie.hitbox.center, RED, [self.visible_sprites])
                    if zombie.health <= 0:
                        self.gain_exp(zombie.exp_reward)
                        zombie.kill()

    def execute_bomb(self, target_pos):
        Explosion(target_pos, [self.visible_sprites])
        self.visible_sprites.screen_shake(25, 8)
        for zombie in self.zombie_sprites:
            dist = (pygame.math.Vector2(zombie.rect.center) - pygame.math.Vector2(target_pos)).magnitude()
            if dist <= 120: 
                zombie.health -= 250 
                for _ in range(15): Particle(zombie.hitbox.center, RED, [self.visible_sprites])
                if zombie.health <= 0:
                    self.gain_exp(zombie.exp_reward)
                    zombie.kill()

    def gain_exp(self, amount):
        self.exp += amount; self.score += amount
        if self.exp >= self.exp_needed: self.trigger_level_up()

    def trigger_level_up(self):
        self.level += 1
        self.exp -= self.exp_needed
        self.exp_needed = int(self.exp_needed * 1.5) # Ngưỡng EXP cấp tiếp theo tăng 1.5 lần
        self.state = 'LEVEL_UP'
        random.shuffle(self.available_upgrades)
        self.current_choices = self.available_upgrades[:3]
        
    def apply_upgrade(self, upgrade_id):
        if upgrade_id == 'hp': self.player.max_health += 30; self.player.health = self.player.max_health
        elif upgrade_id == 'spd': self.player.speed += 25
        elif upgrade_id == 'dmg': self.player.gun_damage += 15
        elif upgrade_id == 'fire': self.player.fire_rate = max(100, self.player.fire_rate - 40)
        elif upgrade_id == 'melee_dmg': self.player.melee_damage += 30
        elif upgrade_id == 'melee_rad': self.player.melee_radius += 30
        elif upgrade_id == 'pierce': self.player.perk_piercing = True
        elif upgrade_id == 'bounce': self.player.perk_bouncy = True
        elif upgrade_id == 'multi': self.player.perk_multishot = True
        elif upgrade_id == 'whirl': self.player.perk_whirlwind = True

        for upg in self.available_upgrades:
            if upg['id'] == upgrade_id and upg['unique']:
                self.available_upgrades.remove(upg); break
        self.state = 'PLAYING' 

    def check_collisions(self):
        # 1. Xét đạn Player bắn trúng Hitbox của Zombie
        for zombie in self.zombie_sprites:
            for bullet in self.bullet_sprites:
                if zombie.hitbox.colliderect(bullet.rect) and zombie not in bullet.pierced_enemies:
                    zombie.health -= bullet.damage
                    bullet.pierced_enemies.append(zombie) 
                    for _ in range(4): Particle(zombie.hitbox.center, RED, [self.visible_sprites])
                    if not bullet.is_piercing: bullet.kill()
                    if zombie.health <= 0:
                        self.gain_exp(zombie.exp_reward)
                        zombie.kill()

        # 2. Xét đạn Player chạm cây (Xử lý phản xạ gương khi có Perk Bouncy)
        hits = pygame.sprite.groupcollide(self.bullet_sprites, self.obstacle_sprites, False, False)
        for bullet, walls in hits.items():
            if bullet.is_bouncy and bullet.bounces_left > 0:
                bullet.bounces_left -= 1
                dx, dy = bullet.rect.centerx - walls[0].rect.centerx, bullet.rect.centery - walls[0].rect.centery
                # Nếu độ lệch ngang lớn hơn độ lệch dọc -> Đạn đập vào sườn trái/phải của cây -> Đảo chiều trục X
                if abs(dx) > abs(dy): bullet.direction.x *= -1 
                else: bullet.direction.y *= -1 # Ngược lại đảo chiều trục Y
                
                angle = math.degrees(math.atan2(-bullet.direction.y, bullet.direction.x))
                bullet.image = pygame.transform.rotate(pygame.Surface((14, 6), pygame.SRCALPHA), angle)
                pygame.draw.rect(bullet.image, (255, 100, 255), (0, 0, 14, 6), border_radius=3)
                bullet.pos += bullet.direction * 15 # Đẩy đạn thoát khỏi bề mặt cây
            else: bullet.kill()

        # 3. Xét đạn Axit chạm Hitbox của Player
        hits = pygame.sprite.spritecollide(self.player, self.enemy_bullet_sprites, True, collided=lambda p, b: p.hitbox.colliderect(b.rect))
        for bullet in hits:
            self.player.health -= bullet.damage
            self.visible_sprites.screen_shake(15, 3) 
            for _ in range(10): Particle(self.player.hitbox.center, (150, 255, 50), [self.visible_sprites]) 
            if self.player.health <= 0: self.state = 'GAME_OVER'

        # 4. Xét Zombie cắn Player (Đo va chạm giữa 2 Hitbox tĩnh)
        zombie_hits = pygame.sprite.spritecollide(self.player, self.zombie_sprites, False, collided=lambda p, z: p.hitbox.colliderect(z.hitbox))
        if zombie_hits:
            current_time = pygame.time.get_ticks()
            for zombie in zombie_hits:
                if current_time - zombie.last_attack_time > 1000: 
                    zombie.last_attack_time = current_time
                    self.player.health -= zombie.damage
                    self.visible_sprites.screen_shake(15, 3) 
                    for _ in range(10): Particle(self.player.hitbox.center, RED, [self.visible_sprites])
                    
                    knockback_dir = pygame.math.Vector2(zombie.hitbox.center) - pygame.math.Vector2(self.player.hitbox.center)
                    if knockback_dir.magnitude() != 0: knockback_dir = knockback_dir.normalize()
                    zombie.pos += knockback_dir * 40
                    zombie.hitbox.center = round(zombie.pos.x), round(zombie.pos.y)
                    if self.player.health <= 0: self.state = 'GAME_OVER' 

        # 5. Xét Player nhặt vật phẩm
        item_hits = pygame.sprite.spritecollide(self.player, self.utility_sprites, True)
        for item in item_hits:
            if item.item_type == 'health': self.player.health = min(self.player.health + 30, self.player.max_health)
            elif item.item_type == 'bomb': self.player.bombs += 1

    def draw_ui(self):
        health_ratio = self.player.health / self.player.max_health
        pygame.draw.rect(self.screen, RED, (20, 20, 200, 20)) 
        pygame.draw.rect(self.screen, GREEN, (20, 20, 200 * health_ratio, 20)) 
        pygame.draw.rect(self.screen, WHITE, (20, 20, 200, 20), 2) 
        
        exp_ratio = self.exp / self.exp_needed
        pygame.draw.rect(self.screen, (50, 50, 50), (20, 45, 200, 10)) 
        pygame.draw.rect(self.screen, (200, 100, 255), (20, 45, 200 * exp_ratio, 10)) 
        
        level_text = self.font.render(f'Lv.{self.level}', True, WHITE)
        self.screen.blit(level_text, (225, 30))
        
        bomb_text = self.font.render(f'Bombs (E): {self.player.bombs}', True, WHITE)
        self.screen.blit(bomb_text, (20, 65))

        survive_time = (pygame.time.get_ticks() - self.start_time) // 1000 
        minutes, seconds = survive_time // 60, survive_time % 60
        time_text = self.font.render(f'{minutes:02d}:{seconds:02d}', True, WHITE)
        self.screen.blit(time_text, time_text.get_rect(center=(WIDTH // 2, 30)))
        
        score_text = self.font.render(f'SCORE: {self.score}', True, (255, 200, 0))
        self.screen.blit(score_text, (WIDTH - 150, 20))

    def draw_level_up_screen(self):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        self.screen.blit(overlay, (0, 0))
        
        title = self.title_font.render("LEVEL UP!", True, (255, 255, 0))
        self.screen.blit(title, (WIDTH//2 - title.get_width()//2, 80))
        
        card_w, card_h, gap = 200, 250, 40
        start_x = (WIDTH - (3 * card_w + 2 * gap)) // 2
        mouse_pos = pygame.mouse.get_pos()
        self.card_rects = [] 
        
        for i, upg in enumerate(self.current_choices):
            rect = pygame.Rect(start_x + i * (card_w + gap), 200, card_w, card_h)
            self.card_rects.append((rect, upg['id']))
            color = (80, 80, 100) if rect.collidepoint(mouse_pos) else (40, 40, 60)
            pygame.draw.rect(self.screen, color, rect, border_radius=10)
            pygame.draw.rect(self.screen, (255, 200, 0), rect, 3, border_radius=10)
            
            name_txt = self.font.render(upg['name'], True, (150, 255, 150))
            self.screen.blit(name_txt, (rect.centerx - name_txt.get_width()//2, rect.y + 30))
            
            words = upg['desc'].split(' ')
            line1, line2 = " ".join(words[:len(words)//2]), " ".join(words[len(words)//2:])
            d1_txt = self.font.render(line1, True, WHITE)
            d2_txt = self.font.render(line2, True, WHITE)
            self.screen.blit(d1_txt, (rect.centerx - d1_txt.get_width()//2, rect.y + 100))
            self.screen.blit(d2_txt, (rect.centerx - d2_txt.get_width()//2, rect.y + 130))

    def run(self):
        while True:
            dt = self.clock.tick(FPS) / 1000.0
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                
                if event.type == pygame.KEYDOWN:
                    if self.state == 'MENU' and event.key == pygame.K_SPACE:
                        self.reset_game(); self.state = 'PLAYING'
                    elif self.state == 'GAME_OVER' and event.key == pygame.K_r:
                        self.reset_game(); self.state = 'PLAYING'
                
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if self.state == 'LEVEL_UP':
                        for rect, upg_id in self.card_rects:
                            if rect.collidepoint(event.pos): self.apply_upgrade(upg_id)

            if self.state == 'PLAYING':
                mouse_screen_pos = pygame.mouse.get_pos()
                world_mouse_pos = (mouse_screen_pos[0] + self.visible_sprites.offset.x, mouse_screen_pos[1] + self.visible_sprites.offset.y)

                self.visible_sprites.update(dt, world_mouse_pos)
                self.check_collisions() 
                self.spawner.spawn_entities_over_time(pygame.time.get_ticks(), self.start_time)

                self.visible_sprites.custom_draw(self.player) 
                self.draw_ui() 

            elif self.state == 'LEVEL_UP':
                self.visible_sprites.custom_draw(self.player) 
                self.draw_ui()
                self.draw_level_up_screen() 

            elif self.state == 'MENU':
                self.screen.fill((30, 40, 30)) 
                title = self.title_font.render("ZOMBOID LITE", True, (200, 255, 200))
                prompt = self.font.render("Press SPACE to Survive", True, WHITE)
                self.screen.blit(title, (WIDTH//2 - title.get_width()//2, HEIGHT//2 - 50))
                self.screen.blit(prompt, (WIDTH//2 - prompt.get_width()//2, HEIGHT//2 + 30))

            elif self.state == 'GAME_OVER':
                overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                overlay.fill((0, 0, 0, 180))
                self.screen.blit(overlay, (0, 0))
                
                title = self.title_font.render("YOU DIED", True, RED)
                score_msg = self.font.render(f"Level: {self.level} | Score: {self.score}", True, (255, 200, 0))
                prompt = self.font.render("Press 'R' to Restart", True, WHITE)
                
                self.screen.blit(title, (WIDTH//2 - title.get_width()//2, HEIGHT//2 - 70))
                self.screen.blit(score_msg, (WIDTH//2 - score_msg.get_width()//2, HEIGHT//2))
                self.screen.blit(prompt, (WIDTH//2 - prompt.get_width()//2, HEIGHT//2 + 40))

            pygame.display.flip()

if __name__ == '__main__':
    game = Game()
    game.run()