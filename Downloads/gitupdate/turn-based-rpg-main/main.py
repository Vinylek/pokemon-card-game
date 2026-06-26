import pygame as py, sys
from settings import *
from combat import Combat
from support import get_spritesheet, Font, get_folder_dict
py.init()

#==============GLOBAL HANDLER===============
SCREEN = py.display.set_mode((WIDTH, HEIGHT))
FPS = 60

#==============VARIABLES===============

#==============CLASSES/METHODS===============
class Game:
    def __init__(self) -> None:
        self.clock = py.time.Clock()
        self.display = py.Surface((320, 180))
        self.font = Font('font/small_font.png')
        
        self.all_assets = {
            'action_bar' : py.image.load('graphics/UI/action_bar.png').convert_alpha(),
            'small_text_box': py.image.load('graphics/UI/small_text_box.png').convert_alpha(),
            'medium_text_box': py.image.load('graphics/UI/medium_text_box.png').convert_alpha(),
            'large_text_box': py.image.load('graphics/UI/large_text_box.png').convert_alpha(),
            'shadow': py.image.load('graphics/Characters/shadow.png').convert_alpha(),
            'pointing_finger': py.image.load('graphics/UI/pointing_finger.png').convert_alpha(),
            'albert' : get_spritesheet('graphics/Characters/Albert.png', 20),
            'klint' : get_spritesheet('graphics/Characters/Klint.png', 20),
            'grassland_background': py.image.load('graphics/Backgrounds/grassland.png').convert_alpha(),
            'spell_icons': get_folder_dict('graphics/Spells')
        }
        
        self.mage_1_data = {
            'name': 'Albert', 
            'graphics': self.all_assets['albert'], 
            'actions': {'Fire Ball', 'Healing Light'},
            'stats' : {'phy attack': 5, 'spe attack': 10, 'phy defense': 5, 'spe defense': 9, 'speed': 7, 'hp': 80}
        }
        self.knight_1_data = {
            'name': 'Klint',
            'graphics': self.all_assets['klint'],
            'actions': {'Cleave Slash', 'Enrage'},
            'stats' : {'phy attack': 10, 'spe attack': 10, 'phy defense': 8, 'spe defense': 9, 'speed': 5, 'hp': 100}
        }
        self.current_combat = Combat(self)

    def run(self):
        while True:
            dt = self.clock.tick(FPS)/1000
            self.current_combat.run(dt)
            
                    
            SCREEN.blit(py.transform.scale(self.display, (WIDTH, HEIGHT)), (0,0))
        
            py.display.update()

#==============MAIN LOOP===============
if __name__ == '__main__':
    game = Game()
    game.run()