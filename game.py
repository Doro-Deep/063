import pygame
import math
import os
import sys
import random
import traceback
from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS, TITLE,
    PLAYER1_COLOR, PLAYER2_COLOR, PLAYER1_START, PLAYER2_START,
    KEYS_PLAYER1, KEYS_PLAYER2, ROUNDS_TO_WIN, ROUND_TIME_LIMIT,
    ROUND_START_DELAY, ROUND_END_DELAY, DASH_POWER, FRUIT_SCORE,
    PLAYER_KNOCKBACK, DANGER_COLOR, UI_COLOR, BG_COLOR
)
from player import Player
from fruit import FruitManager
from arena import Arena
from utils import circle_collision, get_collision_normal, normalize, distance, pulse, mix_colors

DEBUG_MODE = True
USE_CHINESE = True

class GameState:
    MENU = 'menu'
    ROUND_START = 'round_start'
    PLAYING = 'playing'
    ROUND_END = 'round_end'
    GAME_OVER = 'game_over'

class Text:
    TITLE = "圆滚滚水果大乱斗" if USE_CHINESE else "Fruit Frenzy Battle"
    SUBTITLE = "双人同屏竞技" if USE_CHINESE else "2 Players Local Battle"
    START_GAME = "按 空格键 或 回车 开始游戏" if USE_CHINESE else "Press SPACE or ENTER to Start"
    PLAYER1 = "玩家1" if USE_CHINESE else "Player 1"
    PLAYER2 = "玩家2" if USE_CHINESE else "Player 2"
    PLAYER1_RED = "玩家1 (红色)" if USE_CHINESE else "Player 1 (Red)"
    PLAYER2_BLUE = "玩家2 (蓝色)" if USE_CHINESE else "Player 2 (Blue)"
    DANGER_WARNING = "⚠ 竞技场即将收缩完毕 ⚠" if USE_CHINESE else "⚠ Arena Shrinking Soon ⚠"
    DRAW = "平局!" if USE_CHINESE else "Draw!"
    WINNER = "获胜!" if USE_CHINESE else "Wins!"
    CONTINUE = "按 空格键 继续" if USE_CHINESE else "Press SPACE to Continue"
    GAME_OVER = "游戏结束" if USE_CHINESE else "Game Over"
    FINAL_WIN = "获得最终胜利!" if USE_CHINESE else "Wins the Game!"
    BACK_TO_MENU = "按 空格键 返回主菜单" if USE_CHINESE else "Press SPACE for Menu"
    ROUND = "回合" if USE_CHINESE else "Round"
    P1_CONTROLS_MOVE = "W A S D: 移动" if USE_CHINESE else "W A S D: Move"
    P1_CONTROLS_DASH = "左Shift: 冲刺" if USE_CHINESE else "LShift: Dash"
    P2_CONTROLS_MOVE = "方向键: 移动" if USE_CHINESE else "Arrows: Move"
    P2_CONTROLS_DASH = "右Shift: 冲刺" if USE_CHINESE else "RShift: Dash"

def debug_print(msg):
    if DEBUG_MODE:
        print(f"[DEBUG] {msg}")

def check_chinese_support():
    try:
        test_fonts = ['microsoftyahei', 'simhei', 'simsun', 'simkai']
        for font_name in test_fonts:
            try:
                font = pygame.font.SysFont(font_name, 24)
                test = font.render('测试', True, (255, 255, 255))
                if test.get_width() > 30:
                    debug_print(f"检测到中文字体: {font_name}")
                    return True
            except:
                continue
        
        if sys.platform.startswith('win'):
            font_paths = [
                os.path.join(os.environ.get('WINDIR', 'C:\\Windows'), 'Fonts', 'msyh.ttc'),
                os.path.join(os.environ.get('WINDIR', 'C:\\Windows'), 'Fonts', 'simhei.ttf'),
            ]
            for font_path in font_paths:
                if os.path.exists(font_path):
                    try:
                        font = pygame.font.Font(font_path, 24)
                        test = font.render('测试', True, (255, 255, 255))
                        if test.get_width() > 30:
                            debug_print(f"通过文件路径检测到中文字体: {font_path}")
                            return True
                    except:
                        continue
        
        return False
    except:
        return False

