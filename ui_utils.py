"""
Terminal UI yardımcı fonksiyonları
Güvenli çizim ve metin yerleştirme için
"""

import curses
from typing import Tuple, Optional

def safe_addstr(stdscr, y: int, x: int, text: str, attr: int = 0) -> bool:
    """Güvenli metin yazma - terminal sınırlarını kontrol eder"""
    try:
        height, width = stdscr.getmaxyx()
        
        # Koordinatları kontrol et
        if y < 0 or y >= height or x < 0:
            return False
            
        # Metni kırp eğer terminal genişliğini aşıyorsa
        max_width = width - x
        if max_width <= 0:
            return False
            
        # Unicode karakterler için güvenli kırpma
        if len(text) > max_width:
            # Emoji ve Unicode karakterleri dikkate alarak kırp
            truncated = text[:max_width-3] + "..."
        else:
            truncated = text
            
        stdscr.addstr(y, x, truncated, attr)
        return True
        
    except curses.error:
        return False

def safe_center_text(stdscr, y: int, text: str, attr: int = 0) -> bool:
    """Metni güvenli şekilde ortalar"""
    try:
        height, width = stdscr.getmaxyx()
        
        if y < 0 or y >= height:
            return False
            
        # Metin uzunluğunu kontrol et
        text_len = len(text)
        
        # Terminal çok küçükse kırp
        if text_len >= width:
            text = text[:width-4] + "..."
            text_len = len(text)
            
        x = max(0, (width - text_len) // 2)
        
        return safe_addstr(stdscr, y, x, text, attr)
        
    except curses.error:
        return False

def check_terminal_size(stdscr) -> Tuple[bool, str]:
    """Terminal boyutunu kontrol eder"""
    try:
        height, width = stdscr.getmaxyx()
        
        min_height = 20
        min_width = 60
        
        if height < min_height or width < min_width:
            message = f"Terminal çok küçük! Minimum {min_width}x{min_height} boyut gerekli. Şu anki: {width}x{height}"
            return False, message
            
        return True, ""
        
    except curses.error:
        return False, "Terminal boyutu alınamadı"

def show_terminal_size_error(stdscr, message: str):
    """Terminal boyut hatası mesajını göster"""
    try:
        height, width = stdscr.getmaxyx()
        
        stdscr.clear()
        
        # Hata mesajını bölümler halinde göster
        lines = [
            "⚠️ TERMINAL BOYUT HATASI",
            "",
            message,
            "",
            "Lütfen terminal pencerenizi büyütün",
            "ve tekrar deneyin.",
            "",
            "ESC ile çıkış yapın"
        ]
        
        start_y = max(0, (height - len(lines)) // 2)
        
        for i, line in enumerate(lines):
            if start_y + i < height:
                if i == 0:  # Başlık
                    safe_center_text(stdscr, start_y + i, line, curses.color_pair(5) | curses.A_BOLD)
                else:
                    safe_center_text(stdscr, start_y + i, line, curses.color_pair(3))
        
        stdscr.refresh()
        
        # ESC bekle
        while True:
            key = stdscr.getch()
            if key == 27:  # ESC
                break
                
    except curses.error:
        pass

def safe_draw_box(stdscr, y: int, x: int, height: int, width: int, attr: int = 0) -> bool:
    """Güvenli kutu çizimi"""
    try:
        term_height, term_width = stdscr.getmaxyx()
        
        # Sınırları kontrol et
        if (y < 0 or x < 0 or 
            y + height >= term_height or 
            x + width >= term_width):
            return False
            
        # Üst ve alt çizgiler
        horizontal = "─" * (width - 2)
        safe_addstr(stdscr, y, x, f"┌{horizontal}┐", attr)
        safe_addstr(stdscr, y + height - 1, x, f"└{horizontal}┘", attr)
        
        # Yan çizgiler
        for i in range(1, height - 1):
            safe_addstr(stdscr, y + i, x, "│", attr)
            safe_addstr(stdscr, y + i, x + width - 1, "│", attr)
            
        return True
        
    except curses.error:
        return False

def get_display_width(text: str) -> int:
    """Metnin gerçek görüntü genişliğini hesaplar (emoji için)"""
    # Basit yaklaşım - gelecekte daha gelişmiş emoji hesaplaması eklenebilir
    # Şimdilik her karakteri 1 genişlik kabul ediyoruz
    return len(text)