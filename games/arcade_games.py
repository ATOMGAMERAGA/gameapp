import curses
import random
import time
from typing import Optional

class BaseGame:
    """Tüm oyunlar için temel sınıf"""
    
    def __init__(self, stdscr):
        self.stdscr = stdscr
        self.score = 0
        self.running = True
        
    def run(self) -> Optional[int]:
        """Oyunu çalıştır ve skoru döndür"""
        raise NotImplementedError
        
    def show_game_over(self, final_score: int):
        """Oyun bitti ekranını göster"""
        height, width = self.stdscr.getmaxyx()
        
        self.stdscr.clear()
        
        # Oyun bitti mesajı
        game_over_msg = "🎮 OYUN BİTTİ! 🎮"
        score_msg = f"Skorunuz: {final_score}"
        instruction = "ESC ile ana menüye dön"
        
        y_center = height // 2
        
        self.stdscr.attron(curses.color_pair(5) | curses.A_BOLD)
        self.stdscr.addstr(y_center - 1, (width - len(game_over_msg)) // 2, game_over_msg)
        self.stdscr.attroff(curses.color_pair(5) | curses.A_BOLD)
        
        self.stdscr.attron(curses.color_pair(4) | curses.A_BOLD)
        self.stdscr.addstr(y_center + 1, (width - len(score_msg)) // 2, score_msg)
        self.stdscr.attroff(curses.color_pair(4) | curses.A_BOLD)
        
        self.stdscr.attron(curses.color_pair(6))
        self.stdscr.addstr(y_center + 3, (width - len(instruction)) // 2, instruction)
        self.stdscr.attroff(curses.color_pair(6))
        
        self.stdscr.refresh()
        
        while True:
            key = self.stdscr.getch()
            if key == 27:  # ESC
                break

class SnakeGame(BaseGame):
    """🐍 Snake Oyunu"""
    
    def __init__(self, stdscr):
        super().__init__(stdscr)
        self.snake = [(10, 10)]
        self.direction = (0, 1)  # Sağa başla
        self.food = None
        self.generate_food()
        
    def generate_food(self):
        """Yiyecek üret"""
        height, width = self.stdscr.getmaxyx()
        while True:
            self.food = (
                random.randint(1, height - 3),
                random.randint(1, width - 3)
            )
            if self.food not in self.snake:
                break
                
    def run(self) -> Optional[int]:
        """Snake oyununu çalıştır"""
        curses.curs_set(0)
        self.stdscr.timeout(150)  # 150ms gecikme
        
        while self.running:
            self.stdscr.clear()
            
            # Başlık ve skor
            title = f"🐍 SNAKE OYUNU - Skor: {self.score}"
            self.stdscr.attron(curses.color_pair(1) | curses.A_BOLD)
            self.stdscr.addstr(0, 2, title)
            self.stdscr.attroff(curses.color_pair(1) | curses.A_BOLD)
            
            # Yılanı çiz
            for i, (y, x) in enumerate(self.snake):
                if 0 <= y < self.stdscr.getmaxyx()[0] and 0 <= x < self.stdscr.getmaxyx()[1]:
                    if i == 0:  # Baş
                        self.stdscr.attron(curses.color_pair(4) | curses.A_BOLD)
                        self.stdscr.addstr(y, x, "●")
                        self.stdscr.attroff(curses.color_pair(4) | curses.A_BOLD)
                    else:  # Gövde
                        self.stdscr.attron(curses.color_pair(2))
                        self.stdscr.addstr(y, x, "○")
                        self.stdscr.attroff(curses.color_pair(2))
            
            # Yiyeceği çiz
            if self.food:
                y, x = self.food
                if 0 <= y < self.stdscr.getmaxyx()[0] and 0 <= x < self.stdscr.getmaxyx()[1]:
                    self.stdscr.attron(curses.color_pair(5) | curses.A_BOLD)
                    self.stdscr.addstr(y, x, "🍎")
                    self.stdscr.attroff(curses.color_pair(5) | curses.A_BOLD)
            
            # Kontroller
            controls = ["↑↓←→: Hareket", "ESC: Çıkış"]
            for i, control in enumerate(controls):
                self.stdscr.attron(curses.color_pair(6))
                self.stdscr.addstr(self.stdscr.getmaxyx()[0] - 2 + i, 2, control)
                self.stdscr.attroff(curses.color_pair(6))
            
            self.stdscr.refresh()
            
            # Kullanıcı girişini al
            key = self.stdscr.getch()
            
            if key == 27:  # ESC
                break
            elif key == curses.KEY_UP and self.direction != (1, 0):
                self.direction = (-1, 0)
            elif key == curses.KEY_DOWN and self.direction != (-1, 0):
                self.direction = (1, 0)
            elif key == curses.KEY_LEFT and self.direction != (0, 1):
                self.direction = (0, -1)
            elif key == curses.KEY_RIGHT and self.direction != (0, -1):
                self.direction = (0, 1)
            elif key == -1:  # Timeout, hareket et
                self.move_snake()
                
        self.show_game_over(self.score)
        return self.score
        
    def move_snake(self):
        """Yılanı hareket ettir"""
        # Yeni baş pozisyonu
        head_y, head_x = self.snake[0]
        new_head = (head_y + self.direction[0], head_x + self.direction[1])
        
        # Duvar kontrolü
        height, width = self.stdscr.getmaxyx()
        if (new_head[0] <= 0 or new_head[0] >= height - 1 or 
            new_head[1] <= 0 or new_head[1] >= width - 1):
            self.running = False
            return
            
        # Kendine çarpma kontrolü
        if new_head in self.snake:
            self.running = False
            return
            
        # Yeni başı ekle
        self.snake.insert(0, new_head)
        
        # Yiyecek yenip yenmediğini kontrol et
        if new_head == self.food:
            self.score += 10
            self.generate_food()
        else:
            # Kuyruğu kaldır
            self.snake.pop()

class TetrisGame(BaseGame):
    """🧱 Tetris Oyunu"""
    
    def run(self) -> Optional[int]:
        """Tetris oyununu çalıştır"""
        height, width = self.stdscr.getmaxyx()
        
        self.stdscr.clear()
        
        # Geliştirme mesajı
        title = "🧱 TETRIS OYUNU"
        message = "Bu oyun geliştirilme aşamasında!"
        info = "Şu an için basit bir demo mevcut"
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
                
        return 50  # Demo skor

class PongGame(BaseGame):
    """🏓 Pong Oyunu"""
    
    def run(self) -> Optional[int]:
        """Pong oyununu çalıştır"""
        height, width = self.stdscr.getmaxyx()
        
        # Basit Pong implementasyonu
        ball_y = height // 2
        ball_x = width // 2
        ball_dy = 1
        ball_dx = 1
        
        player_y = height // 2
        computer_y = height // 2
        
        curses.curs_set(0)
        self.stdscr.timeout(100)
        
        while self.running:
            self.stdscr.clear()
            
            # Başlık
            title = f"🏓 PONG OYUNU - Skor: {self.score}"
            self.stdscr.attron(curses.color_pair(1) | curses.A_BOLD)
            self.stdscr.addstr(0, 2, title)
            self.stdscr.attroff(curses.color_pair(1) | curses.A_BOLD)
            
            # Oyuncu paddle (sol)
            for i in range(3):
                if 0 < player_y + i < height - 1:
                    self.stdscr.attron(curses.color_pair(4))
                    self.stdscr.addstr(player_y + i, 2, "█")
                    self.stdscr.attroff(curses.color_pair(4))
            
            # Bilgisayar paddle (sağ)
            for i in range(3):
                if 0 < computer_y + i < height - 1:
                    self.stdscr.attron(curses.color_pair(5))
                    self.stdscr.addstr(computer_y + i, width - 4, "█")
                    self.stdscr.attroff(curses.color_pair(5))
            
            # Top
            if 0 < ball_y < height - 1 and 0 < ball_x < width - 1:
                self.stdscr.attron(curses.color_pair(2) | curses.A_BOLD)
                self.stdscr.addstr(ball_y, ball_x, "●")
                self.stdscr.attroff(curses.color_pair(2) | curses.A_BOLD)
            
            # Kontroller
            self.stdscr.attron(curses.color_pair(6))
            self.stdscr.addstr(height - 2, 2, "↑↓: Hareket, ESC: Çıkış")
            self.stdscr.attroff(curses.color_pair(6))
            
            self.stdscr.refresh()
            
            # Top hareketi
            ball_y += ball_dy
            ball_x += ball_dx
            
            # Top duvar çarpması
            if ball_y <= 1 or ball_y >= height - 2:
                ball_dy = -ball_dy
                
            # Paddle çarpması
            if ball_x <= 3 and player_y <= ball_y <= player_y + 2:
                ball_dx = -ball_dx
                self.score += 1
            elif ball_x >= width - 5 and computer_y <= ball_y <= computer_y + 2:
                ball_dx = -ball_dx
                
            # Oyun bitti kontrolü
            if ball_x <= 0 or ball_x >= width - 1:
                self.running = False
                
            # Bilgisayar AI (basit)
            if ball_y < computer_y and computer_y > 1:
                computer_y -= 1
            elif ball_y > computer_y + 2 and computer_y < height - 4:
                computer_y += 1
            
            # Kullanıcı girişi
            key = self.stdscr.getch()
            if key == 27:  # ESC
                break
            elif key == curses.KEY_UP and player_y > 1:
                player_y -= 1
            elif key == curses.KEY_DOWN and player_y < height - 4:
                player_y += 1
                
        self.show_game_over(self.score)
        return self.score

class PacManGame(BaseGame):
    """👻 Pac-Man Tarzı Oyun"""
    
    def run(self) -> Optional[int]:
        """Pac-Man tarzı oyunu çalıştır"""
        height, width = self.stdscr.getmaxyx()
        
        self.stdscr.clear()
        
        # Geliştirme mesajı
        title = "👻 PAC-MAN TARZI OYUN"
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
                
        return 100  # Demo skor