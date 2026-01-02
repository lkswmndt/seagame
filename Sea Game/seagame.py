from pygame import *
from random import randint
from pygame import mixer

# Button class (added for level menu functionality)
class Button:
    def __init__(self, rect, text, font, bg_color, text_color):
        """
        Initialize a button.
        
        Args:
            rect (tuple): Position and size as (x, y, width, height)
            text (str): Button text
            font (pygame.font.Font): Font object for rendering text
            bg_color (tuple): Background color as RGB tuple (e.g., (255, 0, 0))
            text_color (tuple): Text color as RGB tuple (e.g., (255, 255, 255))
        """
        self.rect = Rect(rect)
        self.text = text
        self.font = font
        self.bg_color = bg_color
        self.text_color = text_color
        self.text_surf = font.render(text, True, text_color)
        self.text_rect = self.text_surf.get_rect(center=self.rect.center)

    def draw(self, surface):
        """
        Draw the button on the given surface (e.g., screen).
        
        Args:
            surface (pygame.Surface): The surface to draw on (e.g., screen)
        """
        draw.rect(surface, self.bg_color, self.rect)
        surface.blit(self.text_surf, self.text_rect)

    def is_clicked(self, pos):
        """
        Check if a point (e.g., mouse position) is inside the button.
        
        Args:
            pos (tuple): (x, y) position to check
            
        Returns:
            bool: True if clicked, False otherwise
        """
        return self.rect.collidepoint(pos)

bg = 'insidesea.jpg'
player_img = 'robotbg.png'
asteroid_img = "trashbg.png"
kotor = 'dirty sea.jpg'
bersih = 'clean sea.jpg'
laut = 'seaingame.jpg'

mixer.init()
click_sound = mixer.Sound('button.mp3')
catch_sound = mixer.Sound('catch.mp3')
win_sound = mixer.Sound('winner.mp3')
lose_sound = mixer.Sound('gameover.mp3')
chomp_sound = mixer.Sound('chomp.mp3')

#background music
menu_music = 'game_menu.mp3'
game_music = 'game_gaming.mp3'
current_music = None

# Global game variables
lost = 0   # sampah yg terlewat
score = 0
win_score = 10  # Will be set per level
lost_limit = 3  # Will be set per level
asteroid_speed_min = 1  # Will be set per level
asteroid_speed_max = 4  # Will be set per level
finish = False
lives = 3
monster_img = 'sharkbg.png'

# fonts
font.init()
font_game = font.SysFont('Arial', 36)
font2 = font.SysFont('Arial', 72)
text_win = font2.render('YOU WIN!!!', True, (255,255,0))
text_lost = font2.render('YOU LOSE', True, (255,0,0))

# Menu texts
menu_title = font2.render('OCEAN GUARDIAN', True, (0, 0, 0))
restart_instruction = font_game.render('Press SPACE to return to menu', True, (255, 255, 255))

# Level menu texts
level_title = font2.render('Choose Level', True, (0, 0, 0))

# base sprite
class GameSprite(sprite.Sprite):
    def __init__(self, player_image, player_x, player_y, size_x, size_y, player_speed):
        super().__init__()
        self.image = transform.scale(image.load(player_image).convert_alpha(), (size_x, size_y))
        self.speed = player_speed
        self.rect = self.image.get_rect()
        self.rect.x = player_x
        self.rect.y = player_y

    def reset(self):
        window.blit(self.image, (self.rect.x, self.rect.y))

# player
class Player(GameSprite):
    def update(self):
        keys = key.get_pressed()
        if keys[K_LEFT] and self.rect.x > 5:
            self.rect.x -= self.speed
        if keys[K_RIGHT] and self.rect.x < win_width - 80:
            self.rect.x += self.speed

# enemy
class Enemy(GameSprite):
    def update(self):
        self.rect.y += self.speed
        global lost
        if self.rect.y > win_height:
            self.rect.x = randint(80, win_width - 80)
            self.rect.y = -40
            lost += 1

class Monster(GameSprite):
    def update(self):
        self.rect.y += self.speed
        if self.rect.y > win_height:
            self.rect.x = randint(80, win_width - 80)
            self.rect.y = -40

