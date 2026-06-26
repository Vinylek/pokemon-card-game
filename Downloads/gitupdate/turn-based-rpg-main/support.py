import pygame as py 
from settings import *
import math
from os import listdir

class Spritesheet:
    def __init__(self, path) -> None:
        self.image = py.image.load(path).convert_alpha()
        self.width = self.image.get_width()
        self.height = self.image.get_height()
    
    def get_sprite(self, x, y, width, height):
        surf = py.Surface((width, height))
        surf.blit(self.image, (0,0), (x, y, width, height))
        surf.set_colorkey((0,0,0))
        return surf

def get_folder_dict(path):
    assets = {}
    for img_name in listdir(path):
        assets[img_name.split('.')[0]] = py.image.load(f'{path}/{img_name}').convert_alpha()
    return assets

def get_spritesheet_dict(path, name):
    sheet = Spritesheet(path)
    size = TILE_SIZE
    assets = {}
    for row in range(sheet.height//size):
        for col in range(sheet.width//size):
            assets[name+'-'+str(row*(sheet.width//size)+(col+1))] = sheet.get_sprite(col*size, row*size, size, size)
    return assets

def get_spritesheet(path, size):
    sheet = Spritesheet(path)
    assets = []
    for row in range(sheet.height//size):
        for col in range(sheet.width//size):
            assets.append(sheet.get_sprite(col*size, row*size, size, size))
    return assets


def rot_center(image, angle, pos):
        rotated_image = py.transform.rotate(image, angle)
        new_rect = rotated_image.get_rect(center = image.get_rect(topleft = pos).center)

        return rotated_image, new_rect

def mouse_pos():
    return py.mouse.get_pos()[0]/4, py.mouse.get_pos()[1]/4

def clip(surf,x,y,x_size,y_size):
    handle_surf = surf.copy()
    clipR = py.Rect(x,y,x_size,y_size)
    handle_surf.set_clip(clipR)
    image = surf.subsurface(handle_surf.get_clip())

    return image.copy()

def scale(surf, ratio):
    return py.transform.smoothscale_by(surf, ratio)

class Font():
    def __init__(self, path):
        self.spacing = 1
        self.character_order = ['A','B','C','D','E','F','G','H','I','J','K','L','M','N','O','P','Q','R','S','T','U','V','W','X','Y','Z','a','b','c','d','e','f','g','h','i','j','k','l','m','n','o','p','q','r','s','t','u','v','w','x','y','z','.','-',',',':','+','\'','!','?','0','1','2','3','4','5','6','7','8','9','(',')','/','_','=','\\','[',']','*','"','<','>',';']
        font_img = py.image.load(path).convert_alpha()

        font_img.set_colorkey(BLACK)
        current_char_width = 0
        self.characters = {}
        character_count = 0
        for x in range(font_img.get_width()):
            c = font_img.get_at((x, 0))
            if c == (200, 90, 90, 255):
                char_img = clip(font_img, x - current_char_width, 0, current_char_width, font_img.get_height())
                self.characters[self.character_order[character_count]] = char_img.copy()
                character_count += 1
                current_char_width = 0
            else:
                current_char_width += 1
        self.space_width = self.characters['A'].get_width()

    def render(self, display, text, loc):
        x_offset = 0
        for char in text:
            if char != ' ':
                display.blit(self.characters[char], (loc[0] + x_offset, loc[1]))
                x_offset += self.characters[char].get_width() + self.spacing
            else:
                x_offset += self.space_width + self.spacing