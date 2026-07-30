"""
===============================================================================
FLAPPY BIRD - COMPLETE MCA PRACTICAL ASSIGNMENT IMPLEMENTATION
===============================================================================
File Name: flappy.py
Language: Python 3.11+
Dependency: pygame (install via: pip install pygame)

Description:
A fully functional procedural Flappy Bird clone created purely using Pygame vector 
drawing methods (pygame.draw). Features smooth physics, procedural background 
graphics (clouds/stars/moon), high score tracking, customizable colors, and an 
interactive on-screen button/hotkey to dynamically toggle Day and Night modes.
===============================================================================
"""

import math
import random
import sys
import pygame

# Initialize Pygame subsystems (Video & Font)
pygame.init()
pygame.font.init()


# =============================================================================
# EASY CUSTOMIZATION & CONFIGURATION PARAMETERS
# =============================================================================
# Modify these values to instantly alter colors, physics, and gameplay balance!

# --- SCREEN DIMENSIONS ---
SCREEN_WIDTH = 400
SCREEN_HEIGHT = 600

# --- INITIAL DAY / NIGHT THEME SWITCH ---
# Set to True for initial Night Mode, or False for Day Mode.
# (Note: Player can click the on-screen toggle button or press 'T' to switch during runtime!)
IS_NIGHT_MODE = False

# --- COLOR DEFINITIONS (RGB TRIPLETS) ---
DAY_SKY_COLOR = (135, 206, 235)      # Light blue sky
NIGHT_SKY_COLOR = (15, 20, 45)       # Dark midnight sky
DAY_CLOUD_COLOR = (255, 255, 255)    # White fluffy clouds
NIGHT_CLOUD_COLOR = (70, 80, 110)    # Dimmed night clouds
MOON_COLOR = (240, 240, 210)         # Soft glowing moon
STAR_COLOR = (255, 255, 200)         # Bright twinkling stars

GROUND_COLOR = (181, 101, 29)        # Dirt brown earth
GRASS_COLOR = (34, 139, 34)          # Lush forest green grass surface

PIPE_COLOR = (34, 177, 76)           # Classic vibrant green pipe body
PIPE_BORDER_COLOR = (0, 90, 0)       # Dark outline for depth contrast
PIPE_HIGHLIGHT_COLOR = (100, 230, 130) # Soft inner highlight for 3D look

BIRD_COLOR = (255, 215, 0)           # Golden yellow bird body
BIRD_WING_COLOR = (255, 165, 0)      # Orange accent wing
BIRD_BEAK_COLOR = (255, 69, 0)       # Orange-red beak
BIRD_EYE_COLOR = (255, 255, 255)     # White eye base
BIRD_PUPIL_COLOR = (0, 0, 0)         # Black eye pupil

TEXT_COLOR = (255, 255, 255)         # Crisp white text overlay
TEXT_SHADOW_COLOR = (0, 0, 0)        # Black text shadow for visibility

# --- GAMEPLAY & PHYSICS TUNING ---
GRAVITY = 0.45                        # Downward acceleration applied every frame
JUMP_STRENGTH = -8.5                  # Upward velocity burst applied on jump (SPACE)
MAX_FALL_SPEED = 10.0                 # Terminal velocity limit to prevent tunneling

PIPE_SPEED = 3.5                      # Horizontal scrolling speed of pipes & ground
PIPE_GAP = 160                        # Vertical gap space between top/bottom pipes
PIPE_FREQUENCY = 1400                 # Time interval (milliseconds) between new pipes
PIPE_WIDTH = 70                       # Width of the main pipe body

GROUND_HEIGHT = 100                   # Height of the ground floor from bottom


# =============================================================================
# HELPER FUNCTIONS
# =============================================================================
def draw_text_with_shadow(surface, text, font, color, shadow_color, pos, center=True):
    """
    Renders text with a subtle drop-shadow effect to enhance readability against 
    dynamic background colors.
    """
    text_surface = font.render(text, True, color)
    shadow_surface = font.render(text, True, shadow_color)
    rect = text_surface.get_rect()
    
    if center:
        rect.center = pos
    else:
        rect.topleft = pos

    # Render drop shadow 2 pixels offset to the bottom-right
    shadow_rect = rect.copy()
    shadow_rect.x += 2
    shadow_rect.y += 2
    
    surface.blit(shadow_surface, shadow_rect)
    surface.blit(text_surface, rect)


