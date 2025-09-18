import curses
import random
from typing import Optional, List, Tuple
from games.arcade_games import BaseGame

class Card:
    """Kart sınıfı"""
    
    def __init__(self, suit: str, rank: str, value: int):
        self.suit = suit  # ♠, ♥, ♦, ♣
        self.rank = rank  # A, 2-10, J, Q, K
        self.value = value
        
    def __str__(self):
        return f"{self.rank}{self.suit}"
        
    def __repr__(self):
        return self.__str__()

class Deck:
    """Kart destesi sınıfı"""
    
    def __init__(self):
        self.cards = []
        self.create_deck()
        self.shuffle()
        
    def create_deck(self):
        """52 kartlık deste oluştur"""
        suits = ["♠", "♥", "♦", "♣"]
        ranks = ["A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K"]
        values = [11, 2, 3, 4, 5, 6, 7, 8, 9, 10, 10, 10, 10]  # As için 11, yüz kartları 10
        
        for suit in suits:
            for i, rank in enumerate(ranks):
                card = Card(suit, rank, values[i])
                self.cards.append(card)
                
    def shuffle(self):
        """Desteyi karıştır"""
        random.shuffle(self.cards)
        
    def draw_card(self) -> Optional[Card]:
        """Bir kart çek"""
        if self.cards:
            return self.cards.pop()
        return None

class BlackjackGame(BaseGame):
    """🃏 Blackjack Oyunu"""
    
    def __init__(self, stdscr):
        super().__init__(stdscr)
        self.deck = Deck()
        self.player_hand = []
        self.dealer_hand = []
        self.player_money = 1000
        self.bet = 0
        self.game_over = False
        
    def calculate_hand_value(self, hand: List[Card]) -> int:
        """El değerini hesapla"""
        total = sum(card.value for card in hand)
        aces = sum(1 for card in hand if card.rank == "A")
        
        # As'ları 1 olarak say eğer toplam 21'i aşıyorsa
        while total > 21 and aces > 0:
            total -= 10
            aces -= 1
            
        return total
        
    def run(self) -> Optional[int]:
        """Blackjack oyununu çalıştır"""
        while self.running and self.player_money > 0:
            # Yeni el başlat
            self.start_new_hand()
            
            while not self.game_over:
                self.stdscr.clear()
                self.draw_game()
                
                key = self.stdscr.getch()
                
                if key == 27:  # ESC
                    self.running = False
                    break
                elif key == ord('h'):  # Hit
                    self.player_hit()
                elif key == ord('s'):  # Stand
                    self.player_stand()
                elif key == ord('n') and self.game_over:  # New game
                    break
                    
            if not self.running:
                break
                
        self.show_game_over(self.player_money)
        return self.player_money
        
    def start_new_hand(self):
        """Yeni el başlat"""
        if len(self.deck.cards) < 10:  # Yeterli kart yoksa yeni deste
            self.deck = Deck()
            
        self.player_hand = []
        self.dealer_hand = []
        self.game_over = False
        self.bet = min(50, self.player_money)  # Minimum bahis
        
        # İlk kartları dağıt
        self.player_hand.append(self.deck.draw_card())
        self.dealer_hand.append(self.deck.draw_card())
        self.player_hand.append(self.deck.draw_card())
        self.dealer_hand.append(self.deck.draw_card())
        
    def player_hit(self):
        """Oyuncu kart çeker"""
        if not self.game_over:
            self.player_hand.append(self.deck.draw_card())
            if self.calculate_hand_value(self.player_hand) > 21:
                self.game_over = True
                self.player_money -= self.bet
                
    def player_stand(self):
        """Oyuncu durur"""
        if not self.game_over:
            # Krupiye oynar
            while self.calculate_hand_value(self.dealer_hand) < 17:
                self.dealer_hand.append(self.deck.draw_card())
                
            self.game_over = True
            self.determine_winner()
            
    def determine_winner(self):
        """Kazananı belirle"""
        player_value = self.calculate_hand_value(self.player_hand)
        dealer_value = self.calculate_hand_value(self.dealer_hand)
        
        if player_value > 21:
            self.player_money -= self.bet
        elif dealer_value > 21 or player_value > dealer_value:
            self.player_money += self.bet
        elif player_value < dealer_value:
            self.player_money -= self.bet
        # Beraberlik durumunda para değişmez
        
    def draw_game(self):
        """Oyun ekranını çiz"""
        height, width = self.stdscr.getmaxyx()
        
        # Başlık
        title = f"🃏 BLACKJACK - Para: ${self.player_money} - Bahis: ${self.bet}"
        self.stdscr.attron(curses.color_pair(1) | curses.A_BOLD)
        self.stdscr.addstr(2, 2, title)
        self.stdscr.attroff(curses.color_pair(1) | curses.A_BOLD)
        
        # Krupiye kartları
        dealer_label = "Krupiye:"
        self.stdscr.attron(curses.color_pair(5) | curses.A_BOLD)
        self.stdscr.addstr(4, 2, dealer_label)
        self.stdscr.attroff(curses.color_pair(5) | curses.A_BOLD)
        
        dealer_cards_str = ""
        for i, card in enumerate(self.dealer_hand):
            if i == 1 and not self.game_over:  # İkinci kartı gizle
                dealer_cards_str += " [?]"
            else:
                dealer_cards_str += f" {card}"
                
        self.stdscr.attron(curses.color_pair(3))
        self.stdscr.addstr(5, 2, dealer_cards_str)
        
        if self.game_over:
            dealer_value = self.calculate_hand_value(self.dealer_hand)
            self.stdscr.addstr(6, 2, f"Toplam: {dealer_value}")
        self.stdscr.attroff(curses.color_pair(3))
        
        # Oyuncu kartları
        player_label = "Siz:"
        self.stdscr.attron(curses.color_pair(4) | curses.A_BOLD)
        self.stdscr.addstr(8, 2, player_label)
        self.stdscr.attroff(curses.color_pair(4) | curses.A_BOLD)
        
        player_cards_str = ""
        for card in self.player_hand:
            player_cards_str += f" {card}"
            
        self.stdscr.attron(curses.color_pair(3))
        self.stdscr.addstr(9, 2, player_cards_str)
        
        player_value = self.calculate_hand_value(self.player_hand)
        self.stdscr.addstr(10, 2, f"Toplam: {player_value}")
        self.stdscr.attroff(curses.color_pair(3))
        
        # Oyun durumu
        if self.game_over:
            player_value = self.calculate_hand_value(self.player_hand)
            dealer_value = self.calculate_hand_value(self.dealer_hand)
            
            if player_value > 21:
                result = "💀 Kaybettiniz! (Bust)"
                color = curses.color_pair(5)
            elif dealer_value > 21 or player_value > dealer_value:
                result = "🎉 Kazandınız!"
                color = curses.color_pair(4)
            elif player_value < dealer_value:
                result = "💀 Kaybettiniz!"
                color = curses.color_pair(5)
            else:
                result = "🤝 Berabere!"
                color = curses.color_pair(6)
                
            self.stdscr.attron(color | curses.A_BOLD)
            self.stdscr.addstr(12, 2, result)
            self.stdscr.attroff(color | curses.A_BOLD)
        
        # Kontroller
        controls = []
        if not self.game_over:
            controls = ["H: Kart çek (Hit)", "S: Dur (Stand)", "ESC: Çıkış"]
        else:
            if self.player_money > 0:
                controls = ["N: Yeni el", "ESC: Çıkış"]
            else:
                controls = ["ESC: Çıkış (Para bitti!)"]
        
        for i, control in enumerate(controls):
            self.stdscr.attron(curses.color_pair(6))
            self.stdscr.addstr(height - 3 + i, 2, control)
            self.stdscr.attroff(curses.color_pair(6))
        
        self.stdscr.refresh()

