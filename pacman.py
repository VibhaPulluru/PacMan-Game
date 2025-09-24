# C:\Users\Administrator\AppData\Local\Programs\Python\Python313\python.exe
import pygame
import random

pygame.mixer.init()
start_sound = pygame.mixer.Sound("pacman_beginning.wav") 
chomp_sound = pygame.mixer.Sound("pacman_chomp.wav")
death_sound = pygame.mixer.Sound("pacman_death.wav")   

WIDTH = 800
HEIGHT = 600

WHITE = (225,255,255)  
BLACK = (0,0,0)
RED = (255,0,0)
GREEN = (0,255,0)
BLUE = (0,0,255)
YELLOW =  "#FFFF00"


pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("PacMan")

running = True
font = pygame.font.Font("PressStart2P-Regular.ttf", 25)  

size = 25
score = 0

ghost_img = pygame.image.load("ghost.png")

ghost_speed = 1.3

class Player(pygame.sprite.Sprite):
    def __init__(self, x, y, size=30, speed=5):
        super().__init__()
        self.size = size
        self.speed = speed

        
        self.frames_right = [
            pygame.image.load("close.png").convert_alpha(),
            pygame.image.load("half.png").convert_alpha(),
            pygame.image.load("open.png").convert_alpha()
        ]
        self.frames_right = [pygame.transform.scale(f, (size, size)) for f in self.frames_right]

        self.frame_idx = 0
        self.frame_forward = True
        self.last_anim_ms = pygame.time.get_ticks()
        self.anim_interval_ms = 100   # ms between frame changes

        self.direction = "right"
        self.image = self.frames_right[self.frame_idx]
        self.rect = self.image.get_rect(topleft=(x, y))

    def _apply_direction_orientation(self):
        base = self.frames_right[self.frame_idx]

        if self.direction == "right":
            oriented = base
        elif self.direction == "left":
            oriented = pygame.transform.flip(base, True, False)
        elif self.direction == "up":
            oriented = pygame.transform.rotate(base, 90)
        else:  
            oriented = pygame.transform.rotate(base, -90)

        center = self.rect.center
        self.image = oriented
        self.rect = self.image.get_rect(center=center)

    def animate(self):
        now = pygame.time.get_ticks()
        if now - self.last_anim_ms >= self.anim_interval_ms:
            self.last_anim_ms = now
            # ping-pong through frames: 0 → 1 → 2 → 1 → 0 → ...
            if self.frame_forward:
                self.frame_idx += 1
                if self.frame_idx >= len(self.frames_right) - 1:
                    self.frame_forward = False
            else:
                self.frame_idx -= 1
                if self.frame_idx <= 0:
                    self.frame_forward = True
            self._apply_direction_orientation()

    def handle_input(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            self.rect.x -= self.speed
            self.direction = "left"
        elif keys[pygame.K_RIGHT]:
            self.rect.x += self.speed
            self.direction = "right"
        elif keys[pygame.K_UP]:
            self.rect.y -= self.speed
            self.direction = "up"
        elif keys[pygame.K_DOWN]:
            self.rect.y += self.speed
            self.direction = "down"

        # wrap around screen
        if self.rect.x < -self.size:
            self.rect.x = WIDTH
        if self.rect.x > WIDTH:
            self.rect.x = -self.size
        if self.rect.y < -self.size:
            self.rect.y = HEIGHT
        if self.rect.y > HEIGHT:
            self.rect.y = -self.size

        self._apply_direction_orientation()

    def move_back(self, keys):
        # undo last move if colliding with wall
        if self.direction == "up" and keys[pygame.K_UP]:
            self.rect.y += self.speed
        if self.direction == "down" and keys[pygame.K_DOWN]:
            self.rect.y -= self.speed
        if self.direction == "left" and keys[pygame.K_LEFT]:
            self.rect.x += self.speed
        if self.direction == "right" and keys[pygame.K_RIGHT]:
            self.rect.x -= self.speed


        
        
class Wall (pygame.sprite.Sprite):
    def __init__ (self,x,y,w,h,color = BLUE):
        pygame.sprite.Sprite.__init__(self)
        self.image = pygame.Surface((w,h))
        self.image.fill(color)
        self.rect = self.image.get_rect(topleft = (x,y))


wall_data = [
    # Left & Right borders with tunnel openings
    (0, 0, 20, 200),
    (0, 260, 20, 330),
    (780, 0, 20, 190),
    (780, 260, 20, 320),
    # Top & Bottom walls
    (0, 0, 800, 20),
    (0, 580, 800, 20),
    # Inside walls
    (100, 50, 90, 20),
    (250, 50, 90, 20),
    (400, 0, 20, 100),
    (500, 50, 90, 20),
    (650, 50, 90, 20),
    (75, 100, 90, 20),
    (230, 120, 20, 100),
    (230, 170, 90, 20),
    (330, 125, 150, 20),
    (400, 125, 20, 80),
    (570, 120, 20, 100),
    (500, 170, 90, 20),
    (650, 100, 90, 20),
    
    (330, 300, 150, 20),
    (470, 250, 20, 70),
    (320, 250, 20, 70),
    (250, 400, 90, 20),
    (500, 400, 90, 20),
    
    (330, 350, 150, 20), 
    (400, 350, 20, 80),
    
    (200, 300, 20, 80),
    (625, 300, 20, 80),
  
    (600, 500, 150, 20),
    (100, 500, 150, 20),
    (150, 425, 20, 80),
    (650, 425, 20, 80),
    
    (330, 475, 150, 20),
    (400, 475, 20, 80),
    
    (0, 180, 140, 20),
    (0, 250, 140, 20),
    
    (650, 170, 130, 20),
    (650, 240, 130, 20),
    (700, 300, 20, 150),
    (50, 350, 20, 150),
]


class Coins( pygame.sprite.Sprite):
    def __init__(self,x,y):
        pygame.sprite.Sprite.__init__(self)
        self.image = pygame.Surface((8,8))
        self.image.fill(YELLOW)
        self.rect = self.image.get_rect(center = (x,y))   


class Ghosts(pygame.sprite.Sprite):
    def __init__(self, x, y, mode):
        pygame.sprite.Sprite.__init__(self)
        self.image = pygame.Surface((size, size))
        self.image.fill(GREEN) 
        self.image = pygame.transform.scale(ghost_img,(size,size))
        self.rect = self.image.get_rect(topleft=(x, y))
        self.speed = ghost_speed
        
        self.mode = mode

    def update(self, player):
        if self.mode == "chase":
            
            if player.rect.x < self.rect.x:
                self.rect.x -= self.speed
            elif player.rect.x > self.rect.x:
                self.rect.x += self.speed
            if player.rect.y < self.rect.y:
                self.rect.y -= self.speed
            elif player.rect.y > self.rect.y:
                self.rect.y += self.speed
        
        elif self.mode == "horizontal":
            self.rect.x += self.speed
            if self.rect.right >= WIDTH:
                self.rect.right = WIDTH   # clamp inside
                self.speed *= -1          # bounce
            elif self.rect.left <= 0:
                self.rect.left = 0
                self.speed *= -1

        elif self.mode == "vertical":
            self.rect.y += self.speed
            if self.rect.bottom >= HEIGHT:
                self.rect.bottom = HEIGHT
                self.speed *= -1
            elif self.rect.top <= 0:
                self.rect.top = 0
                self.speed *= -1


    

clock = pygame.time.Clock()
all_sprites = pygame.sprite.Group()
walls = pygame.sprite.Group()

ghosts = pygame.sprite.Group()

ghost1 = Ghosts(360, 260,"chase")
ghost2 = Ghosts(400,260,"vertical")
ghost3 = Ghosts(440,260,"horizontal")

ghosts.add(ghost1, ghost2, ghost3)

all_sprites.add(ghost1, ghost2, ghost3)


COIN_SPACING = 40
COIN_OFFSET = 20

coins = pygame.sprite.Group()


player = Player(50,50)
all_sprites.add(player)

for x,y,w,h in wall_data:
    wall = Wall(x,y,w,h)
    walls.add(wall)
    all_sprites.add(wall)

for y in range(COIN_OFFSET, HEIGHT - COIN_OFFSET, COIN_SPACING):
    for x in range(COIN_OFFSET, WIDTH - COIN_OFFSET, COIN_SPACING):
        coin = Coins(x, y)
        if not pygame.sprite.spritecollideany(coin, walls):
            coins.add(coin)
            all_sprites.add(coin)

start_sound.play()
intro_until = pygame.time.get_ticks() + 4000  # 4 seconds
while pygame.time.get_ticks() < intro_until:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit

    # draw board while intro plays
    screen.fill(BLACK)
    pygame.draw.rect(screen, (50, 50, 50), (0, 190, 20, 80))   # left tunnel
    pygame.draw.rect(screen, (50, 50, 50), (780, 190, 20, 80)) # right tunnel
    all_sprites.draw(screen)

    text = font.render(f"Collected Coins: {score}", True, WHITE)
    screen.blit(text, (30, 550))

    pygame.display.update()
    clock.tick(60)

while running:
    screen.fill(BLACK)
    pygame.draw.rect(screen, (50, 50, 50), (0, 190, 20, 80))      # left tunnel
    pygame.draw.rect(screen, (50, 50, 50), (780, 190, 20, 80))
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    keys = pygame.key.get_pressed()
    player.handle_input()
    player.animate() 

    if pygame.sprite.spritecollide(player, walls, False):
        player.move_back(keys)

    collected = pygame.sprite.spritecollide(player, coins, dokill=True)
    if collected:
        chomp_sound.play()
        score += len(collected)

    if len(coins) == 0:
        win_msg = font.render("YOU WIN!", True, GREEN)
        screen.fill(BLACK)
        screen.blit(
            win_msg,
            (WIDTH // 2 - win_msg.get_width() // 2,
             HEIGHT // 2 - win_msg.get_height() // 2)
        )
        pygame.display.update()
        pygame.time.delay(2000)
        running = False
        break 

    for ghost in ghosts:
        ghost.update(player)


    if pygame.sprite.spritecollideany(player, ghosts):
        death_sound.play()  # 👈 play death sound

        screen.fill(BLACK)
        text = font.render("GAME OVER", True, RED)
        screen.blit(
            text,
            (WIDTH // 2 - text.get_width() // 2,
            HEIGHT // 2 - text.get_height() // 2)
        )
        pygame.display.update()

        pygame.time.delay(int(death_sound.get_length() * 1000))

        running = False
        break

    all_sprites.draw(screen)

    text = font.render(f"Collected Coins: {score}", True, WHITE)
    screen.blit(text, (30, 550))

    pygame.display.update()
    clock.tick(30)

pygame.quit()
