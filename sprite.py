import pygame as py 
from settings import *
from support import get_mouse_pos, Font
from random import choice
from pokedex_data import CARD_DATA



class Card:
    def __init__(self, pos, img, data_index, target_pos = None, has_an_offset = False) -> None:
        self.center_pos = list(pos)
        self.surf = img
        self.init_surf = img.copy()
        self.rect = self.surf.get_rect(center = self.center_pos)
        self.data_index = data_index  
        
        self.font = Font("./graphics/font/small_white_border_font.png", 0)
        
        self.slot_pos = None
        self.target_pos = self.center_pos if not target_pos else target_pos
        
        
        self.has_attacked = False
        self.is_selected = False    
        self.is_visible = True
        self.is_dead = False
        self.has_an_offset = has_an_offset
        
        self.shaking = False
        self.shake_timer = self.shake_timer_init = 4
        self.shake_force = 2
        
        self.hp = CARD_DATA[self.data_index]["card_base_hp"]
        text = str(self.hp)
        self.font.render(self.surf, text, (28, 67), center=True, alpha=CARD_TEXT_ALPHA)
        
        
        self.type_a = CARD_DATA[self.data_index]["card_type_a"]
        self.type_b = CARD_DATA[self.data_index]["card_type_b"]
        self.type_a_label = TYPE[self.type_a]
        if self.type_b != -1:
            self.type_b_label = TYPE[self.type_b]
        self.type_a_rect = py.Rect(3, 3, 12, 11)
        self.type_b_rect = py.Rect(3, 14, 12, 11) if self.type_b != -1 else None
        
        self.type_a_hover = False
        self.type_b_hover = False
        
    
    def take_damage(self, damage):
        self.shaking = True
        self.shake_timer = self.shake_timer_init
        self.hp -= damage
        self.surf = self.init_surf.copy()
        text = str(self.hp)
        self.font.render(self.surf, text, (28, 67), center=True, alpha=CARD_TEXT_ALPHA)
        if self.hp < 0:
            self.hp = 0
    
    def shake(self):
        if py.time.get_ticks() % 4 == 0:
            self.rect.center = self.slot_pos
            self.rect.centerx += choice([self.shake_force,-self.shake_force])
            self.rect.centery += choice([self.shake_force,-self.shake_force])
            
    
    def render(self, display):
        if self.is_visible:
            display.blit(self.surf, self.rect)
            if self.is_selected:
                py.draw.rect(display, WHITE, self.rect, 1, 3)
    
    def update(self, dt, offset=(0,0)):
        if self.has_an_offset:
            self.rect.center = self.center_pos + py.Vector2(offset) 
        mouse_pos = get_mouse_pos()
        self.type_a_rect.topleft = self.rect.topleft + py.Vector2(1,1)
        if self.type_a_rect.collidepoint(mouse_pos):
            self.type_a_hover = True
        else:
            self.type_a_hover = False
            
        if self.type_b_rect:
            self.type_b_rect.topleft = self.rect.topleft + py.Vector2(1, 12)
            if self.type_b_rect.collidepoint(mouse_pos):
                self.type_b_hover = True
            else:
                self.type_b_hover = False
        if self.shaking:
            self.shake()
            self.shake_timer -= 5 * dt
            if self.shake_timer < 0:
                self.shaking = False
                self.rect.center = self.slot_pos
    