class PokerGame(BaseGame):
    """🎲 Poker Oyunu"""
    
    def run(self) -> Optional[int]:
        """Poker oyununu çalıştır"""
        height, width = self.stdscr.getmaxyx()
        
        self.stdscr.clear()
        
        # Geliştirme mesajı
        title = "🎲 POKER OYUNU"
        message = "Bu oyun geliştirilme aşamasında!"
        instruction = "ESC ile geri dön"
        
        y_center = height // 2
        
        self.stdscr.attron(curses.color_pair(1) | curses.A_BOLD)
        self.stdscr.addstr(y_center - 1, (width - len(title)) // 2, title)
        self.stdscr.attroff(curses.color_pair(1) | curses.A_BOLD)
        
        self.stdscr.attron(curses.color_pair(6))
        self.stdscr.addstr(y_center + 1, (width - len(message)) // 2, message)
        self.stdscr.addstr(y_center + 3, (width - len(instruction)) // 2, instruction)
        self.stdscr.attroff(curses.color_pair(6))
        
        self.stdscr.refresh()
        
        while True:
            key = self.stdscr.getch()
            if key == 27:  # ESC
                break
                
        return 300  # Demo skor

class SolitaireGame(BaseGame):
    """♦️ Solitaire Oyunu"""
    
    def run(self) -> Optional[int]:
        """Solitaire oyununu çalıştır"""
        height, width = self.stdscr.getmaxyx()
        
        self.stdscr.clear()
        
        # Geliştirme mesajı
        title = "♦️ SOLITAIRE OYUNU"
        message = "Bu oyun geliştirilme aşamasında!"
        instruction = "ESC ile geri dön"
        
        y_center = height // 2
        
        self.stdscr.attron(curses.color_pair(1) | curses.A_BOLD)
        self.stdscr.addstr(y_center - 1, (width - len(title)) // 2, title)
        self.stdscr.attroff(curses.color_pair(1) | curses.A_BOLD)
        
        self.stdscr.attron(curses.color_pair(6))
        self.stdscr.addstr(y_center + 1, (width - len(message)) // 2, message)
        self.stdscr.addstr(y_center + 3, (width - len(instruction)) // 2, instruction)
        self.stdscr.attroff(curses.color_pair(6))
        
        self.stdscr.refresh()
        
        while True:
            key = self.stdscr.getch()
            if key == 27:  # ESC
                break
                
        return 400  # Demo skor