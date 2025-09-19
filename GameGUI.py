import pygame
import pygame_gui

pygame.init()

pygame.display.set_caption('Quick Start')
window_surface = pygame.display.set_mode((800, 800))
img = pygame.image.load('png_Files/_mainBattleScreen.png')
scaled = pygame.transform.scale(img, (800, 800))
background = scaled

manager = pygame_gui.UIManager((800, 800), theme_path="themes/theme.json")
rect = pygame.Rect(0, 0, 800, 800)
# draw it
pygame.draw.rect(window_surface, (255,255,255), rect, 2)


hello_button = pygame_gui.elements.UIButton(
    relative_rect=pygame.Rect(350, 375, 100, 50),  # coords are relative to the panel
    text='Say Hello',
    manager=manager
)

color = (255, 192, 203)
clock = pygame.time.Clock()
is_running = True

def createButton(text: str, posx: int, posy: int, width: int, height: int) -> pygame_gui.elements.UIButton:
    return pygame_gui.elements.UIButton(relative_rect=pygame.Rect((posx, posy), (width, height)),text=text, manager=manager)

def createLabel(text: str, posx: int, posy: int, width: int, height: int) -> pygame_gui.elements.UILabel:
    return pygame_gui.elements.UILabel(relative_rect=pygame.Rect((posx, posy), (width, height)),text=text, manager=manager)

def createImage(image: pygame.Surface, posx: int, posy: int) -> pygame_gui.elements.UIImage:
    image = pygame.transform.scale(image, (800, 800))
    return pygame_gui.elements.UIImage(relative_rect=(posx, posy, image.get_width(), image.get_height()),image_surface=image, manager=manager)
# you can use .disable .show .hide and .enable

buttonUno = createButton("Button Uno", 100, 100, 50, 50)
speed = 5
while is_running:
    time_delta = clock.tick(60) / 1000.0

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            is_running = False

        if event.type == pygame_gui.UI_BUTTON_PRESSED:
            if event.ui_element == hello_button:
                print("Hello!")

        keys = pygame.key.get_pressed()
        dx = dy = 0
        if keys[pygame.K_LEFT]:  dx -= speed
        if keys[pygame.K_RIGHT]: dx += speed
        if keys[pygame.K_UP]:    dy -= speed
        if keys[pygame.K_DOWN]:  dy += speed

        abs_rect = hello_button.rect
        x, y = abs_rect.topleft

        if dx or dy:
            r = hello_button.rect  # current rect in container coords
            hello_button.set_relative_position((r.x + dx, r.y + dy))
            print(f"The buttons x and y are {x}, {y}")

        manager.process_events(event)

    manager.update(time_delta)

    # Draw in correct order
    window_surface.blit(background, (0, 0))                       # clear screen
    pygame.draw.rect(window_surface, color, pygame.Rect(0, 0, 100, 50), 2, 10)  # draw rectangle
    manager.draw_ui(window_surface)                               # draw UI elements

    pygame.display.update()

# pos coords for certain labels: ____ wants to fight (45, 515)
#Opponent Pokemon Name: (115,90)
#your Pokemon name: (440,440)
#Opponent Pokemon LV : (165,45)
#opponent Pokemon name : (45,0)
#use item #1: (195, 180), #2(195,270) Put the X symbol at (555, (180,270)) respectively for the # of items (635,(180,270))
#Main btl screen: Your lvl:(550,355) your pkmn name:(400,305)
#Your pkmn current hp: (440,445) Max hp: (590,445)
#REMEBER TO FIX POINTER