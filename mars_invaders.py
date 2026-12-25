import pygame
import sys
import random 
import math 

# --- 1. Initialization ---
pygame.init()

# --- 2. Setup Constants and Screen ---
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
SCREEN_SIZE = (SCREEN_WIDTH, SCREEN_HEIGHT)
screen = pygame.display.set_caption("Mars Invaders - Final Build")

# Colors
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0) # Player Color
BLUE = (0, 0, 255) # Enemy Color
YELLOW = (255, 255, 0) # Bullet Color
WHITE = (255, 255, 255) # Star Color

# Initialize font and clock globally for the module scope
font = pygame.font.Font(None, 36)
clock = pygame.time.Clock()

# --- Helper Function for Drawing ---
def get_rect_for_object(center_x, center_y, size):
    """Returns a pygame.Rect representing the object's bounding box."""
    half_size = size / 2
    # Using pygame.Rect constructor for maximum compliance
    return pygame.Rect(center_x - half_size, center_y - half_size, size, size)


class Star:
    """Represents a single star particle."""
    def __init__(self):
        self.x = random.randint(0, SCREEN_WIDTH)
        self.y = random.randint(-50, 0) # Start above the visible screen area
        self.size = random.randint(1, 2) # Original range was 2-4
        self.speed = random.uniform(1, 3) # Variable speed for more natural look
        self.color = WHITE
    
    def update(self):
        self.y += self.speed
        # Loop effect: if it falls below the screen, reset it to the top
        if self.y > SCREEN_HEIGHT + self.size:
            self.y = random.randint(-50, 0)
            self.x = random.randint(0, SCREEN_WIDTH)
            self.speed = random.uniform(1, 3)

    def draw(self, surface):
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.size)