# =============================================================================
# GAME CLASSES
# =============================================================================

class ThemeButton:
    """
    Interactive UI button to toggle between Day and Night themes.
    Can be clicked with the mouse or activated using the 'T' key.
    """
    def __init__(self, x, y, width=100, height=34):
        self.rect = pygame.Rect(x, y, width, height)
        self.font = pygame.font.SysFont("Arial", 14, bold=True)

    def is_clicked(self, mouse_pos):
        """Returns True if user clicked inside the button bounding area."""
        return self.rect.collidepoint(mouse_pos)

    def draw(self, surface, is_night):
        """Renders theme toggle pill button with sun/moon icon styling."""
        bg_color = (40, 45, 70) if is_night else (220, 235, 255)
        border_color = (255, 255, 255) if is_night else (50, 100, 150)
        text_color = (255, 255, 255) if is_night else (30, 30, 30)

        # Button background card
        pygame.draw.rect(surface, bg_color, self.rect, border_radius=17)
        pygame.draw.rect(surface, border_color, self.rect, 2, border_radius=17)

        # Draw Sun / Moon Icon
        icon_cx = self.rect.x + 20
        icon_cy = self.rect.centery
        if is_night:
            # Crescent Moon
            pygame.draw.circle(surface, MOON_COLOR, (icon_cx, icon_cy), 8)
            pygame.draw.circle(surface, bg_color, (icon_cx - 3, icon_cy - 2), 7)
            label = "NIGHT [T]"
        else:
            # Sun
            pygame.draw.circle(surface, (255, 200, 0), (icon_cx, icon_cy), 7)
            label = "DAY [T]"

        # Button Label Text
        text_surf = self.font.render(label, True, text_color)
        text_rect = text_surf.get_rect(midleft=(self.rect.x + 34, icon_cy))
        surface.blit(text_surf, text_rect)


class Background:
    """
    Handles rendering of environmental details such as clouds, stars, and moon.
    Pre-generates positions on creation so background elements stay persistent.
    """
    def __init__(self):
        # Generate random static star positions for Night Mode
        self.stars = [
            (random.randint(10, SCREEN_WIDTH - 10), random.randint(10, SCREEN_HEIGHT - GROUND_HEIGHT - 20))
            for _ in range(35)
        ]
        
        # Generate random persistent clouds for Day/Night sky decoration
        self.clouds = []
        for _ in range(4):
            x = random.randint(0, SCREEN_WIDTH)
            y = random.randint(30, 200)
            scale = random.uniform(0.6, 1.2)
            self.clouds.append({'x': x, 'y': y, 'scale': scale})

    def update_clouds(self):
        """Scrolls clouds slowly across the screen for subtle parallax movement."""
        for cloud in self.clouds:
            cloud['x'] -= PIPE_SPEED * 0.2  # Moves slower than pipes
            if cloud['x'] < -100:
                cloud['x'] = SCREEN_WIDTH + 50
                cloud['y'] = random.randint(30, 200)

    def draw(self, surface, is_night):
        """Draws sky, stars/moon or clouds based on current theme state."""
        current_sky = NIGHT_SKY_COLOR if is_night else DAY_SKY_COLOR
        surface.fill(current_sky)

        if is_night:
            # Draw Stars
            for x, y in self.stars:
                pygame.draw.circle(surface, STAR_COLOR, (x, y), 2)

            # Draw Moon with crescent shadow
            moon_x, moon_y = SCREEN_WIDTH - 80, 80
            pygame.draw.circle(surface, MOON_COLOR, (moon_x, moon_y), 28)
            pygame.draw.circle(surface, NIGHT_SKY_COLOR, (moon_x - 10, moon_y - 5), 24)
        else:
            # Draw Clouds
            cloud_color = NIGHT_CLOUD_COLOR if is_night else DAY_CLOUD_COLOR
            for cloud in self.clouds:
                cx, cy, s = cloud['x'], cloud['y'], cloud['scale']
                # Render clustered circles to form a realistic fluffy cloud shape
                pygame.draw.circle(surface, cloud_color, (int(cx), int(cy)), int(20 * s))
                pygame.draw.circle(surface, cloud_color, (int(cx + 15 * s), int(cy - 10 * s)), int(16 * s))
                pygame.draw.circle(surface, cloud_color, (int(cx + 30 * s), int(cy)), int(18 * s))
                pygame.draw.circle(surface, cloud_color, (int(cx + 15 * s), int(cy + 5 * s)), int(14 * s))


