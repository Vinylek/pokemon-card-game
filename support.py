import pygame as py 
from settings import *
from pokedex_data import CARD_DATA

class Button:
    def __init__(self, pos, img, on_hov_img = None, func = None, info = "") -> None:
        self.center_pos = pos
        self.surf = self.init_surf = img
        self.on_hov_surf = on_hov_img if on_hov_img else img
        self.rect = self.surf.get_rect(center = self.center_pos)
        self.func = func
        self.hover = False
        self.click = False
        
        self.info = info
    
    def render(self, display):
        if self.hover:
            self.surf = self.on_hov_surf
        else:
            self.surf = self.init_surf
        display.blit(self.surf, self.rect)
    
    def update(self, mouse_pos, event):
        if self.rect.collidepoint(mouse_pos):
            self.hover = True
            if event.type == py.MOUSEBUTTONDOWN and event.button == 1:
                self.click = True
                if self.func:
                    self.func()
        else:
            self.hover = False
            self.click = False

class SpriteSheet:
    def __init__(self, filename) -> None:
        self.filename = filename
        self.surf = py.image.load(filename).convert_alpha()
    
    def get_sprite(self, x, y, width, height, scale=None, colorkey=(0,0,0)):
        surf = py.Surface((width, height))
        surf.blit(self.surf, (0,0), (x, y, width, height))
        surf.set_colorkey(colorkey)
        if scale:
            surf = smooth_scale(surf, scale)
        return surf.convert_alpha()
    
def smooth_scale(surf, scale):
    return py.transform.scale(surf, (scale[0], scale[1]))
    
def get_sprites_from_sheet(filename, rows, cols, scale=None):
    sheet = SpriteSheet(filename)
    sprites = []
    sprite_width = sheet.surf.get_width() // cols
    sprite_height = sheet.surf.get_height() // rows
    for row in range(rows):
        for col in range(cols):
            sprites.append(sheet.get_sprite(col * sprite_width, row * sprite_height, sprite_width, sprite_height, scale))
    return sprites

def get_dict_from_sheet(filename, rows, cols, scale=None):
    sheet = SpriteSheet(filename)
    sprites = {}
    sprite_width = sheet.surf.get_width() // cols
    sprite_height = sheet.surf.get_height() // rows
    for row in range(rows):
        for col in range(cols):
            sprites[len(sprites)] = sheet.get_sprite(col * sprite_width, row * sprite_height, sprite_width, sprite_height)
            if scale:
                sprites[len(sprites)-1] = smooth_scale(sprites[len(sprites)-1], scale)
    return sprites
    

def load_pokemons_data(filename):
    sheet = SpriteSheet(filename)
    size = (64, 32)
    data = {}
    for row in range(37):
        for col in range(15):
            x = 1 + col * (size[0]+1)
            y = 1 + row * (size[1]+1)
            if sheet.surf.get_at((x, y))[:3] == (0,0,0):
                card = sheet.get_sprite(x, y, size[0], size[1])
                data[len(data)] = card
    return data


def get_image(filename, scale=None, alpha=255):
    surf = py.image.load(filename).convert_alpha()
    if scale:
        surf = smooth_scale(surf, scale)
    surf.set_alpha(alpha)
    return surf

def get_mouse_pos(cursor="cursor1"):
    if cursor == "cursor1":
        pos = py.mouse.get_pos()
    elif cursor == "cursor2":
        pos = py.mouse.get_pos() + py.Vector2(7, 3)
    else:
        pos = py.mouse.get_pos()
    return pos[0]/2, pos[1]/2

def get_topleft_pos(surf, surf_to_blit):
    return (surf.get_width()//2 - surf_to_blit.get_width()//2), (surf.get_height()//2 - surf_to_blit.get_height()//2)

def get_font(size):
    return py.font.Font("./graphics/font/PixeloidSans-mLxMm.ttf", size)

def get_font_numbers(size):
    return py.font.Font("./graphics/font/upheavtt.ttf", size)

def get_index_from_name(name):
    for index in CARD_DATA:
        if CARD_DATA[index]["card_name"] == name:
            return index
    return None

def clip(surf,x,y,x_size,y_size):
    handle_surf = surf.copy()
    clipR = py.Rect(x,y,x_size,y_size)
    handle_surf.set_clip(clipR)
    image = surf.subsurface(handle_surf.get_clip())

    return image.copy()


class Font():
    def __init__(self, path, spacing = 1):
        self.spacing = spacing
        self.character_order = ['A','B','C','D','E','F','G','H','I','J','K','L','M','N','O','P','Q','R','S','T','U','V','W','X','Y','Z','a','b','c','d','e','f','g','h','i','j','k','l','m','n','o','p','q','r','s','t','u','v','w','x','y','z','.','-',',',':','+',"\'", "\\",'/','!','?','0','1','2','3','4','5','6','7','8','9','♀','♂']
        font_img = py.image.load(path).convert_alpha()

        font_img.set_colorkey(BLACK)
        current_char_width = 0
        self.characters = {}
        character_count = 0
        for x in range(font_img.get_width()):
            c = font_img.get_at((x, 0))
            if c[0] == 127:
                char_img = clip(font_img, x - current_char_width, 0, current_char_width, font_img.get_height())
                self.characters[self.character_order[character_count]] = char_img.copy()
                character_count += 1
                current_char_width = 0
            else:
                current_char_width += 1
        self.space_width = self.characters['a'].get_width()

    def get_text_size(self, text):
        width = 0
        for char in text:
            if char != ' ':
                width += self.characters[char].get_width() + self.spacing
            else:
                width += self.space_width + self.spacing
        return (width, self.characters['A'].get_height())

    def render(self, display, text, loc, center = False, alpha = 255, offset = (0,0)):
        if center:
            x_offset = -self.get_text_size(text)[0]//2 + offset[0]
            y_offset = -self.get_text_size(text)[1]//2 + offset[1]
        else:
            x_offset = offset[0]
            y_offset = offset[1]
        for char in text:
            if char != ' ':
                if alpha != 255:
                    char = self.characters[char].copy()
                    char.set_alpha(alpha)
                    display.blit(char, (loc[0] + x_offset, loc[1] + y_offset))
                    x_offset += char.get_width() + self.spacing
                else:
                    display.blit(self.characters[char], (loc[0] + x_offset, loc[1] + y_offset))
                    x_offset += self.characters[char].get_width() + self.spacing
            else:
                x_offset += self.space_width + self.spacing
    
class Timer:
    def __init__(self, time, func = None) -> None:
        self.time = time
        self.func = func
        self.args = []
        
        self.start_time = 0
        
        self.active = False
    
    def activate(self):
        self.active = True
        self.start_time = py.time.get_ticks()

    
    def update(self, dt):
        if self.active:
            if py.time.get_ticks() - self.start_time >= self.time:
                self.active = False
                self.start_time = 0
                if self.func:
                    self.func(*self.args)
                    