class Game:
    """
    Manages the entire state of the game, encapsulating all variables and logic.
    """
    def __init__(self):
        # --- Player Setup ---
        self.player_size = 50
        self.player_x = SCREEN_WIDTH // 2 - self.player_size // 2
        self.player_y = SCREEN_HEIGHT - self.player_size - 10
        self.player_speed = 10

        # --- Enemy Grid & State Setup ---
        self.num_rows = 4
        self.num_cols = 10
        self.enemy_size = 30

        self.enemies = [] 

        # State variables that control the entire formation's movement
        self.enemy_direction = 1 
        self.enemy_move_down = False 

        # --- Projectile Management ---
        self.bullets = [] 
        self.enemy_bullets = [] 
        self.last_shot_time = pygame.time.get_ticks()
        self.last_enemy_shot_time = pygame.time.get_ticks()
        self.bullet_cooldown = 300 # Cooldown to slow the player down
        self.enemy_shoot_cooldown = random.randint(500, 1500)

        # --- Game State ---
        self.score = 0
        self.player_health = 3 
        self.wave_count = 1 
        
        # Star System Setup
        # STARS ARE NOT INITIALIZED HERE TO START THE GAME QUIETLY
        self.stars = [Star() for _ in range(50)] # Keeping the list for updates, but initial visibility is handled in run_game
        
        # Initial setup call
        self.enemy_speed_x = 3 
        self.enemy_speed_y = 2 
        self.initialize_wave(1)


    def initialize_wave(self, wave):
        """
        Resets the enemy formation and spawns new enemies based on the wave number.
        """
        self.enemies = []
        
        # Difficulty Scaling: Increase speed based on wave count
        self.enemy_speed_x = 3 + (wave - 1) * 0.5
        self.enemy_speed_y = 2 + (wave - 1) * 0.2
        
        # Initial spawning logic: Placing enemies in a grid pattern
        for row in range(self.num_rows):
            for col in range(self.num_cols):
                x = 50 + col * (self.enemy_size + 20)
                y = 50 + row * (self.enemy_size + 20)
                
                # LOGIC UPDATE: The last row (row 3) now takes 2 hits.
                enemy_health = 2 if row == self.num_rows - 1 else 1
                self.enemies.append({
                    'x': x, 
                    'y': y, 
                    'row': row, 
                    'col': col,
                    'active': True,
                    'health': enemy_health
                })
        
        # Reset direction and state flags
        self.enemy_direction = 1 
        self.enemy_move_down = False 

    def handle_player_input(self):
        """Processes user input events and returns True if the game should continue."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False # Signal to quit
            
            # Player Firing Logic (Triggered by Spacebar press)
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    current_time = pygame.time.get_ticks()
                    if current_time - self.last_shot_time > self.bullet_cooldown:
                        # Create a new bullet object (Projectile)
                        # Player bullet speed is 5 (50% reduction)
                        new_bullet = {'x': self.player_x + self.player_size/2, 'y': self.player_y - 20, 'speed': 5}
                        self.bullets.append(new_bullet)
                        self.last_shot_time = current_time
        return True # Signal to continue running

    def update_player_movement(self):
        """Calculates new player position based on key presses."""
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            self.player_x -= self.player_speed
        if keys[pygame.K_RIGHT]:
            self.player_x += self.player_speed
        
        # Boundary Checking
        self.player_x = max(0, min(self.player_x, SCREEN_WIDTH - self.player_size))

    def update_enemy_movement(self):
        """Handles the entire formation movement logic."""
        
        # 1. Determine Boundaries (Find min/max X of all active enemies)
        min_x = SCREEN_WIDTH
        max_x = 0
        
        for enemy in self.enemies:
            if enemy['active']:
                # We use the Rect for boundaries now
                enemy_rect = pygame.Rect(enemy['x'] - self.enemy_size/2, enemy['y'] - self.enemy_size/2, self.enemy_size, self.enemy_size)
                
                if enemy_rect.left < min_x:
                    min_x = enemy_rect.left
                if enemy_rect.right > max_x:
                    max_x = enemy_rect.right
                    
        # 2. Check the overall status of the formation (The Trigger)
        needs_to_move_down = False
        
        # Check if the formation hit the left or right edge of the screen
        if self.enemy_direction == 1 and max_x >= SCREEN_WIDTH - 20:
            needs_to_move_down = True
        elif self.enemy_direction == -1 and min_x <= 20:
            needs_to_move_down = True
            
        # 3. Execute the Movement (The marching and descending logic)
        if needs_to_move_down:
            self.enemy_direction *= -1 # Reverse direction
            self.enemy_move_down = True 
            
            # Update every enemy's Y position and reset the horizontal movement state
            for enemy in self.enemies:
                if enemy['active']:
                    enemy['y'] += self.enemy_speed_y # Drop them down
                    
        # 4. Move all enemies horizontally
        for enemy in self.enemies:
            if enemy['active']:
                enemy['x'] += self.enemy_direction * self.enemy_speed_x
                
                self.enemy_move_down = False 

    def update_projectiles_and_enemy_firing(self):
        """Handles projectile movement and controls random enemy firing."""
        
        # 5a. Update Player Projectiles (Movement)
        for bullet in self.bullets:
            bullet['y'] -= bullet['speed']
            
        # 5b. Update Enemy Projectiles (Movement)
        current_time = pygame.time.get_ticks()
        if current_time - self.last_enemy_shot_time > self.enemy_shoot_cooldown:
            active_enemies = [e for e in self.enemies if e['active']]
            if active_enemies:
                random_enemy = random.choice(active_enemies)
                new_bullet = {'x': random_enemy['x'] + self.enemy_size/2, 'y': random_enemy['y'] + self.enemy_size, 'speed': 8}
                self.enemy_bullets.append(new_bullet)
                self.last_enemy_shot_time = current_time
            
        # Move all active projectiles
        for bullet in self.bullets:
            bullet['y'] -= bullet['speed']
        for bullet in self.enemy_bullets:
            bullet['y'] += bullet['speed']

    def check_collisions(self):
        """Handles all interaction logic, ensuring both colliding objects are removed."""
        
        # --- 1. Track Objects for Removal ---
        bullets_to_remove = set() # Stores the indices of player bullets to remove
        enemy_bullets_to_remove = set() # Stores the indices of enemy bullets to remove
        enemies_to_deactivate = set() # Stores indices of enemies hit
        
        # --- 2. Player Bullet vs. Enemy Collision ---
        for i, bullet in enumerate(self.bullets):
            player_bullet_rect = pygame.Rect(bullet['x'] - 10, bullet['y'], 20, 10)
            
            for j, enemy in enumerate(self.enemies):
                if enemy['active']:
                    enemy_rect = pygame.Rect(enemy['x'] - self.enemy_size/2, enemy['y'] - self.enemy_size/2, self.enemy_size, self.enemy_size)
                    
                    if player_bullet_rect.colliderect(enemy_rect):
                        # Collision detected! Damage enemy and mark bullet for removal.
                        bullets_to_remove.add(i)
                        
                        # Apply damage and check if the enemy is defeated
                        self.enemies[j]['health'] -= 1
                        self.score += 5 # Reward per hit
                        
                        if self.enemies[j]['health'] <= 0:
                            enemies_to_deactivate.add(j)
                        
                        break

        # --- 3. Enemy Bullet vs. Player Collision ---
        player_rect = pygame.Rect(self.player_x, self.player_y, self.player_size, self.player_size)
        
        for i, bullet in enumerate(self.enemy_bullets):
            enemy_bullet_rect = pygame.Rect(bullet['x'] - 10, bullet['y'], 20, 10)
            
            if enemy_bullet_rect.colliderect(player_rect):
                enemy_bullets_to_remove.add(i)
                # Player takes damage
                self.player_health -= 1
                if self.player_health < 0:
                    self.player_health = 0 # Cap at zero

        # --- 4. Collision Resolution (The Removal Phase) ---
        
        # Remove collided bullets
        self.bullets = [bullet for i, bullet in enumerate(self.bullets) if i not in bullets_to_remove]
        
        # Remove collided enemy bullets
        self.enemy_bullets = [bullet for i, bullet in enumerate(self.enemy_bullets) if i not in enemy_bullets_to_remove]
        
        # Deactivate hit enemies
        for j in enemies_to_deactivate:
            self.enemies[j]['active'] = False

        # --- 5. Check Win/Loss Condition After Collision ---
        if self.player_health <= 0:
            print("\n\n**************************************")
            print("**************************************")
            print("!!! GAME OVER !!! Player hit!")
            print(f"Final Score: {self.score} | Wave Reached: {self.wave_count}")
            print("**************************************\n")
            self.player_health = 0 


    def cleanup_lists(self):
        """Removes projectiles that have left the screen."""
        
        # Filter logic: only keep bullets that are still on screen vertically and within reasonable X bounds
        self.bullets = [bullet for bullet in self.bullets if bullet['y'] > -20 and bullet['y'] < SCREEN_HEIGHT]
        
        # Filter enemy bullets
        self.enemy_bullets = [bullet for bullet in self.enemy_bullets if bullet['y'] > -20 and bullet['y'] < SCREEN_HEIGHT]

    # --- WAVE MANAGEMENT (The New System) ---
    def check_wave_completion(self):
        """Checks if all enemies are defeated to signal a new wave."""
        
        # Check if all enemies are defeated
        all_enemies_defeated = all(not e['active'] for e in self.enemies)

        if all_enemies_defeated:
            print("\n\n**************************************")
            print("**************************************")
            print(f"*** WAVE {self.wave_count} CLEARED! ***")
            print("**************************************\n")
            
            # Resetting the Game State for the next wave
            self.wave_count += 1
            
            # Minor health recovery for progression
            self.player_health = min(self.player_health + 1, 3) 
            
            # Reset the formation and increase difficulty
            self.initialize_wave(self.wave_count)


# --- Game Over Screen Logic ---
def draw_game_over_screen(screen, final_score, final_wave):
    """Displays a final, static screen after the game loop ends."""
    # Draw a semi-transparent black overlay
    overlay = pygame.Surface(SCREEN_SIZE)
    overlay.set_alpha(150) # Transparency value (out of 255)
    overlay.fill((0, 0, 0))
    pygame.draw.rect(screen, overlay, pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT))

    # Draw the final message
    game_over_text = font.render("GAME OVER! Press any key to quit.", True, (255, 255, 255))
    text_rect = pygame.Rect(SCREEN_WIDTH//2 - 150, SCREEN_HEIGHT//2, 300, 50)
    pygame.draw.rect(screen, (0, 0, 0), text_rect) # Background box for readability
    screen.blit(game_over_text, (SCREEN_WIDTH//2 - 150, SCREEN_HEIGHT//2))

    # Redraw final score data on top of the overlay
    final_score_text = font.render(f'FINAL SCORE: {final_score} | WAVES: {final_wave}', True, (255, 255, 255))
    screen.blit(final_score_text, (SCREEN_WIDTH//2 - 150, SCREEN_HEIGHT//2 + 50))
    
    pygame.display.flip()
    
    # Wait for user input before quitting
    pygame.time.wait(2000) # Wait 2 seconds before quitting


def run_game():
    """
    Initializes and runs the main game loop, managing the display surface state
    to prevent drawing errors.
    """
    # 1. Initialize Display Surface (CRITICAL FIX)
    # This MUST be the first step in the loop logic to ensure 'screen' exists.
    screen = pygame.display.set_mode(SCREEN_SIZE)
    
    # 2. Instantiate the game state object
    game = Game()
    
    # 3. Main Game Loop
    running = True
    while running:
        # A. Event Handling (Checking for Input)
        if not game.handle_player_input():
            running = False
        
        # B. Update State (Calculating new positions)
        game.update_player_movement()
        game.update_enemy_movement()
        game.update_projectiles_and_enemy_firing()

        # C. Collision Detection & State Update
        game.check_collisions()
        
        # D. Cleanup & Wave Check
        game.cleanup_lists()
        game.check_wave_completion()
        
        # --- STAR UPDATE ---
        for star in game.stars:
            star.update()

        # Check for Game Over Condition (Player hit or health depletion)
        if game.player_health <= 0:
            running = False

        # E. Drawing (Rendering the new frame)
        
        # 1. Fill the background (clears the previous frame)
        pygame.draw.rect(screen, BLACK, pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT))
        
        # 2. Draw the Stars (Background Effect)
        for star in game.stars:
            star.draw(screen)

        # 3. Draw the objects
        # --- Player Rectangle ---
        player_rect = pygame.Rect(game.player_x, game.player_y, game.player_size, game.player_size)
        pygame.draw.rect(screen, RED, player_rect)
        
        # --- Enemy Rectangles ---
        for enemy in game.enemies:
            if enemy['active']:
                # Use the enemy's calculated bounding box (Rect)
                enemy_rect = pygame.Rect(enemy['x'] - game.enemy_size/2, enemy['y'] - game.enemy_size/2, game.enemy_size, game.enemy_size)
                pygame.draw.rect(screen, BLUE, enemy_rect)
        
        # 3. Draw the score and health (UI elements)
        score_text = font.render(f'Score: {game.score}', True, (255, 255, 255))
        screen.blit(score_text, (10, 10))
        
        health_text = font.render(f'Health: {game.player_health}', True, (255, 255, 255))
        screen.blit(health_text, (10, 40))
        
        # 4. Draw Projectiles (THE FEATURE)
        # Player Bullets (Yellow)
        for bullet in game.bullets:
            pygame.draw.rect(screen, YELLOW, pygame.Rect(bullet['x'] - 10, bullet['y'], 20, 10))
        
        # Enemy Bullets (Red/Orange)
        for bullet in game.enemy_bullets:
            pygame.draw.rect(screen, RED, pygame.Rect(bullet['x'] - 10, bullet['y'], 20, 10))
        
        # 5. Update the display
        pygame.display.flip()
        
        # Control the frame rate
        clock.tick(60)

    # 6. Final Cleanup
    draw_game_over_screen(screen, game.score, game.wave_count)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    run_game()
