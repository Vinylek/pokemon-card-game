import pygame as py
from settings import *
from support import Font, mouse_pos


class DialogueBox:
    def __init__(self, game, pos, text_data, size='large'):
        self.font = game.font
        self.background = game.all_assets[f'{size}_text_box']
        self.rect = self.background.get_rect(topleft=pos)
        self.pos = pos
        self.text_data = text_data
        self.current_line = 0
        self.current_letter = 0
        self.current_line_completed = False
        self.text_offset = py.Vector2(10, 5)
        self.done = False

    def advance(self):
        if not self.current_line_completed:
            self.current_letter += 0.5
            if self.current_letter >= len(self.text_data[self.current_line]):
                self.current_line_completed = True
        if self.current_line_completed:
            self.current_letter = len(self.text_data[self.current_line]) - 1

    def skip(self):
        if not self.current_line_completed:
            self.current_line_completed = True
        else:
            self.current_line += 1
            self.current_letter = 0
            self.current_line_completed = False
            if self.current_line >= len(self.text_data):
                self.done = True
                self.current_line = len(self.text_data) - 1

    def render(self, display):
        display.blit(self.background, self.rect)
        self.advance()
        self.font.render(display, self.text_data[self.current_line][:int(self.current_letter) + 1], self.pos + self.text_offset)


class Button:
    def __init__(self, pos, img, hov_img=None, label=None):
        self.pos = pos
        self.img = self.init_image = img
        self.hov_img = hov_img
        self.hovering = False
        self.label = label
        if self.label:
            self.font = Font('font/small_font.png')
        self.rect = self.img.get_rect(topleft=pos)

    def render(self, display):
        display.blit(self.img, self.pos)
        if self.label and self.hovering:
            self.font.render(display, self.label, (self.pos[0], self.rect.bottom + 1))

    def update(self):
        if self.rect.collidepoint(mouse_pos()):
            self.hovering = True
            self.img = self.hov_img if self.hov_img else self.init_image
        else:
            self.hovering = False
            self.img = self.init_image
