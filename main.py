import pygame
import random
import os

pygame.init()

# ----- WINDOW SETTINGS -----
WIDTH, HEIGHT = 800, 600
WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Brick Breaker - by Om")

# ----- COLORS -----
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (50, 150, 255)
RED = (255, 80, 80)
GREEN = (0, 200, 100)
YELLOW = (255, 255, 100)
COLORS = [BLUE, RED, GREEN, YELLOW]

# ----- FONTS -----
FONT = pygame.font.SysFont("comicsans", 28)
BIG_FONT = pygame.font.SysFont("comicsans", 54)
MED_FONT = pygame.font.SysFont("comicsans", 36)

FPS = 60
BALL_RADIUS = 10
PADDLE_WIDTH, PADDLE_HEIGHT = 100, 12

# High score file
if not os.path.exists("highscores.txt"):
    with open("highscores.txt", "w") as f:
        f.write("Easy:0\nMedium:0\nHard:0\n")

def get_highscore(level):
    with open("highscores.txt", "r") as f:
        lines = f.readlines()
    for line in lines:
        if line.startswith(level):
            return int(line.split(":")[1])
    return 0

def set_highscore(level, score):
    lines = []
    with open("highscores.txt", "r") as f:
        lines = f.readlines()
    with open("highscores.txt", "w") as f:
        for line in lines:
            if line.startswith(level):
                f.write(f"{level}:{score}\n")
            else:
                f.write(line)

