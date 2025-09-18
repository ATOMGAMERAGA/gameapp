import json
import os
from datetime import datetime
from typing import Dict, List, Any

class DataManager:
    """Veri yönetim sınıfı - skorlar ve ayarlar için"""
    
    def __init__(self):
        self.data_file = "game_data.json"
        self.data = self.load_data()
        
    def load_data(self) -> Dict[str, Any]:
        """Veri dosyasından verileri yükle"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                pass
                
        # Varsayılan veri yapısı
        return {
            "high_scores": {},
            "settings": {
                "sound_enabled": True,
                "difficulty": "medium",
                "language": "tr"
            },
            "player_stats": {
                "games_played": 0,
                "total_time": 0
            }
        }
        
    def save_data(self):
        """Verileri dosyaya kaydet"""
        try:
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, ensure_ascii=False, indent=2)
        except IOError as e:
            print(f"Veri kaydetme hatası: {e}")
            
    def add_score(self, game_name: str, score: int):
        """Yeni skor ekle"""
        if "high_scores" not in self.data:
            self.data["high_scores"] = {}
            
        if game_name not in self.data["high_scores"]:
            self.data["high_scores"][game_name] = []
            
        # Skor verisi
        score_data = {
            "score": score,
            "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "timestamp": datetime.now().timestamp()
        }
        
        self.data["high_scores"][game_name].append(score_data)
        
        # Skorları büyükten küçüğe sırala ve en fazla 10 tane tut
        self.data["high_scores"][game_name].sort(
            key=lambda x: x["score"], reverse=True
        )
        self.data["high_scores"][game_name] = self.data["high_scores"][game_name][:10]
        
        # Oyun istatistiklerini güncelle
        self.data["player_stats"]["games_played"] += 1
        
        self.save_data()
        
    def get_high_scores(self, game_name: str = None) -> Dict[str, List[Dict]]:
        """Yüksek skorları getir"""
        scores = self.data.get("high_scores", {})
        
        if game_name:
            return {game_name: scores.get(game_name, [])}
        
        return scores
        
    def get_best_score(self, game_name: str) -> int:
        """Belirtilen oyun için en yüksek skoru getir"""
        scores = self.data.get("high_scores", {}).get(game_name, [])
        if scores:
            return scores[0]["score"]
        return 0
        
    def clear_scores(self, game_name: str = None):
        """Skorları temizle"""
        if game_name:
            if "high_scores" in self.data and game_name in self.data["high_scores"]:
                del self.data["high_scores"][game_name]
        else:
            self.data["high_scores"] = {}
            
        self.save_data()
        
    def get_setting(self, key: str, default=None):
        """Ayar değeri getir"""
        return self.data.get("settings", {}).get(key, default)
        
    def set_setting(self, key: str, value: Any):
        """Ayar değeri kaydet"""
        if "settings" not in self.data:
            self.data["settings"] = {}
            
        self.data["settings"][key] = value
        self.save_data()
        
    def get_stats(self) -> Dict[str, Any]:
        """Oyuncu istatistiklerini getir"""
        return self.data.get("player_stats", {})
        
    def update_play_time(self, seconds: int):
        """Oyun süresini güncelle"""
        if "player_stats" not in self.data:
            self.data["player_stats"] = {"games_played": 0, "total_time": 0}
            
        self.data["player_stats"]["total_time"] += seconds
        self.save_data()