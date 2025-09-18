import curses
import json
import os
from datetime import datetime
from typing import Dict, Any

# Oyun modüllerini import et
from games.arcade_games import SnakeGame, TetrisGame, PongGame, PacManGame
from games.puzzle_games import Game2048, SudokuGame, WordGameManager, SlidingPuzzle
from games.card_games import BlackjackGame, PokerGame, SolitaireGame
from games.strategy_games import TicTacToeGame, Connect4Game, ChessGame
from games.action_games import SpaceInvadersGame, SimpleShooterGame
from games.rpg_game import TextRPGGame
from data_manager import DataManager
from ui_utils import safe_addstr, safe_center_text, check_terminal_size, show_terminal_size_error

class GamePlatform:
    """Ana oyun platformu sınıfı"""
    
    def __init__(self, stdscr):
        self.stdscr = stdscr
        self.data_manager = DataManager()
        self.current_menu = "main"
        self.menu_index = 0
        self.setup_colors()
        self.setup_games()
        
    def setup_colors(self):
        """Terminal renklerini ayarla"""
        if curses.has_colors():
            curses.start_color()
            curses.init_pair(1, curses.COLOR_WHITE, curses.COLOR_BLUE)      # Başlık
            curses.init_pair(2, curses.COLOR_YELLOW, curses.COLOR_BLACK)    # Seçili menü
            curses.init_pair(3, curses.COLOR_WHITE, curses.COLOR_BLACK)     # Normal metin
            curses.init_pair(4, curses.COLOR_GREEN, curses.COLOR_BLACK)     # Başarı
            curses.init_pair(5, curses.COLOR_RED, curses.COLOR_BLACK)       # Hata
            curses.init_pair(6, curses.COLOR_CYAN, curses.COLOR_BLACK)      # Bilgi
            curses.init_pair(7, curses.COLOR_MAGENTA, curses.COLOR_BLACK)   # Özel
            
    def setup_games(self):
        """Oyunları kategorilere göre ayarla"""
        self.game_categories = {
            "🎮 ARCADE OYUNLARI": {
                "🐍 Snake Oyunu": SnakeGame,
                "🧱 Tetris": TetrisGame,
                "🏓 Pong": PongGame,
                "👻 Pac-Man Tarzı": PacManGame
            },
            "🧩 BULMACA OYUNLARI": {
                "🔢 2048": Game2048,
                "🔤 Sudoku": SudokuGame,
                "📝 Kelime Oyunları": WordGameManager,
                "🔀 Sliding Puzzle": SlidingPuzzle
            },
            "♠️ KART OYUNLARI": {
                "🃏 Blackjack": BlackjackGame,
                "🎲 Poker": PokerGame,
                "♦️ Solitaire": SolitaireGame
            },
            "♟️ STRATEJİ OYUNLARI": {
                "❌ Tic-Tac-Toe": TicTacToeGame,
                "🔴 Connect 4": Connect4Game,
                "♛ Satranç": ChessGame
            },
            "🚀 AKSİYON OYUNLARI": {
                "👾 Space Invaders": SpaceInvadersGame,
                "🔫 Basit Shooter": SimpleShooterGame
            },
            "⚔️ ROL YAPMA OYUNU": {
                "🗡️ Text RPG": TextRPGGame
            }
        }
        
        # Ana menü seçenekleri
        self.main_menu_items = list(self.game_categories.keys()) + [
            "🏆 YÜKSEK SKORLAR",
            "⚙️ AYARLAR",
            "❌ ÇIKIŞ"
        ]
        
    def run(self):
        """Ana oyun döngüsü"""
        curses.curs_set(0)  # İmleci gizle
        self.stdscr.keypad(True)  # Özel tuşları etkinleştir
        
        # Terminal boyutunu kontrol et
        size_ok, size_error = check_terminal_size(self.stdscr)
        if not size_ok:
            show_terminal_size_error(self.stdscr, size_error)
            return
        
        while True:
            try:
                self.stdscr.clear()
                
                # Her döngüde terminal boyutunu kontrol et
                size_ok, size_error = check_terminal_size(self.stdscr)
                if not size_ok:
                    show_terminal_size_error(self.stdscr, size_error)
                    continue
                
                if self.current_menu == "main":
                    if self.show_main_menu():
                        break  # Çıkış seçildi
                elif self.current_menu.startswith("category_"):
                    category = self.current_menu[9:]  # "category_" prefixini kaldır
                    if self.show_category_menu(category):
                        self.current_menu = "main"
                        self.menu_index = 0
                elif self.current_menu == "high_scores":
                    if self.show_high_scores():
                        self.current_menu = "main"
                        self.menu_index = 0
                elif self.current_menu == "settings":
                    if self.show_settings():
                        self.current_menu = "main"
                        self.menu_index = 0
                        
                self.stdscr.refresh()
                
            except KeyboardInterrupt:
                break
            except Exception as e:
                self.show_error(f"Beklenmeyen hata: {str(e)}")
                
    def show_main_menu(self) -> bool:
        """Ana menüyü göster"""
        height, width = self.stdscr.getmaxyx()
        
        # Başlık
        title = "🎮 KAPSAMLI TERMİNAL OYUN PLATFORMU 🎮"
        subtitle = "Türkçe Gelişmiş Terminal Oyun Koleksiyonu"
        
        safe_center_text(self.stdscr, 2, title, curses.color_pair(1) | curses.A_BOLD)
        safe_center_text(self.stdscr, 3, subtitle, curses.color_pair(6))
        
        # Menü öğelerini göster
        start_y = 6
        for i, item in enumerate(self.main_menu_items):
            y_pos = start_y + i
            
            if i == self.menu_index:
                safe_center_text(self.stdscr, y_pos, f"▶ {item} ◀", curses.color_pair(2) | curses.A_BOLD)
            else:
                safe_center_text(self.stdscr, y_pos, item, curses.color_pair(3))
                
        # Kontrol bilgileri
        controls = [
            "↑/↓: Menüde gezin",
            "Enter: Seç",
            "ESC: Geri dön",
            "q: Çıkış"
        ]
        
        control_start_y = max(1, height - len(controls) - 2)
        for i, control in enumerate(controls):
            if control_start_y + i < height - 1:
                safe_addstr(self.stdscr, control_start_y + i, 2, control, curses.color_pair(6))
            
        # Kullanıcı girişini işle
        key = self.stdscr.getch()
        
        if key == curses.KEY_UP:
            self.menu_index = (self.menu_index - 1) % len(self.main_menu_items)
        elif key == curses.KEY_DOWN:
            self.menu_index = (self.menu_index + 1) % len(self.main_menu_items)
        elif key in [10, 13]:  # Enter
            return self.handle_main_menu_selection()
        elif key == 27:  # ESC
            return True  # Çıkış
        elif key == ord('q'):
            return True  # Çıkış
            
        return False
        
    def handle_main_menu_selection(self) -> bool:
        """Ana menü seçimini işle"""
        selected_item = self.main_menu_items[self.menu_index]
        
        if selected_item == "❌ ÇIKIŞ":
            return True
        elif selected_item == "🏆 YÜKSEK SKORLAR":
            self.current_menu = "high_scores"
        elif selected_item == "⚙️ AYARLAR":
            self.current_menu = "settings"
        elif selected_item in self.game_categories:
            self.current_menu = f"category_{selected_item}"
            self.menu_index = 0
            
        return False
        
    def show_category_menu(self, category: str) -> bool:
        """Kategori menüsünü göster"""
        if category not in self.game_categories:
            return True
            
        games = self.game_categories[category]
        game_list = list(games.keys())
        
        height, width = self.stdscr.getmaxyx()
        
        # Başlık
        self.stdscr.attron(curses.color_pair(1) | curses.A_BOLD)
        self.stdscr.addstr(2, (width - len(category)) // 2, category)
        self.stdscr.attroff(curses.color_pair(1) | curses.A_BOLD)
        
        # Oyunları göster
        start_y = 5
        for i, game_name in enumerate(game_list):
            y_pos = start_y + i
            x_pos = (width - len(game_name)) // 2
            
            if i == self.menu_index:
                self.stdscr.attron(curses.color_pair(2) | curses.A_BOLD)
                self.stdscr.addstr(y_pos, x_pos - 2, f"▶ {game_name} ◀")
                self.stdscr.attroff(curses.color_pair(2) | curses.A_BOLD)
            else:
                self.stdscr.attron(curses.color_pair(3))
                self.stdscr.addstr(y_pos, x_pos, game_name)
                self.stdscr.attroff(curses.color_pair(3))
                
        # Geri dön seçeneği
        back_option = "🔙 ANA MENÜYE DÖN"
        y_pos = start_y + len(game_list) + 1
        x_pos = (width - len(back_option)) // 2
        
        if self.menu_index == len(game_list):
            self.stdscr.attron(curses.color_pair(2) | curses.A_BOLD)
            self.stdscr.addstr(y_pos, x_pos - 2, f"▶ {back_option} ◀")
            self.stdscr.attroff(curses.color_pair(2) | curses.A_BOLD)
        else:
            self.stdscr.attron(curses.color_pair(3))
            self.stdscr.addstr(y_pos, x_pos, back_option)
            self.stdscr.attroff(curses.color_pair(3))
            
        # Kullanıcı girişini işle
        key = self.stdscr.getch()
        
        if key == curses.KEY_UP:
            self.menu_index = (self.menu_index - 1) % (len(game_list) + 1)
        elif key == curses.KEY_DOWN:
            self.menu_index = (self.menu_index + 1) % (len(game_list) + 1)
        elif key in [10, 13]:  # Enter
            if self.menu_index == len(game_list):  # Geri dön
                return True
            else:
                # Oyunu başlat
                game_name = game_list[self.menu_index]
                game_class = games[game_name]
                self.start_game(game_class, game_name)
        elif key == 27:  # ESC
            return True
            
        return False
        
    def start_game(self, game_class, game_name: str):
        """Oyunu başlat"""
        try:
            game_instance = game_class(self.stdscr)
            score = game_instance.run()
            
            # Skoru kaydet
            if score is not None and score > 0:
                self.data_manager.add_score(game_name, score)
                self.show_message(f"Oyun bitti! Skorunuz: {score}", "success")
            else:
                self.show_message("Oyun bitti!", "info")
                
        except Exception as e:
            self.show_error(f"Oyun başlatılırken hata: {str(e)}")
            
    def show_high_scores(self) -> bool:
        """Yüksek skorları göster"""
        height, width = self.stdscr.getmaxyx()
        
        # Başlık
        title = "🏆 YÜKSEK SKORLAR 🏆"
        self.stdscr.attron(curses.color_pair(1) | curses.A_BOLD)
        self.stdscr.addstr(2, (width - len(title)) // 2, title)
        self.stdscr.attroff(curses.color_pair(1) | curses.A_BOLD)
        
        # Skorları göster
        scores = self.data_manager.get_high_scores()
        start_y = 5
        
        if not scores:
            message = "Henüz kayıtlı skor yok. Oyun oynayarak skor kazanın!"
            self.stdscr.attron(curses.color_pair(6))
            self.stdscr.addstr(start_y + 2, (width - len(message)) // 2, message)
            self.stdscr.attroff(curses.color_pair(6))
        else:
            for i, (game, score_list) in enumerate(scores.items()):
                game_line = f"📈 {game}:"
                self.stdscr.attron(curses.color_pair(4) | curses.A_BOLD)
                self.stdscr.addstr(start_y + i * 3, 5, game_line)
                self.stdscr.attroff(curses.color_pair(4) | curses.A_BOLD)
                
                for j, score_data in enumerate(score_list[:3]):  # Top 3
                    score_line = f"  {j+1}. {score_data['score']} - {score_data['date']}"
                    self.stdscr.attron(curses.color_pair(3))
                    self.stdscr.addstr(start_y + i * 3 + j + 1, 8, score_line)
                    self.stdscr.attroff(curses.color_pair(3))
                    
        # Geri dön talimatı
        instruction = "ESC veya ENTER ile geri dön"
        self.stdscr.attron(curses.color_pair(6))
        self.stdscr.addstr(height - 3, (width - len(instruction)) // 2, instruction)
        self.stdscr.attroff(curses.color_pair(6))
        
        key = self.stdscr.getch()
        return key in [27, 10, 13]  # ESC, Enter
        
    def show_settings(self) -> bool:
        """Ayarları göster"""
        height, width = self.stdscr.getmaxyx()
        
        # Başlık
        title = "⚙️ AYARLAR ⚙️"
        self.stdscr.attron(curses.color_pair(1) | curses.A_BOLD)
        self.stdscr.addstr(2, (width - len(title)) // 2, title)
        self.stdscr.attroff(curses.color_pair(1) | curses.A_BOLD)
        
        settings_info = [
            "🎮 Platform Bilgileri:",
            f"  • Toplam oyun sayısı: {sum(len(games) for games in self.game_categories.values())}",
            f"  • Oyun kategorisi: {len(self.game_categories)}",
            f"  • Terminal boyutu: {width}x{height}",
            "",
            "🎯 Özellikler:",
            "  • Renkli terminal arayüzü",
            "  • Skor kaydetme sistemi", 
            "  • Gelişmiş oyun kontrolleri",
            "  • Türkçe dil desteği",
            "",
            "🔧 Kontroller:",
            "  • ↑/↓: Menüde gezinme",
            "  • Enter: Seçim yapma",
            "  • ESC: Geri dönme",
            "  • q: Hızlı çıkış"
        ]
        
        start_y = 5
        for i, info in enumerate(settings_info):
            if info.startswith("🎮") or info.startswith("🎯") or info.startswith("🔧"):
                self.stdscr.attron(curses.color_pair(4) | curses.A_BOLD)
            else:
                self.stdscr.attron(curses.color_pair(3))
            self.stdscr.addstr(start_y + i, 3, info)
            self.stdscr.attroff(curses.color_pair(4) | curses.A_BOLD)
            self.stdscr.attroff(curses.color_pair(3))
        
        # Geri dön talimatı
        instruction = "ESC veya ENTER ile geri dön"
        self.stdscr.attron(curses.color_pair(6))
        self.stdscr.addstr(height - 3, (width - len(instruction)) // 2, instruction)
        self.stdscr.attroff(curses.color_pair(6))
        
        key = self.stdscr.getch()
        return key in [27, 10, 13]  # ESC, Enter
        
    def show_message(self, message: str, msg_type: str = "info"):
        """Mesaj göster"""
        height, width = self.stdscr.getmaxyx()
        
        color_map = {
            "success": 4,
            "error": 5,
            "info": 6,
            "warning": 2
        }
        
        color = color_map.get(msg_type, 3)
        
        # Mesajı ortala
        y_pos = height // 2
        
        self.stdscr.clear()
        safe_center_text(self.stdscr, y_pos, message, curses.color_pair(color) | curses.A_BOLD)
        
        instruction = "Devam etmek için herhangi bir tuşa basın..."
        safe_center_text(self.stdscr, y_pos + 2, instruction, curses.color_pair(3))
        
        self.stdscr.refresh()
        self.stdscr.getch()
        
    def show_error(self, error_message: str):
        """Hata mesajı göster"""
        self.show_message(f"❌ HATA: {error_message}", "error")