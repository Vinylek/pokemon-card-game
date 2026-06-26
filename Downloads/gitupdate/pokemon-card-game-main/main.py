import pygame as py
from settings import *
from level import Level
from menu import Menu
from support import get_sprites_from_sheet, get_image, get_mouse_pos, load_pokemons_data, get_font, get_font_numbers, get_dict_from_sheet, Font, get_topleft_pos
from pokedex_data import CARD_DATA
from random import randint, choice
from transition import Transition
py.init()

#==============GLOBAL HANDLER===============
SCREEN = py.display.set_mode((WIDTH, HEIGHT))
FPS = 60
py.mouse.set_visible(False)

#==============VARIABLES===============

#==============CLASSES/METHODS===============
class Game:
    def __init__(self) -> None:
        self.clock = py.time.Clock()
        self.display = py.Surface((D_WIDTH, D_HEIGHT))
        
        self.font = get_font(20)
        self.card_font = Font('./graphics/font/small_white_border_font.png', 0)
        self.info_font = Font("./graphics/font/large_white_border_font.png", 0)
        
        self.graphics = {
            'backgrounds' : get_sprites_from_sheet("./graphics/background/backgrounds.png", 4, 6, scale=(D_WIDTH, D_HEIGHT)),
            'overlay': get_image("./graphics/background/overlay.png", scale=(D_WIDTH, D_HEIGHT)),
            'step_background': get_image("./graphics/object/step_background.png"),
            "damage_background": get_image("./graphics/object/damage_background.png"),
            "square_background": get_image("./graphics/object/square_background.png", alpha=150),
            "dialog_box_background": get_image("./graphics/object/dialog_box_background.png", alpha=255),
            
            'card' : get_image("./graphics/object/card1.png"),
            'card_slot' : get_image("./graphics/object/card_slot1.png", alpha=100),
            "card_slot_empty": get_image("./graphics/object/card_slot2.png", alpha= 100),
            "deck": get_image("./graphics/object/deck.png"),
            'card_back': get_image("./graphics/object/card_back.png"),
            
            "type_icons": get_dict_from_sheet("./graphics/object/type_icons.png", 1, 18),
            "attack_icon": get_image("./graphics/object/attack_icon.png"),
            "valid_button": get_sprites_from_sheet("./graphics/object/valid_button.png", 2, 1),
            "waiting_button": get_sprites_from_sheet("./graphics/object/waiting_button.png", 2, 1),
            "quit_button": get_sprites_from_sheet("./graphics/object/quit_button.png", 2, 1),
            "info_button": get_sprites_from_sheet("./graphics/object/info_button.png", 2, 1),
            "sword": get_sprites_from_sheet("./graphics/object/sword.png", 2, 1),
            "type_chart": get_image("./graphics/type_chart_220503.png"),
            "type_label_background": get_image("./graphics/object/type_label.png"),
            "l_r_arrows": get_sprites_from_sheet("./graphics/object/l_r_arrows.png", 2, 2),
            "invent_deck": get_sprites_from_sheet("./graphics/object/inven_deck.png", 1, 3),
            
            "star_particle": get_sprites_from_sheet("./graphics/object/star_particle.png", 1, 4),
            
            'cursor1': get_image("./graphics/cursor/cursor1.png"),
            "cursor2": get_image("./graphics/cursor/cursor2.png"),
            "cursor3": get_image("./graphics/cursor/cursor3.png"),
            
            "pokemons": load_pokemons_data("./graphics/pokemons.png"),       
            
        }
        self.load_cards()
        
        self.transition = None
        self.game_over_font = get_font_numbers(80)

        self.player_deck = []
        
        self.change_menu()
        
        self.cursor = self.graphics['cursor1']
    
    def change_level(self):
        self.current = Level(self.display, self.graphics, self.player_deck)
        self.current_screen = "level"
    
    def change_menu(self):
        self.current = Menu(self.display, self.graphics, self.player_deck)
        self.current_screen = "menu"
        
    
    def load_cards(self):
        self.imgs = {}
        for data_index in CARD_DATA:
            img = self.graphics["card"].copy()
            
            poke_surf =  self.graphics["pokemons"][data_index-1]
            type_a_surf = self.graphics["type_icons"][CARD_DATA[data_index]["card_type_a"]-1]
            img.blit(type_a_surf, (7, 6)-py.Vector2(type_a_surf.get_width()//2, type_a_surf.get_height()//2))
            if CARD_DATA[data_index]["card_type_b"] != -1:
                type_b_surf = self.graphics["type_icons"][CARD_DATA[data_index]["card_type_b"]-1]
                img.blit(type_b_surf, (7, 17)-py.Vector2(type_b_surf.get_width()//2, type_b_surf.get_height()//2))
            
            self.card_font.render(img, CARD_DATA[data_index]["card_name"], (28, 47), center=True, alpha=CARD_TEXT_ALPHA)
            text = str(CARD_DATA[data_index]["card_base_atk"])
            self.card_font.render(img, text, (8, 74), center=True, alpha=CARD_TEXT_ALPHA)
            text = str(CARD_DATA[data_index]["card_base_def"])
            self.card_font.render(img, text, (48, 74), center=True, alpha=CARD_TEXT_ALPHA)
            img.blit(poke_surf, (28, 20)-py.Vector2(poke_surf.get_width()//2, poke_surf.get_height()//2))
            self.imgs[data_index] = img
        self.graphics["cards"] = self.imgs
        
    def display_text(self, text, pos, color=(0,0,0)):
        surf = self.font.render(text, True, color)
        SCREEN.blit(surf, pos)
    
    def display_info(self, text, pos, center=True, alpha=255):
        surf = self.graphics["type_label_background"].copy()
        text_size = self.info_font.get_text_size(text)
        surf = py.transform.scale(surf, (text_size[0]+10, text_size[1]+10))
        if center:
            rect = surf.get_rect(center = pos)
        else:
            rect = surf.get_rect(bottomleft = pos)
        SCREEN.blit(surf, rect)
        self.info_font.render(SCREEN, text, rect.center, center=True, alpha=alpha)

    
    def display_type_info(self, card):
        pos = py.mouse.get_pos()
        if card.type_a_hover:
            self.display_info(card.type_a_label, pos+py.Vector2(30,23), center=False)
        if card.type_b_hover:
            self.display_info(card.type_b_label, pos+py.Vector2(30,23), center=False)
    
    def draw_game_over(self):
        overlay = py.Surface((WIDTH, HEIGHT), py.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        SCREEN.blit(overlay, (0, 0))
        result = self.current.game_result
        if result == "win":
            color = (255, 215, 0)
            label = "Victory!"
        elif result == "loss":
            color = (220, 60, 60)
            label = "Defeat..."
        else:
            color = (200, 200, 200)
            label = "Draw!"
        surf = self.game_over_font.render(label, True, color)
        SCREEN.blit(surf, (WIDTH // 2 - surf.get_width() // 2, HEIGHT // 2 - surf.get_height() // 2))

    def draw_level_addition(self):
        if self.current.timers["step_changing_header"].active:
            self.current.animations["step_changing_header"].render(SCREEN)
        if self.current.timers["damage_animation"].active:
            self.current.animations["damage_animation"].render(SCREEN)

        for usr in self.current.cards_slot:
            for slot in self.current.cards_slot[usr]:
                if "card" in self.current.cards_slot[usr][slot]:
                    self.display_type_info(self.current.cards_slot[usr][slot]["card"])
        for card in self.current.hand_cards:
            self.display_type_info(card)
        for button in self.current.buttons.values():
            if button.hover:
                self.display_info(button.info, py.mouse.get_pos()+py.Vector2(30, 23), center=False, alpha=200)

        if self.current.game_result:
            self.draw_game_over()
    
    def draw_menu_addition(self, dt):
        for card in self.current.deck_cards_sprites:
            self.display_type_info(card)
        for card in self.current.available_cards_sprites:
            self.display_type_info(card)
        for box in self.current.dialog_boxes.values():
            if box.active:
                box.update(dt)
                box.render(SCREEN)
                self.current.in_dialog = True
                return
        self.current.in_dialog = False
        
            
    
    def run(self):
        while True:
            dt = self.clock.tick(FPS) / 1000
            self.current.update(dt)
            SCREEN.blit(py.transform.scale(self.display, (WIDTH, HEIGHT)), (0,0))
            if self.current_screen == "level":
                self.draw_level_addition()
            else:
                self.draw_menu_addition(dt)
                
            self.cursor = self.graphics[self.current.cursor]
            SCREEN.blit(self.cursor, py.mouse.get_pos())
                
            if not self.current.active and not self.transition:
                if self.current_screen == "level":
                    self.transition = Transition(self.change_menu)
                else:
                    self.transition = Transition(self.change_level)
            elif self.transition:
                self.transition.fade_in(SCREEN)
                if not self.transition.active:
                    self.transition = None
                    
                
            py.display.update()

#==============MAIN LOOP===============
if __name__ == '__main__':
    game = Game()
    game.run()