import curses
import random
from typing import Optional, List
from games.arcade_games import BaseGame

class Game2048(BaseGame):
    """🔢 2048 Oyunu"""
    
    def __init__(self, stdscr):
        super().__init__(stdscr)
        self.grid = [[0 for _ in range(4)] for _ in range(4)]
        self.add_random_tile()
        self.add_random_tile()
        
    def add_random_tile(self):
        """Rastgele pozisyona 2 veya 4 ekle"""
        empty_cells = [(i, j) for i in range(4) for j in range(4) if self.grid[i][j] == 0]
        if empty_cells:
            i, j = random.choice(empty_cells)
            self.grid[i][j] = 2 if random.random() < 0.9 else 4
            
    def run(self) -> Optional[int]:
        """2048 oyununu çalıştır"""
        while self.running:
            self.stdscr.clear()
            self.draw_grid()
            
            key = self.stdscr.getch()
            
            if key == 27:  # ESC
                break
            elif key in [curses.KEY_UP, ord('w')]:
                if self.move_up():
                    self.add_random_tile()
            elif key in [curses.KEY_DOWN, ord('s')]:
                if self.move_down():
                    self.add_random_tile()
            elif key in [curses.KEY_LEFT, ord('a')]:
                if self.move_left():
                    self.add_random_tile()
            elif key in [curses.KEY_RIGHT, ord('d')]:
                if self.move_right():
                    self.add_random_tile()
                    
            # Oyun bitti kontrolü
            if not self.can_move():
                self.running = False
                
        # En yüksek değeri skor olarak kullan
        max_tile = max(max(row) for row in self.grid)
        self.score = max_tile
        
        self.show_game_over(self.score)
        return self.score
        
    def draw_grid(self):
        """2048 gridini çiz"""
        height, width = self.stdscr.getmaxyx()
        
        # Başlık
        title = f"🔢 2048 OYUNU - En Yüksek: {max(max(row) for row in self.grid)}"
        self.stdscr.attron(curses.color_pair(1) | curses.A_BOLD)
        self.stdscr.addstr(2, 2, title)
        self.stdscr.attroff(curses.color_pair(1) | curses.A_BOLD)
        
        # Grid çiz
        start_y = 4
        start_x = 5
        
        for i in range(4):
            for j in range(4):
                y = start_y + i * 3
                x = start_x + j * 8
                
                value = self.grid[i][j]
                
                # Kutuyu çiz
                self.stdscr.attron(curses.color_pair(3))
                self.stdscr.addstr(y, x, "┌─────┐")
                self.stdscr.addstr(y + 1, x, "│     │")
                self.stdscr.addstr(y + 2, x, "└─────┘")
                self.stdscr.attroff(curses.color_pair(3))
                
                # Değeri çiz
                if value > 0:
                    value_str = str(value)
                    value_x = x + (7 - len(value_str)) // 2
                    
                    # Değere göre renk seç
                    if value >= 2048:
                        color = curses.color_pair(4) | curses.A_BOLD  # Yeşil
                    elif value >= 512:
                        color = curses.color_pair(7) | curses.A_BOLD  # Magenta
                    elif value >= 128:
                        color = curses.color_pair(2) | curses.A_BOLD  # Sarı
                    else:
                        color = curses.color_pair(6)  # Cyan
                        
                    self.stdscr.attron(color)
                    self.stdscr.addstr(y + 1, value_x, value_str)
                    self.stdscr.attroff(color)
        
        # Kontroller
        controls = [
            "↑↓←→ / WASD: Hareket",
            "ESC: Çıkış",
            "Hedef: 2048'e ulaşın!"
        ]
        
        for i, control in enumerate(controls):
            self.stdscr.attron(curses.color_pair(6))
            self.stdscr.addstr(start_y + 13 + i, 2, control)
            self.stdscr.attroff(curses.color_pair(6))
        
        self.stdscr.refresh()
        
    def move_left(self) -> bool:
        """Sola hareket ettir"""
        moved = False
        for i in range(4):
            # Sıkıştır
            row = [x for x in self.grid[i] if x != 0]
            
            # Birleştir
            j = 0
            while j < len(row) - 1:
                if row[j] == row[j + 1]:
                    row[j] *= 2
                    del row[j + 1]
                j += 1
                
            # Sıfırları ekle
            row.extend([0] * (4 - len(row)))
            
            if row != self.grid[i]:
                moved = True
                self.grid[i] = row
                
        return moved
        
    def move_right(self) -> bool:
        """Sağa hareket ettir"""
        moved = False
        for i in range(4):
            # Tersine çevir, sola hareket ettir, tekrar tersine çevir
            self.grid[i] = self.grid[i][::-1]
            
        if self.move_left():
            moved = True
            
        for i in range(4):
            self.grid[i] = self.grid[i][::-1]
            
        return moved
        
    def move_up(self) -> bool:
        """Yukarı hareket ettir"""
        # Transpoz al, sola hareket ettir, tekrar transpoz al
        self.grid = list(map(list, zip(*self.grid)))
        moved = self.move_left()
        self.grid = list(map(list, zip(*self.grid)))
        return moved
        
    def move_down(self) -> bool:
        """Aşağı hareket ettir"""
        # Transpoz al, sağa hareket ettir, tekrar transpoz al
        self.grid = list(map(list, zip(*self.grid)))
        moved = self.move_right()
        self.grid = list(map(list, zip(*self.grid)))
        return moved
        
    def can_move(self) -> bool:
        """Hareket edebilir mi kontrol et"""
        # Boş hücre var mı?
        for row in self.grid:
            if 0 in row:
                return True
                
        # Birleştirilebilir hücreler var mı?
        for i in range(4):
            for j in range(4):
                current = self.grid[i][j]
                # Sağdaki ile aynı mı?
                if j < 3 and current == self.grid[i][j + 1]:
                    return True
                # Altındaki ile aynı mı?
                if i < 3 and current == self.grid[i + 1][j]:
                    return True
                    
        return False

