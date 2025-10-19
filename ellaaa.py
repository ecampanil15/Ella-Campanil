import pygame
import random
import math
import os

# Initialize Pygame
pygame.init()
pygame.mixer.init()  # Initialize the mixer for sound

# Screen dimensions
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Space Defender")

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 120, 255)
YELLOW = (255, 255, 0)
PURPLE = (180, 0, 255)

# Load sound effects
try:
    # Shooting sound
    shoot_sound = pygame.mixer.Sound(os.path.join('sounds', 'shoot.wav'))
    shoot_sound.set_volume(0.3)
    
    # Enemy explosion sound
    explosion_sound = pygame.mixer.Sound(os.path.join('sounds', 'explosion.wav'))
    explosion_sound.set_volume(0.4)
    
    # Player death sound
    death_sound = pygame.mixer.Sound(os.path.join('sounds', 'death.wav'))
    death_sound.set_volume(0.5)
    
    # Power-up collection sound
    powerup_sound = pygame.mixer.Sound(os.path.join('sounds', 'powerup.wav'))
    powerup_sound.set_volume(0.4)
    
    # Load background music
    pygame.mixer.music.load(os.path.join('sounds', 'background_music.mp3'))
    pygame.mixer.music.set_volume(0.3)
    
    # Start background music (loop indefinitely)
    pygame.mixer.music.play(-1)
    
    sounds_loaded = True
except:
    # If sound files aren't found, we'll continue without sounds
    print("Sound files not found. Continuing without audio.")
    sounds_loaded = False

