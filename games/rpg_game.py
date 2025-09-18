import curses
import random
import json
from typing import Optional, Dict, Any
from games.arcade_games import BaseGame

class Character:
    """Karakter sınıfı"""
    
    def __init__(self, name: str, char_class: str):
        self.name = name
        self.char_class = char_class
        self.level = 1
        self.experience = 0
        self.health = 100
        self.max_health = 100
        self.mana = 50
        self.max_mana = 50
        self.attack = 15
        self.defense = 10
        self.gold = 100
        
        # Sınıfa göre özellikler
        self.setup_class_stats()
        
    def setup_class_stats(self):
        """Sınıfa göre başlangıç özelliklerini ayarla"""
        if self.char_class == "Savaşçı":
            self.health = self.max_health = 120
            self.attack = 20
            self.defense = 15
            self.mana = self.max_mana = 30
        elif self.char_class == "Büyücü":
            self.health = self.max_health = 80
            self.attack = 12
            self.defense = 8
            self.mana = self.max_mana = 80
        elif self.char_class == "Okçu":
            self.health = self.max_health = 100
            self.attack = 18
            self.defense = 12
            self.mana = self.max_mana = 50
            
    def level_up(self):
        """Seviye atlama"""
        if self.experience >= self.level * 100:
            self.experience -= self.level * 100
            self.level += 1
            
            # Özellik artışları
            self.max_health += 20
            self.health = self.max_health
            self.max_mana += 10
            self.mana = self.max_mana
            self.attack += 3
            self.defense += 2
            
            return True
        return False
        
    def take_damage(self, damage: int):
        """Hasar alma"""
        actual_damage = max(1, damage - self.defense // 2)
        self.health = max(0, self.health - actual_damage)
        return actual_damage
        
    def heal(self, amount: int):
        """İyileşme"""
        self.health = min(self.max_health, self.health + amount)
        
    def is_alive(self) -> bool:
        """Hayatta mı?"""
        return self.health > 0

class Enemy:
    """Düşman sınıfı"""
    
    def __init__(self, name: str, level: int = 1):
        self.name = name
        self.level = level
        self.health = 50 + (level - 1) * 20
        self.max_health = self.health
        self.attack = 10 + (level - 1) * 3
        self.defense = 5 + (level - 1) * 2
        self.gold_reward = 20 + level * 10
        self.exp_reward = 30 + level * 15
        
    def take_damage(self, damage: int):
        """Hasar alma"""
        actual_damage = max(1, damage - self.defense // 2)
        self.health = max(0, self.health - actual_damage)
        return actual_damage
        
    def is_alive(self) -> bool:
        """Hayatta mı?"""
        return self.health > 0

class TextRPGGame(BaseGame):
    """⚔️ Text RPG Oyunu"""
    
    def __init__(self, stdscr):
        super().__init__(stdscr)
        self.character = None
        self.current_location = "köy"
        self.game_state = "character_creation"  # character_creation, main_game, combat
        self.enemy = None
        self.locations = {
            "köy": {
                "description": "🏘️ Huzurlu köy. Burada dinlenebilir ve alışveriş yapabilirsiniz.",
                "options": ["orman", "mağara", "dinlen", "istatistikler"]
            },
            "orman": {
                "description": "🌲 Karanlık orman. Burada zayıf canavarlar yaşar.",
                "options": ["savaş", "köy", "keşfet"]
            },
            "mağara": {
                "description": "🕳️ Derin mağara. Güçlü canavarlar burada yaşar.",
                "options": ["savaş", "köy", "hazine_ara"]
            }
        }
        
    def run(self) -> Optional[int]:
        """RPG oyununu çalıştır"""
        while self.running:
            self.stdscr.clear()
            
            if self.game_state == "character_creation":
                if self.character_creation():
                    self.game_state = "main_game"
                else:
                    break
            elif self.game_state == "main_game":
                if not self.main_game_loop():
                    break
            elif self.game_state == "combat":
                if not self.combat_loop():
                    self.game_state = "main_game"
                    
            self.stdscr.refresh()
            
        if self.character:
            self.score = self.character.level * 100 + self.character.gold
        
        self.show_game_over(self.score)
        return self.score
        
    def character_creation(self) -> bool:
        """Karakter yaratma"""
        height, width = self.stdscr.getmaxyx()
        
        # Başlık
        title = "⚔️ KARAKTER YARATMA"
        self.stdscr.attron(curses.color_pair(1) | curses.A_BOLD)
        self.stdscr.addstr(2, (width - len(title)) // 2, title)
        self.stdscr.attroff(curses.color_pair(1) | curses.A_BOLD)
        
        # Sınıf seçenekleri
        classes = ["🗡️ Savaşçı", "🔮 Büyücü", "🏹 Okçu"]
        class_descriptions = [
            "Güçlü saldırı ve savunma, az mana",
            "Güçlü büyüler, zayıf savunma",
            "Dengeli özellikler, orta düzey her şey"
        ]
        
        selected_class = 0
        
        while True:
            # Sınıfları göster
            self.stdscr.attron(curses.color_pair(4) | curses.A_BOLD)
            self.stdscr.addstr(5, 5, "Sınıf seçin:")
            self.stdscr.attroff(curses.color_pair(4) | curses.A_BOLD)
            
            for i, (cls, desc) in enumerate(zip(classes, class_descriptions)):
                y_pos = 7 + i * 2
                if i == selected_class:
                    self.stdscr.attron(curses.color_pair(2) | curses.A_BOLD)
                    self.stdscr.addstr(y_pos, 5, f"▶ {cls}")
                    self.stdscr.attroff(curses.color_pair(2) | curses.A_BOLD)
                    
                    self.stdscr.attron(curses.color_pair(6))
                    self.stdscr.addstr(y_pos, 25, desc)
                    self.stdscr.attroff(curses.color_pair(6))
                else:
                    self.stdscr.attron(curses.color_pair(3))
                    self.stdscr.addstr(y_pos, 7, cls)
                    self.stdscr.attroff(curses.color_pair(3))
            
            # Kontroller
            controls = ["↑↓: Sınıf seç", "Enter: Onayla", "ESC: Çıkış"]
            for i, control in enumerate(controls):
                self.stdscr.attron(curses.color_pair(6))
                self.stdscr.addstr(height - 3 + i, 5, control)
                self.stdscr.attroff(curses.color_pair(6))
            
            self.stdscr.refresh()
            
            key = self.stdscr.getch()
            
            if key == 27:  # ESC
                return False
            elif key == curses.KEY_UP:
                selected_class = (selected_class - 1) % len(classes)
            elif key == curses.KEY_DOWN:
                selected_class = (selected_class + 1) % len(classes)
            elif key in [10, 13]:  # Enter
                # Karakter ismi al (basit)
                name = f"Kahraman{random.randint(1, 999)}"
                class_name = classes[selected_class].split()[1]  # Emoji'yi kaldır
                
                self.character = Character(name, class_name)
                return True
                
    def main_game_loop(self) -> bool:
        """Ana oyun döngüsü"""
        height, width = self.stdscr.getmaxyx()
        
        if not self.character.is_alive():
            self.show_message("💀 Karakteriniz öldü! Oyun bitti.", "error")
            return False
            
        # Karakter bilgileri
        char_info = f"⚔️ {self.character.name} (Seviye {self.character.level} {self.character.char_class})"
        self.stdscr.attron(curses.color_pair(1) | curses.A_BOLD)
        self.stdscr.addstr(1, 2, char_info)
        self.stdscr.attroff(curses.color_pair(1) | curses.A_BOLD)
        
        # Sağlık ve mana çubukları
        health_bar = self.create_bar(self.character.health, self.character.max_health, "❤️")
        mana_bar = self.create_bar(self.character.mana, self.character.max_mana, "💙")
        
        self.stdscr.attron(curses.color_pair(5))
        self.stdscr.addstr(2, 2, health_bar)
        self.stdscr.attroff(curses.color_pair(5))
        
        self.stdscr.attron(curses.color_pair(6))
        self.stdscr.addstr(3, 2, mana_bar)
        self.stdscr.attroff(curses.color_pair(6))
        
        # Altın ve deneyim
        gold_exp = f"💰 {self.character.gold} altın | ⭐ {self.character.experience}/{self.character.level * 100} EXP"
        self.stdscr.attron(curses.color_pair(4))
        self.stdscr.addstr(4, 2, gold_exp)
        self.stdscr.attroff(curses.color_pair(4))
        
        # Konum bilgisi
        location = self.locations[self.current_location]
        self.stdscr.attron(curses.color_pair(2) | curses.A_BOLD)
        self.stdscr.addstr(6, 2, f"Konum: {self.current_location.upper()}")
        self.stdscr.attroff(curses.color_pair(2) | curses.A_BOLD)
        
        self.stdscr.attron(curses.color_pair(3))
        self.stdscr.addstr(7, 2, location["description"])
        self.stdscr.attroff(curses.color_pair(3))
        
        # Seçenekler
        options = location["options"]
        self.stdscr.attron(curses.color_pair(4) | curses.A_BOLD)
        self.stdscr.addstr(9, 2, "Seçenekler:")
        self.stdscr.attroff(curses.color_pair(4) | curses.A_BOLD)
        
        for i, option in enumerate(options):
            option_text = self.get_option_text(option)
            self.stdscr.attron(curses.color_pair(6))
            self.stdscr.addstr(10 + i, 4, f"{i+1}. {option_text}")
            self.stdscr.attroff(curses.color_pair(6))
        
        # Kontroller
        controls = [f"1-{len(options)}: Seçenek seç", "ESC: Çıkış"]
        for i, control in enumerate(controls):
            self.stdscr.attron(curses.color_pair(6))
            self.stdscr.addstr(height - 2 + i, 2, control)
            self.stdscr.attroff(curses.color_pair(6))
        
        self.stdscr.refresh()
        
        key = self.stdscr.getch()
        
        if key == 27:  # ESC
            return False
        elif ord('1') <= key <= ord('9'):
            option_index = key - ord('1')
            if option_index < len(options):
                return self.handle_option(options[option_index])
                
        return True
        
    def create_bar(self, current: int, maximum: int, icon: str) -> str:
        """Sağlık/mana çubuğu oluştur"""
        bar_length = 20
        filled = int((current / maximum) * bar_length)
        bar = "█" * filled + "░" * (bar_length - filled)
        return f"{icon} {current}/{maximum} [{bar}]"
        
    def get_option_text(self, option: str) -> str:
        """Seçenek metnini al"""
        option_texts = {
            "orman": "🌲 Ormana git",
            "mağara": "🕳️ Mağaraya git", 
            "köy": "🏘️ Köye dön",
            "dinlen": "😴 Dinlen (Sağlık ve mana doldur)",
            "istatistikler": "📊 İstatistikleri göster",
            "savaş": "⚔️ Canavar ara ve savaş",
            "keşfet": "🔍 Keşfet (Rastgele olay)",
            "hazine_ara": "💰 Hazine ara"
        }
        return option_texts.get(option, option)
        
    def handle_option(self, option: str) -> bool:
        """Seçeneği işle"""
        if option in ["orman", "mağara", "köy"]:
            self.current_location = option
        elif option == "dinlen":
            self.character.health = self.character.max_health
            self.character.mana = self.character.max_mana
            self.show_message("😴 Dinlendiniz. Sağlık ve mana dolu!", "success")
        elif option == "istatistikler":
            self.show_character_stats()
        elif option == "savaş":
            self.start_combat()
        elif option == "keşfet":
            self.random_event()
        elif option == "hazine_ara":
            self.treasure_hunt()
            
        return True
        
    def start_combat(self):
        """Savaş başlat"""
        enemy_types = {
            "orman": [("🐺 Kurt", 1), ("🐻 Ayı", 2), ("🕷️ Dev Örümcek", 1)],
            "mağara": [("👹 Goblin", 2), ("🐉 Ejder Yavrusu", 3), ("💀 İskelet", 2)]
        }
        
        if self.current_location in enemy_types:
            enemy_name, enemy_level = random.choice(enemy_types[self.current_location])
            self.enemy = Enemy(enemy_name, enemy_level)
            self.game_state = "combat"
            
    def combat_loop(self) -> bool:
        """Savaş döngüsü"""
        if not self.enemy or not self.enemy.is_alive():
            # Zafer
            if self.enemy:
                self.character.gold += self.enemy.gold_reward
                self.character.experience += self.enemy.exp_reward
                
                if self.character.level_up():
                    self.show_message(f"🎉 Seviye atladınız! Yeni seviye: {self.character.level}", "success")
                else:
                    self.show_message(f"💰 {self.enemy.gold_reward} altın ve {self.enemy.exp_reward} deneyim kazandınız!", "success")
                    
            return False  # Savaş bitti
            
        if not self.character.is_alive():
            return False  # Oyuncu öldü
            
        height, width = self.stdscr.getmaxyx()
        
        # Savaş başlığı
        title = "⚔️ SAVAŞ!"
        self.stdscr.attron(curses.color_pair(5) | curses.A_BOLD)
        self.stdscr.addstr(2, (width - len(title)) // 2, title)
        self.stdscr.attroff(curses.color_pair(5) | curses.A_BOLD)
        
        # Karakter durumu
        char_health = self.create_bar(self.character.health, self.character.max_health, "❤️")
        self.stdscr.attron(curses.color_pair(4))
        self.stdscr.addstr(4, 2, f"Siz: {char_health}")
        self.stdscr.attroff(curses.color_pair(4))
        
        # Düşman durumu
        enemy_health = self.create_bar(self.enemy.health, self.enemy.max_health, "💀")
        self.stdscr.attron(curses.color_pair(5))
        self.stdscr.addstr(5, 2, f"{self.enemy.name}: {enemy_health}")
        self.stdscr.attroff(curses.color_pair(5))
        
        # Savaş seçenekleri
        combat_options = ["⚔️ Saldır", "🛡️ Savun", "💊 İyileş (10 mana)", "🏃 Kaç"]
        
        self.stdscr.attron(curses.color_pair(6) | curses.A_BOLD)
        self.stdscr.addstr(7, 2, "Savaş seçenekleri:")
        self.stdscr.attroff(curses.color_pair(6) | curses.A_BOLD)
        
        for i, option in enumerate(combat_options):
            self.stdscr.attron(curses.color_pair(3))
            self.stdscr.addstr(8 + i, 4, f"{i+1}. {option}")
            self.stdscr.attroff(curses.color_pair(3))
        
        self.stdscr.refresh()
        
        key = self.stdscr.getch()
        
        if key == ord('1'):  # Saldır
            damage = random.randint(self.character.attack - 5, self.character.attack + 5)
            actual_damage = self.enemy.take_damage(damage)
            self.show_message(f"⚔️ {actual_damage} hasar verdiniz!", "success")
            
        elif key == ord('2'):  # Savun
            self.show_message("🛡️ Savunma pozisyonu aldınız!", "info")
            # Savunma bonusu bir sonraki tur için
            
        elif key == ord('3') and self.character.mana >= 10:  # İyileş
            self.character.mana -= 10
            heal_amount = random.randint(20, 40)
            self.character.heal(heal_amount)
            self.show_message(f"💊 {heal_amount} sağlık kazandınız!", "success")
            
        elif key == ord('4'):  # Kaç
            if random.random() < 0.7:  # %70 kaçma şansı
                self.show_message("🏃 Başarıyla kaçtınız!", "info")
                return False
            else:
                self.show_message("🚫 Kaçamadınız!", "error")
        
        # Düşman saldırısı
        if self.enemy.is_alive():
            enemy_damage = random.randint(self.enemy.attack - 3, self.enemy.attack + 3)
            actual_damage = self.character.take_damage(enemy_damage)
            self.show_message(f"💀 {self.enemy.name} size {actual_damage} hasar verdi!", "error")
        
        return True
        
    def random_event(self):
        """Rastgele olay"""
        events = [
            ("💰 Yerde altın buldunuz!", lambda: setattr(self.character, 'gold', self.character.gold + random.randint(10, 50))),
            ("🔮 Büyülü bir mana iksiri buldunuz!", lambda: setattr(self.character, 'mana', min(self.character.max_mana, self.character.mana + 20))),
            ("❤️ Şifalı otlar buldunuz!", lambda: self.character.heal(random.randint(15, 30))),
            ("⚔️ Büyücü size güç verdi!", lambda: setattr(self.character, 'attack', self.character.attack + 1))
        ]
        
        event_text, event_action = random.choice(events)
        event_action()
        self.show_message(event_text, "success")
        
    def treasure_hunt(self):
        """Hazine arama"""
        if random.random() < 0.6:  # %60 şans
            treasure = random.randint(50, 200)
            self.character.gold += treasure
            self.show_message(f"💰 {treasure} altın değerinde hazine buldunuz!", "success")
        else:
            self.show_message("🕳️ Hiçbir şey bulamadınız.", "info")
            
    def show_character_stats(self):
        """Karakter istatistiklerini göster"""
        height, width = self.stdscr.getmaxyx()
        
        self.stdscr.clear()
        
        title = "📊 KARAKTER İSTATİSTİKLERİ"
        self.stdscr.attron(curses.color_pair(1) | curses.A_BOLD)
        self.stdscr.addstr(2, (width - len(title)) // 2, title)
        self.stdscr.attroff(curses.color_pair(1) | curses.A_BOLD)
        
        stats = [
            f"👤 İsim: {self.character.name}",
            f"⚔️ Sınıf: {self.character.char_class}",
            f"📈 Seviye: {self.character.level}",
            f"❤️ Sağlık: {self.character.health}/{self.character.max_health}",
            f"💙 Mana: {self.character.mana}/{self.character.max_mana}",
            f"⚔️ Saldırı: {self.character.attack}",
            f"🛡️ Savunma: {self.character.defense}",
            f"💰 Altın: {self.character.gold}",
            f"⭐ Deneyim: {self.character.experience}/{self.character.level * 100}"
        ]
        
        for i, stat in enumerate(stats):
            self.stdscr.attron(curses.color_pair(3))
            self.stdscr.addstr(5 + i, 5, stat)
            self.stdscr.attroff(curses.color_pair(3))
        
        instruction = "ESC veya ENTER ile geri dön"
        self.stdscr.attron(curses.color_pair(6))
        self.stdscr.addstr(height - 2, (width - len(instruction)) // 2, instruction)
        self.stdscr.attroff(curses.color_pair(6))
        
        self.stdscr.refresh()
        
        while True:
            key = self.stdscr.getch()
            if key in [27, 10, 13]:  # ESC, Enter
                break
                
    def show_message(self, message: str, msg_type: str):
        """Mesaj göster"""
        height, width = self.stdscr.getmaxyx()
        
        color_map = {"success": 4, "error": 5, "info": 6}
        color = color_map.get(msg_type, 3)
        
        y_pos = height - 5
        x_pos = (width - len(message)) // 2
        
        # Mesaj alanını temizle
        self.stdscr.addstr(y_pos, 2, " " * (width - 4))
        
        self.stdscr.attron(curses.color_pair(color) | curses.A_BOLD)
        self.stdscr.addstr(y_pos, x_pos, message)
        self.stdscr.attroff(curses.color_pair(color) | curses.A_BOLD)
        
        self.stdscr.refresh()
        
        # Kısa bekleme
        import time
        time.sleep(1.5)