class SudokuGame(BaseGame):
    """🔤 Sudoku Oyunu"""
    
    def run(self) -> Optional[int]:
        """Sudoku oyununu çalıştır"""
        height, width = self.stdscr.getmaxyx()
        
        self.stdscr.clear()
        
        # Geliştirme mesajı
        title = "🔤 SUDOKU OYUNU"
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

class WordGameManager(BaseGame):
    """📝 Kelime Oyunları Yöneticisi"""
    
    def run(self) -> Optional[int]:
        """Kelime oyunlarını çalıştır"""
        # Basit kelime bulma oyunu
        words = [
            "PYTHON", "OYUN", "TERMINAL", "BİLGİSAYAR", "PROGRAMLAMA",
            "GELİŞTİRİCİ", "YAZILIM", "KOD", "UYGULAMA", "PROJECodes"
        ]
        
        target_word = random.choice(words)
        guessed_letters = set()
        wrong_guesses = 0
        max_wrong = 6
        
        while self.running:
            self.stdscr.clear()
            height, width = self.stdscr.getmaxyx()
            
            # Başlık
            title = "📝 KELIME BULMA OYUNU"
            self.stdscr.attron(curses.color_pair(1) | curses.A_BOLD)
            self.stdscr.addstr(2, (width - len(title)) // 2, title)
            self.stdscr.attroff(curses.color_pair(1) | curses.A_BOLD)
            
            # Kelimeyi göster
            displayed_word = ""
            for letter in target_word:
                if letter in guessed_letters:
                    displayed_word += letter + " "
                else:
                    displayed_word += "_ "
                    
            self.stdscr.attron(curses.color_pair(4) | curses.A_BOLD)
            self.stdscr.addstr(5, (width - len(displayed_word)) // 2, displayed_word)
            self.stdscr.attroff(curses.color_pair(4) | curses.A_BOLD)
            
            # Yanlış tahminler
            wrong_msg = f"Yanlış tahminler: {wrong_guesses}/{max_wrong}"
            self.stdscr.attron(curses.color_pair(5))
            self.stdscr.addstr(7, (width - len(wrong_msg)) // 2, wrong_msg)
            self.stdscr.attroff(curses.color_pair(5))
            
            # Tahmin edilen harfler
            if guessed_letters:
                guessed_msg = f"Tahmin edilen: {', '.join(sorted(guessed_letters))}"
                self.stdscr.attron(curses.color_pair(6))
                self.stdscr.addstr(9, (width - len(guessed_msg)) // 2, guessed_msg)
                self.stdscr.attroff(curses.color_pair(6))
            
            # Kontroller
            instruction = "Bir harf girin (A-Z) veya ESC ile çıkın"
            self.stdscr.attron(curses.color_pair(3))
            self.stdscr.addstr(12, (width - len(instruction)) // 2, instruction)
            self.stdscr.attroff(curses.color_pair(3))
            
            self.stdscr.refresh()
            
            # Kazanma kontrolü
            if all(letter in guessed_letters for letter in target_word):
                self.score = (len(target_word) - wrong_guesses) * 10
                self.stdscr.attron(curses.color_pair(4) | curses.A_BOLD)
                win_msg = f"🎉 TEBRİKLER! Kelimeyi buldunuz: {target_word}"
                self.stdscr.addstr(14, (width - len(win_msg)) // 2, win_msg)
                self.stdscr.attroff(curses.color_pair(4) | curses.A_BOLD)
                self.stdscr.refresh()
                time.sleep(2)
                break
                
            # Kaybetme kontrolü
            if wrong_guesses >= max_wrong:
                self.stdscr.attron(curses.color_pair(5) | curses.A_BOLD)
                lose_msg = f"💀 Oyunu kaybettiniz! Kelime: {target_word}"
                self.stdscr.addstr(14, (width - len(lose_msg)) // 2, lose_msg)
                self.stdscr.attroff(curses.color_pair(5) | curses.A_BOLD)
                self.stdscr.refresh()
                time.sleep(2)
                break
            
            # Kullanıcı girişi
            key = self.stdscr.getch()
            
            if key == 27:  # ESC
                break
            elif 65 <= key <= 90:  # A-Z
                letter = chr(key)
                if letter not in guessed_letters:
                    guessed_letters.add(letter)
                    if letter not in target_word:
                        wrong_guesses += 1
            elif 97 <= key <= 122:  # a-z
                letter = chr(key).upper()
                if letter not in guessed_letters:
                    guessed_letters.add(letter)
                    if letter not in target_word:
                        wrong_guesses += 1
                        
        self.show_game_over(self.score)
        return self.score

class SlidingPuzzle(BaseGame):
    """🔀 Sliding Puzzle Oyunu"""
    
    def run(self) -> Optional[int]:
        """Sliding puzzle oyununu çalıştır"""
        height, width = self.stdscr.getmaxyx()
        
        self.stdscr.clear()
        
        # Geliştirme mesajı
        title = "🔀 SLIDING PUZZLE"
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
                
        return 200  # Demo skor