class Animation:
    def __init__(self, surfs, starting_pos, target_pos = [], speed = 1, loop = False, pos_coef = 1, alpha_decrease = 0) -> None:
        self.surfs = surfs
        self.index = 0
        self.speed = speed
        self.center_pos = py.Vector2(starting_pos) * pos_coef
        self.target_pos = target_pos
        if not self.target_pos:
            self.target_pos.append(self.center_pos)
        else:
            for i in range(len(self.target_pos)):
                self.target_pos[i] = py.Vector2(self.target_pos[i]) * pos_coef
        self.pos_index = 0
        self.surf = self.surfs[self.index]
        self.rect = self.surf.get_rect(center = self.center_pos)
        self.loop = loop
        self.alpha_decrease = alpha_decrease
        self.alpha = 255
    
    def render(self, display):
        self.surf.set_alpha(self.alpha)
        display.blit(self.surf, self.rect)
    
    def animate(self, dt):
        self.index += 16 * dt
        if self.index >= len(self.surfs):
            if self.loop:
                self.index = 0
            else:
                self.index = len(self.surfs) - 1
        self.surf = self.surfs[int(self.index)]
    
    def update(self, dt):
        self.animate(dt)
        self.alpha -= self.alpha_decrease * dt
        rect = self.rect
        target_pos = self.target_pos[self.pos_index]
        vel = max(0.1, self.speed * dt)
        if target_pos[0] < rect.centerx:
            rect.centerx -= (rect.centerx - target_pos[0]) * vel + 0.9
        else:
            rect.centerx -= (rect.centerx - target_pos[0]) * vel - 0.9
        if target_pos[1] < rect.centery:
            rect.centery -= (rect.centery - target_pos[1]) * vel + 0.9
        else:
            rect.centery -= (rect.centery - target_pos[1]) * vel - 0.9
            
        if abs(rect.centerx - target_pos[0]) < 1 and abs(rect.centery - target_pos[1]) < 1:
            rect.center = target_pos
            self.pos_index += 1
            if self.pos_index >= len(self.target_pos):
                self.pos_index = len(self.target_pos) - 1

class PopAnimation:
    def __init__(self, pos, img) -> None:
        self.surf = img
        self.surf.set_alpha(0)
        self.scale = 0.1
        self.rect = self.surf.get_rect(center = pos)
    
    def render(self, display):
        surf = py.transform.scale(self.surf, (int(self.surf.get_width() * self.scale), int(self.surf.get_height() * self.scale)))
        rect = surf.get_rect(center = self.rect.center)
        display.blit(surf, rect)
    
    def reset(self):
        self.scale = 0.1
        self.surf.set_alpha(0)
    
    def update(self, dt):
        self.scale += 5 * dt
        self.surf.set_alpha(self.surf.get_alpha() + 500 * dt)
        if self.surf.get_alpha() > 255:
            self.surf.set_alpha(255)
        if self.scale > 1:
            self.scale = 1
        

class Particle:
    def __init__(self, pos, color, size, vel, lifetime) -> None:
        self.pos = pos
        self.color = color
        self.size = size
        self.vel = py.Vector2(vel)
        self.lifetime = lifetime
        
        self.speed = 120
    
    def render(self, display):
        py.draw.circle(display, self.color, self.pos, self.size)
    
    def update(self, dt):
        self.lifetime -= dt
        self.pos += self.vel * dt * self.speed
        self.size -= dt * 5
        if self.size < 0:
            self.size = 0
        if self.lifetime < 0:
            self.life = 0
        return self.lifetime > 0
        
class CustomParticle:
    def __init__(self, pos, imgs, vel, lifetime, gravity = False) -> None:
        self.pos = pos
        self.imgs = imgs
        self.index = 0
        self.surf = self.imgs[self.index]
        self.rect = self.surf.get_rect(center = self.pos)
        self.vel = py.Vector2(vel)
        self.lifetime = lifetime
        self.speed = 120
        self.alpha = 255
        self.gravity = gravity
    
    def render(self, display):
        self.surf.set_alpha(self.alpha)
        display.blit(self.surf, self.rect)
        
    
    def update(self, dt):
        self.lifetime -= dt
        self.pos += self.vel * dt * self.speed
        if self.gravity:
            self.speed = max(-100, self.speed - 100 * dt)
        self.rect.center = self.pos
        self.index += 16 * dt
        self.alpha -= 200 * dt
        if self.alpha < 0:
            self.alpha = 0
        if self.index >= len(self.imgs):
            self.index = 0
        self.surf = self.imgs[int(self.index)]
        if self.lifetime < 0:
            self.life = 0
        return self.lifetime > 0


