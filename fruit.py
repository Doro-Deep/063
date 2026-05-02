import pygame
import math
import random
from config import FRUIT_RADIUS, FRUIT_TYPES
from utils import random_point_in_circle, distance, point_in_circle, pulse, circle_collision

class Fruit:
    def __init__(self, x, y, fruit_type=None):
        self.x = x
        self.y = y
        self.radius = FRUIT_RADIUS
        
        if fruit_type is None:
            weights = [35, 30, 20, 10, 5]
            total = sum(weights)
            r = random.randint(1, total)
            cumulative = 0
            for i, w in enumerate(weights):
                cumulative += w
                if r <= cumulative:
                    self.fruit_type = FRUIT_TYPES[i]
                    break
        else:
            self.fruit_type = fruit_type
        
        self.color = self.fruit_type['color']
        self.score = self.fruit_type['score']
        self.name = self.fruit_type['name']
        
        self.bob_offset = random.uniform(0, math.pi * 2)
        self.bob_speed = random.uniform(2, 4)
        self.rotation = random.uniform(0, math.pi * 2)
        self.rotation_speed = random.uniform(-0.02, 0.02)
        
        self.spawn_animation = 0
        self.spawn_duration = 30
        
        self.picked = False
        self.pick_timer = 0
    
    def get_pos(self):
        return (self.x, self.y)
    
    def update(self):
        self.bob_offset += 0.05 * self.bob_speed
        self.rotation += self.rotation_speed
        
        if self.spawn_animation < self.spawn_duration:
            self.spawn_animation += 1
        
        if self.picked:
            self.pick_timer += 1
    
    def get_draw_scale(self):
        if self.spawn_animation < self.spawn_duration:
            t = self.spawn_animation / self.spawn_duration
            return 0.5 + 0.5 * (1 - (1 - t) ** 3)
        if self.picked:
            t = self.pick_timer / 20
            return max(0, 1 - t)
        return 1.0
    
    def get_bob_offset(self):
        return math.sin(self.bob_offset) * 3
    
    def draw(self, screen):
        scale = self.get_draw_scale()
        if scale <= 0:
            return
        
        bob_y = self.get_bob_offset()
        draw_radius = int(self.radius * scale)
        draw_x = int(self.x)
        draw_y = int(self.y + bob_y)
        
        glow_alpha = int(pulse(pygame.time.get_ticks() / 1000.0, 1.5) * 60 + 40)
        glow_radius = draw_radius + 8
        glow_surface = pygame.Surface((glow_radius * 2, glow_radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(glow_surface, (*self.color, glow_alpha),
                         (glow_radius, glow_radius), glow_radius)
        screen.blit(glow_surface, (draw_x - glow_radius, draw_y - glow_radius))
        
        pygame.draw.circle(screen, self.color, (draw_x, draw_y), draw_radius)
        
        highlight_color = (
            min(255, self.color[0] + 80),
            min(255, self.color[1] + 80),
            min(255, self.color[2] + 80)
        )
        pygame.draw.circle(screen, highlight_color,
                         (draw_x - draw_radius // 3, draw_y - draw_radius // 3),
                         draw_radius // 3)
        
        pygame.draw.circle(screen, (0, 0, 0), (draw_x, draw_y), draw_radius, 2)
        
        if self.name == 'apple':
            stem_color = (100, 70, 50)
            stem_rect = pygame.Rect(draw_x - 2, draw_y - draw_radius - 5, 4, 8)
            pygame.draw.rect(screen, stem_color, stem_rect)
            
            leaf_color = (80, 180, 100)
            pygame.draw.ellipse(screen, leaf_color,
                              (draw_x + 3, draw_y - draw_radius - 2, 10, 6))
        elif self.name == 'star':
            star_surface = pygame.Surface((draw_radius * 2, draw_radius * 2), pygame.SRCALPHA)
            star_center = (draw_radius, draw_radius)
            points = []
            for i in range(10):
                angle = i * math.pi / 5 - math.pi / 2
                r = draw_radius if i % 2 == 0 else draw_radius * 0.5
                px = star_center[0] + math.cos(angle) * r
                py = star_center[1] + math.sin(angle) * r
                points.append((px, py))
            pygame.draw.polygon(screen, self.color,
                              [(draw_x + p[0] - draw_radius, draw_y + p[1] - draw_radius) for p in points])
    
    def is_out_of_arena(self, arena):
        return not point_in_circle(self.get_pos(), arena.center, arena.radius - self.radius)

class FruitManager:
    def __init__(self):
        self.fruits = []
        self.spawn_timer = 0
    
    def spawn_fruit(self, arena):
        if len(self.fruits) >= 8:
            return
        
        from config import FRUIT_SPAWN_INTERVAL
        
        self.spawn_timer += 1
        if self.spawn_timer >= FRUIT_SPAWN_INTERVAL:
            self.spawn_timer = 0
            
            margin = 30
            max_attempts = 20
            
            for _ in range(max_attempts):
                x, y = random_point_in_circle(arena.center, arena.radius - margin)
                
                valid = True
                for fruit in self.fruits:
                    if distance((x, y), fruit.get_pos()) < fruit.radius * 2:
                        valid = False
                        break
                
                if valid:
                    new_fruit = Fruit(x, y)
                    self.fruits.append(new_fruit)
                    break
    
    def update(self, arena):
        self.spawn_fruit(arena)
        
        for fruit in self.fruits[:]:
            fruit.update()
            
            if fruit.picked and fruit.pick_timer > 20:
                self.fruits.remove(fruit)
            
            if fruit.is_out_of_arena(arena) and not fruit.picked:
                self.fruits.remove(fruit)
    
    def draw(self, screen):
        for fruit in self.fruits:
            fruit.draw(screen)
    
    def check_collision(self, player):
        if player.eliminated:
            return None
        
        for fruit in self.fruits:
            if fruit.picked:
                continue
            
            if circle_collision(player.get_pos(), player.radius,
                               fruit.get_pos(), fruit.radius):
                fruit.picked = True
                return fruit
        
        return None
    
    def reset(self):
        self.fruits = []
        self.spawn_timer = 0