# ----- CLASSES -----
class Brick:
    def __init__(self, x, y, width, height, color):
        self.rect = pygame.Rect(x, y, width, height)
        self.color = color
        self.break_anim = 0
        self.broken = False

    def draw(self, win):
        if not self.broken:
            pygame.draw.rect(win, self.color, self.rect)
            pygame.draw.rect(win, BLACK, self.rect, 2)
        elif self.break_anim < 15:
            alpha = max(0, 255 - self.break_anim * 15)
            size = self.rect.width + self.break_anim * 4
            surface = pygame.Surface((size, size), pygame.SRCALPHA)
            pygame.draw.circle(surface, (*self.color, alpha), (size//2, size//2), size//2)
            win.blit(surface, (self.rect.centerx - size//2, self.rect.centery - size//2))
            self.break_anim += 1

class Ball:
    def __init__(self, x, y, vel):
        self.x, self.y = x, y
        self.vel_x = vel * random.choice([-1, 1])
        self.vel_y = -vel
        self.radius = BALL_RADIUS

    def move(self):
        self.x += self.vel_x
        self.y += self.vel_y
        if self.x <= 0 or self.x >= WIDTH:
            self.vel_x *= -1
        if self.y <= 0:
            self.vel_y *= -1

    def draw(self, win):
        pygame.draw.circle(win, WHITE, (int(self.x), int(self.y)), self.radius)

class Paddle:
    def __init__(self):
        self.rect = pygame.Rect(WIDTH//2 - PADDLE_WIDTH//2, HEIGHT - 40, PADDLE_WIDTH, PADDLE_HEIGHT)

    def move(self, keys):
        if keys[pygame.K_LEFT] and self.rect.left > 0:
            self.rect.x -= 7
        if keys[pygame.K_RIGHT] and self.rect.right < WIDTH:
            self.rect.x += 7

    def draw(self, win):
        pygame.draw.rect(win, WHITE, self.rect)

# ----- LEVEL GENERATION -----
def create_bricks(level):
    bricks = []
    rows = {"Easy": 4, "Medium": 6, "Hard": 8}[level]
    cols = 10
    brick_width = WIDTH // cols
    brick_height = 25
    for row in range(rows):
        for col in range(cols):
            x = col * brick_width
            y = 60 + row * (brick_height + 5)
            color = random.choice(COLORS)
            bricks.append(Brick(x + 2, y, brick_width - 4, brick_height, color))
    return bricks

# ----- MAIN GAME -----
def play_game(level):
    run = True
    clock = pygame.time.Clock()
    paddle = Paddle()
    speed = {"Easy": 4, "Medium": 5, "Hard": 6}[level]
    ball = Ball(WIDTH//2, HEIGHT//2, speed)
    bricks = create_bricks(level)
    score = 0
    highscore = get_highscore(level)

    while run:
        clock.tick(FPS)
        WIN.fill(BLACK)

        # Draw everything
        for brick in bricks:
            brick.draw(WIN)
        paddle.draw(WIN)
        ball.draw(WIN)

        score_text = FONT.render(f"Score: {score}", True, WHITE)
        high_text = FONT.render(f"High Score ({level}): {highscore}", True, YELLOW)
        WIN.blit(score_text, (20, 10))
        WIN.blit(high_text, (WIDTH - high_text.get_width() - 20, 10))

        keys = pygame.key.get_pressed()
        paddle.move(keys)
        ball.move()

        # Ball-paddle collision
        if paddle.rect.collidepoint(ball.x, ball.y + ball.radius):
            ball.vel_y *= -1

        # Ball-brick collision
        for brick in bricks:
            if not brick.broken and brick.rect.collidepoint(ball.x, ball.y):
                ball.vel_y *= -1
                brick.broken = True
                score += 10

        # Remove finished animations
        bricks = [b for b in bricks if not (b.broken and b.break_anim >= 15)]

        # Game over
        if ball.y > HEIGHT:
            game_over_screen(level, score, highscore)
            run = False
        elif len(bricks) == 0:
            level_cleared_screen(level, score, highscore)
            run = False

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False

        pygame.display.update()

# ----- SCREEN: GAME OVER -----
def game_over_screen(level, score, highscore):
    WIN.fill(BLACK)
    text = BIG_FONT.render("Game Over!", True, RED)
    WIN.blit(text, (WIDTH//2 - text.get_width()//2, HEIGHT//2 - 50))

    if score > highscore:
        set_highscore(level, score)
        msg = FONT.render("🎉 New High Score!", True, GREEN)
    else:
        msg = FONT.render(f"Score: {score}", True, WHITE)
    WIN.blit(msg, (WIDTH//2 - msg.get_width()//2, HEIGHT//2 + 20))

    pygame.display.update()
    pygame.time.delay(2500)

# ----- SCREEN: LEVEL CLEARED -----
def level_cleared_screen(level, score, highscore):
    WIN.fill(BLACK)
    text = BIG_FONT.render("Level Cleared!", True, GREEN)
    WIN.blit(text, (WIDTH//2 - text.get_width()//2, HEIGHT//2 - 50))

    if score > highscore:
        set_highscore(level, score)
        msg = FONT.render("🎉 New High Score!", True, YELLOW)
    else:
        msg = FONT.render(f"Score: {score}", True, WHITE)
    WIN.blit(msg, (WIDTH//2 - msg.get_width()//2, HEIGHT//2 + 20))

    pygame.display.update()
    pygame.time.delay(2500)

# ----- SCREEN: LEVEL SELECTION -----
def level_select_screen():
    run = True
    while run:
        WIN.fill(BLACK)
        title = BIG_FONT.render("Select Difficulty", True, WHITE)
        WIN.blit(title, (WIDTH//2 - title.get_width()//2, 150))

        easy_rect = pygame.Rect(WIDTH//2 - 100, 250, 200, 50)
        med_rect = pygame.Rect(WIDTH//2 - 100, 320, 200, 50)
        hard_rect = pygame.Rect(WIDTH//2 - 100, 390, 200, 50)

        pygame.draw.rect(WIN, GREEN, easy_rect)
        pygame.draw.rect(WIN, YELLOW, med_rect)
        pygame.draw.rect(WIN, RED, hard_rect)

        WIN.blit(MED_FONT.render("Easy", True, BLACK), (easy_rect.x + 55, easy_rect.y + 10))
        WIN.blit(MED_FONT.render("Medium", True, BLACK), (med_rect.x + 35, med_rect.y + 10))
        WIN.blit(MED_FONT.render("Hard", True, BLACK), (hard_rect.x + 55, hard_rect.y + 10))

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if easy_rect.collidepoint(event.pos):
                    play_game("Easy")
                elif med_rect.collidepoint(event.pos):
                    play_game("Medium")
                elif hard_rect.collidepoint(event.pos):
                    play_game("Hard")

# ----- SCREEN: WELCOME -----
def welcome_screen():
    run = True
    while run:
        WIN.fill(BLACK)
        title = BIG_FONT.render("Welcome to Brick Breaker!", True, WHITE)
        WIN.blit(title, (WIDTH//2 - title.get_width()//2, 180))

        start_rect = pygame.Rect(WIDTH//2 - 100, 320, 200, 60)
        pygame.draw.rect(WIN, BLUE, start_rect, border_radius=10)
        WIN.blit(MED_FONT.render("Start", True, WHITE), (WIDTH//2 - 40, 330))

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()
            if event.type == pygame.MOUSEBUTTONDOWN and start_rect.collidepoint(event.pos):
                level_select_screen()

# ----- MAIN -----
if __name__ == "__main__":
    welcome_screen()
