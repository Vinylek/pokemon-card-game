import pygame as py 
from settings import *
from sprite import Card, Animation, Particle, CustomParticle, PopAnimation
from support import get_mouse_pos, Button, Font, Timer, get_font, get_font_numbers, get_topleft_pos, get_index_from_name
from bot import Bot
from random import choice, randint, random
from pokedex_data import CARD_DATA
from transition import Transition


class Level:
    def __init__(self, display, graphics, player_deck) -> None:
        self.active = True
        self.display = display
        self.graphics = graphics
        
        self.transition = None
        
        self.background_layer_0 = choice(self.graphics['backgrounds'])  
        self.background_layer_1 = py.Surface((D_WIDTH, D_HEIGHT))
        self.background_layer_1.fill(BG_COLOR)
        self.background_layer_1.set_alpha(175)
        self.overlay = self.graphics['overlay']
        self.cursor = "cursor1"
        
        self.font = Font("./graphics/font/small_white_border_font.png", 0)
        self.header_font = get_font_numbers(40)
        self.damage_font = get_font_numbers(30)
        center = (D_WIDTH//2, D_HEIGHT//2)
        padding = 5
        self.cards_slot = {
            "player":
                {"slot1": {"pos":(center[0]-CARD_SIZE[0]*2-padding*2, center[1]+CARD_SIZE[1]//2+padding//2)},
                "slot2": {"pos":(center[0]-CARD_SIZE[0]-padding, center[1]+CARD_SIZE[1]//2+padding//2)}, 
                "slot3": {"pos":(center[0], center[1]+CARD_SIZE[1]//2+padding//2)}, 
                "slot4": {"pos":(center[0]+CARD_SIZE[0]+padding, center[1]+CARD_SIZE[1]//2+padding//2)},
                "slot5": {"pos":(center[0]+CARD_SIZE[0]*2+padding*2, center[1]+CARD_SIZE[1]//2+padding//2)}},
            "opponent":
                {"slot1": {"pos":(center[0]-CARD_SIZE[0]*2-padding*2, center[1]-CARD_SIZE[1]//2-padding//2)},
                "slot2": {"pos":(center[0]-CARD_SIZE[0]-padding, center[1]-CARD_SIZE[1]//2-padding//2)}, 
                "slot3": {"pos":(center[0], center[1]-CARD_SIZE[1]//2-padding//2)}, 
                "slot4": {"pos":(center[0]+CARD_SIZE[0]+padding, center[1]-CARD_SIZE[1]//2-padding//2)},
                "slot5": {"pos":(center[0]+CARD_SIZE[0]*2+padding*2, center[1]-CARD_SIZE[1]//2-padding//2)}}
        }
        
        self.real_plauer_deck = player_deck
        self.player_deck = player_deck.copy()
        self.player_hand = []
        self.player_graveyard = []
        
        self.bot = Bot([randint(1, len(CARD_DATA)-1) for _ in range(20)])
        self.opp_hand = []
        
        self.gy_cards = []
        self.hand_cards = []
        self.selected_card = None   
        self.has_summoned = False
        self.has_drawn = False
        self.can_draw = False
        self.show_chart = False
        self.game_result = None

        self.buttons = {
            "draw" : Button(DECK_POS, self.graphics["deck"], func=self.draw_card, info = f"{len(self.player_deck)}/{len(self.real_plauer_deck)}"),
            "next_step": Button(STEP_VALID_BUTTON_POS, self.graphics["valid_button"][0], on_hov_img=self.graphics["valid_button"][1], func = self.add_step, info = "Next step"),
            "info": Button(INFO_POS, self.graphics["info_button"][0], on_hov_img=self.graphics["info_button"][1], func = lambda: setattr(self, "show_chart", not self.show_chart), info = "Show type chart" ),
            "quit": Button(QUIT_POS, self.graphics["quit_button"][0], on_hov_img=self.graphics["quit_button"][1], func = lambda: setattr(self, "transition", Transition(func = lambda: setattr(self, "active", False))), info = "Give up"),
        }
        self.timers = {
            "step_changing_header": Timer(1000), # 1 s
            "damage_animation": Timer(2000), # 2 s
            "star_animation": Timer(1000), # 1 s
            "card_damaged_animation": Timer(300),
            "img_pop_animation": Timer(1000),
            "attack_delay_0": Timer(100),
            "attack_delay_1": Timer(400),
            "attack_delay_2": Timer(700),
            "attack_delay_3": Timer(1000),
            "attack_delay_4": Timer(1300),
            "opp_delay": Timer(1000),
            "opp_delay_between_moves": Timer(1000, func = lambda: self.add_step()),
            "game_over": Timer(3000, func = lambda: setattr(self, "active", False)),
        }

        self.animations = {} # animations name have to be the same as timers name
        
        surf = py.Surface((300, 250))
        surf.fill(BG_COLOR)
        surf.blit(self.graphics["type_chart"], (get_topleft_pos(surf, self.graphics["type_chart"])))
        self.custom_animations = {
            "pop_animation": PopAnimation((D_WIDTH//2, D_HEIGHT//2), surf),
        }
        self.particles = []
        
        self.steps = ["player draw_phase", "player main_phase", "player battle_phase", "player end_phase", "opponent draw_phase", "opponent main_phase", "opponent battle_phase", "opponent end_phase"]
        self.current_step = 0
        for _ in range(3):
            self.draw_card(usr="player", next_step=False)
            self.draw_card(usr="opponent")
        
    
    def create_card(self, data_index, starting_pos, target_pos=None):
        img = self.graphics['cards'][data_index].copy() 
        card = Card(starting_pos, img, data_index, target_pos=target_pos)
        return card
    
    def add_card_to_hand(self, index, usr="player"):
        if usr == "player":
            self.player_hand.append(index)
            card = self.create_card(index, HAND_CENTER_POS)
            self.hand_cards.append(card)
            for i, card in enumerate(self.hand_cards):
                half_length = len(self.hand_cards) // 2
                card.target_pos = HAND_CENTER_POS + py.Vector2(((i - half_length) * CARD_SIZE[0], 0))
        else:
            self.opp_hand.append(index)
            card = self.create_card(index, OPP_HAND_CENTER_POS, target_pos=OPP_HAND_CENTER_POS)
            self.bot.hand.append(card)
            for i, card in enumerate(self.bot.hand):
                half_length = len(self.bot.hand) // 2
                card.target_pos = OPP_HAND_CENTER_POS + py.Vector2(((i - half_length) * CARD_SIZE[0], 0))
                        
    def add_card_to_slot(self, usr, slot, index, starting_pos=None):
        if not starting_pos:
            card = self.create_card(index, self.cards_slot[usr][slot]["pos"], target_pos=self.cards_slot[usr][slot]["pos"])
        else:
            card = self.create_card(index, starting_pos, target_pos=self.cards_slot[usr][slot]["pos"])
        card.slot_pos = self.cards_slot[usr][slot]["pos"]
        self.cards_slot[usr][slot]["card"] = card
              
    def draw_card(self, usr="player", next_step=True):
        if next_step:
            if usr == "player" and len(self.player_deck) > 0:
                card = choice(self.player_deck)
                self.player_deck.remove(card)
                self.add_card_to_hand(card)
                self.can_draw = False
            elif usr == "opponent" and len(self.bot.deck) > 0:
                card = choice(self.bot.deck)
                self.bot.deck.remove(card)
                self.add_card_to_hand(card, usr="opponent")
        else:
            if usr == "player" and len(self.player_deck) > 0:
                card = choice(self.player_deck)
                self.player_deck.remove(card)
                self.add_card_to_hand(card)
    
    def check_game_over(self):
        if self.game_result or self.timers["game_over"].active:
            return
        opp_board_empty = all("card" not in self.cards_slot["opponent"][s] for s in self.cards_slot["opponent"])
        if opp_board_empty and not self.bot.hand and not self.bot.deck:
            player_board_empty = all("card" not in self.cards_slot["player"][s] for s in self.cards_slot["player"])
            if player_board_empty and not self.hand_cards and not self.player_deck:
                self.game_result = "draw"
            else:
                self.game_result = "win"
            self.timers["game_over"].activate()
            return
        player_board_empty = all("card" not in self.cards_slot["player"][s] for s in self.cards_slot["player"])
        if player_board_empty and not self.hand_cards and not self.player_deck:
            self.game_result = "loss"
            self.timers["game_over"].activate()

    def events(self):
        if self.game_result:
            for event in py.event.get():
                if event.type == py.QUIT:
                    py.quit()
                    exit()
            return
        for event in py.event.get():
            if event.type == py.QUIT:
                py.quit()
                exit()
            for button in self.buttons.copy().values():
                button.update(get_mouse_pos(), event)
            self.select_card(event)
            self.deselect_card(event)
                
                    
        if self.selected_card and self.steps[self.current_step] in ["player main_phase", "player battle_phase"]:
            self.selected_card.rect.center = get_mouse_pos()
            self.selected_card.target_pos = self.selected_card.rect.center
    
    def move(self, object, target_pos, dt, speed=1):
        rect = object.rect
        vel = max(0.1, speed * dt)
        if target_pos[0] < rect.centerx:
            rect.centerx -= (rect.centerx - target_pos[0]) * vel + 0.9
        else:
            rect.centerx -= (rect.centerx - target_pos[0]) * vel - 0.9
        if target_pos[1] < rect.centery:
            rect.centery -= (rect.centery - target_pos[1]) * vel + 0.9
        else:
            rect.centery -= (rect.centery - target_pos[1]) * vel - 0.9
            
        if abs(rect.centerx - target_pos[0]) < 1 and abs(rect.centery - target_pos[1]) < 1:
            object.rect.center = list(target_pos)
    
    def select_card(self, event):
        if self.steps[self.current_step] == "player main_phase" and not self.has_summoned:
            for card in self.hand_cards:
                if card.rect.collidepoint(get_mouse_pos()) and event.type == py.MOUSEBUTTONDOWN and event.button == 1:
                    self.selected_card = card
                    self.selected_card.is_selected = True  
                    self.selected_card.target_pos = self.selected_card.rect.center
                    break # only one card can be selected at a time
            # deselect all other cards
            for card in self.hand_cards:
                if card != self.selected_card:
                    card.is_selected = False
        elif self.steps[self.current_step] == "player battle_phase":
            for slot in self.cards_slot["player"]:
                if "card" in self.cards_slot["player"][slot]:
                    card = self.cards_slot["player"][slot]["card"]
                    if card.rect.collidepoint(get_mouse_pos()) and event.type == py.MOUSEBUTTONDOWN and event.button == 1 and not card.has_attacked:
                        self.selected_card = card 
                        self.selected_card.is_selected = True
                        self.selected_card.target_pos = self.selected_card.rect.center
            # deselect all other cards
            for slot in self.cards_slot["player"]:
                if "card" in self.cards_slot["player"][slot] and self.cards_slot["player"][slot]["card"] != self.selected_card:
                    self.cards_slot["player"][slot]["card"].is_selected = False
     
    def deselect_card(self, event):
        if self.steps[self.current_step] == "player main_phase" and not self.has_summoned:
            if event.type == py.MOUSEBUTTONUP and event.button == 1 and self.selected_card:
                for slot in self.cards_slot["player"]:
                    if not "card" in self.cards_slot["player"][slot]:
                        rect = self.selected_card.rect
                        if rect.collidepoint(self.cards_slot["player"][slot]["pos"]):
                            self.add_card_to_slot("player", slot, self.selected_card.data_index, starting_pos=rect.center)
                            self.hand_cards.remove(self.selected_card)
                            self.has_summoned = True
                        else:
                            for i, card in enumerate(self.hand_cards):
                                half_length = len(self.hand_cards) // 2
                                card.target_pos = HAND_CENTER_POS + py.Vector2(((i - half_length) * CARD_SIZE[0], 0))
                self.selected_card = None
        elif self.steps[self.current_step] == "player battle_phase":
            if event.type == py.MOUSEBUTTONUP and event.button == 1 and self.selected_card:
                for slot in self.cards_slot["opponent"]:
                    if "card" in self.cards_slot["opponent"][slot]:
                        rect = self.selected_card.rect
                        if rect.collidepoint(self.cards_slot["opponent"][slot]["pos"]):
                            self.attack(self.selected_card, self.cards_slot["opponent"][slot]["card"])
                            break
                self.selected_card.target_pos = self.selected_card.slot_pos
                self.selected_card.is_selected = False
                self.selected_card = None
    
    def calculate_damage(self, attacker, defender):
        type_a = CARD_DATA[attacker.data_index]["card_type_a"]
        type_b = CARD_DATA[attacker.data_index]["card_type_b"]
        type_a_def = CARD_DATA[defender.data_index]["card_type_a"]
        type_b_def = CARD_DATA[defender.data_index]["card_type_b"]
        if type_b != -1 and type_b_def != -1:
            effective_coef = TYPE_CHART[type_a][type_a_def] * TYPE_CHART[type_a][type_b_def] * TYPE_CHART[type_b][type_a_def] * TYPE_CHART[type_b][type_b_def]
        elif type_b != -1:
            effective_coef = TYPE_CHART[type_a][type_a_def] * TYPE_CHART[type_b][type_a_def]
        elif type_b_def != -1:
            effective_coef = TYPE_CHART[type_a][type_a_def] * TYPE_CHART[type_a][type_b_def]
        else:
            effective_coef = TYPE_CHART[type_a][type_a_def]
        defender_def = CARD_DATA[defender.data_index]["card_base_def"]
        attacker_att = CARD_DATA[attacker.data_index]["card_base_atk"]
        critical = 2 if randint(1, 100) < 10 else 1
        damage = round((attacker_att/defender_def * 20 *critical)* effective_coef)
        return damage
       
    def attack(self, attacker, defender, usr="player", damage = None):
        if defender.hp <= 0:
            return
        if not damage:
            damage = self.calculate_damage(attacker, defender)
        self.timers["damage_animation"].activate()
        self.animations["damage_animation"] = Animation([self.get_damage_surf(damage)], defender.rect.center, target_pos=[(defender.rect.centerx, defender.rect.centery-80)], loop=False, pos_coef = 2, speed = 0.2, alpha_decrease = 200)
        
        defender.take_damage(damage)
        if defender.hp > 0:
            self.timers["card_damaged_animation"].activate()
            if usr == "player": # attacker is player
                self.animations["card_damaged_animation"] = Animation([defender.surf.copy()], defender.slot_pos, target_pos=[(defender.slot_pos[0], defender.slot_pos[1]-50)], loop=False, alpha_decrease=500)
            else: # attacker is opponent
                self.animations["card_damaged_animation"] = Animation([defender.surf.copy()], defender.slot_pos, target_pos=[(defender.slot_pos[0], defender.slot_pos[1]+50)], loop=False, alpha_decrease=500)
        for _ in range(2):
            self.particles.append(CustomParticle(defender.rect.center, self.graphics["star_particle"], (-random(), -random()), 1, True))
        for _ in range(2):
            self.particles.append(CustomParticle(defender.rect.center, self.graphics["star_particle"], (random(), -random()), 1, True))
        attacker.has_attacked = True
            
    def get_new_step_surf(self, step):
        background = self.graphics["step_background"].copy()
        if step in ["player draw_phase", "opponent draw_phase"]:
            text = self.header_font.render("Draw Phase", True, WHITE)
        elif step in ["player main_phase", "opponent main_phase"]:
            text = self.header_font.render("Main Phase", True, WHITE)
        elif step in ["player battle_phase", "opponent battle_phase"]:
            text = self.header_font.render("Battle Phase", True, WHITE)
        elif step in ["player end_phase", "opponent end_phase"]:
            text = self.header_font.render("End Phase", True, WHITE)
        
        background.blit(text, (background.get_width()//2-text.get_width()//2, background.get_height()//2-text.get_height()//2))
        return background
    
    def get_damage_surf(self, damage):
        background = self.graphics["damage_background"].copy()
        text =  self.damage_font.render(f"{damage}", True, WHITE)
        background.blit(text, (background.get_width()//2-text.get_width()//2, background.get_height()//2-text.get_height()//2))
        return background
    
    def handle_board(self, dt):
        self.display.blit(self.background_layer_0, (0,0))
        self.display.blit(self.background_layer_1, (0,0))
        # Cards in slots
        for usr in self.cards_slot:
            for slot in self.cards_slot[usr]:
                if not "card" in self.cards_slot[usr][slot]:
                    rect = self.graphics['card_slot'].get_rect()
                    rect.center = self.cards_slot[usr][slot]["pos"]
                    if self.steps[self.current_step] == "player main_phase" and self.selected_card and usr == 'player':
                        self.display.blit(self.graphics['card_slot_empty'], rect)
                    else:
                        self.display.blit(self.graphics['card_slot'], rect)
        for usr in self.cards_slot:
            for slot in self.cards_slot[usr].copy():
                if "card" in self.cards_slot[usr][slot]:
                    card = self.cards_slot[usr][slot]["card"]
                    if card.rect.center != card.target_pos:
                        self.move(card, card.target_pos, dt)
                    if card != self.selected_card:
                        card.render(self.display)
                        card.update(dt)
                        if self.steps[self.current_step] == "player battle_phase" and usr == "player" and not card.has_attacked:
                            rect = self.graphics['attack_icon'].get_rect(center = (card.rect.centerx, card.rect.top + 5))
                            self.display.blit(self.graphics['attack_icon'], rect)
                    if card.hp == 0 and usr == 'player':
                        new_card = self.create_card(card.data_index, card.rect.center, target_pos=GRAVEYARD_POS)
                        self.gy_cards.append(new_card)
                        del self.cards_slot[usr][slot]['card']
                    elif card.hp == 0 and usr == "opponent":
                        new_card = self.create_card(card.data_index, card.rect.center, target_pos=OPP_GRAVEYARD_POS)
                        self.bot.gy.append(new_card)
                        del self.cards_slot[usr][slot]['card']
                        

        # Cards in hand
        for card in self.hand_cards:
            if not self.selected_card:
                if card.rect.collidepoint(get_mouse_pos()):
                    self.cursor = "cursor3"
                    card.target_pos = (card.target_pos[0], HAND_CENTER_POS[1]-28)
                else:
                    card.target_pos = (card.target_pos[0], HAND_CENTER_POS[1])
                if card.rect.center != card.target_pos:
                    self.move(card, card.target_pos, dt)
            card.render(self.display)
            card.update(dt)
        for card in self.bot.hand:
            if card.rect.center != card.target_pos:
                self.move(card, card.target_pos, dt)
            self.display.blit(self.graphics['card_back'], card.rect)
            
        # Cards in Graveyard
        for card in self.gy_cards:
            if card.rect.center != card.target_pos:
                self.move(card, card.target_pos, dt)
            card.render(self.display)
        for card in self.bot.gy:
            if card.rect.center != card.target_pos:
                self.move(card, card.target_pos, dt)
            card.render(self.display)
        
        for button in self.buttons.values():
            button.render(self.display) 
        self.buttons["draw"].info = f"{len(self.player_deck)}/{len(self.real_plauer_deck)}"
        
    

        # self.display.blit(self.overlay, (0,0))
    
    def add_step(self):
        if not self.timers["step_changing_header"].active:
            self.current_step += 1
            if self.current_step == len(self.steps):
                self.current_step = 0
            self.timers["step_changing_header"].activate()
            self.animations["step_changing_header"] = Animation([self.get_new_step_surf(self.steps[self.current_step])], 
                                                                (WIDTH+100, HEIGHT//2), target_pos=[(WIDTH//2, HEIGHT//2), (-1000, HEIGHT//2)], 
                                                                loop=False)
            if self.steps[self.current_step] == "player draw_phase":
                self.buttons["next_step"].surf = self.buttons["next_step"].init_surf = self.graphics["valid_button"][0]
                self.buttons["next_step"].on_hov_surf = self.graphics["valid_button"][1]
                self.buttons["next_step"].func = lambda: self.add_step()
                self.can_draw = True        
            elif self.steps[self.current_step] == "player main_phase":
                self.can_draw = False
                self.has_summoned = False
            elif self.steps[self.current_step] == "player battle_phase":
                for slot in self.cards_slot["player"]:
                    if "card" in self.cards_slot["player"][slot]:
                        self.cards_slot["player"][slot]["card"].has_attacked = False
            elif self.steps[self.current_step] == "player end_phase":
                self.selected_card = None
                for slot in self.cards_slot["player"]:
                    if "card" in self.cards_slot["player"][slot]:
                        self.cards_slot["player"][slot]["card"].is_selected = False
                        
            elif self.steps[self.current_step] == "opponent draw_phase":
                # Updating button
                self.buttons["next_step"].surf = self.buttons["next_step"].init_surf = self.graphics["waiting_button"][0]
                self.buttons["next_step"].on_hov_surf = self.graphics["waiting_button"][1]
                self.buttons["next_step"].func = None
                # Bot draws
                draw = self.bot.play(self.current_step, self.cards_slot["player"], self.cards_slot["opponent"])
                if draw == "draw":
                    self.draw_card(usr="opponent")
                self.timers['opp_delay_between_moves'].activate()          
            elif self.steps[self.current_step] == "opponent main_phase":
                # Bot plays
                summon, card, slot = self.bot.play(self.current_step, self.cards_slot["player"], self.cards_slot["opponent"])
                if summon == "summon" and card and slot:
                    self.add_card_to_slot("opponent", slot, card.data_index, starting_pos=(WIDTH//2, -100))
                    self.bot.hand.remove(card)
                self.timers['opp_delay_between_moves'].activate()        
            elif self.steps[self.current_step] == "opponent battle_phase":
                # reset has_attacked
                for slot in self.cards_slot["opponent"]: # reset has_attacked
                    if "card" in self.cards_slot["opponent"][slot]:
                        self.cards_slot["opponent"][slot]["card"].has_attacked = False
                # Bot attacks
                attacks= self.bot.play(self.current_step, self.cards_slot["player"], self.cards_slot["opponent"]) # attacks = [(attacker slot, defender slot)]
                for i, attack in enumerate(attacks):
                    attacker, defenser = self.cards_slot["opponent"][attack[0]]["card"], self.cards_slot["player"][attack[1]]["card"]
                    dmg = attack[2]
                    self.timers[f"attack_delay_{i}"].func= self.attack
                    self.timers[f"attack_delay_{i}"].args = [attacker, defenser, "opponent", dmg]
                    self.timers[f"attack_delay_{i}"].activate()
                self.timers['opp_delay_between_moves'].activate()
            elif self.steps[self.current_step] == "opponent end_phase":
                self.timers['opp_delay_between_moves'].activate()
        
    
    def update(self, dt):
        self.cursor = "cursor1"
        self.display.fill(BG_COLOR)
        self.events()

        self.check_game_over()
        self.handle_board(dt)
        for button in self.buttons.values():
            if button.hover:
                self.cursor = "cursor2"
        
        
        for name, timer in self.timers.items():
            timer.update(dt)
            if name == "card_damaged_animation" and timer.active:
                self.animations[name].render(self.display)
            if name in self.animations:
                self.animations[name].update(dt)
                if not timer.active:
                    del self.animations[name]
                    
        for particle in self.particles.copy():
            if not particle.update(dt):
                self.particles.remove(particle)
            particle.render(self.display)
        
        if self.selected_card:
            self.cursor = "cursor3"
            self.selected_card.render(self.display)
            
        if self.show_chart:
            self.custom_animations["pop_animation"].render(self.display)
            self.custom_animations["pop_animation"].update(dt)
        else:
            self.custom_animations["pop_animation"].reset()
            
        if self.transition:
            self.transition.fade_out(self.display)
            if not self.transition.active:
                self.transition = None
        
        

        