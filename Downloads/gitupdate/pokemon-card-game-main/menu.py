import pygame as py
from settings import *
from support import get_mouse_pos, Font, get_font_numbers, get_topleft_pos
from sprite import Card, DialogBox, MovingIcon
from random import choice, randint
from pokedex_data import POKEDEX

class Menu:
    def __init__(self, display, graphics, player_deck) -> None:
        self.active = True
        
        self.display = display
        self.graphics = graphics
        self.padding = 5
        
        self.current = 'main'
        self.offset = 0
        self.target_offset = 0
        self.available_scroll = 0
        self.deck_scroll = 0
        self.scroll_force = (CARD_SIZE[0] + self.padding)//2
        
        self.selected_card = None
        
        self.player_deck = player_deck
        self.available_cards = [randint(1, len(POKEDEX)-1) for _ in range(4)]
        self.deck_cards_sprites = [self.create_card(index, (self.padding + CARD_SIZE[0]//2, self.padding + CARD_SIZE[1]//2)) 
                                   for i, index in enumerate(self.player_deck)]
        self.available_cards_sprites = [self.create_card(index, (self.padding + CARD_SIZE[0]//2, self.padding + CARD_SIZE[1]//2))
                                        for i, index in enumerate(self.available_cards)]
        
        self.deck_area = py.Rect(0, D_HEIGHT - (self.padding*2) - CARD_SIZE[1], D_WIDTH, self.padding*2 + CARD_SIZE[1])
        self.available_area = py.Rect(0,0, D_WIDTH, self.padding*2 + CARD_SIZE[1])
        self.deck_area.move_ip(D_WIDTH, 0)
        self.available_area.move_ip(D_WIDTH, 0)
        
        self.background_layer_0 = self.graphics['backgrounds'][2]
        self.background_layer_1 = py.Surface((D_WIDTH, D_HEIGHT))
        self.background_layer_1.fill(BG_COLOR)
        self.background_layer_1.set_alpha(220)
        self.font = Font("./graphics/font/small_white_border_font.png", 0)
        self.large_font = Font("./graphics/font/large_white_border_font.png", 0)
        
        self.icons = {
            "switch_to_option": MovingIcon((20, D_HEIGHT//2), self.graphics['l_r_arrows'][0], self.graphics['l_r_arrows'][2], text="Options", text_pos=(0, 20), font=self.font , text_alpha=200),
            "switch_to_deck": MovingIcon((D_WIDTH-20, D_HEIGHT//2), self.graphics['l_r_arrows'][1], self.graphics['l_r_arrows'][3], text="Deck", text_pos=(0, 20), font=self.font, text_alpha=200, delay=1),
            "switch_deck_to_main": MovingIcon((D_WIDTH+20, D_HEIGHT//2), self.graphics['l_r_arrows'][0], self.graphics['l_r_arrows'][2], text="Main", text_pos=(0, 20), font=self.font, text_alpha=200),
            "switch_option_to_main": MovingIcon((-20, D_HEIGHT//2), self.graphics['l_r_arrows'][1], self.graphics['l_r_arrows'][3], text="Main", text_pos=(0, 20), font=self.font, text_alpha=200),
            "start_game": MovingIcon((D_WIDTH//2, D_HEIGHT//2), self.graphics['sword'][0], self.graphics['sword'][1], moving_dir=1),
            "inventory": MovingIcon((D_WIDTH + D_WIDTH*0.15, D_HEIGHT//2-self.padding*4), self.graphics['invent_deck'][0], None, moving_dir=1, delay=1),
            "deck": MovingIcon((D_WIDTH + D_WIDTH*0.15, D_HEIGHT//2+self.padding*4), self.graphics['invent_deck'][1], None, moving_dir=1),
        }
        
        texts = {"welcome" : 
                ["Welcome to the Pokemon card game where you have to build your deck and battle your way to the top.",
                 "You can switch between the main menu, the deck builder and the options menu using the arrows on the sides.",
                 "Try going to the deck builder and build your deck with the cards you have available."],
                 "deck_builder1": 
                ["In the deck builder, you can select the cards you want to add to your deck and the cards you want to remove.",
                "To select a card, hold the left mouse button and drag the card where you want it to be. When you are done, release the mouse button.",
                "To add a card to your deck, click on the card in the inventory cards area and drag it to the deck area. Try adding these few cards to your deck."],
                "deck_builder2":
                ["Great ! You can remove a card from your deck by doing the opposite. Oh and you can also scroll through the cards using the mouse wheel or the arrow keys. It'll be pretty useful when you will have a lot of cards later in the game.",
                "But for now, let's start our first battle. When you are ready, go back to the main menu and click on the sword icon to start a battle."],
        }
        self.dialog_boxes = {
            "welcome": DialogBox(texts["welcome"], self.graphics["dialog_box_background"], 10),
            "deck_builder1": DialogBox(texts["deck_builder1"], self.graphics["dialog_box_background"], 10),
            "deck_builder2": DialogBox(texts["deck_builder2"], self.graphics["dialog_box_background"], 10),
        }
        self.visit_count_deck_builder = 0
        self.welcome_dialog = True
        self.dialog_conditions = {
            "welcome": lambda: self.welcome_dialog,
            "deck_builder1": lambda: self.visit_count_deck_builder == 1,
            "deck_builder2": lambda: len(self.player_deck) == 3,
        }
        
        self.cursor = "cursor1"
        self.in_dialog = False

    def events(self, dt):
        for event in py.event.get():
            if event.type == py.QUIT:
                py.quit()
                exit()
            if event.type == py.MOUSEBUTTONDOWN and event.button == 1 and not self.in_dialog:
                for icon in self.icons.values():
                    if icon.rect.collidepoint(get_mouse_pos(self.cursor)):
                        if icon == self.icons["switch_to_option"]:
                            self.target_offset = D_WIDTH
                            self.current = "option"
                        elif icon == self.icons["switch_to_deck"]:
                            self.target_offset = -D_WIDTH
                            self.current = "deck"
                            self.visit_count_deck_builder += 1
                        elif icon == self.icons["switch_deck_to_main"]:
                            self.target_offset = 0
                            self.deck_scroll = 0
                            self.available_scroll = 0
                            self.current = "main"
                        elif icon == self.icons["switch_option_to_main"]:
                            self.target_offset = 0
                            self.current = "main"
                        elif icon == self.icons["start_game"]:
                            self.start_game()
            if event.type == py.MOUSEBUTTONDOWN and event.button == 4:
                pos = get_mouse_pos(self.cursor)
                if self.deck_area.collidepoint(pos):
                    self.deck_scroll = min(0, self.deck_scroll + self.scroll_force)
                elif self.available_area.collidepoint(pos):
                    self.available_scroll = min(0, self.available_scroll + self.scroll_force)
            if event.type == py.MOUSEBUTTONDOWN and event.button == 5:
                pos = get_mouse_pos(self.cursor)
                if self.deck_area.collidepoint(pos):
                    self.deck_scroll -= (CARD_SIZE[0] + self.padding)//2
                elif self.available_area.collidepoint(pos):
                    self.available_scroll -= (CARD_SIZE[0] + self.padding)//2
            if self.current == "deck":
                self.select_card(event)
                self.deselect_card(event) 
            for box in self.dialog_boxes.values():
                box.input(event)                      
    
    def start_game(self):
        if len(self.player_deck) > 0:
            self.active = False
    
    def create_card(self, data_index, starting_pos, target_pos=None):
        img = self.graphics['cards'][data_index].copy() 
        card = Card(starting_pos, img, data_index, target_pos=target_pos, has_an_offset=True)
        return card
    
    def move(self, object, target_pos, dt, speed=1):
        vel = max(0.1, speed * dt)
        object.center_pos = list(object.center_pos)
        if target_pos[0] < object.center_pos[0]:
            object.center_pos[0] -= (object.center_pos[0] - target_pos[0]) * vel + 0.9
        else:
            object.center_pos[0] -= (object.center_pos[0] - target_pos[0]) * vel - 0.9
        if target_pos[1] < object.center_pos[1]:
            object.center_pos[1] -= (object.center_pos[1] - target_pos[1]) * vel + 0.9
        else:
            object.center_pos[1] -= (object.center_pos[1] - target_pos[1]) * vel - 0.9
            
        if abs(object.center_pos[0] - target_pos[0]) < 1 and abs(object.center_pos[1] - target_pos[1]) < 1:
            object.center_pos = target_pos
    
    def select_card(self, event):
        if event.type == py.MOUSEBUTTONDOWN and event.button == 1 and  not self.in_dialog:
            for card in self.deck_cards_sprites:
                if card.rect.collidepoint(get_mouse_pos(self.cursor)):
                    card.is_selected = True
                    self.selected_card = [card, "deck"]
                    break
            for card in self.available_cards_sprites:
                if card.rect.collidepoint(get_mouse_pos(self.cursor)):
                    card.is_selected = True
                    self.selected_card = [card, "available"]
                    break
    def deselect_card(self, event):
        if event.type == py.MOUSEBUTTONUP and event.button == 1:
            if self.selected_card:
                card, area = self.selected_card
                if area == "deck":
                    if self.available_area.collidepoint(get_mouse_pos(self.cursor)):
                        new_card = self.create_card(card.data_index, card.center_pos)
                        self.available_cards_sprites.append(new_card)
                        self.player_deck.remove(new_card.data_index)
                        self.deck_cards_sprites.remove(card)
                elif area == "available":
                    if self.deck_area.collidepoint(get_mouse_pos(self.cursor)):
                        new_card = self.create_card(card.data_index, card.center_pos)
                        self.deck_cards_sprites.append(new_card)
                        self.player_deck.append(new_card.data_index)
                        self.available_cards_sprites.remove(card)
                card.is_selected = False  
                self.selected_card = None
            
    def draw_main(self, dt, offset = (0,0)):
        
        self.display.blit(self.graphics["square_background"], get_topleft_pos(self.display, self.graphics["square_background"])+py.Vector2(offset))
        self.large_font.render(self.display, "Battle", (D_WIDTH//2, D_HEIGHT//2+40), center=True, alpha=200, offset=offset)

        for icon in self.icons.values():
            icon.update(dt, offset)
            icon.render(self.display)
            if icon.rect.collidepoint(get_mouse_pos(self.cursor)):
                self.cursor = "cursor2"
    
    def draw_deck_builder(self, dt, offset = (0,0)):
        n_offset = (offset[0]+self.deck_scroll, offset[1])
        for i, card in enumerate(self.deck_cards_sprites):
            if self.selected_card != [card, "deck"]:
                card.target_pos = (CARD_SIZE[0]//2 + self.padding + i*(CARD_SIZE[0]+self.padding), D_HEIGHT - CARD_SIZE[1]//2 - self.padding)
                if card.center_pos != card.target_pos:
                    self.move(card, card.target_pos, dt, speed=2)
                card.update(dt, offset=n_offset)
                card.render(self.display)
                
                if card.rect.collidepoint(get_mouse_pos(self.cursor)):
                    self.cursor = "cursor2"
        
        n_offset = (offset[0]+self.available_scroll, offset[1])
        for i, card in enumerate(self.available_cards_sprites):
            if self.selected_card != [card, "available"]:
                card.target_pos = (CARD_SIZE[0]//2 + self.padding + i*(CARD_SIZE[0]+self.padding), CARD_SIZE[1]//2 + self.padding)
                if card.center_pos != card.target_pos:
                    self.move(card, card.target_pos, dt, speed=2)
                card.update(dt, offset= n_offset)
                card.render(self.display)
                
                if card.rect.collidepoint(get_mouse_pos(self.cursor)):
                    self.cursor = "cursor2"
        
        text = f"Deck: {len(self.player_deck)}/30"
        self.font.render(self.display, text, (self.padding, D_HEIGHT - (self.padding*3) - CARD_SIZE[1]), alpha=200, offset=offset)
        
        
        self.deck_area.topleft = (D_WIDTH+self.offset, D_HEIGHT - (self.padding*2) - CARD_SIZE[1])
        self.available_area.topleft = (D_WIDTH+self.offset, 0)
        
    def draw_options(self, dt, offset=(0,0)):
        self.large_font.render(self.display, "Controls", (D_WIDTH//2, 20), center=True, alpha=220, offset=offset)
        controls = [
            "Draw: click the deck",
            "Summon: drag card to empty slot",
            "Attack: drag card to enemy",
            "Next: advance the phase",
            "Info: show type chart",
            "Quit: give up the battle",
            "",
            "Scroll: browse deck builder",
            "Need 1+ cards to start",
        ]
        for i, line in enumerate(controls):
            if line:
                self.font.render(self.display, line, (D_WIDTH//2, 50 + i * 22), center=True, alpha=200, offset=offset)

    def update(self, dt):
        self.cursor = "cursor1"
        self.display.fill((0,0,0))
        self.display.blit(self.background_layer_0, (0,0))
        self.display.blit(self.background_layer_1, (0,0))
        self.events(dt)

        if self.target_offset != self.offset:
            self.offset += (self.target_offset - self.offset) * dt * 5
        if abs(self.target_offset - self.offset) < 1:
            self.offset = self.target_offset

        self.draw_options(dt, (-D_WIDTH+self.offset, 0))
        self.draw_main(dt, (self.offset, 0))
        self.draw_deck_builder(dt, (D_WIDTH+self.offset, 0))


        if self.selected_card:
            self.selected_card[0].center_pos = get_mouse_pos(self.cursor)
            self.selected_card[0].update(dt)
            self.selected_card[0].render(self.display)

            self.cursor = "cursor3"

        for name in self.dialog_conditions:
            if self.dialog_conditions[name]():
                self.dialog_boxes[name].activate()
                self.dialog_conditions[name] = lambda: False
                self.in_dialog = True
                break

        
        
        