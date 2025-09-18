# Overview

Bu kapsamlı Türkçe terminal tabanlı oyun platformu, birden fazla türde klasik oyunların koleksiyonunu sunar. Platform arcade oyunları (Snake, Tetris, Pong, Pac-Man), bulmaca oyunları (2048, Sudoku, Kelime Oyunları), kart oyunları (Blackjack, Poker, Solitaire), strateji oyunları (XOX, Connect 4, Satranç), aksiyon oyunları (Space Invaders, Shooter) ve bir RPG oyunu içerir. Sistem kalıcı veri depolama, kullanıcı tercihleri ve merkezi menü sistemi ile birleşik bir oyun platformu olarak tasarlanmıştır. Platform başarıyla tamamlanmış ve çalışır durumda.

# User Preferences

Preferred communication style: Simple, everyday language.
Project Language: Turkish interface and content preferred.

# System Architecture

## Core Architecture Pattern
- **Modular Game System**: Uses a base class inheritance pattern with `BaseGame` as the foundation for all games
- **Category-based Organization**: Games are organized into logical categories (arcade, puzzle, card, strategy, action, RPG) for better navigation
- **Terminal-based UI**: Built entirely on Python's curses library for cross-platform terminal interface compatibility

## Data Management
- **JSON-based Persistence**: Uses `DataManager` class to handle all persistent data storage in JSON format
- **Local File Storage**: Game data, high scores, settings, and player statistics are stored in `game_data.json`
- **Structured Data Schema**: Maintains organized data structure for high scores by game, user settings, and player statistics

## User Interface System
- **Safe Terminal Operations**: Implements `ui_utils` module with bounds-checking functions for safe terminal drawing
- **Responsive Design**: Includes terminal size validation and error handling for different screen sizes
- **Color Management**: Centralized color scheme setup with 7 different color pairs for consistent theming
- **Unicode Support**: Handles emoji and Unicode characters safely across different terminal environments

## Game Engine Architecture
- **Inheritance-based Game Framework**: All games extend `BaseGame` class providing common functionality like scoring and game over screens
- **Real-time Input Processing**: Uses curses timeout and non-blocking input for smooth gameplay
- **Modular Game Categories**: Each game type is organized in separate modules for maintainability

## State Management
- **Centralized Platform Controller**: `GamePlatform` class manages menu navigation, game launching, and platform-wide state
- **Menu System**: Hierarchical menu structure with category-based game selection
- **Session Persistence**: Tracks games played, total time, and maintains high scores across sessions

# External Dependencies

## Core Dependencies
- **Python curses**: Terminal user interface library for cross-platform console applications
- **Python standard library**: json, os, datetime, typing, random, time, traceback, sys

## File System Dependencies
- **Local JSON Storage**: Depends on local file system access for game_data.json persistence
- **Module Import System**: Relies on Python's module system for dynamic game loading from games package

## Terminal Requirements
- **Terminal Compatibility**: Requires terminal with cursor positioning and color support
- **Minimum Terminal Size**: Games require minimum terminal dimensions for proper display
- **Unicode Support**: Terminal must support Unicode characters and emojis for proper game display

## No External APIs
- **Offline Operation**: System operates entirely offline with no external API dependencies
- **Self-contained**: All functionality is implemented within the local codebase without external service calls