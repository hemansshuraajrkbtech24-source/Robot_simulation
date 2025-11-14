import pygame
import numpy as np
import math
from collections import deque

class environment:
    def __init__(self, dim):
        self.height = dim[0]
        self.width = dim[1]
        
        self.black = (0, 0, 0)
        self.white = (255, 255, 255)
        self.dark_blue = (0, 51, 102)
        pygame.display.set_caption("Nyan Cat")
        self.map = pygame.display.set_mode((self.height, self.width))

class robot:
    def __init__(self, robot_skin, start_pos, width):
        self.x = start_pos[0]
        self.y = start_pos[1]
        self.theta = 0
        self.m2p = 3780
        self.w = width

        # Fixed speed with smooth steering
        self.v_c = 0.3 * self.m2p  # Fixed forward speed
        self.omega_c = 0.0
        self.target_v = 0.3 * self.m2p
        self.target_omega = 0.0
        
        # Physics parameters
        self.base_speed = 0.05 * self.m2p
        self.boost_speed = 0.2 * self.m2p
        self.slow_speed = 0.15 * self.m2p
        self.turn_speed = 0.0008 * self.m2p
        self.turn_friction = 0.92  # Angular velocity damping
        
        # Load and scale the nyan cat image
        self.img = pygame.image.load(robot_skin)
        self.img = pygame.transform.scale(self.img, (80, 60))
        self.rotated = self.img
        self.rect = self.rotated.get_rect(center=(self.x, self.y))
        
        # Rainbow trail
        self.trail = deque(maxlen=300)
        self.rainbow_colors = [
            (255, 0, 0),      # Red
            (255, 165, 0),    # Orange
            (255, 255, 0),    # Yellow
            (0, 255, 0),      # Green
            (0, 127, 255),    # Blue
            (139, 0, 255)     # Purple
        ]
        self.trail_width = 40
        self.trail_height = 8

    def draw(self, map):
        # Draw rainbow trail
        if len(self.trail) > 1:
            for i, pos in enumerate(self.trail):
                for j, color in enumerate(self.rainbow_colors):
                    stripe_y = pos[1] - self.trail_height * len(self.rainbow_colors) // 2 + j * self.trail_height
                    
                    # Fade effect
                    alpha = int(255 * (i / len(self.trail)))
                    
                    stripe_surf = pygame.Surface((self.trail_width, self.trail_height))
                    stripe_surf.set_alpha(alpha)
                    stripe_surf.fill(color)
                    
                    map.blit(stripe_surf, (pos[0] - self.trail_width // 2, stripe_y))
        
        # Draw Nyan Cat
        map.blit(self.rotated, self.rect)

    def move(self, dt):
        # Get currently pressed keys
        keys = pygame.key.get_pressed()
        
        # Simple speed control (optional)
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.target_v = self.boost_speed  # Boost
        elif keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.target_v = self.slow_speed  # Slow down
        else:
            self.target_v = self.base_speed  # Normal cruising speed
        
        # Smooth steering
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.target_omega = self.turn_speed
        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.target_omega = -self.turn_speed
        else:
            # Return to center when no steering input
            self.target_omega *= 0.85
        
        # Smooth interpolation to target values
        self.v_c += (self.target_v - self.v_c) * 0.1
        self.omega_c += (self.target_omega - self.omega_c) * 0.15
        
        # Apply friction to steering
        self.omega_c *= self.turn_friction
        
        # Update positions
        new_x = self.x + self.v_c * math.cos(self.theta) * dt
        new_y = self.y + self.v_c * math.sin(self.theta) * dt
        
        # Collision detection and bounce
        bounced = False
        
        # Check horizontal boundaries (left and right walls)
        if new_x < 40 or new_x > 1760:
            # Reflect horizontal velocity component
            self.theta = math.pi - self.theta
            self.v_c *= 0.8  # Lose some speed on bounce
            bounced = True
            # Keep within bounds
            new_x = max(40, min(1760, new_x))
        
        # Check vertical boundaries (top and bottom walls)
        if new_y < 40 or new_y > 760:
            # Reflect vertical velocity component
            self.theta = -self.theta
            self.v_c *= 0.8  # Lose some speed on bounce
            bounced = True
            # Keep within bounds
            new_y = max(40, min(760, new_y))
        
        self.x = new_x
        self.y = new_y
        self.theta += self.omega_c * dt
        
        # Add current position to trail
        self.trail.append((int(self.x), int(self.y)))
        
        self.rotated = pygame.transform.rotozoom(self.img, math.degrees(-self.theta), 1)
        self.rect = self.rotated.get_rect(center=(self.x, self.y))

pygame.init()
start = (200, 400)
running = True
dim = (1800, 800)
width = 3780 * 0.20

myenv = environment(dim)
# Use your robot_skin.png image
myrobot = robot(r"C:\Users\RK\Desktop\ROBOTICS\robot_skin.png", start, width)
dt = 0
last_time = pygame.time.get_ticks()
clock = pygame.time.Clock()

# Animation Loop
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    
    dt = (pygame.time.get_ticks() - last_time) / 1000
    last_time = pygame.time.get_ticks()
    
    myenv.map.fill(myenv.dark_blue)
    myrobot.move(dt)
    myrobot.draw(myenv.map)
    
    pygame.display.update()
    clock.tick(60)  # 60 FPS for smooth gameplay

pygame.quit()