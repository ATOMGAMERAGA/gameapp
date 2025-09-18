import curses
import random
import time
from typing import Optional, List, Tuple
from games.arcade_games import BaseGame

class SpaceInvadersGame(BaseGame):
    """👾 Space Invaders Oyunu"""
    
    def __init__(self, stdscr):
        super().__init__(stdscr)
        self.player_x = 0
        self.player_y = 0
        self.bullets = []
        self.invaders = []
        self.invader_bullets = []
        self.setup_game()
        
    def setup_game(self):
        """Oyunu ayarla"""
        height, width = self.stdscr.getmaxyx()
        self.player_x = width // 2
        self.player_y = height - 3
        
        # Uzaylıları oluştur
        for row in range(3):
            for col in range(8):
                self.invaders.append({
                    'x': col * 8 + 5,
                    'y': row * 2 + 3,
                    'alive': True
                })
                
    def run(self) -> Optional[int]:
        """Space Invaders oyununu çalıştır"""
        curses.curs_set(0)
        self.stdscr.timeout(50)  # 50ms gecikme
        
        last_invader_shot = time.time()
        invader_direction = 1
        
        while self.running:
            self.stdscr.clear()
            height, width = self.stdscr.getmaxyx()
            
            # Başlık
            title = f"👾 SPACE INVADERS - Skor: {self.score}"
            self.stdscr.attron(curses.color_pair(1) | curses.A_BOLD)
            self.stdscr.addstr(0, 2, title)
            self.stdscr.attroff(curses.color_pair(1) | curses.A_BOLD)
            
            # Oyuncuyu çiz
            if 0 <= self.player_x < width and 0 <= self.player_y < height:
                self.stdscr.attron(curses.color_pair(4) | curses.A_BOLD)
                self.stdscr.addstr(self.player_y, self.player_x, "🚀")
                self.stdscr.attroff(curses.color_pair(4) | curses.A_BOLD)
            
            # Uzaylıları çiz
            alive_invaders = [inv for inv in self.invaders if inv['alive']]
            for invader in alive_invaders:
                if 0 <= invader['x'] < width and 0 <= invader['y'] < height:
                    self.stdscr.attron(curses.color_pair(5) | curses.A_BOLD)
                    self.stdscr.addstr(invader['y'], invader['x'], "👾")
                    self.stdscr.attroff(curses.color_pair(5) | curses.A_BOLD)
            
            # Mermileri çiz
            for bullet in self.bullets:
                if 0 <= bullet['x'] < width and 0 <= bullet['y'] < height:
                    self.stdscr.attron(curses.color_pair(2) | curses.A_BOLD)
                    self.stdscr.addstr(bullet['y'], bullet['x'], "|")
                    self.stdscr.attroff(curses.color_pair(2) | curses.A_BOLD)
                    
            # Uzaylı mermilerini çiz
            for bullet in self.invader_bullets:
                if 0 <= bullet['x'] < width and 0 <= bullet['y'] < height:
                    self.stdscr.attron(curses.color_pair(5))
                    self.stdscr.addstr(bullet['y'], bullet['x'], "!")
                    self.stdscr.attroff(curses.color_pair(5))
            
            # Kontroller
            self.stdscr.attron(curses.color_pair(6))
            self.stdscr.addstr(height - 2, 2, "←→: Hareket, Space: Ateş, ESC: Çıkış")
            self.stdscr.attroff(curses.color_pair(6))
            
            self.stdscr.refresh()
            
            # Kullanıcı girişi
            key = self.stdscr.getch()
            
            if key == 27:  # ESC
                break
            elif key == curses.KEY_LEFT and self.player_x > 0:
                self.player_x -= 2
            elif key == curses.KEY_RIGHT and self.player_x < width - 2:
                self.player_x += 2
            elif key == ord(' '):  # Space - ateş et
                self.bullets.append({'x': self.player_x, 'y': self.player_y - 1})
            elif key == -1:  # Timeout - oyun mantığını güncelle
                self.update_game_logic(invader_direction, last_invader_shot)
                
            # Uzaylı ateşi
            if time.time() - last_invader_shot > 1.0:  # 1 saniyede bir
                if alive_invaders and random.random() < 0.3:
                    shooter = random.choice(alive_invaders)
                    self.invader_bullets.append({'x': shooter['x'], 'y': shooter['y'] + 1})
                last_invader_shot = time.time()
                
            # Kazanma/kaybetme kontrolü
            if not alive_invaders:
                self.score += 100
                self.show_message("🎉 Tüm uzaylıları yok ettiniz!", "success")
                break
                
            # Uzaylılar oyuncuya ulaştı mı?
            if any(inv['y'] >= self.player_y - 1 for inv in alive_invaders):
                self.show_message("💀 Uzaylılar sizi yakaladı!", "error")
                break
                
        self.show_game_over(self.score)
        return self.score
        
    def update_game_logic(self, invader_direction: int, last_shot: float):
        """Oyun mantığını güncelle"""
        height, width = self.stdscr.getmaxyx()
        
        # Mermileri hareket ettir
        self.bullets = [b for b in self.bullets if b['y'] > 0]
        for bullet in self.bullets:
            bullet['y'] -= 1
            
        # Uzaylı mermilerini hareket ettir
        self.invader_bullets = [b for b in self.invader_bullets if b['y'] < height - 1]
        for bullet in self.invader_bullets:
            bullet['y'] += 1
            
        # Çarpışma kontrolü - oyuncu mermileri ve uzaylılar
        for bullet in self.bullets[:]:
            for invader in self.invaders:
                if (invader['alive'] and 
                    abs(bullet['x'] - invader['x']) <= 1 and 
                    abs(bullet['y'] - invader['y']) <= 1):
                    invader['alive'] = False
                    self.bullets.remove(bullet)
                    self.score += 10
                    break
                    
        # Çarpışma kontrolü - uzaylı mermileri ve oyuncu
        for bullet in self.invader_bullets[:]:
            if (abs(bullet['x'] - self.player_x) <= 1 and 
                abs(bullet['y'] - self.player_y) <= 1):
                self.running = False
                break
                
        # Uzaylıları hareket ettir (basit)
        alive_invaders = [inv for inv in self.invaders if inv['alive']]
        if alive_invaders:
            # Kenara ulaştılar mı kontrol et
            rightmost = max(inv['x'] for inv in alive_invaders)
            leftmost = min(inv['x'] for inv in alive_invaders)
            
            if rightmost >= width - 3 or leftmost <= 2:
                # Aşağı hareket et ve yön değiştir
                for invader in alive_invaders:
                    invader['y'] += 1
                invader_direction *= -1
            else:
                # Yatay hareket et
                for invader in alive_invaders:
                    invader['x'] += invader_direction
                    
    def show_message(self, message: str, msg_type: str):
        """Oyun içi mesaj göster"""
        height, width = self.stdscr.getmaxyx()
        
        color_map = {"success": 4, "error": 5}
        color = color_map.get(msg_type, 3)
        
        y_pos = height // 2
        x_pos = (width - len(message)) // 2
        
        self.stdscr.attron(curses.color_pair(color) | curses.A_BOLD)
        self.stdscr.addstr(y_pos, x_pos, message)
        self.stdscr.attroff(curses.color_pair(color) | curses.A_BOLD)
        
        self.stdscr.refresh()
        time.sleep(2)