def get_font_path():
    possible_paths = []
    
    if sys.platform.startswith('win'):
        possible_paths = [
            os.path.join(os.environ.get('WINDIR', 'C:\\Windows'), 'Fonts', 'msyh.ttc'),
            os.path.join(os.environ.get('WINDIR', 'C:\\Windows'), 'Fonts', 'simhei.ttf'),
            os.path.join(os.environ.get('WINDIR', 'C:\\Windows'), 'Fonts', 'simsun.ttc'),
            os.path.join(os.environ.get('WINDIR', 'C:\\Windows'), 'Fonts', 'simkai.ttf'),
        ]
    
    for path in possible_paths:
        if os.path.exists(path):
            return path
    
    return None

def create_font(size, bold=False, force_english=False):
    global USE_CHINESE
    
    if not USE_CHINESE or force_english:
        try:
            font = pygame.font.SysFont('arial', size, bold=bold)
            return font
        except:
            return pygame.font.Font(None, size)
    
    font_path = get_font_path()
    
    if font_path:
        try:
            font = pygame.font.Font(font_path, size)
            test = font.render('测试', True, (255, 255, 255))
            if test.get_width() > 30:
                debug_print(f"成功加载中文字体: {font_path}")
                return font
        except Exception as e:
            debug_print(f"加载字体文件失败 {font_path}: {e}")
    
    font_names = ['microsoftyahei', 'simhei', 'simsun', 'simkai']
    for font_name in font_names:
        try:
            font = pygame.font.SysFont(font_name, size, bold=bold)
            test = font.render('测试', True, (255, 255, 255))
            if test.get_width() > 30:
                debug_print(f"成功加载系统中文字体: {font_name}")
                return font
        except:
            continue
    
    debug_print("警告: 未找到中文字体，将使用英文界面")
    USE_CHINESE = False
    
    try:
        font = pygame.font.SysFont('arial', size, bold=bold)
        return font
    except:
        pass
    
    return pygame.font.Font(None, size)