# Player class
class Player:
    def __init__(self):
        self.width = 50
        self.height = 40
        self.x = WIDTH // 2 - self.width // 2
        self.y = HEIGHT - self.height - 20
        self.speed = 5
        self.color = BLUE
        self.lives = 3
        self.shoot_cooldown = 0
        self.power_level = 1
        self.power_timer = 0

    def draw(self):
        # Draw player ship
        pygame.draw.polygon(screen, self.color, [
            (self.x + self.width // 2, self.y),
            (self.x, self.y + self.height),
            (self.x + self.width, self.y + self.height)
        ])
        # Draw engine glow
        pygame.draw.polygon(screen, YELLOW, [
            (self.x + self.width // 2 - 10, self.y + self.height),
            (self.x + self.width // 2, self.y + self.height + 15),
            (self.x + self.width // 2 + 10, self.y + self.height)
        ])

    def move(self, direction):
        if direction == "left" and self.x > 0:
            self.x -= self.speed
        if direction == "right" and self.x < WIDTH - self.width:
            self.x += self.speed

    def shoot(self, bullets):
        if self.shoot_cooldown == 0:
            if self.power_level == 1:
                bullets.append(Bullet(self.x + self.width // 2, self.y, self.power_level))
            elif self.power_level == 2:
                bullets.append(Bullet(self.x + self.width // 4, self.y, self.power_level))
                bullets.append(Bullet(self.x + 3 * self.width // 4, self.y, self.power_level))
            else:  # power_level 3
                bullets.append(Bullet(self.x + self.width // 2, self.y, self.power_level))
                bullets.append(Bullet(self.x + self.width // 4, self.y + 10, self.power_level))
                bullets.append(Bullet(self.x + 3 * self.width // 4, self.y + 10, self.power_level))
            
            # Play shooting sound
            if sounds_loaded:
                shoot_sound.play()
                
            self.shoot_cooldown = 10

    def update(self):
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1
        if self.power_timer > 0:
            self.power_timer -= 1
            if self.power_timer == 0:
                self.power_level = 1

# Bullet class
class Bullet:
    def __init__(self, x, y, power_level):
        self.x = x
        self.y = y
        self.speed = 7
        self.color = YELLOW
        self.power = power_level
        self.width = 3 + power_level
        self.height = 10 + power_level * 2

    def draw(self):
        pygame.draw.rect(screen, self.color, (self.x - self.width // 2, self.y, self.width, self.height))

    def move(self):
        self.y -= self.speed

    def off_screen(self):
        return self.y < 0

# Enemy class
class Enemy:
    def __init__(self, x, y, enemy_type):
        self.x = x
        self.y = y
        self.type = enemy_type
        self.speed = 1 + enemy_type * 0.5
        self.health = 1 + enemy_type
        self.width = 30 + enemy_type * 10
        self.height = 30 + enemy_type * 10
        self.color = [RED, PURPLE, YELLOW][enemy_type]
        self.shoot_cooldown = random.randint(50, 150)

    def draw(self):
        pygame.draw.rect(screen, self.color, (self.x, self.y, self.width, self.height))
        # Draw details based on enemy type
        if self.type == 0:  # Basic enemy
            pygame.draw.circle(screen, BLACK, (self.x + self.width // 2, self.y + self.height // 2), 5)
        elif self.type == 1:  # Stronger enemy
            pygame.draw.polygon(screen, BLACK, [
                (self.x + self.width // 2, self.y + 5),
                (self.x + 5, self.y + self.height - 5),
                (self.x + self.width - 5, self.y + self.height - 5)
            ])
        else:  # Fast enemy
            pygame.draw.rect(screen, BLACK, (self.x + 5, self.y + 5, self.width - 10, self.height - 10))

    def move(self):
        self.y += self.speed

    def off_screen(self):
        return self.y > HEIGHT

    def shoot(self, enemy_bullets):
        if self.shoot_cooldown <= 0:
            enemy_bullets.append(EnemyBullet(self.x + self.width // 2, self.y + self.height))
            self.shoot_cooldown = random.randint(100, 200)
        else:
            self.shoot_cooldown -= 1

# Enemy Bullet class
class EnemyBullet:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.speed = 3
        self.radius = 5
        self.color = RED

    def draw(self):
        pygame.draw.circle(screen, self.color, (self.x, self.y), self.radius)

    def move(self):
        self.y += self.speed

    def off_screen(self):
        return self.y > HEIGHT

# Power-up class
class PowerUp:
    def __init__(self, x, y, power_type):
        self.x = x
        self.y = y
        self.type = power_type  # 0: rapid fire, 1: shield, 2: life
        self.speed = 2
        self.width = 20
        self.height = 20
        self.colors = [GREEN, BLUE, YELLOW]

    def draw(self):
        pygame.draw.rect(screen, self.colors[self.type], (self.x, self.y, self.width, self.height))
        # Draw symbol based on type
        if self.type == 0:  # Rapid fire
            pygame.draw.rect(screen, WHITE, (self.x + 5, self.y + 5, 10, 10))
        elif self.type == 1:  # Shield
            pygame.draw.circle(screen, WHITE, (self.x + self.width // 2, self.y + self.height // 2), 6, 2)
        else:  # Extra life
            pygame.draw.polygon(screen, WHITE, [
                (self.x + self.width // 2, self.y + 5),
                (self.x + 5, self.y + self.height - 5),
                (self.x + self.width - 5, self.y + self.height - 5)
            ])

    def move(self):
        self.y += self.speed

    def off_screen(self):
        return self.y > HEIGHT

# Boss class
class Boss:
    def __init__(self):
        self.width = 100
        self.height = 80
        self.x = WIDTH // 2 - self.width // 2
        self.y = 50
        self.speed = 2
        self.health = 50
        self.max_health = 50
        self.color = PURPLE
        self.direction = 1
        self.shoot_cooldown = 0

    def draw(self):
        # Draw boss ship
        pygame.draw.rect(screen, self.color, (self.x, self.y, self.width, self.height))
        pygame.draw.polygon(screen, RED, [
            (self.x, self.y),
            (self.x - 20, self.y + self.height // 2),
            (self.x, self.y + self.height)
        ])
        pygame.draw.polygon(screen, RED, [
            (self.x + self.width, self.y),
            (self.x + self.width + 20, self.y + self.height // 2),
            (self.x + self.width, self.y + self.height)
        ])
        
        # Draw health bar
        bar_width = 200
        bar_height = 20
        pygame.draw.rect(screen, RED, (WIDTH // 2 - bar_width // 2, 10, bar_width, bar_height))
        pygame.draw.rect(screen, GREEN, (WIDTH // 2 - bar_width // 2, 10, bar_width * (self.health / self.max_health), bar_height))
        pygame.draw.rect(screen, WHITE, (WIDTH // 2 - bar_width // 2, 10, bar_width, bar_height), 2)

    def move(self):
        self.x += self.speed * self.direction
        if self.x <= 0 or self.x >= WIDTH - self.width:
            self.direction *= -1

    def shoot(self, enemy_bullets):
        if self.shoot_cooldown <= 0:
            # Shoot multiple bullets in a pattern
            enemy_bullets.append(EnemyBullet(self.x + self.width // 2, self.y + self.height))
            enemy_bullets.append(EnemyBullet(self.x + 20, self.y + self.height))
            enemy_bullets.append(EnemyBullet(self.x + self.width - 20, self.y + self.height))
            self.shoot_cooldown = 60
        else:
            self.shoot_cooldown -= 1

# Star background
class Star:
    def __init__(self):
        self.x = random.randint(0, WIDTH)
        self.y = random.randint(0, HEIGHT)
        self.size = random.randint(1, 3)
        self.speed = random.randint(1, 3)

    def draw(self):
        pygame.draw.circle(screen, WHITE, (self.x, self.y), self.size)

    def move(self):
        self.y += self.speed
        if self.y > HEIGHT:
            self.y = 0
            self.x = random.randint(0, WIDTH)

# Explosion effect
class Explosion:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.radius = 5
        self.max_radius = 20
        self.growing = True

    def draw(self):
        pygame.draw.circle(screen, YELLOW, (self.x, self.y), self.radius)
        pygame.draw.circle(screen, RED, (self.x, self.y), self.radius - 3)

    def update(self):
        if self.growing:
            self.radius += 1
            if self.radius >= self.max_radius:
                self.growing = False
        else:
            self.radius -= 1
        return self.radius <= 0

# Game setup
player = Player()
bullets = []
enemies = []
enemy_bullets = []
power_ups = []
stars = [Star() for _ in range(100)]
explosions = []
boss = None

# Game variables
score = 0
level = 1
enemy_spawn_timer = 0
power_up_timer = 0
game_over = False
game_won = False
font = pygame.font.SysFont(None, 36)

# Main game loop
clock = pygame.time.Clock()
running = True

while running:
    # Handle events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN and (game_over or game_won):
            if event.key == pygame.K_r:
                # Reset game
                player = Player()
                bullets = []
                enemies = []
                enemy_bullets = []
                power_ups = []
                explosions = []
                boss = None
                score = 0
                level = 1
                enemy_spawn_timer = 0
                game_over = False
                game_won = False
                
                # Restart background music if it has stopped
                if sounds_loaded and not pygame.mixer.music.get_busy():
                    pygame.mixer.music.play(-1)

    if not game_over and not game_won:
        # Handle continuous key presses
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            player.move("left")
        if keys[pygame.K_RIGHT]:
            player.move("right")
        if keys[pygame.K_SPACE]:
            player.shoot(bullets)

        # Update player
        player.update()

        # Spawn enemies
        enemy_spawn_timer += 1
        if enemy_spawn_timer >= 60 - min(level * 5, 50):  # Spawn faster as level increases
            enemy_type = random.randint(0, min(level // 3, 2))  # Stronger enemies as level increases
            enemies.append(Enemy(random.randint(0, WIDTH - 40), -40, enemy_type))
            enemy_spawn_timer = 0

        # Spawn power-ups randomly
        power_up_timer += 1
        if power_up_timer >= 600:  # Every 10 seconds
            power_ups.append(PowerUp(random.randint(0, WIDTH - 20), -20, random.randint(0, 2)))
            power_up_timer = 0

        # Spawn boss every 5 levels
        if level % 5 == 0 and len(enemies) == 0 and boss is None:
            boss = Boss()

        # Update bullets
        for bullet in bullets[:]:
            bullet.move()
            if bullet.off_screen():
                bullets.remove(bullet)

        # Update enemy bullets
        for bullet in enemy_bullets[:]:
            bullet.move()
            if bullet.off_screen():
                enemy_bullets.remove(bullet)

        # Update enemies
        for enemy in enemies[:]:
            enemy.move()
            if enemy.off_screen():
                enemies.remove(enemy)
            else:
                # Enemy shooting
                enemy.shoot(enemy_bullets)

        # Update boss
        if boss:
            boss.move()
            boss.shoot(enemy_bullets)

        # Update power-ups
        for power_up in power_ups[:]:
            power_up.move()
            if power_up.off_screen():
                power_ups.remove(power_up)

        # Update stars
        for star in stars:
            star.move()

        # Update explosions
        for explosion in explosions[:]:
            if explosion.update():
                explosions.remove(explosion)

        # Check collisions - bullets vs enemies
        for bullet in bullets[:]:
            # With regular enemies
            for enemy in enemies[:]:
                if (bullet.x > enemy.x and bullet.x < enemy.x + enemy.width and
                    bullet.y > enemy.y and bullet.y < enemy.y + enemy.height):
                    enemy.health -= bullet.power
                    if enemy.health <= 0:
                        score += (enemy.type + 1) * 10
                        enemies.remove(enemy)
                        explosions.append(Explosion(enemy.x + enemy.width // 2, enemy.y + enemy.height // 2))
                        
                        # Play explosion sound
                        if sounds_loaded:
                            explosion_sound.play()
                            
                    if bullet in bullets:
                        bullets.remove(bullet)
                    break
            
            # With boss
            if boss and (bullet.x > boss.x and bullet.x < boss.x + boss.width and
                         bullet.y > boss.y and bullet.y < boss.y + boss.height):
                boss.health -= bullet.power
                explosions.append(Explosion(bullet.x, bullet.y))
                if bullet in bullets:
                    bullets.remove(bullet)
                if boss.health <= 0:
                    score += 500
                    explosions.append(Explosion(boss.x + boss.width // 2, boss.y + boss.height // 2))
                    
                    # Play explosion sound for boss
                    if sounds_loaded:
                        explosion_sound.play()
                        
                    boss = None
                    level += 1
                    # Heal player when boss is defeated
                    player.lives = min(player.lives + 1, 5)

        # Check collisions - player vs enemy bullets
        for bullet in enemy_bullets[:]:
            if (bullet.x > player.x and bullet.x < player.x + player.width and
                bullet.y > player.y and bullet.y < player.y + player.height):
                enemy_bullets.remove(bullet)
                player.lives -= 1
                explosions.append(Explosion(player.x + player.width // 2, player.y + player.height // 2))
                
                if player.lives <= 0:
                    # Play death sound
                    if sounds_loaded:
                        death_sound.play()
                        pygame.mixer.music.stop()  # Stop background music on death
                    game_over = True

        # Check collisions - player vs enemies
        for enemy in enemies[:]:
            if (player.x < enemy.x + enemy.width and player.x + player.width > enemy.x and
                player.y < enemy.y + enemy.height and player.y + player.height > enemy.y):
                enemies.remove(enemy)
                player.lives -= 1
                explosions.append(Explosion(enemy.x + enemy.width // 2, enemy.y + enemy.height // 2))
                
                # Play explosion sound
                if sounds_loaded:
                    explosion_sound.play()
                    
                if player.lives <= 0:
                    # Play death sound
                    if sounds_loaded:
                        death_sound.play()
                        pygame.mixer.music.stop()  # Stop background music on death
                    game_over = True

        # Check collisions - player vs boss
        if boss and (player.x < boss.x + boss.width and player.x + player.width > boss.x and
                     player.y < boss.y + boss.height and player.y + player.height > boss.y):
            player.lives = 0
            # Play death sound
            if sounds_loaded:
                death_sound.play()
                pygame.mixer.music.stop()  # Stop background music on death
            game_over = True

        # Check collisions - player vs power-ups
        for power_up in power_ups[:]:
            if (player.x < power_up.x + power_up.width and player.x + player.width > power_up.x and
                player.y < power_up.y + power_up.height and player.y + player.height > power_up.y):
                if power_up.type == 0:  # Rapid fire
                    player.power_level = 3
                    player.power_timer = 600  # 10 seconds
                elif power_up.type == 1:  # Shield (extra life in this implementation)
                    player.lives = min(player.lives + 1, 5)
                else:  # Extra life
                    player.lives = min(player.lives + 1, 5)
                    
                # Play power-up collection sound
                if sounds_loaded:
                    powerup_sound.play()
                    
                power_ups.remove(power_up)

        # Level progression
        if len(enemies) == 0 and boss is None and enemy_spawn_timer > 60:
            level += 1
            enemy_spawn_timer = 0

        # Check for win condition
        if level > 10:  # Win after level 10
            game_won = True
            if sounds_loaded:
                pygame.mixer.music.stop()  # Stop background music on win

    # Draw everything
    screen.fill(BLACK)
    
    # Draw stars
    for star in stars:
        star.draw()
    
    # Draw player
    player.draw()
    
    # Draw bullets
    for bullet in bullets:
        bullet.draw()
    
    # Draw enemy bullets
    for bullet in enemy_bullets:
        bullet.draw()
    
    # Draw enemies
    for enemy in enemies:
        enemy.draw()
    
    # Draw boss
    if boss:
        boss.draw()
    
    # Draw power-ups
    for power_up in power_ups:
        power_up.draw()
    
    # Draw explosions
    for explosion in explosions:
        explosion.draw()
    
    # Draw UI
    score_text = font.render(f"Score: {score}", True, WHITE)
    lives_text = font.render(f"Lives: {player.lives}", True, WHITE)
    level_text = font.render(f"Level: {level}", True, WHITE)
    power_text = font.render(f"Power: {player.power_level}", True, WHITE)
    
    screen.blit(score_text, (10, 10))
    screen.blit(lives_text, (10, 50))
    screen.blit(level_text, (WIDTH - 120, 10))
    screen.blit(power_text, (WIDTH - 120, 50))
    
    # Draw game over or win screen
    if game_over:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        screen.blit(overlay, (0, 0))
        
        game_over_text = font.render("GAME OVER", True, RED)
        final_score_text = font.render(f"Final Score: {score}", True, WHITE)
        restart_text = font.render("Press R to Restart", True, GREEN)
        
        screen.blit(game_over_text, (WIDTH // 2 - game_over_text.get_width() // 2, HEIGHT // 2 - 50))
        screen.blit(final_score_text, (WIDTH // 2 - final_score_text.get_width() // 2, HEIGHT // 2))
        screen.blit(restart_text, (WIDTH // 2 - restart_text.get_width() // 2, HEIGHT // 2 + 50))
    
    if game_won:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        screen.blit(overlay, (0, 0))
        
        win_text = font.render("YOU WIN!", True, GREEN)
        final_score_text = font.render(f"Final Score: {score}", True, WHITE)
        restart_text = font.render("Press R to Restart", True, GREEN)
        
        screen.blit(win_text, (WIDTH // 2 - win_text.get_width() // 2, HEIGHT // 2 - 50))
        screen.blit(final_score_text, (WIDTH // 2 - final_score_text.get_width() // 2, HEIGHT // 2))
        screen.blit(restart_text, (WIDTH // 2 - restart_text.get_width() // 2, HEIGHT // 2 + 50))

    # Update display
    pygame.display.flip()
    
    # Cap the frame rate
    clock.tick(60)

pygame.quit()