class DialogBox:
    def __init__(self, text, background, padding = 5, text_speed = 0.01) -> None:
        self.active = False
        self.wait_for_input = False
        self.text = text
        self.current_text = 0
        self.current_letter = -1
        self.current_word = 0
        self.words = self.text[self.current_text].split(" ")
        self.y_offset = padding
        self.word_offset = 0
        self.x_offset = 0
        self.letter_delay = self.init_text_speed = text_speed
        self.font = Font("./graphics/font/large_white_border_font.png", 0)
        
        self.padding = padding
        self.spacing = 0
        self.surf = background.copy()
        self.init_surf = background.copy()
        self.rect = self.surf.get_rect(topleft = (padding, HEIGHT - self.surf.get_height() - padding))
    
    def activate(self):
        self.active = True
    
    def render(self, display):
        display.blit(self.surf, self.rect)

    def _next(self):
        self.current_letter += 1
        
        if self.current_letter >= len(self.text[self.current_text]):
            self.wait_for_input = True
            self.current_letter = len(self.text[self.current_text]) - 1
        else:
            space_size = self.font.get_text_size(' ')[0]
            letter = self.text[self.current_text][self.current_letter]
            # if the current letter is a space, move to the next word
            if letter == " ": 
                self.current_word += 1
                self.x_offset = 0
                self.word_offset += self.get_word_size(self.words[self.current_word-1]) + space_size + self.spacing
                self.font.render(self.surf, " ", (self.padding + self.word_offset + self.x_offset, self.y_offset), alpha=255)
            # if the word is too long to fit in the screen, move to the next line
            if self.word_offset + self.get_word_size(self.words[self.current_word]) + space_size > self.surf.get_width() - self.padding * 2:
                self.y_offset += self.padding + self.font.characters['A'].get_height()
                self.x_offset = 0
                self.word_offset = 0

            if letter != " ":
                self.font.render(self.surf, letter, (self.padding + self.word_offset + self.x_offset, self.y_offset), alpha=255)
                self.x_offset += self.font.characters[letter].get_width() + self.spacing
            
    def get_word_size(self, word):
        width = 0
        for char in word:
            width += self.font.characters[char].get_width() + self.spacing
        return width
    
    def input(self, event):
        if self.wait_for_input:
            if event.type == py.MOUSEBUTTONDOWN and event.button == 1:
                self.current_text += 1
                self.wait_for_input = False
                self.current_letter = -1
                self.y_offset = self.padding
                self.x_offset = 0
                self.word_offset = 0
                self.current_word = 0
                self.surf = self.init_surf.copy()
                if self.current_text >= len(self.text):
                    self.active = False
                    self.current_text = 0
                else:
                    self.words = self.text[self.current_text].split(" ")
                    self.letter_delay = self.init_text_speed              
    
    def update(self, dt):
        if self.active and not self.wait_for_input:
            self.letter_delay -= dt
            if self.letter_delay < 0:
                self.letter_delay = self.init_text_speed
                self._next() 
        
class MovingIcon:
    def __init__(self, pos, surf, on_hov_surf, text=None, text_pos=(0,0), font=None, text_alpha = 255, moving_dir = 0, delay = 0) -> None:
        self.center_pos = list(pos)
        self.surf = surf
        self.init_surf = surf.copy()
        self.on_hov_surf = on_hov_surf
        self.rect = self.surf.get_rect(center = self.center_pos)
        self.hover = False
        self.click = False
        self.has_moved = False
        self.text = text
        self.text_pos = py.Vector2(text_pos)
        self.font = font
        self.text_alpha = text_alpha
        
        self.mv_dir = moving_dir    
        
        self.move_timer = delay
        self.move(0.0016)
        
    def move(self, dt):
        self.move_timer += 2*dt
        if self.move_timer >= 1:
            self.center_pos[self.mv_dir] += 1 if not self.has_moved else -1
            self.has_moved = not self.has_moved 
            self.move_timer = 0
    
    def render(self, display, offset=(0,0)):
        if self.on_hov_surf and self.hover:
            self.surf = self.on_hov_surf
        else:
            self.surf = self.init_surf
        display.blit(self.surf, self.rect.topleft)
        if self.text:
            self.font.render(display, self.text, self.rect.center + py.Vector2(self.text_pos), center=True, alpha=self.text_alpha)
    
    def update(self, dt, offset=(0,0)):
        self.rect.center = self.center_pos + py.Vector2(offset)
        self.move(dt)
        pos = get_mouse_pos()
        if self.rect.collidepoint(pos):
            self.hover = True
        else:
            self.hover = False
        
    