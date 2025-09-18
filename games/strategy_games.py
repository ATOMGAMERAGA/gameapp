import curses
import random
from typing import Optional, List, Tuple
from games.arcade_games import BaseGame

class TicTacToeGame(BaseGame):
    """❌ Tic-Tac-Toe Oyunu"""
    
    def __init__(self, stdscr):
        super().__init__(stdscr)
        self.board = [[' ' for _ in range(3)] for _ in range(3)]
        self.current_player = 'X'  # X oyuncu, O bilgisayar
        self.game_state = "playing"  # playing, win, draw
        
    def run(self) -> Optional[int]:
        """Tic-Tac-Toe oyununu çalıştır"""
        cursor_x, cursor_y = 1, 1
        
        while self.running:
            self.stdscr.clear()
            self.draw_board(cursor_x, cursor_y)
            
            if self.game_state == "playing":
                if self.current_player == 'X':  # Oyuncu sırası
                    key = self.stdscr.getch()
                    
                    if key == 27:  # ESC
                        break
                    elif key == curses.KEY_UP and cursor_y > 0:
                        cursor_y -= 1
                    elif key == curses.KEY_DOWN and cursor_y < 2:
                        cursor_y += 1
                    elif key == curses.KEY_LEFT and cursor_x > 0:
                        cursor_x -= 1
                    elif key == curses.KEY_RIGHT and cursor_x < 2:
                        cursor_x += 1
                    elif key in [10, 13, ord(' ')]:  # Enter veya Space
                        if self.board[cursor_y][cursor_x] == ' ':
                            self.board[cursor_y][cursor_x] = 'X'
                            self.current_player = 'O'
                            self.check_game_state()
                else:  # Bilgisayar sırası
                    self.computer_move()
                    self.current_player = 'X'
                    self.check_game_state()
            else:
                # Oyun bitti
                key = self.stdscr.getch()
                if key in [27, 10, 13]:  # ESC, Enter
                    break
                elif key == ord('r'):  # Restart
                    self.restart_game()
                    cursor_x, cursor_y = 1, 1
                    
        if self.game_state == "win":
            if self.get_winner() == 'X':
                self.score = 100
            else:
                self.score = 0
        else:
            self.score = 50  # Berabere
            
        self.show_game_over(self.score)
        return self.score
        
    def draw_board(self, cursor_x: int, cursor_y: int):
        """Oyun tahtasını çiz"""
        height, width = self.stdscr.getmaxyx()
        
        # Başlık
        title = "❌ TIC-TAC-TOE OYUNU"
        self.stdscr.attron(curses.color_pair(1) | curses.A_BOLD)
        self.stdscr.addstr(2, (width - len(title)) // 2, title)
        self.stdscr.attroff(curses.color_pair(1) | curses.A_BOLD)
        
        # Oyun durumu
        if self.game_state == "playing":
            status = f"Sıra: {'Sizin' if self.current_player == 'X' else 'Bilgisayar'}"
            color = curses.color_pair(4) if self.current_player == 'X' else curses.color_pair(5)
        elif self.game_state == "win":
            winner = self.get_winner()
            if winner == 'X':
                status = "🎉 Kazandınız!"
                color = curses.color_pair(4) | curses.A_BOLD
            else:
                status = "💀 Kaybettiniz!"
                color = curses.color_pair(5) | curses.A_BOLD
        else:
            status = "🤝 Berabere!"
            color = curses.color_pair(6) | curses.A_BOLD
            
        self.stdscr.attron(color)
        self.stdscr.addstr(4, (width - len(status)) // 2, status)
        self.stdscr.attroff(color)
        
        # Oyun tahtası
        board_start_y = 7
        board_start_x = (width - 11) // 2  # Tahta genişliği 11 karakter
        
        for i in range(3):
            for j in range(3):
                y = board_start_y + i * 2
                x = board_start_x + j * 4
                
                # Hücre içeriği
                cell_content = self.board[i][j] if self.board[i][j] != ' ' else ' '
                
                # Cursor pozisyonunu vurgula
                if i == cursor_y and j == cursor_x and self.game_state == "playing":
                    self.stdscr.attron(curses.color_pair(2) | curses.A_BOLD)
                    self.stdscr.addstr(y, x, f"[{cell_content}]")
                    self.stdscr.attroff(curses.color_pair(2) | curses.A_BOLD)
                else:
                    # X ve O için farklı renkler
                    if cell_content == 'X':
                        self.stdscr.attron(curses.color_pair(4) | curses.A_BOLD)
                    elif cell_content == 'O':
                        self.stdscr.attron(curses.color_pair(5) | curses.A_BOLD)
                    else:
                        self.stdscr.attron(curses.color_pair(3))
                        
                    self.stdscr.addstr(y, x, f" {cell_content} ")
                    self.stdscr.attroff(curses.color_pair(4) | curses.A_BOLD)
                    self.stdscr.attroff(curses.color_pair(5) | curses.A_BOLD)
                    self.stdscr.attroff(curses.color_pair(3))
                
                # Dikey çizgiler
                if j < 2:
                    self.stdscr.addstr(y, x + 3, "│")
            
            # Yatay çizgiler
            if i < 2:
                horizontal_line = "───┼───┼───"
                self.stdscr.addstr(board_start_y + i * 2 + 1, board_start_x, horizontal_line)
        
        # Kontroller
        controls = []
        if self.game_state == "playing":
            controls = [
                "↑↓←→: Hareket",
                "Enter/Space: Seç",
                "ESC: Çıkış"
            ]
        else:
            controls = [
                "R: Yeniden başla",
                "Enter: Devam",
                "ESC: Çıkış"
            ]
            
        for i, control in enumerate(controls):
            self.stdscr.attron(curses.color_pair(6))
            self.stdscr.addstr(height - 3 + i, 2, control)
            self.stdscr.attroff(curses.color_pair(6))
        
        self.stdscr.refresh()
        
    def computer_move(self):
        """Bilgisayar hamlesi"""
        # Basit AI: Önce kazanmaya çalış, sonra oyuncuyu engelle, sonra rastgele
        
        # Kazanma kontrolü
        move = self.find_winning_move('O')
        if move:
            self.board[move[0]][move[1]] = 'O'
            return
            
        # Engelleme kontrolü
        move = self.find_winning_move('X')
        if move:
            self.board[move[0]][move[1]] = 'O'
            return
            
        # Rastgele hamle
        empty_cells = [(i, j) for i in range(3) for j in range(3) if self.board[i][j] == ' ']
        if empty_cells:
            i, j = random.choice(empty_cells)
            self.board[i][j] = 'O'
            
    def find_winning_move(self, player: str) -> Optional[Tuple[int, int]]:
        """Kazanan hamleyi bul"""
        for i in range(3):
            for j in range(3):
                if self.board[i][j] == ' ':
                    # Hamleyi test et
                    self.board[i][j] = player
                    if self.check_winner() == player:
                        self.board[i][j] = ' '  # Geri al
                        return (i, j)
                    self.board[i][j] = ' '  # Geri al
        return None
        
    def check_game_state(self):
        """Oyun durumunu kontrol et"""
        winner = self.check_winner()
        if winner:
            self.game_state = "win"
        elif self.is_board_full():
            self.game_state = "draw"
            
    def check_winner(self) -> Optional[str]:
        """Kazananı kontrol et"""
        # Satırları kontrol et
        for row in self.board:
            if row[0] == row[1] == row[2] != ' ':
                return row[0]
        
        # Sütunları kontrol et
        for j in range(3):
            if self.board[0][j] == self.board[1][j] == self.board[2][j] != ' ':
                return self.board[0][j]
        
        # Çaprazları kontrol et
        if self.board[0][0] == self.board[1][1] == self.board[2][2] != ' ':
            return self.board[0][0]
        if self.board[0][2] == self.board[1][1] == self.board[2][0] != ' ':
            return self.board[0][2]
        
        return None
        
    def get_winner(self) -> Optional[str]:
        """Kazananı getir"""
        return self.check_winner()
        
    def is_board_full(self) -> bool:
        """Tahta dolu mu kontrol et"""
        return all(self.board[i][j] != ' ' for i in range(3) for j in range(3))
        
    def restart_game(self):
        """Oyunu yeniden başlat"""
        self.board = [[' ' for _ in range(3)] for _ in range(3)]
        self.current_player = 'X'
        self.game_state = "playing"

class Connect4Game(BaseGame):
    """🔴 Connect 4 Oyunu"""
    
    def run(self) -> Optional[int]:
        """Connect 4 oyununu çalıştır"""
        height, width = self.stdscr.getmaxyx()
        
        self.stdscr.clear()
        
        # Geliştirme mesajı
        title = "🔴 CONNECT 4 OYUNU"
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
                
        return 150  # Demo skor

class ChessGame(BaseGame):
    """♛ Satranç Oyunu"""
    
    def run(self) -> Optional[int]:
        """Satranç oyununu çalıştır"""
        height, width = self.stdscr.getmaxyx()
        
        self.stdscr.clear()
        
        # Geliştirme mesajı
        title = "♛ SATRANÇ OYUNU"
        message = "Bu oyun geliştirilme aşamasında!"
        info = "Satranç oyunu çok karmaşık bir implementasyon gerektirir"
        instruction = "ESC ile geri dön"
        
        y_center = height // 2
        
        self.stdscr.attron(curses.color_pair(1) | curses.A_BOLD)
        self.stdscr.addstr(y_center - 2, (width - len(title)) // 2, title)
        self.stdscr.attroff(curses.color_pair(1) | curses.A_BOLD)
        
        self.stdscr.attron(curses.color_pair(6))
        self.stdscr.addstr(y_center, (width - len(message)) // 2, message)
        self.stdscr.addstr(y_center + 1, (width - len(info)) // 2, info)
        self.stdscr.addstr(y_center + 3, (width - len(instruction)) // 2, instruction)
        self.stdscr.attroff(curses.color_pair(6))
        
        self.stdscr.refresh()
        
        while True:
            key = self.stdscr.getch()
            if key == 27:  # ESC
                break
                
        return 500  # Demo skor