[GAME_DESIGN_DOCUMENT.md](https://github.com/user-attachments/files/36829888/GAME_DESIGN_DOCUMENT.md)
# Mars Invaders - Game Design Document (GDD)

**Version:** 1.0 (Final Polish)
**Date:** 2026-12-23
**Author:** AI Agent / Seeker Collaboration
**Project Status:** Complete (Mini-Game Prototype)

---

## 🕹️ 1. Game Overview
**Concept:** A fixed-screen, side-scrolling shooter where the player (the laser cannon) defends Earth from an advancing, wave-based enemy formation (the invaders).
**Objective:** Survive as many waves as possible and achieve the highest score.
**Core Loop:** Check Input $\rightarrow$ Update State $\rightarrow$ Check Collisions $\rightarrow$ Draw Screen.

## 🧱 2. Technical Architecture (The Code Blueprint)
**Language:** Python
**Library:** Pygame
**Design Pattern:** Object-Oriented (Implemented via Python Dictionaries/Lists)
**Key Concept:** State Management (The variables that track the current status of the game, like `player_health`, `wave_count`, `enemy_direction`).

**Crucial Structural Note (Scope Management):**
Due to the complexity of modifying global variables (`player_health`, `score`, `enemies`, etc.) across multiple functions (like collision checks and wave resets), we must use the `global` keyword at the top of the script to explicitly tell Python that these variables are shared state.

---

## 📐 3. Core Components & Mechanics

### A. Player (The Cannon)
*   **Movement:** Constrained to the X-axis (left/right).
*   **Drawing:** Uses a diamond polygon shape defined by its center coordinates.
*   **Input:** Uses `pygame.key.get_pressed()` to check for *continuous* input, allowing smooth movement.
*   **Action:** Fires projectiles on a timed cooldown (`bullet_cooldown`).

### B. Enemy Formation (The Invaders)
*   **Structure:** Managed as a list of dictionaries, where each dictionary holds the enemy's unique state (`x`, `y`, `active`, `row`, `col`).
*   **Movement (The Logic):**
    1.  **Boundary Check:** The formation checks the `min_x` and `max_x` of all active enemies against the screen edges.
    2.  **State Change:** If the edge is hit, the `enemy_direction` is flipped, and the `enemy_move_down` flag is set.
    3.  **Execution:** The formation then drops vertically and immediately starts moving in the new horizontal direction.
*   **Difficulty:** Speed variables (`enemy_speed_x`, `enemy_speed_y`) scale up based on the current wave number (`wave_count`), increasing difficulty.

### C. Projectiles (The Action)
*   **Player Bullets:** Move upwards, constrained by the player's current location.
*   **Enemy Bullets:** Move downwards, spawned randomly from any active enemy.
*   **Movement:** All projectiles are moved based on their stored `speed` variable each frame.
*   **Cleanup:** At the end of the loop, any projectile that moves off-screen is filtered out of its respective list.

### D. Collision Resolution (The Physics)
*   **Method:** We use `pygame.Rect.colliderect()`—checking the bounding boxes of the objects.
*   **Player Bullet vs Enemy:** If a hit occurs, the enemy is marked `'active': False` (deactivating it) and the bullet is removed.
*   **Enemy Bullet vs Player:** If a hit occurs, the `global player_health` is decremented, and the enemy bullet is marked for removal.

---

## 📈 4. Game Flow: The Progression

1.  **Start:** `wave_count` is 1. `initialize_wave(1)` runs, setting initial positions and speeds.
2.  **Win Condition:** When `all(not e['active'] for e in enemies)` is true, the game enters the Wave Management sequence.
    *   The score increases, the wave count increases.
    *   `initialize_wave(wave_count)` is called again, resetting the entire field and increasing difficulty.
3.  **Lose Condition:** The game ends if `player_health <= 0` or a collision happens that sets `player_hit = True`.

---

## 🚀 Future Expansion Roadmap (V2.0)

1.  **Enemy Types:** Implement different enemy types (e.g., Crab, Squid) with unique movement patterns or firing rates.
2.  **Power-Ups:** Add randomized, temporary power-ups (e.g., Triple Shot, Shield) that modify the player's stats or projectile behavior.
3.  **Level Design:** Introduce structural elements like "shields" or "barriers" that the player must shoot to clear the path (returning to the original concept).
4.  **Audio:** Integrating background music and sound effects to greatly enhance immersion.