class Game:
    def __init__(self):
        debug_print("初始化 pygame...")
        pygame.init()
        
        debug_print("初始化字体系统...")
        try:
            pygame.font.init()
            debug_print(f"字体系统初始化状态: {pygame.font.get_init()}")
        except Exception as e:
            debug_print(f"字体系统初始化异常: {e}")
        
        debug_print(f"查找字体路径: {get_font_path()}")
        
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(Text.TITLE)
        self.clock = pygame.time.Clock()
        self.running = True
        
        debug_print("创建字体...")
        
        try:
            has_chinese = check_chinese_support()
            debug_print(f"中文字体支持检测: {has_chinese}")
        except Exception as e:
            debug_print(f"中文字体检测异常: {e}")
            global USE_CHINESE
            USE_CHINESE = False
        
        self.font_large = create_font(48, bold=True)
        self.font_medium = create_font(32, bold=True)
        self.font_small = create_font(20)
        self.font_tiny = create_font(14)
        debug_print(f"字体创建完成: large={self.font_large}, medium={self.font_medium}")
        debug_print(f"当前语言设置: USE_CHINESE={USE_CHINESE}")
        
        self.state = GameState.MENU
        debug_print(f"初始游戏状态: {self.state}")
        
        self.player1 = Player(PLAYER1_START[0], PLAYER1_START[1], 1, PLAYER1_COLOR, KEYS_PLAYER1)
        self.player2 = Player(PLAYER2_START[0], PLAYER2_START[1], 2, PLAYER2_COLOR, KEYS_PLAYER2)
        
        self.arena = Arena()
        self.fruit_manager = FruitManager()
        
        self.round_timer = 0
        self.current_round = 1
        self.round_winner = None
        
        self.round_start_timer = 0
        self.round_end_timer = 0
        
        self.global_timer = 0
        self.screen_shake = 0
        self.screen_shake_intensity = 0
        
        self.score_popups = []
        
        self.particles = []
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                debug_print("收到 QUIT 事件")
                self.running = False
            
            if event.type == pygame.KEYDOWN:
                debug_print(f"收到 KEYDOWN 事件: key={event.key}, state={self.state}")
                
                if event.key == pygame.K_ESCAPE:
                    if self.state == GameState.PLAYING:
                        pass
                    elif self.state == GameState.MENU:
                        debug_print("MENU状态下按下ESC，退出游戏")
                        self.running = False
                
                if self.state == GameState.MENU:
                    if event.key == pygame.K_SPACE:
                        debug_print("MENU状态下按下SPACE，开始游戏")
                        self.start_game()
                    elif event.key == pygame.K_RETURN:
                        debug_print("MENU状态下按下RETURN，开始游戏")
                        self.start_game()
                    elif event.key == pygame.K_KP_ENTER:
                        debug_print("MENU状态下按下KP_ENTER，开始游戏")
                        self.start_game()
                
                elif self.state == GameState.GAME_OVER:
                    if event.key == pygame.K_SPACE or event.key == pygame.K_RETURN or event.key == pygame.K_KP_ENTER:
                        debug_print("GAME_OVER状态下按下按键，返回主菜单")
                        self.reset_game()
                        self.state = GameState.MENU
                
                elif self.state == GameState.ROUND_END:
                    if event.key == pygame.K_SPACE or event.key == pygame.K_RETURN or event.key == pygame.K_KP_ENTER:
                        debug_print("ROUND_END状态下按下按键，开始下一回合")
                        self.start_next_round()
        
        keys = pygame.key.get_pressed()
        
        if self.state == GameState.PLAYING:
            self._handle_dash_input(keys, self.player1)
            self._handle_dash_input(keys, self.player2)
    
    def _handle_dash_input(self, keys, player):
        if keys[player.keys['dash']]:
            move_x = 0
            move_y = 0
            if keys[player.keys['up']]: move_y -= 1
            if keys[player.keys['down']]: move_y += 1
            if keys[player.keys['left']]: move_x -= 1
            if keys[player.keys['right']]: move_x += 1
            
            if move_x != 0 or move_y != 0:
                player.dash(move_x, move_y)
            else:
                vx, vy = player.get_velocity()
                if abs(vx) > 0.1 or abs(vy) > 0.1:
                    player.dash(vx, vy)
                else:
                    player.dash(1, 0)
    
    def start_game(self):
        self.reset_game()
        self.state = GameState.ROUND_START
        self.round_start_timer = ROUND_START_DELAY
    
    def reset_game(self):
        self.player1.score = 0
        self.player2.score = 0
        self.player1.round_wins = 0
        self.player2.round_wins = 0
        self.current_round = 1
        self.round_winner = None
        self.arena.reset()
        self.fruit_manager.reset()
        self.player1.reset_round(PLAYER1_START[0], PLAYER1_START[1])
        self.player2.reset_round(PLAYER2_START[0], PLAYER2_START[1])
        self.score_popups = []
        self.particles = []
    
    def start_next_round(self):
        if self.player1.round_wins >= ROUNDS_TO_WIN or self.player2.round_wins >= ROUNDS_TO_WIN:
            self.state = GameState.GAME_OVER
            return
        
        self.current_round += 1
        self.round_winner = None
        self.arena.reset()
        self.fruit_manager.reset()
        self.player1.reset_round(PLAYER1_START[0], PLAYER1_START[1])
        self.player2.reset_round(PLAYER2_START[0], PLAYER2_START[1])
        self.score_popups = []
        self.particles = []
        self.state = GameState.ROUND_START
        self.round_start_timer = ROUND_START_DELAY
    
    def update(self):
        self.global_timer += 1
        
        if self.screen_shake > 0:
            self.screen_shake -= 1
        
        self.score_popups = [p for p in self.score_popups if p['timer'] < 60]
        for popup in self.score_popups:
            popup['timer'] += 1
            popup['y'] -= 1
        
        self.particles = [p for p in self.particles if p['life'] > 0]
        for particle in self.particles:
            particle['x'] += particle['vx']
            particle['y'] += particle['vy']
            particle['vy'] += 0.1
            particle['life'] -= 1
        
        keys = pygame.key.get_pressed()
        
        if self.state == GameState.ROUND_START:
            self.round_start_timer -= 1
            if self.round_start_timer <= 0:
                self.state = GameState.PLAYING
        
        elif self.state == GameState.PLAYING:
            self.player1.update(keys, self.arena)
            self.player2.update(keys, self.arena)
            
            self.arena.update(True)
            self.fruit_manager.update(self.arena)
            
            self._check_fruit_collision(self.player1)
            self._check_fruit_collision(self.player2)
            
            self._check_player_collision()
            
            self._check_round_end()
        
        elif self.state == GameState.ROUND_END:
            self.round_end_timer -= 1
            if self.round_end_timer <= 0:
                pass
        
        elif self.state == GameState.GAME_OVER:
            pass
    
    def _check_fruit_collision(self, player):
        fruit = self.fruit_manager.check_collision(player)
        if fruit:
            player.add_score(fruit.score)
            
            self._create_score_popup(fruit.x, fruit.y, f"+{fruit.score}", fruit.color)
            self._create_explosion_particles(fruit.x, fruit.y, fruit.color)
    
    def _check_player_collision(self):
        p1 = self.player1
        p2 = self.player2
        
        if p1.eliminated or p2.eliminated:
            return
        
        if circle_collision(p1.get_pos(), p1.radius, p2.get_pos(), p2.radius):
            dx = p2.x - p1.x
            dy = p2.y - p1.y
            nx, ny = normalize(dx, dy)
            
            v1x, v1y = p1.get_velocity()
            v2x, v2y = p2.get_velocity()
            
            rel_vx = v1x - v2x
            rel_vy = v1y - v2y
            dot_product = rel_vx * nx + rel_vy * ny
            
            if dot_product > 0:
                p1_speed = math.sqrt(v1x * v1x + v1y * v1y)
                p2_speed = math.sqrt(v2x * v2x + v2y * v2y)
                
                is_p1_dashing = p1.is_dashing
                is_p2_dashing = p2.is_dashing
                
                p1_knockback = PLAYER_KNOCKBACK
                p2_knockback = PLAYER_KNOCKBACK
                
                if is_p1_dashing:
                    p1_knockback = DASH_POWER * 0.8
                if is_p2_dashing:
                    p2_knockback = DASH_POWER * 0.8
                
                p1_bonus = p1.fruit_bonus * 2
                p2_bonus = p2.fruit_bonus * 2
                
                if not p1.invincible:
                    p1.apply_knockback(-nx, -ny, p2_knockback + p2_bonus)
                if not p2.invincible:
                    p2.apply_knockback(nx, ny, p1_knockback + p1_bonus)
                
                center_x = (p1.x + p2.x) / 2
                center_y = (p1.y + p2.y) / 2
                self._create_collision_effect(center_x, center_y)
    
    def _create_collision_effect(self, x, y):
        for _ in range(15):
            angle = random.uniform(0, math.pi * 2)
            speed = random.uniform(3, 8)
            self.particles.append({
                'x': x,
                'y': y,
                'vx': math.cos(angle) * speed,
                'vy': math.sin(angle) * speed - 2,
                'color': (255, 255, 255),
                'life': 30,
                'max_life': 30,
                'size': random.randint(3, 6)
            })
        
        self.screen_shake = 15
        self.screen_shake_intensity = 5
    
    def _create_score_popup(self, x, y, text, color):
        self.score_popups.append({
            'x': x,
            'y': y,
            'text': text,
            'color': color,
            'timer': 0
        })
    
    def _create_explosion_particles(self, x, y, color):
        for _ in range(12):
            angle = random.uniform(0, math.pi * 2)
            speed = random.uniform(2, 6)
            self.particles.append({
                'x': x,
                'y': y,
                'vx': math.cos(angle) * speed,
                'vy': math.sin(angle) * speed - 3,
                'color': color,
                'life': 40,
                'max_life': 40,
                'size': random.randint(4, 8)
            })
    
    def _check_round_end(self):
        p1_eliminated = self.player1.eliminated
        p2_eliminated = self.player2.eliminated
        
        if p1_eliminated and p2_eliminated:
            if self.player1.score > self.player2.score:
                self.round_winner = 1
                self.player1.round_wins += 1
            elif self.player2.score > self.player1.score:
                self.round_winner = 2
                self.player2.round_wins += 1
            else:
                self.round_winner = 0
            self.state = GameState.ROUND_END
            self.round_end_timer = ROUND_END_DELAY
        
        elif p1_eliminated:
            self.round_winner = 2
            self.player2.round_wins += 1
            self.state = GameState.ROUND_END
            self.round_end_timer = ROUND_END_DELAY
        
        elif p2_eliminated:
            self.round_winner = 1
            self.player1.round_wins += 1
            self.state = GameState.ROUND_END
            self.round_end_timer = ROUND_END_DELAY
        
        if self.player1.round_wins >= ROUNDS_TO_WIN or self.player2.round_wins >= ROUNDS_TO_WIN:
            self.state = GameState.GAME_OVER
    
    def get_shake_offset(self):
        if self.screen_shake > 0:
            return (
                random.uniform(-self.screen_shake_intensity, self.screen_shake_intensity),
                random.uniform(-self.screen_shake_intensity, self.screen_shake_intensity)
            )
        return (0, 0)
    
    def draw(self):
        shake_x, shake_y = self.get_shake_offset()
        
        self.screen.fill(BG_COLOR)
        
        if self.state == GameState.MENU:
            self._draw_menu()
        else:
            self.arena.draw(self.screen)
            self.arena.draw_danger_zone(self.screen)
            
            self.fruit_manager.draw(self.screen)
            
            if self.player1.elimination_timer < 60 or not self.player1.eliminated:
                self.player1.draw(self.screen, (shake_x, shake_y))
            if self.player2.elimination_timer < 60 or not self.player2.eliminated:
                self.player2.draw(self.screen, (shake_x, shake_y))
            
            self._draw_particles()
            self._draw_score_popups()
            self._draw_hud()
            
            if self.state == GameState.ROUND_START:
                self._draw_round_start()
            elif self.state == GameState.ROUND_END:
                self._draw_round_end()
            elif self.state == GameState.GAME_OVER:
                self._draw_game_over()
        
        pygame.display.flip()
    
    def _draw_menu(self):
        title_text = self.font_large.render(Text.TITLE, True, UI_COLOR)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3))
        self.screen.blit(title_text, title_rect)
        
        subtitle_text = self.font_medium.render(Text.SUBTITLE, True, (180, 200, 220))
        subtitle_rect = subtitle_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3 + 60))
        self.screen.blit(subtitle_text, subtitle_rect)
        
        pulse_alpha = int((pulse(self.global_timer / 60.0, 1.5) * 0.5 + 0.5) * 255)
        start_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        start_text = self.font_medium.render(Text.START_GAME, True, (*UI_COLOR, pulse_alpha))
        start_rect = start_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT * 0.65))
        start_surface.blit(start_text, start_rect)
        self.screen.blit(start_surface, (0, 0))
        
        self._draw_controls_info()
    
    def _draw_controls_info(self):
        info_y = SCREEN_HEIGHT * 0.75
        spacing = 25
        
        p1_title = self.font_small.render(Text.PLAYER1_RED, True, PLAYER1_COLOR)
        p1_title_rect = p1_title.get_rect(midleft=(SCREEN_WIDTH * 0.15, info_y))
        self.screen.blit(p1_title, p1_title_rect)
        
        p1_controls = [Text.P1_CONTROLS_MOVE, Text.P1_CONTROLS_DASH]
        for i, text in enumerate(p1_controls):
            control_text = self.font_tiny.render(text, True, UI_COLOR)
            control_rect = control_text.get_rect(midleft=(SCREEN_WIDTH * 0.15, info_y + 25 + i * spacing))
            self.screen.blit(control_text, control_rect)
        
        p2_title = self.font_small.render(Text.PLAYER2_BLUE, True, PLAYER2_COLOR)
        p2_title_rect = p2_title.get_rect(midright=(SCREEN_WIDTH * 0.85, info_y))
        self.screen.blit(p2_title, p2_title_rect)
        
        p2_controls = [Text.P2_CONTROLS_MOVE, Text.P2_CONTROLS_DASH]
        for i, text in enumerate(p2_controls):
            control_text = self.font_tiny.render(text, True, UI_COLOR)
            control_rect = control_text.get_rect(midright=(SCREEN_WIDTH * 0.85, info_y + 25 + i * spacing))
            self.screen.blit(control_text, control_rect)
    
    def _draw_hud(self):
        margin = 20
        
        p1_surface = pygame.Surface((200, 80), pygame.SRCALPHA)
        p1_surface.fill((0, 0, 0, 128))
        pygame.draw.rect(p1_surface, PLAYER1_COLOR, (0, 0, 200, 80), 3)
        self.screen.blit(p1_surface, (margin, margin))
        
        p1_name = self.font_small.render(Text.PLAYER1, True, PLAYER1_COLOR)
        self.screen.blit(p1_name, (margin + 15, margin + 10))
        
        p1_score = self.font_medium.render(str(self.player1.score), True, UI_COLOR)
        p1_score_rect = p1_score.get_rect(center=(margin + 100, margin + 50))
        self.screen.blit(p1_score, p1_score_rect)
        
        if USE_CHINESE:
            p1_rounds_text = f"{Text.ROUND}: {self.player1.round_wins}/{ROUNDS_TO_WIN}"
        else:
            p1_rounds_text = f"{Text.ROUND}: {self.player1.round_wins}/{ROUNDS_TO_WIN}"
        p1_rounds = self.font_tiny.render(p1_rounds_text, True, UI_COLOR)
        self.screen.blit(p1_rounds, (margin + 15, margin + 70))
        
        p2_surface = pygame.Surface((200, 80), pygame.SRCALPHA)
        p2_surface.fill((0, 0, 0, 128))
        pygame.draw.rect(p2_surface, PLAYER2_COLOR, (0, 0, 200, 80), 3)
        self.screen.blit(p2_surface, (SCREEN_WIDTH - margin - 200, margin))
        
        p2_name = self.font_small.render(Text.PLAYER2, True, PLAYER2_COLOR)
        p2_name_rect = p2_name.get_rect(topright=(SCREEN_WIDTH - margin - 15, margin + 10))
        self.screen.blit(p2_name, p2_name_rect)
        
        p2_score = self.font_medium.render(str(self.player2.score), True, UI_COLOR)
        p2_score_rect = p2_score.get_rect(center=(SCREEN_WIDTH - margin - 100, margin + 50))
        self.screen.blit(p2_score, p2_score_rect)
        
        if USE_CHINESE:
            p2_rounds_text = f"{Text.ROUND}: {self.player2.round_wins}/{ROUNDS_TO_WIN}"
        else:
            p2_rounds_text = f"{Text.ROUND}: {self.player2.round_wins}/{ROUNDS_TO_WIN}"
        p2_rounds = self.font_tiny.render(p2_rounds_text, True, UI_COLOR)
        p2_rounds_rect = p2_rounds.get_rect(topright=(SCREEN_WIDTH - margin - 15, margin + 70))
        self.screen.blit(p2_rounds, p2_rounds_rect)
        
        if USE_CHINESE:
            round_display = f"第 {self.current_round} {Text.ROUND}"
        else:
            round_display = f"{Text.ROUND} {self.current_round}"
        round_text = self.font_small.render(round_display, True, UI_COLOR)
        round_rect = round_text.get_rect(center=(SCREEN_WIDTH // 2, margin + 15))
        self.screen.blit(round_text, round_rect)
        
        if self.arena.is_danger():
            danger_text = self.font_small.render(Text.DANGER_WARNING, True, DANGER_COLOR)
            danger_rect = danger_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - margin))
            self.screen.blit(danger_text, danger_rect)
    
    def _draw_round_start(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 100))
        self.screen.blit(overlay, (0, 0))
        
        if USE_CHINESE:
            round_display = f"第 {self.current_round} {Text.ROUND}"
        else:
            round_display = f"{Text.ROUND} {self.current_round}"
        round_text = self.font_large.render(round_display, True, UI_COLOR)
        round_rect = round_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
        self.screen.blit(round_text, round_rect)
        
        countdown = max(1, (self.round_start_timer // 60) + 1)
        countdown_text = self.font_large.render(str(countdown), True, UI_COLOR)
        countdown_rect = countdown_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20))
        self.screen.blit(countdown_text, countdown_rect)
    
    def _draw_round_end(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        self.screen.blit(overlay, (0, 0))
        
        if self.round_winner == 0:
            result_text = self.font_large.render(Text.DRAW, True, (200, 200, 200))
        else:
            winner_color = PLAYER1_COLOR if self.round_winner == 1 else PLAYER2_COLOR
            if USE_CHINESE:
                winner_text = f"{Text.PLAYER1 if self.round_winner == 1 else Text.PLAYER2} {Text.WINNER}"
            else:
                winner_text = f"{Text.PLAYER1 if self.round_winner == 1 else Text.PLAYER2} {Text.WINNER}"
            result_text = self.font_large.render(winner_text, True, winner_color)
        
        result_rect = result_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 30))
        self.screen.blit(result_text, result_rect)
        
        score_text = f"{self.player1.score} : {self.player2.score}"
        score_surface = self.font_medium.render(score_text, True, UI_COLOR)
        score_rect = score_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 30))
        self.screen.blit(score_surface, score_rect)
        
        if self.round_end_timer < 90:
            continue_text = self.font_small.render(Text.CONTINUE, True, UI_COLOR)
            continue_rect = continue_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 80))
            self.screen.blit(continue_text, continue_rect)
    
    def _draw_game_over(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))
        
        if self.player1.round_wins >= ROUNDS_TO_WIN:
            winner_color = PLAYER1_COLOR
            if USE_CHINESE:
                winner_text = f"{Text.PLAYER1} {Text.FINAL_WIN}"
            else:
                winner_text = f"{Text.PLAYER1} {Text.FINAL_WIN}"
        else:
            winner_color = PLAYER2_COLOR
            if USE_CHINESE:
                winner_text = f"{Text.PLAYER2} {Text.FINAL_WIN}"
            else:
                winner_text = f"{Text.PLAYER2} {Text.FINAL_WIN}"
        
        title_text = self.font_large.render(Text.GAME_OVER, True, UI_COLOR)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 80))
        self.screen.blit(title_text, title_rect)
        
        result_text = self.font_large.render(winner_text, True, winner_color)
        result_rect = result_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(result_text, result_rect)
        
        if USE_CHINESE:
            rounds_display = f"回合比分: {self.player1.round_wins} : {self.player2.round_wins}"
        else:
            rounds_display = f"Score: {self.player1.round_wins} : {self.player2.round_wins}"
        rounds_surface = self.font_medium.render(rounds_display, True, UI_COLOR)
        rounds_rect = rounds_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
        self.screen.blit(rounds_surface, rounds_rect)
        
        restart_text = self.font_small.render(Text.BACK_TO_MENU, True, UI_COLOR)
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 100))
        self.screen.blit(restart_text, restart_rect)
    
    def _draw_score_popups(self):
        for popup in self.score_popups:
            alpha = max(0, 1 - popup['timer'] / 60)
            scale = 1 + popup['timer'] / 120
            
            text_surface = self.font_medium.render(popup['text'], True, popup['color'])
            text_surface = pygame.transform.scale(text_surface,
                (int(text_surface.get_width() * scale), int(text_surface.get_height() * scale)))
            
            temp_surface = pygame.Surface(text_surface.get_size(), pygame.SRCALPHA)
            temp_surface.fill((*popup['color'], 0))
            temp_surface.blit(text_surface, (0, 0))
            temp_surface.set_alpha(int(alpha * 255))
            
            rect = temp_surface.get_rect(center=(int(popup['x']), int(popup['y'])))
            self.screen.blit(temp_surface, rect)
    
    def _draw_particles(self):
        for particle in self.particles:
            alpha = particle['life'] / particle['max_life']
            size = int(particle['size'] * alpha)
            if size < 1:
                continue
            
            color = mix_colors(particle['color'], (255, 255, 255), alpha * 0.5)
            pygame.draw.circle(self.screen, color,
                             (int(particle['x']), int(particle['y'])), size)
    
    def run(self):
        debug_print("游戏开始运行...")
        frame_count = 0
        try:
            while self.running:
                frame_count += 1
                
                try:
                    self.handle_events()
                except Exception as e:
                    debug_print(f"handle_events 错误 (帧 {frame_count}): {e}")
                    debug_print(traceback.format_exc())
                
                try:
                    self.update()
                except Exception as e:
                    debug_print(f"update 错误 (帧 {frame_count}): {e}")
                    debug_print(traceback.format_exc())
                
                try:
                    self.draw()
                except Exception as e:
                    debug_print(f"draw 错误 (帧 {frame_count}): {e}")
                    debug_print(traceback.format_exc())
                
                self.clock.tick(FPS)
                
                if frame_count % 60 == 0:
                    debug_print(f"帧 {frame_count}, 状态: {self.state}")
        
        except Exception as e:
            debug_print(f"游戏崩溃 (帧 {frame_count}): {e}")
            debug_print(traceback.format_exc())
            print(f"\n=== 崩溃详情 ===")
            print(traceback.format_exc())
        
        finally:
            debug_print("游戏退出")
            pygame.quit()