class Ground:
    """
    Manages the scrolling ground floor, grass layer, and repeating stripe details
    to give a continuous sense of forward motion.
    """
    def __init__(self):
        self.height = GROUND_HEIGHT
        self.y = SCREEN_HEIGHT - self.height
        self.x_offset = 0

    def update(self):
        """Scrolls ground offset to match game speed."""
        self.x_offset = (self.x_offset - PIPE_SPEED) % 20

    def draw(self, surface):
        """Renders brown dirt, green grass top, and animated motion lines."""
        # Dirt rectangle base
        pygame.draw.rect(surface, GROUND_COLOR, (0, self.y, SCREEN_WIDTH, self.height))
        # Top grass surface line
        pygame.draw.rect(surface, GRASS_COLOR, (0, self.y, SCREEN_WIDTH, 15))
        # Dark grass outline
        pygame.draw.line(surface, (20, 90, 20), (0, self.y), (SCREEN_WIDTH, self.y), 2)

        # Ground texture/stripes to visualize horizontal motion
        for x in range(int(self.x_offset) - 20, SCREEN_WIDTH + 20, 20):
            pygame.draw.polygon(surface, (140, 70, 20), [
                (x, self.y + 15),
                (x + 10, self.y + 15),
                (x + 5, self.y + self.height),
                (x - 5, self.y + self.height)
            ])


class Bird:
    """
    Handles bird physics (gravity, flap velocity, angle calculation), animation
    (wing flap rhythm), and custom procedural drawing using basic geometric shapes.
    """
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.velocity = 0.0
        self.radius = 16
        self.angle = 0.0
        self.wing_timer = 0

    def jump(self):
        """Applies instantaneous upward impulse velocity when SPACE is pressed."""
        self.velocity = JUMP_STRENGTH

    def update(self):
        """Updates bird downward movement via gravity and calculates rotation angle."""
        # Apply gravitational acceleration
        self.velocity += GRAVITY
        if self.velocity > MAX_FALL_SPEED:
            self.velocity = MAX_FALL_SPEED
            
        self.y += self.velocity

        # Smooth rotation angle calculation based on vertical speed
        if self.velocity < 0:
            self.angle = max(-30.0, self.velocity * 3.5)  # Pitch up during flap
        else:
            self.angle = min(70.0, self.velocity * 6.0)   # Pitch nose-down during fall

        # Advance wing flap animation step timer
        self.wing_timer = (self.wing_timer + 1) % 20

    def get_mask_rect(self):
        """Returns bounding rectangle surrounding bird body for collision checking."""
        return pygame.Rect(self.x - self.radius, self.y - self.radius, self.radius * 2, self.radius * 2)

    def draw(self, surface):
        """
        Draws the bird using procedurally rotated surface shapes (body, eye, 
        beak, wing, tail) so rotation looks clean and smooth.
        """
        # Create a transparent temporary surface to hold bird graphics for rotation
        bird_size = 50
        bird_surf = pygame.Surface((bird_size, bird_size), pygame.SRCALPHA)
        cx, cy = bird_size // 2, bird_size // 2

        # 1. Tail Feather
        pygame.draw.polygon(bird_surf, BIRD_WING_COLOR, [(cx - 12, cy - 2), (cx - 22, cy - 8), (cx - 20, cy + 5)])

        # 2. Main Body (Yellow Circle)
        pygame.draw.circle(bird_surf, BIRD_COLOR, (cx, cy), self.radius)
        pygame.draw.circle(bird_surf, (0, 0, 0), (cx, cy), self.radius, 1)  # Outline

        # 3. Beak (Orange Triangle on right side)
        pygame.draw.polygon(bird_surf, BIRD_BEAK_COLOR, [(cx + 10, cy - 4), (cx + 22, cy + 2), (cx + 10, cy + 8)])
        pygame.draw.polygon(bird_surf, (0, 0, 0), [(cx + 10, cy - 4), (cx + 22, cy + 2), (cx + 10, cy + 8)], 1)

        # 4. Eye & Pupil
        eye_x, eye_y = cx + 6, cy - 6
        pygame.draw.circle(bird_surf, BIRD_EYE_COLOR, (eye_x, eye_y), 5)
        pygame.draw.circle(bird_surf, (0, 0, 0), (eye_x, eye_y), 5, 1)
        pygame.draw.circle(bird_surf, BIRD_PUPIL_COLOR, (eye_x + 2, eye_y), 2)

        # 5. Animated Wing (Oscillates up and down based on wing_timer)
        wing_y_offset = -4 if self.wing_timer < 10 else 4
        pygame.draw.ellipse(bird_surf, BIRD_WING_COLOR, (cx - 8, cy - 2 + wing_y_offset, 14, 9))
        pygame.draw.ellipse(bird_surf, (0, 0, 0), (cx - 8, cy - 2 + wing_y_offset, 14, 9), 1)

        # Rotate entire bird surface based on current velocity angle
        rotated_surf = pygame.transform.rotate(bird_surf, -self.angle)
        rotated_rect = rotated_surf.get_rect(center=(int(self.x), int(self.y)))

        # Blit rotated bird onto main game surface
        surface.blit(rotated_surf, rotated_rect.topleft)


