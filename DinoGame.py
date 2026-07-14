import os
import random
import sys
from pathlib import Path

import pygame

BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"


def get_asset_path(filename):
    return str(ASSETS_DIR / filename)


if os.environ.get("DINO_HEADLESS", "").lower() in {"1", "true", "yes"}:
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

# ----------------- SETUP -----------------
pygame.init()


SCREEN_WIDTH = 800
SCREEN_HEIGHT = 400

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Dino Run")

# Load Images
dino_img = pygame.image.load(get_asset_path("dino.png")).convert_alpha()
dino_img = pygame.transform.scale(dino_img, (50, 50))

cactus_img = pygame.image.load(get_asset_path("fire.png")).convert_alpha()
cactus_img = pygame.transform.scale(cactus_img, (30, 60))

clock = pygame.time.Clock()
FPS = 60

# Colors
BLACK = (0, 0, 0)
RED = (255, 0, 0)
SKY_BLUE = (0, 0, 0)

GROUND_Y = SCREEN_HEIGHT - 50

DINO_SIZE = 40
GRAVITY = 1.5
JUMP_STRENGTH = -20

INITIAL_SPEED = 6
DIFFICULTY_INCREASE = 0.003

font = pygame.font.Font(None, 36)


# ----------------- DINOSAUR -----------------
class Dinosaur:

    def __init__(self):
        self.rect = pygame.Rect(
            80,
            GROUND_Y - DINO_SIZE,
            DINO_SIZE,
            DINO_SIZE
        )

        self.velocity = 0
        self.jumping = False
        

    def jump(self):
        if not self.jumping:
           # First jump from the ground
           self.velocity = JUMP_STRENGTH
           self.jumping = True
        else:
        # Every click while in the air gives an upward boost
            self.velocity -= 5

        # Prevent infinite acceleration
        if self.velocity < -35:
            self.velocity = -35

    def update(self):

        if self.jumping:

            self.rect.y += self.velocity
            self.velocity += GRAVITY

            if self.rect.bottom >= GROUND_Y:
                self.rect.bottom = GROUND_Y
                self.velocity = 0
                self.jumping = False

    def draw(self):
      screen.blit(dino_img, self.rect)

# ----------------- CACTUS -----------------
class Cactus:

    def __init__(self):

        width = random.randint(20, 35)
        height = random.randint(35, 60)

        self.rect = pygame.Rect(
            SCREEN_WIDTH + 20,
            GROUND_Y - height,
            width,
            height
        )

    def update(self, speed):

        self.rect.x -= speed

        return self.rect.right > 0

    def draw(self):
        screen.blit(cactus_img, self.rect)


# ----------------- GAME -----------------
class Game:

    def __init__(self):

        self.dino = Dinosaur()

        self.cactus_list = []

        self.score = 0

        self.speed = INITIAL_SPEED

        self.game_over = False

    def reset(self):
        self.__init__()

    def handle_input(self):

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            # SPACE
            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_SPACE and not self.game_over:
                    self.dino.jump()

                elif event.key == pygame.K_r and self.game_over:
                    self.reset()

            # LEFT CLICK
            if event.type == pygame.MOUSEBUTTONDOWN:

                if event.button == 1 and not self.game_over:
                    self.dino.jump()

    def update(self):

        if self.game_over:
            return

        self.dino.update()

        self.cactus_list = [
            cactus for cactus in self.cactus_list
            if cactus.update(self.speed)
        ]

        if random.randint(1, 60) == 1:
            self.cactus_list.append(Cactus())

        self.speed += DIFFICULTY_INCREASE

        self.score += 0.1

        for cactus in self.cactus_list:

            if self.dino.rect.colliderect(cactus.rect):
                self.game_over = True

    def draw(self):

        screen.fill(SKY_BLUE)

        pygame.draw.line(
            screen,
            BLACK,
            (0, GROUND_Y),
            (SCREEN_WIDTH, GROUND_Y),
            3
        )

        self.dino.draw()

        for cactus in self.cactus_list:
            cactus.draw()

        score = font.render(
            f"Score : {int(self.score)}",
            True,
            BLACK
        )

        screen.blit(score, (10, 10))

        if self.game_over:

            text = pygame.font.Font(None, 70).render(
                "GAME OVER",
                True,
                RED
            )

            restart = font.render(
                "Press R to Restart",
                True,
                BLACK
            )

            screen.blit(
                text,
                (
                    SCREEN_WIDTH // 2 - text.get_width() // 2,
                    120
                )
            )

            screen.blit(
                restart,
                (
                    SCREEN_WIDTH // 2 - restart.get_width() // 2,
                    200
                )
            )

        pygame.display.flip()


# ----------------- MAIN -----------------
def main():

    game = Game()

    while True:

        game.handle_input()

        game.update()

        game.draw()

        clock.tick(FPS)


def run_game(headless=False):
    if headless:
        os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

    main()


if __name__ == "__main__":
    run_game(headless=os.environ.get("DINO_HEADLESS", "").lower() in {"1", "true", "yes"})
