import pygame
import math
from config import (
    ARENA_START_RADIUS, ARENA_MIN_RADIUS, ARENA_SHRINK_RATE,
    ARENA_CENTER, ARENA_COLOR, ARENA_BORDER_COLOR, DANGER_COLOR
)
from utils import pulse, mix_colors

class Arena:
    def __init__(self):
        self.center = ARENA_CENTER
        self.start_radius = ARENA_START_RADIUS
        self.min_radius = ARENA_MIN_RADIUS
        self.radius = ARENA_START_RADIUS
        self.shrink_rate = ARENA_SHRINK_RATE
        
        self.shrinking = True
        self.pause_timer = 0
        
        self.border_pulse = 0
        
        self.warning_threshold = 0.15
        self.danger_threshold = 0.10
    
    def get_danger_ratio(self):
        ratio = (self.radius - self.min_radius) / (self.start_radius - self.min_radius)
        return 1 - ratio
    
    def is_warning(self):
        return self.get_danger_ratio() >= self.warning_threshold
    
    def is_danger(self):
        return self.get_danger_ratio() >= self.danger_threshold
    
    def update(self, round_started=True):
        if not round_started:
            return
        
        if self.pause_timer > 0:
            self.pause_timer -= 1
            return
        
        if self.shrinking and self.radius > self.min_radius:
            self.radius -= self.shrink_rate
            if self.radius < self.min_radius:
                self.radius = self.min_radius
        
        self.border_pulse += 0.03
    
    def draw(self, screen):
        danger_ratio = self.get_danger_ratio()
        
        bg_surface = pygame.Surface((screen.get_width(), screen.get_height()), pygame.SRCALPHA)
        
        border_color = ARENA_BORDER_COLOR
        if self.is_danger():
            pulse_amount = pulse(pygame.time.get_ticks() / 1000.0, 0.5)
            border_color = mix_colors(DANGER_COLOR, ARENA_BORDER_COLOR, 0.7 + pulse_amount * 0.3)
        elif self.is_warning():
            pulse_amount = pulse(pygame.time.get_ticks() / 1000.0, 1.0)
            border_color = mix_colors((255, 150, 50), ARENA_BORDER_COLOR, 0.5 + pulse_amount * 0.3)
        
        pygame.draw.circle(bg_surface, (0, 0, 0, 50), self.center, int(self.radius) + 60)
        
        for i in range(5):
            ring_radius = self.radius + 60 - i * 15
            ring_alpha = max(0, 50 - i * 10)
            pygame.draw.circle(bg_surface, (0, 0, 0, ring_alpha), self.center, int(ring_radius), 3)
        
        screen.blit(bg_surface, (0, 0))
        
        arena_surface = pygame.Surface((int(self.radius) * 2 + 10, int(self.radius) * 2 + 10), pygame.SRCALPHA)
        arena_center_local = (int(self.radius) + 5, int(self.radius) + 5)
        
        pygame.draw.circle(arena_surface, ARENA_COLOR, arena_center_local, int(self.radius))
        
        grid_lines = 8
        for i in range(1, grid_lines):
            angle = (i / grid_lines) * math.pi * 2
            line_color = (255, 255, 255, 15)
            pygame.draw.line(
                arena_surface, line_color,
                arena_center_local,
                (
                    arena_center_local[0] + math.cos(angle) * self.radius,
                    arena_center_local[1] + math.sin(angle) * self.radius
                ),
                1
            )
        
        for ring_r in [int(self.radius * 0.33), int(self.radius * 0.66)]:
            pygame.draw.circle(arena_surface, (255, 255, 255, 10), arena_center_local, ring_r, 1)
        
        screen.blit(arena_surface, (
            self.center[0] - int(self.radius) - 5,
            self.center[1] - int(self.radius) - 5
        ))
        
        border_width = 6
        outer_border_width = 3
        
        if self.is_danger():
            pulse_offset = math.sin(self.border_pulse * 2) * 3
            warning_radius = int(self.radius + 15 + pulse_offset)
            warning_surface = pygame.Surface((warning_radius * 2, warning_radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(warning_surface, (*DANGER_COLOR, 40),
                             (warning_radius, warning_radius), warning_radius, 10)
            screen.blit(warning_surface,
                       (self.center[0] - warning_radius, self.center[1] - warning_radius))
        
        pygame.draw.circle(screen, border_color, self.center, int(self.radius), border_width)
        
        outer_pulse = math.sin(self.border_pulse) * 0.5 + 0.5
        outer_color = mix_colors(border_color, (255, 255, 255), outer_pulse * 0.3)
        pygame.draw.circle(screen, outer_color, self.center,
                         int(self.radius + border_width // 2 + 2), outer_border_width)
    
    def draw_danger_zone(self, screen):
        if not self.is_danger():
            return
        
        danger_surface = pygame.Surface((screen.get_width(), screen.get_height()), pygame.SRCALPHA)
        
        border_color = DANGER_COLOR
        alpha = int(30 + pulse(pygame.time.get_ticks() / 1000.0, 0.5) * 20)
        
        pygame.draw.circle(danger_surface, (*border_color, alpha),
                         self.center, int(self.radius) + 30, 20)
        
        pygame.draw.circle(danger_surface, (*border_color, alpha // 2),
                         self.center, int(self.radius) + 50, 10)
        
        screen.blit(danger_surface, (0, 0))
    
    def reset(self):
        self.radius = self.start_radius
        self.pause_timer = 0
        self.border_pulse = 0