class Pipe:
    """
    Represents a single pair of obstacle pipes (top and bottom).
    Manages horizontal scrolling, rendering with caps & 3D bevel highlights,
    and bounding rectangle checks for scoring/collisions.
    """
    def __init__(self, x):
        self.x = float(x)
        self.width = PIPE_WIDTH
        self.passed = False  # Track if bird successfully passed this pipe pair

        # Calculate random opening position while ensuring top/bottom minimum clearance
        min_top = 50
        max_top = SCREEN_HEIGHT - GROUND_HEIGHT - PIPE_GAP - 50
        self.top_height = random.randint(min_top, max_top)
        self.bottom_y = self.top_height + PIPE_GAP

    def update(self):
        """Scrolls pipe leftward according to PIPE_SPEED."""
        self.x -= PIPE_SPEED

    def is_offscreen(self):
        """Returns True if pipe completely moves past left edge of screen."""
        return self.x < -self.width - 20

    def get_rects(self):
        """Returns top and bottom pipe bounding boxes for precise collision testing."""
        top_rect = pygame.Rect(int(self.x), 0, self.width, int(self.top_height))
        bottom_rect = pygame.Rect(int(self.x), int(self.bottom_y), self.width, int(SCREEN_HEIGHT - GROUND_HEIGHT - self.bottom_y))
        return top_rect, bottom_rect

    def draw(self, surface):
        """
        Draws classic green pipes complete with decorative lip caps, inner 
        highlights, and dark outline borders using Pygame draw methods.
        """
        top_rect, bottom_rect = self.get_rects()
        cap_height = 24
        cap_overhang = 5

        # --- DRAW TOP PIPE BODY ---
        pygame.draw.rect(surface, PIPE_COLOR, top_rect)
        pygame.draw.rect(surface, PIPE_BORDER_COLOR, top_rect, 2)
        # Inner 3D highlight strip
        pygame.draw.rect(surface, PIPE_HIGHLIGHT_COLOR, (top_rect.x + 6, top_rect.y, 8, top_rect.height))

        # Top Pipe Bottom Cap
        top_cap_rect = pygame.Rect(top_rect.x - cap_overhang, top_rect.bottom - cap_height, top_rect.width + (cap_overhang * 2), cap_height)
        pygame.draw.rect(surface, PIPE_COLOR, top_cap_rect)
        pygame.draw.rect(surface, PIPE_BORDER_COLOR, top_cap_rect, 2)
        pygame.draw.rect(surface, PIPE_HIGHLIGHT_COLOR, (top_cap_rect.x + 6, top_cap_rect.y, 8, top_cap_rect.height))

        # --- DRAW BOTTOM PIPE BODY ---
        pygame.draw.rect(surface, PIPE_COLOR, bottom_rect)
        pygame.draw.rect(surface, PIPE_BORDER_COLOR, bottom_rect, 2)
        # Inner 3D highlight strip
        pygame.draw.rect(surface, PIPE_HIGHLIGHT_COLOR, (bottom_rect.x + 6, bottom_rect.y, 8, bottom_rect.height))

        # Bottom Pipe Top Cap
        bottom_cap_rect = pygame.Rect(bottom_rect.x - cap_overhang, bottom_rect.y, bottom_rect.width + (cap_overhang * 2), cap_height)
        pygame.draw.rect(surface, PIPE_COLOR, bottom_cap_rect)
        pygame.draw.rect(surface, PIPE_BORDER_COLOR, bottom_cap_rect, 2)
        pygame.draw.rect(surface, PIPE_HIGHLIGHT_COLOR, (bottom_cap_rect.x + 6, bottom_cap_rect.y, 8, bottom_cap_rect.height))


