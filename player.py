import pygame
import math
from config import (
    PLAYER_RADIUS, PLAYER_SPEED, PLAYER_MAX_SPEED, PLAYER_ACCELERATION,
    PLAYER_FRICTION, PLAYER_KNOCKBACK, PLAYER_KNOCKBACK_FRICTION,
    DASH_COOLDOWN, DASH_POWER, DASH_DURATION, PLAYER1_COLOR, PLAYER2_COLOR
)
from utils import normalize, distance, clamp, ease_out, mix_colors, fade_color, get_arena_constrained_position, point_in_circle

class Player:
    def __init__(self, x, y, player_id, color, keys):
        self.x = x
        self.y = y
        self.radius = PLAYER_RADIUS
        self.player_id = player_id
        self.color = color
        self.keys = keys
        
        self.vx = 0
        self.vy = 0
        self.speed = PLAYER_SPEED
        self.max_speed = PLAYER_MAX_SPEED
        self.acceleration = PLAYER_ACCELERATION
        self.friction = PLAYER_FRICTION
        
        self.score = 0
        self.round_wins = 0
        self.eliminated = False
        self.elimination_timer = 0
        
        self.is_dashing = False
        self.dash_timer = 0
        self.dash_cooldown = 0
        self.dash_vx = 0
        self.dash_vy = 0
        
        self.is_knocked_back = False
        self.knockback_timer = 0
        self.knockback_vx = 0
        self.knockback_vy = 0
        
        self.invincible = False
        self.invincible_timer = 0
        
        self.trail = []
        self.max_trail_length = 12
        
        self.fruit_bonus = 0
        self.face_direction = 0
        
        self.shake_timer = 0
        self.shake_intensity = 0
    
    def get_pos(self):
        return (self.x, self.y)
    
    def get_velocity(self):
        return (self.vx, self.vy)
    
    def set_velocity(self, vx, vy):
        self.vx = vx
        self.vy = vy
    
    def apply_knockback(self, direction_x, direction_y, force=PLAYER_KNOCKBACK):
        nx, ny = normalize(direction_x, direction_y)
        if nx == 0 and ny == 0:
            nx, ny = 1, 0
        
        bonus_force = self.fruit_bonus * 2
        total_force = force + bonus_force
        
        self.knockback_vx = nx * total_force
        self.knockback_vy = ny * total_force
        self.is_knocked_back = True
        self.knockback_timer = 30
        self.fruit_bonus = 0
        
        self.shake_timer = 10
        self.shake_intensity = 5
        
        self.invincible = True
        self.invincible_timer = 15
    
    def dash(self, direction_x, direction_y):
        if self.dash_cooldown > 0:
            return
        
        nx, ny = normalize(direction_x, direction_y)
        if nx == 0 and ny == 0:
            nx, ny = 1, 0
        
        self.dash_vx = nx * DASH_POWER
        self.dash_vy = ny * DASH_POWER
        self.is_dashing = True
        self.dash_timer = DASH_DURATION
        self.dash_cooldown = DASH_COOLDOWN
    
    def update(self, keys_pressed, arena):
        if self.eliminated:
            self.elimination_timer += 1
            return
        
        if self.dash_cooldown > 0:
            self.dash_cooldown -= 1
        
        if self.invincible_timer > 0:
            self.invincible_timer -= 1
            if self.invincible_timer <= 0:
                self.invincible = False
        
        if self.shake_timer > 0:
            self.shake_timer -= 1
        
        move_x = 0
        move_y = 0
        
        if not self.is_dashing and not self.is_knocked_back:
            if keys_pressed[self.keys['up']]:
                move_y -= 1
            if keys_pressed[self.keys['down']]:
                move_y += 1
            if keys_pressed[self.keys['left']]:
                move_x -= 1
            if keys_pressed[self.keys['right']]:
                move_x += 1
            
            if move_x != 0 or move_y != 0:
                nx, ny = normalize(move_x, move_y)
                self.vx += nx * self.acceleration
                self.vy += ny * self.acceleration
                self.face_direction = math.atan2(ny, nx)
            
            self.vx *= self.friction
            self.vy *= self.friction
            
            speed = math.sqrt(self.vx * self.vx + self.vy * self.vy)
            if speed > self.max_speed and speed > 0.0001:
                inv_speed = 1.0 / speed
                self.vx = self.vx * inv_speed * self.max_speed
                self.vy = self.vy * inv_speed * self.max_speed
        
        if self.is_dashing:
            self.vx = self.dash_vx
            self.vy = self.dash_vy
            self.dash_timer -= 1
            if self.dash_timer <= 0:
                self.is_dashing = False
        
        if self.is_knocked_back:
            self.vx = self.knockback_vx
            self.vy = self.knockback_vy
            self.knockback_vx *= PLAYER_KNOCKBACK_FRICTION
            self.knockback_vy *= PLAYER_KNOCKBACK_FRICTION
            self.knockback_timer -= 1
            if self.knockback_timer <= 0:
                self.is_knocked_back = False
        
        old_x, old_y = self.x, self.y
        
        self.x += self.vx
        self.y += self.vy
        
        constrained_pos, normal = get_arena_constrained_position(
            self.get_pos(), self.radius, arena.radius, arena.center
        )
        self.x, self.y = constrained_pos
        
        if normal[0] != 0 or normal[1] != 0:
            dot_product = self.vx * normal[0] + self.vy * normal[1]
            if dot_product > 0:
                self.vx -= 2 * dot_product * normal[0]
                self.vy -= 2 * dot_product * normal[1]
                self.vx *= 0.7
                self.vy *= 0.7
        
        if not point_in_circle(self.get_pos(), arena.center, arena.radius - self.radius):
            self.eliminate()
        
        self._update_trail()
    
    def _update_trail(self):
        if self.is_dashing or self.is_knocked_back:
            self.trail.append({
                'x': self.x,
                'y': self.y,
                'radius': self.radius * 0.8,
                'color': self.color
            })
            if len(self.trail) > self.max_trail_length:
                self.trail.pop(0)
        else:
            if len(self.trail) > 0:
                self.trail.pop(0)
    
    def eliminate(self):
        self.eliminated = True
        self.elimination_timer = 0
    
    def add_score(self, points):
        self.score += points
        self.fruit_bonus += 1
    
    def reset_round(self, start_x, start_y):
        self.x = start_x
        self.y = start_y
        self.vx = 0
        self.vy = 0
        self.eliminated = False
        self.elimination_timer = 0
        self.is_dashing = False
        self.dash_timer = 0
        self.dash_cooldown = 0
        self.is_knocked_back = False
        self.knockback_timer = 0
        self.invincible = False
        self.invincible_timer = 0
        self.trail = []
        self.fruit_bonus = 0
        self.shake_timer = 0
    
    def draw(self, screen, shake_offset=(0, 0)):
        if self.eliminated:
            return
        
        screen_shake_x, screen_shake_y = shake_offset
        if self.shake_timer > 0:
            import random
            screen_shake_x += random.uniform(-self.shake_intensity, self.shake_intensity)
            screen_shake_y += random.uniform(-self.shake_intensity, self.shake_intensity)
        
        draw_x = self.x + screen_shake_x
        draw_y = self.y + screen_shake_y
        
        for i, trail in enumerate(self.trail):
            alpha = (i + 1) / len(self.trail) * 0.6
            trail_color = fade_color(trail['color'], alpha)
            pygame.draw.circle(screen, trail_color,
                             (int(trail['x']), int(trail['y'])),
                             int(trail['radius'] * alpha))
        
        if self.invincible:
            flash_interval = 3
            if (pygame.time.get_ticks() // flash_interval) % 2 == 0:
                pygame.draw.circle(screen, (255, 255, 255),
                                 (int(draw_x), int(draw_y)), self.radius + 4)
        
        pygame.draw.circle(screen, self.color,
                         (int(draw_x), int(draw_y)), self.radius)
        
        darker_color = mix_colors(self.color, (0, 0, 0), 0.3)
        pygame.draw.circle(screen, darker_color,
                         (int(draw_x), int(draw_y)), self.radius, 3)
        
        eye_offset = 10
        eye_radius = 5
        eye_x1 = draw_x - eye_offset + math.cos(self.face_direction) * 5
        eye_y1 = draw_y - 3 + math.sin(self.face_direction) * 3
        eye_x2 = draw_x + eye_offset + math.cos(self.face_direction) * 5
        eye_y2 = draw_y - 3 + math.sin(self.face_direction) * 3
        
        pygame.draw.circle(screen, (255, 255, 255), (int(eye_x1), int(eye_y1)), eye_radius)
        pygame.draw.circle(screen, (255, 255, 255), (int(eye_x2), int(eye_y2)), eye_radius)
        
        pupil_offset = 2
        pygame.draw.circle(screen, (0, 0, 0),
                         (int(eye_x1 + math.cos(self.face_direction) * pupil_offset),
                          int(eye_y1 + math.sin(self.face_direction) * pupil_offset)),
                         eye_radius - 2)
        pygame.draw.circle(screen, (0, 0, 0),
                         (int(eye_x2 + math.cos(self.face_direction) * pupil_offset),
                          int(eye_y2 + math.sin(self.face_direction) * pupil_offset)),
                         eye_radius - 2)
        
        if self.is_dashing:
            dash_color = mix_colors(self.color, (255, 255, 255), 0.5)
            pygame.draw.circle(screen, dash_color,
                             (int(draw_x), int(draw_y)), self.radius + 8, 3)
        
        if self.fruit_bonus > 0:
            bonus_radius = min(15, self.radius * 0.4)
            bonus_x = draw_x + math.cos(self.face_direction) * (self.radius + 5)
            bonus_y = draw_y + math.sin(self.face_direction) * (self.radius + 5)
            bonus_color = (255, 215, 0)
            pygame.draw.circle(screen, bonus_color, (int(bonus_x), int(bonus_y)), bonus_radius)
            
            font = pygame.font.SysFont('arial', 12, bold=True)
            text = font.render(str(self.fruit_bonus), True, (0, 0, 0))
            text_rect = text.get_rect(center=(bonus_x, bonus_y))
            screen.blit(text, text_rect)
        
        if self.dash_cooldown > 0:
            cooldown_ratio = 1 - (self.dash_cooldown / DASH_COOLDOWN)
            if cooldown_ratio < 1:
                arc_radius = self.radius + 10
                arc_rect = pygame.Rect(draw_x - arc_radius, draw_y - arc_radius,
                                       arc_radius * 2, arc_radius * 2)
                start_angle = -math.pi / 2
                end_angle = start_angle + (math.pi * 2 * cooldown_ratio)
                
                cooldown_color = mix_colors(self.color, (150, 150, 150), 0.5)
                pygame.draw.arc(screen, cooldown_color, arc_rect, start_angle, end_angle, 2)
