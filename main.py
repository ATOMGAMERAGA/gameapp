#!/usr/bin/env python3
"""
Kapsamlı Terminal Oyun Platformu
Türkçe Gelişmiş Terminal Oyun Koleksiyonu

Bu platform aşağıdaki oyun türlerini içerir:
- Klasik Arcade Oyunları (Snake, Tetris, Pong, Pac-Man)
- Bulmaca Oyunları (2048, Sudoku, Kelime Oyunları)
- Kart Oyunları (Blackjack, Poker, Solitaire)
- Strateji Oyunları (XOX, Connect 4, Satranç)
- Aksiyon Oyunları (Space Invaders, Shooter)
- RPG Oyunu (Metin tabanlı rol yapma oyunu)
"""

import curses
import sys
import traceback
from game_platform import GamePlatform

def main(stdscr):
    """Ana oyun döngüsü"""
    platform = GamePlatform(stdscr)
    platform.run()

if __name__ == "__main__":
    try:
        curses.wrapper(main)
    except KeyboardInterrupt:
        print("\n\nOyun sonlandırıldı. Teşekkürler!")
    except Exception as e:
        print(f"\nHata oluştu: {str(e)}")
        print("\nDetaylı hata bilgisi:")
        traceback.print_exc()