class SimpleShooterGame(BaseGame):
    """🔫 Basit Shooter Oyunu"""
    
    def __init__(self, stdscr):
        super().__init__(stdscr)
        self.player_x = 0
        self.player_y = 0
        self.targets = []
        self.bullets = []
        self.setup_game()
        
    def setup_game(self):
        """Oyunu ayarla"""
        height, width = self.stdscr.getmaxyx()
        self.player_x = width // 2
        self.player_y = height - 5
        
        # Hedefleri oluştur
        for i in range(5):
            self.targets.append({
                'x': random.randint(2, width - 3),
                'y': random.randint(2, height // 2),
                'alive': True
            })
            
    def run(self) -> Optional[int]:
        """Basit shooter oyununu çalıştır"""
        curses.curs_set(0)
        self.stdscr.timeout(100)  # 100ms gecikme
        
        target_spawn_timer = 0
        
        while self.running:
            self.stdscr.clear()
            height, width = self.stdscr.getmaxyx()
            
            # Başlık
            title = f"🔫 BASIT SHOOTER - Skor: {self.score}"
            self.stdscr.attron(curses.color_pair(1) | curses.A_BOLD)
            self.stdscr.addstr(0, 2, title)
            self.stdscr.attroff(curses.color_pair(1) | curses.A_BOLD)
            
            # Oyuncuyu çiz
            if 0 <= self.player_x < width and 0 <= self.player_y < height:
                self.stdscr.attron(curses.color_pair(4) | curses.A_BOLD)
                self.stdscr.addstr(self.player_y, self.player_x, "🤖")
                self.stdscr.attroff(curses.color_pair(4) | curses.A_BOLD)
            
            # Hedefleri çiz
            alive_targets = [t for t in self.targets if t['alive']]
            for target in alive_targets:
                if 0 <= target['x'] < width and 0 <= target['y'] < height:
                    self.stdscr.attron(curses.color_pair(5) | curses.A_BOLD)
                    self.stdscr.addstr(target['y'], target['x'], "🎯")
                    self.stdscr.attroff(curses.color_pair(5) | curses.A_BOLD)
            
            # Mermileri çiz
            for bullet in self.bullets:
                if 0 <= bullet['x'] < width and 0 <= bullet['y'] < height:
                    self.stdscr.attron(curses.color_pair(2) | curses.A_BOLD)
                    self.stdscr.addstr(bullet['y'], bullet['x'], "•")
                    self.stdscr.attroff(curses.color_pair(2) | curses.A_BOLD)
            
            # Kontroller
            self.stdscr.attron(curses.color_pair(6))
            self.stdscr.addstr(height - 2, 2, "←→↑↓: Hareket, Space: Ateş, ESC: Çıkış")
            self.stdscr.attroff(curses.color_pair(6))
            
            self.stdscr.refresh()
            
            # Kullanıcı girişi
            key = self.stdscr.getch()
            
            if key == 27:  # ESC
                break
            elif key == curses.KEY_LEFT and self.player_x > 0:
                self.player_x -= 1
            elif key == curses.KEY_RIGHT and self.player_x < width - 2:
                self.player_x += 1
            elif key == curses.KEY_UP and self.player_y > 2:
                self.player_y -= 1
            elif key == curses.KEY_DOWN and self.player_y < height - 3:
                self.player_y += 1
            elif key == ord(' '):  # Space - ateş et
                # 8 yöne mermi gönder
                directions = [(-1,-1), (-1,0), (-1,1), (0,-1), (0,1), (1,-1), (1,0), (1,1)]
                for dx, dy in directions:
                    self.bullets.append({
                        'x': self.player_x,
                        'y': self.player_y,
                        'dx': dx,
                        'dy': dy
                    })
            elif key == -1:  # Timeout - oyun mantığını güncelle
                self.update_shooter_logic()
                target_spawn_timer += 1
                
            # Yeni hedef spawn
            if target_spawn_timer > 30 and len(alive_targets) < 8:  # 3 saniyede bir
                self.targets.append({
                    'x': random.randint(2, width - 3),
                    'y': random.randint(2, height // 2),
                    'alive': True
                })
                target_spawn_timer = 0
                
        self.show_game_over(self.score)
        return self.score
        
    def update_shooter_logic(self):
        """Shooter oyun mantığını güncelle"""
        height, width = self.stdscr.getmaxyx()
        
        # Mermileri hareket ettir
        new_bullets = []
        for bullet in self.bullets:
            bullet['x'] += bullet['dx']
            bullet['y'] += bullet['dy']
            
            # Sınırları kontrol et
            if 0 <= bullet['x'] < width and 0 <= bullet['y'] < height:
                new_bullets.append(bullet)
                
        self.bullets = new_bullets
        
        # Çarpışma kontrolü
        for bullet in self.bullets[:]:
            for target in self.targets:
                if (target['alive'] and 
                    abs(bullet['x'] - target['x']) <= 1 and 
                    abs(bullet['y'] - target['y']) <= 1):
                    target['alive'] = False
                    if bullet in self.bullets:
                        self.bullets.remove(bullet)
                    self.score += 15
                    break