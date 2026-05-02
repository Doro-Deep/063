import math
import random
from config import ARENA_CENTER

def distance(pos1, pos2):
    dx = pos1[0] - pos2[0]
    dy = pos1[1] - pos2[1]
    return math.sqrt(dx * dx + dy * dy)

def normalize(dx, dy):
    length = math.sqrt(dx * dx + dy * dy)
    if length < 0.0001:
        return 0, 0
    return dx / length, dy / length

def angle_to_vector(angle):
    return math.cos(angle), math.sin(angle)

def clamp(value, min_value, max_value):
    return max(min_value, min(value, max_value))

def random_point_in_circle(center, radius):
    angle = random.uniform(0, math.pi * 2)
    r = random.uniform(0, radius)
    x = center[0] + math.cos(angle) * r
    y = center[1] + math.sin(angle) * r
    return x, y

def random_point_on_circle_border(center, radius, margin=0):
    angle = random.uniform(0, math.pi * 2)
    effective_radius = radius - margin
    x = center[0] + math.cos(angle) * effective_radius
    y = center[1] + math.sin(angle) * effective_radius
    return x, y

def point_in_circle(point, center, radius):
    return distance(point, center) <= radius

def circle_collision(pos1, radius1, pos2, radius2):
    return distance(pos1, pos2) < (radius1 + radius2)

def get_collision_normal(pos1, pos2):
    dx = pos2[0] - pos1[0]
    dy = pos2[1] - pos1[1]
    return normalize(dx, dy)

def reflect_velocity(vx, vy, nx, ny):
    dot = vx * nx + vy * ny
    return vx - 2 * dot * nx, vy - 2 * dot * ny

def bounce_elastic_collision(v1, m1, v2, m2):
    total_mass = m1 + m2
    if total_mass == 0:
        return (0, 0), (0, 0)
    
    v1x, v1y = v1
    v2x, v2y = v2
    
    nx, ny = get_collision_normal(v1, v2) if v1 != v2 else (0, 0)
    
    if nx == 0 and ny == 0:
        return (0, 0), (0, 0)
    
    dvx = v1x - v2x
    dvy = v1y - v2y
    
    dvn = dvx * nx + dvy * ny
    
    if dvn > 0:
        return (v1x, v1y), (v2x, v2y)
    
    impulse = 2 * dvn / total_mass
    
    new_v1x = v1x - impulse * m2 * nx
    new_v1y = v1y - impulse * m2 * ny
    new_v2x = v2x + impulse * m1 * nx
    new_v2y = v2y + impulse * m1 * ny
    
    return (new_v1x, new_v1y), (new_v2x, new_v2y)

def get_arena_constrained_position(pos, radius, arena_radius, arena_center=None):
    if arena_center is None:
        arena_center = ARENA_CENTER
    
    dx = pos[0] - arena_center[0]
    dy = pos[1] - arena_center[1]
    dist_from_center = math.sqrt(dx * dx + dy * dy)
    
    max_dist = arena_radius - radius
    
    if dist_from_center <= max_dist:
        return pos, (0, 0)
    
    if dist_from_center < 0.0001:
        return pos, (0, 0)
    
    angle = math.atan2(dy, dx)
    new_x = arena_center[0] + math.cos(angle) * max_dist
    new_y = arena_center[1] + math.sin(angle) * max_dist
    
    nx = dx / dist_from_center
    ny = dy / dist_from_center
    
    return (new_x, new_y), (nx, ny)

def lerp(a, b, t):
    return a + (b - a) * t

def ease_out(t):
    return 1 - math.pow(1 - t, 3)

def pulse(t, period=1.0):
    return (math.sin(t * math.pi * 2 / period) + 1) / 2

def random_color():
    return (random.randint(50, 255), random.randint(50, 255), random.randint(50, 255))

def fade_color(color, alpha):
    return (
        int(color[0] * alpha),
        int(color[1] * alpha),
        int(color[2] * alpha)
    )

def mix_colors(color1, color2, t):
    t = clamp(t, 0, 1)
    return (
        int(lerp(color1[0], color2[0], t)),
        int(lerp(color1[1], color2[1], t)),
        int(lerp(color1[2], color2[2], t))
    )