import pygame as py 
from settings import *
from random import choice, randint
from pokedex_data import CARD_DATA


class Bot:
    def __init__(self, deck) -> None:
        self.deck = deck
        self.hand = []
        self.gy = []
        self.has_summoned = False
    
    def play(self, current_step, player_board, opponent_board):
        
        if current_step == 4: # draw step
            return "draw"
        elif current_step == 5: # main step
            empty_slot = self.find_empty_slot(opponent_board)
            if not self.hand or not empty_slot:
                return "pass", None, None
            for card in self.hand:
                for slot in player_board:
                    if "card" in player_board[slot]:
                        effective_coef = self.get_effective_coef(card, player_board[slot]["card"])
                        if effective_coef > 1:
                            return "summon", card, empty_slot
            return "summon", choice(self.hand), empty_slot
        elif current_step == 6: # battle step
            simulation_player_board = {}
            for slot in player_board:
                if "card" in player_board[slot]:
                    simulation_player_board[slot] = player_board[slot]["card"].hp

            attacks = []
            for slot in opponent_board:
                if "card" in opponent_board[slot]:
                    target = self.find_best_target(player_board, opponent_board[slot]["card"], simulation_player_board)
                    if target:
                        damage = self.calculate_damage(opponent_board[slot]["card"], player_board[target]["card"])
                        attacks.append((slot, target, damage))
                        simulation_player_board[target] -= damage
            return attacks
    
    def calculate_damage(self, attacker, defender):
        effective_coef = self.get_effective_coef(attacker, defender)
        defender_def = CARD_DATA[defender.data_index]["card_base_def"]
        attacker_att = CARD_DATA[attacker.data_index]["card_base_atk"]
        critical = 2 if randint(1, 100) < 10 else 1
        damage = round((attacker_att/defender_def * 20 *critical)* effective_coef)
        return damage
            
    def find_empty_slot(self, board):
        for slot in board:
            if not "card" in board[slot]:
                return slot
        return None

    def get_effective_coef(self, card, target):
        type_a = CARD_DATA[card.data_index]["card_type_a"]
        type_b = CARD_DATA[card.data_index]["card_type_b"]
        type_a_target = CARD_DATA[target.data_index]["card_type_a"]
        type_b_target = CARD_DATA[target.data_index]["card_type_b"]
        if type_b != -1 and type_b_target != -1:
            effective_coef = TYPE_CHART[type_a][type_a_target] * TYPE_CHART[type_a][type_b_target] * TYPE_CHART[type_b][type_a_target] * TYPE_CHART[type_b][type_b_target]
        elif type_b != -1:
            effective_coef = TYPE_CHART[type_a][type_a_target] * TYPE_CHART[type_b][type_a_target]
        elif type_b_target != -1:
            effective_coef = TYPE_CHART[type_a][type_a_target] * TYPE_CHART[type_a][type_b_target]
        else:
            effective_coef = TYPE_CHART[type_a][type_a_target]
        return effective_coef
                        
    
    # Return the slot of the best target
    def find_best_target(self, board, card, simulation_board): # TO UPGRADE
        for slot in board:
            if "card" in board[slot] and simulation_board[slot] > 0:
                target = board[slot]["card"]
                effective_coef = self.get_effective_coef(card, target)
                if effective_coef > 1:
                    return slot
        for slot in board:
            if "card" in board[slot] and simulation_board[slot] > 0:
                target = board[slot]["card"]
                effective_coef = self.get_effective_coef(card, target)
                if effective_coef == 1:
                    return slot
        for slot in board:
            if "card" in board[slot] and simulation_board[slot] > 0:
                return slot
        return None
                