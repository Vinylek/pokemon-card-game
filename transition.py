import pygame as py
from settings import *

class Transition:
    def __init__(self, func = None) -> None:
        self.func = func
        self.active = True
        self.color = (0,0,0)
        self.alpha = 0
    def fade_in(self, display, speed = 5):
        if self.alpha < 255:
            self.alpha += speed
            self.color = (0,0,0,self.alpha)
            width, height = display.get_width(), display.get_height()
            surf = py.Surface((width, height), py.SRCALPHA)
            surf.fill(self.color)
            display.blit(surf, (0,0))
        else:
            self.func()
            self.active = False

    def fade_out(self, display, speed = 5):
        if self.alpha > 0:
            self.alpha -= speed
            self.color = (0,0,0,self.alpha)
            width, height = display.get_width(), display.get_height()
            surf = py.Surface((width, height), py.SRCALPHA)
            surf.fill(self.color)
            display.blit(surf, (0,0))
        else:
            self.func()
            self.active = False