class Game:
    """
    Main Game State Engine handling loop transitions, pipe spawner timers,
    collision validation logic, score tracking, UI displays, and theme switching.
    """
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Flappy Bird - MCA Practical Project")
        self.clock = pygame.time.Clock()

        # Dynamic theme state
        self.is_night = IS_NIGHT_MODE
        self.theme_button = ThemeButton(15, 15)

        # Fonts setup (System default fonts used to eliminate external file dependence)
        self.font_large = pygame.font.SysFont("Arial", 42, bold=True)
        self.font_medium = pygame.font.SysFont("Arial", 26, bold=True)
        self.font_small = pygame.font.SysFont("Arial", 18, bold=True)

        self.background = Background()
        self.ground = Ground()

        self.high_score = 0
        self.last_pipe_time = 0

        # State options: 'READY', 'PLAYING', 'GAMEOVER'
        self.state = 'READY'
        self.reset_game()

    def toggle_theme(self):
        """Switches theme between Day and Night mode."""
        self.is_night = not self.is_night

    def reset_game(self):
        """Resets bird, clears pipe lists, and zeroes active score."""
        self.bird = Bird(SCREEN_WIDTH // 3, SCREEN_HEIGHT // 2 - 30)
        self.pipes = []
        self.score = 0
        self.last_pipe_time = pygame.time.get_ticks()

    def spawn_pipe(self):
        """Instantiates a new pair of pipes off-screen to the right."""
        self.pipes.append(Pipe(SCREEN_WIDTH + 20))

    def check_collisions(self):
        """
        Checks bounding collisions between bird, ceiling, ground floor, 
        and all active obstacle pipes on screen.
        """
        bird_rect = self.bird.get_mask_rect()

        # Ceiling Collision
        if bird_rect.top <= 0:
            return True

        # Ground Collision
        if bird_rect.bottom >= SCREEN_HEIGHT - GROUND_HEIGHT:
            return True

        # Pipe Collisions
        for pipe in self.pipes:
            top_rect, bottom_rect = pipe.get_rects()
            if bird_rect.colliderect(top_rect) or bird_rect.colliderect(bottom_rect):
                return True

        return False

    def update(self):
        """Main game logic tick update."""
        self.background.update_clouds()

        if self.state == 'READY':
            # Idle hovering motion before starting
            self.ground.update()
            self.bird.y = (SCREEN_HEIGHT // 2 - 30) + math.sin(pygame.time.get_ticks() * 0.005) * 8

        elif self.state == 'PLAYING':
            self.bird.update()
            self.ground.update()

            # Pipe Spawning Logic based on time interval
            current_time = pygame.time.get_ticks()
            if current_time - self.last_pipe_time > PIPE_FREQUENCY:
                self.spawn_pipe()
                self.last_pipe_time = current_time

            # Update pipes and check scoring
            for pipe in list(self.pipes):
                pipe.update()

                # Score point when bird passes pipe center
                if not pipe.passed and pipe.x + pipe.width < self.bird.x:
                    pipe.passed = True
                    self.score += 1
                    if self.score > self.high_score:
                        self.high_score = self.score

                # Remove off-screen pipes
                if pipe.is_offscreen():
                    self.pipes.remove(pipe)

            # Evaluate Collision
            if self.check_collisions():
                self.state = 'GAMEOVER'

        elif self.state == 'GAMEOVER':
            # Drop bird down to ground upon collision
            if self.bird.get_mask_rect().bottom < SCREEN_HEIGHT - GROUND_HEIGHT:
                self.bird.velocity += GRAVITY
                self.bird.y += self.bird.velocity

    def draw(self):
        """Main game render pipeline."""
        # 1. Render Environment Background according to current theme state
        self.background.draw(self.screen, self.is_night)

        # 2. Render Pipes
        for pipe in self.pipes:
            pipe.draw(self.screen)

        # 3. Render Ground
        self.ground.draw(self.screen)

        # 4. Render Bird
        self.bird.draw(self.screen)

        # 5. Render Theme Toggle Button (Always accessible)
        self.theme_button.draw(self.screen, self.is_night)

        # 6. Render UI Overlays according to state
        if self.state == 'READY':
            draw_text_with_shadow(self.screen, "FLAPPY BIRD", self.font_large, TEXT_COLOR, TEXT_SHADOW_COLOR, (SCREEN_WIDTH // 2, 140))
            draw_text_with_shadow(self.screen, "Press SPACE to Jump", self.font_medium, TEXT_COLOR, TEXT_SHADOW_COLOR, (SCREEN_WIDTH // 2, 260))
            draw_text_with_shadow(self.screen, "Press SPACE to Start", self.font_small, (255, 230, 150), TEXT_SHADOW_COLOR, (SCREEN_WIDTH // 2, 310))

        elif self.state == 'PLAYING':
            # Active Score counter at top center
            draw_text_with_shadow(self.screen, str(self.score), self.font_large, TEXT_COLOR, TEXT_SHADOW_COLOR, (SCREEN_WIDTH // 2, 50))

        elif self.state == 'GAMEOVER':
            # Semi-transparent dark overlay for Game Over screen background
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 100))
            self.screen.blit(overlay, (0, 0))

            # Game Over Card
            card_rect = pygame.Rect(40, 150, SCREEN_WIDTH - 80, 240)
            pygame.draw.rect(self.screen, (222, 216, 149), card_rect, border_radius=12)
            pygame.draw.rect(self.screen, (112, 104, 52), card_rect, 4, border_radius=12)

            draw_text_with_shadow(self.screen, "GAME OVER", self.font_large, (220, 50, 50), TEXT_SHADOW_COLOR, (SCREEN_WIDTH // 2, 190))
            draw_text_with_shadow(self.screen, f"Score: {self.score}", self.font_medium, (50, 50, 50), (200, 200, 200), (SCREEN_WIDTH // 2, 250))
            draw_text_with_shadow(self.screen, f"Best Score: {self.high_score}", self.font_medium, (50, 50, 50), (200, 200, 200), (SCREEN_WIDTH // 2, 290))
            draw_text_with_shadow(self.screen, "Press SPACE to Restart", self.font_small, (30, 30, 30), (180, 180, 180), (SCREEN_WIDTH // 2, 340))

        pygame.display.flip()

    def run(self):
        """Main game loop managing events, tick updates, and rendering at 60 FPS."""
        running = True
        while running:
            self.clock.tick(60)  # Maintain stable 60 FPS frame rate

            # Handle user events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                # Handle Mouse Clicks (Theme button toggle)
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if self.theme_button.is_clicked(event.pos):
                        self.toggle_theme()

                # Handle Keyboard Input
                if event.type == pygame.KEYDOWN:
                    # Press 'T' key anytime to toggle theme
                    if event.key == pygame.K_t:
                        self.toggle_theme()

                    # Press SPACE to Jump / Start / Restart
                    if event.key == pygame.K_SPACE:
                        if self.state == 'READY':
                            self.state = 'PLAYING'
                            self.bird.jump()
                        elif self.state == 'PLAYING':
                            self.bird.jump()
                        elif self.state == 'GAMEOVER':
                            self.reset_game()
                            self.state = 'READY'

            self.update()
            self.draw()

        pygame.quit()
        sys.exit()


# =============================================================================
# PROGRAM ENTRY POINT
# =============================================================================
if __name__ == '__main__':
    game = Game()
    game.run()