# Function to initialize the game for a specific level
def init_game(level):
    global hero, asteroids, monster, score, lost, lives, win_score, lost_limit, asteroid_speed_min, asteroid_speed_max, finish, current_background
    score = 0
    lost = 0
    lives = 3
    finish = False
    
    # Difficulty scaling based on level (1-10) - adjusted for easier progression
    # Level 1 remains the same: 4 asteroids, speeds 1-4, win_score 10, lost_limit 5
    num_asteroids = 4  # Level 1: 4; Level 10: 9 (slower increase)
    asteroid_speed_min = 1 + (level - 1) // 3  # Level 1: 1; Level 10: 4 (slower increase)
    asteroid_speed_max = 3 + (level - 1) // 3  # Level 1: 4; Level 10: 7 (slower increase)
    win_score = 10+(level-1)*2  # Level 1: 10; Level 10: 37 (capped at 40 for balance)
    lost_limit = 5  # Level 1: 5; Level 10: 3 (slower decrease)
    
    hero = Player(player_img, 5, win_height - 100, 80, 100, 10)  # Player speed constant
    asteroids = sprite.Group()
    for i in range(num_asteroids):
        asteroid = Enemy(asteroid_img, randint(80, win_width - 80), -50, 80, 50, randint(asteroid_speed_min, asteroid_speed_max))
        asteroids.add(asteroid)
    monster = Monster(monster_img, randint(100, win_width-100), win_height // 2,80,80,4)
    

# window
win_width = 1200
win_height = 720
display.set_caption('OCEAN GUARDIAN')
window = display.set_mode((win_width, win_height))
background_menu = transform.scale(image.load(bg).convert(), (win_width, win_height))
background_kotor = transform.scale(image.load(kotor).convert(), (win_width, win_height))
background_bersih = transform.scale(image.load(bersih).convert(), (win_width, win_height))
background_sea = transform.scale(image.load(laut).convert(), (win_width, win_height))

# Global for current background during playing
current_background = background_menu  # Default fallback

# Game state
game_state = "menu"

# Level menu buttons (10 levels in a 2x5 grid)
button_width = 150
button_height = 50
buttons_per_row = 5
button_spacing_x = 160
button_spacing_y = 70
start_x = (win_width - (buttons_per_row * button_spacing_x)) // 2 + 50
start_y = win_height // 2 - 100

level_buttons = []
for level in range(1, 11):
    row = (level - 1) // buttons_per_row
    col = (level - 1) % buttons_per_row
    x = start_x + col * button_spacing_x
    y = start_y + row * button_spacing_y
    button = Button(
        rect=(x, y, button_width, button_height),
        text=f"Level {level}",
        font=font_game,
        bg_color=(0, 100 + level * 15, 0),  # Green shades, darker for higher levels
        text_color=(255, 255, 255)
    )
    level_buttons.append(button)

backmenu_button = Button(
    rect=(win_width // 2 - 75, start_y + 2 * button_spacing_y + 50, 150, 50),
    text="Back",
    font=font_game,
    bg_color=(0, 0, 0),
    text_color=(255, 255, 255)
)

# Main menu buttons
play_button = Button(
    rect=(win_width // 2 - 100, win_height // 2 - 50, 200, 60),
    text="PLAY",
    font=font_game,
    bg_color=(0, 0, 0),
    text_color=(255, 255, 255)
)

quit_button = Button(
    rect=(win_width // 2 - 100, win_height // 2 + 110, 200, 60),
    text="QUIT",
    font=font_game,
    bg_color=(0, 0, 0),
    text_color=(255, 255, 255)
)

tutorial_button = Button(
    rect=(win_width // 2 - 100, win_height // 2 + 30, 200, 60),  # Position below Back
    text="How To Play",
    font=font_game,
    bg_color=(0, 0, 0),  # Blue for ocean theme
    text_color=(255, 255, 255)
)

# main loop
run = True
clock = time.Clock()

while run:
    for e in event.get():
        if e.type == QUIT:
            run = False
        if game_state == "menu":
            if e.type == MOUSEBUTTONDOWN and e.button == 1:  # Left click
                mouse_pos = e.pos
                if play_button.is_clicked(mouse_pos):
                    click_sound.play()
                    game_state = "level_menu"
                elif quit_button.is_clicked(mouse_pos):
                    click_sound.play()
                    run = False
                if tutorial_button.is_clicked(mouse_pos):
                    click_sound.play()
                    game_state = "tutorial"
        elif game_state == "tutorial":
             if e.type == MOUSEBUTTONDOWN and e.button == 1:  # Left click
                mouse_pos = e.pos
                if backmenu_button.is_clicked(mouse_pos):
                    click_sound.play()
                    game_state = 'menu'  # Reuse for back
        elif game_state == "level_menu":
            if e.type == MOUSEBUTTONDOWN and e.button == 1:  # Left click
                mouse_pos = e.pos
                for level, button in enumerate(level_buttons, start=1):
                    if button.is_clicked(mouse_pos):
                        click_sound.play()
                        init_game(level)
                        game_state = "playing"
                        break
                if backmenu_button.is_clicked(mouse_pos):
                    click_sound.play()
                    game_state = "menu"
        elif game_state == "playing":
            if finish:
                if e.type == MOUSEBUTTONDOWN and e.button == 1:  # Left click
                    mouse_pos = e.pos
                    if backmenu_button.is_clicked(mouse_pos):
                        click_sound.play()
                        game_state = 'menu'

    # Switch music based on game state
    if game_state == "menu" or game_state == "level_menu":
        if current_music != menu_music:
                mixer.music.stop()  # Explicitly stop any current music
                mixer.music.load(menu_music)
                mixer.music.play(-1)  # Loop indefinitely
                current_music = menu_music
    elif game_state == "playing":
        if finish:  # Game over: Stop music
            mixer.music.stop()
            current_music = None  # Reset to allow reloading later
        elif current_music != game_music:  # Normal playing: Switch to game music
                mixer.music.stop()  # Explicitly stop any current music
                mixer.music.load(game_music)
                mixer.music.play(-1)  # Loop indefinitely
                current_music = game_music

    if game_state == "menu":
        window.blit(background_menu, (0, 0))
        # Draw menu
        window.blit(menu_title, (win_width // 2 - 260, win_height // 2 - 150))
        play_button.draw(window)
        quit_button.draw(window)
        tutorial_button.draw(window)
        display.update()
    elif game_state == "tutorial":
        window.blit(background_menu, (0, 0))
        # Draw instructions
        title = font_game.render("How to Play: Clean the Ocean!", True, (0, 0, 0))
        window.blit(title, (win_width // 2 - 200, 100))
        instructions = [
            "Use LEFT/RIGHT arrows to move the robot.",
            "Catch falling trash to score points.",
            "Avoid the shark to keep your lives!",
            "Win by reaching the score goal without losing too many.",
            "Help save the future of our sea!"
        ]
        for i, line in enumerate(instructions):
            text = font_game.render(line, True, (0, 0, 0))
            window.blit(text, (win_width // 2 - 250, 150 + i * 40))
        backmenu_button.draw(window)
        display.update() 
    elif game_state == "level_menu":
        window.blit(background_menu, (0, 0))
        # Draw level menu title
        window.blit(level_title, (win_width // 2 - 120, 100))
        # Draw level buttons
        for button in level_buttons:
            button.draw(window)
        # Draw back button
        backmenu_button.draw(window)
        display.update()
    elif game_state == "playing":
        if not finish:
            window.blit(background_sea, (0, 0))  # Use level-specific background

            # HUD
            text_lose = font_game.render('Missed: ' + str(lost) + '/' + str(lost_limit), 1, (255,0,0))
            window.blit(text_lose, (10,20))
            text_score = font_game.render('Score: ' + str(score) + '/' + str(win_score), 1, (0,0,0))
            window.blit(text_score, (10,60))
            text_lives = font_game.render('Life: ' + str(lives) , True , (255,0,0))
            window.blit(text_lives, (10,100))

            # update game objects
            hero.update()
            asteroids.update()
            monster.update()

            # collision check
            collides = sprite.spritecollide(hero, asteroids, True)
            for c in collides:
                score += 1
                catch_sound.play()
                asteroid = Enemy(asteroid_img, randint(80, win_width - 80), -50, 80, 50, randint(asteroid_speed_min, asteroid_speed_max))
                asteroids.add(asteroid)

            if sprite.collide_rect(hero, monster):
                lives -= 1
                chomp_sound.play()
                monster = Monster(monster_img, randint(100, win_width-100), -40, 80, 80, 4)

            hero.reset()
            asteroids.draw(window)
            monster.reset()

            # Check win/lose conditions
            if lost >= lost_limit or lives <= 0:
                finish = True
                lose_sound.play()
            if score >= win_score:
                finish = True
                win_sound.play()

            display.update()
        else:
            # Game over screen
            if score >= win_score:
                window.blit(background_bersih, (0, 0))
                window.blit(text_win, (win_width / 2 - 180, win_height / 2 - 100))
            else:
                window.blit(background_kotor, (0, 0))
                window.blit(text_lost, (win_width / 2 - 180, win_height / 2 - 100))
            
            # Final score
            final_score_text = font_game.render('Final Score: ' + str(score), True, (255, 255, 255))
            window.blit(final_score_text, (win_width / 2 - 180, win_height / 2))
            
            backmenu_button.draw(window)
            display.update()

    clock.tick(60)

quit()