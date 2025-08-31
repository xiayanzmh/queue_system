import json
import uuid
from datetime import datetime
from typing import List, Dict, Optional
import os

class QueueManager:
    def __init__(self, data_file: str = "data/queue_data.json", config_file: str = "config/processing_config.json"):
        self.data_file = data_file
        self.config_file = config_file
        self.ensure_data_file_exists()
        self.config = self.load_processing_config()
    
    def load_processing_config(self) -> Dict:
        """Load processing times and costs from configuration file"""
        try:
            with open(self.config_file, 'r') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            # Fallback to default config if file doesn't exist
            default_config = {
                "processing_times_and_costs": {
                    "Foil": {
                        "item1": {"time_per_item_minutes": 2, "cost_per_item": 15.00},
                        "item2": {"time_per_item_minutes": 6, "cost_per_item": 25.00}
                    },
                    "Saber": {
                        "item1": {"time_per_item_minutes": 3, "cost_per_item": 20.00},
                        "item2": {"time_per_item_minutes": 8, "cost_per_item": 35.00}
                    },
                    "Epee": {
                        "item1": {"time_per_item_minutes": 2.5, "cost_per_item": 18.00},
                        "item2": {"time_per_item_minutes": 7, "cost_per_item": 30.00}
                    }
                },
                "currency": "USD"
            }
            # Create config directory and file
            os.makedirs(os.path.dirname(self.config_file), exist_ok=True)
            with open(self.config_file, 'w') as f:
                json.dump(default_config, f, indent=2)
            return default_config
    
    def ensure_data_file_exists(self):
        # Create data directory if it doesn't exist
        os.makedirs(os.path.dirname(self.data_file), exist_ok=True)
        
        if not os.path.exists(self.data_file):
            with open(self.data_file, 'w') as f:
                json.dump([], f)
    
    def load_queue(self) -> List[Dict]:
        try:
            with open(self.data_file, 'r') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return []
    
    def save_queue(self, queue_data: List[Dict]):
        with open(self.data_file, 'w') as f:
            json.dump(queue_data, f, indent=2)
    
    def check_duplicate(self, name: str, email: str, type_field: str, item_description: str, number: int) -> Optional[Dict]:
        queue = self.load_queue()
        
        name_lower = name.lower().strip()
        email_lower = email.lower().strip()
        
        for entry in queue:
            if (entry["status"] == "pending" and 
                entry["name"].lower().strip() == name_lower and
                entry.get("email", "").lower().strip() == email_lower and
                entry.get("type", "") == type_field and
                entry["item_description"] == item_description and
                entry["number"] == number):
                return entry
        
        return None
    
    def add_entry(self, name: str, email: str, type_field: str, item_description: str, number: int) -> tuple:
        queue = self.load_queue()
        
        entry = {
            "id": str(uuid.uuid4()),
            "name": name,
            "email": email,
            "type": type_field,
            "item_description": item_description,
            "number": number,
            "timestamp": datetime.now().isoformat(),
            "status": "pending"
        }
        
        queue.append(entry)
        self.save_queue(queue)
        
        pending_ahead = len([item for item in queue if item["status"] == "pending"]) - 1
        
        return entry["id"], pending_ahead
    
    def get_pending_count(self) -> int:
        queue = self.load_queue()
        return len([item for item in queue if item["status"] == "pending"])
    
    def get_queue(self) -> List[Dict]:
        return self.load_queue()
    
    def update_status(self, entry_id: str, new_status: str) -> bool:
        queue = self.load_queue()
        
        for entry in queue:
            if entry["id"] == entry_id:
                entry["status"] = new_status
                if new_status == "completed":
                    entry["completed_at"] = datetime.now().isoformat()
                self.save_queue(queue)
                return True
        
        return False
    
    def delete_entry(self, entry_id: str) -> bool:
        queue = self.load_queue()
        original_length = len(queue)
        
        queue = [entry for entry in queue if entry["id"] != entry_id]
        
        if len(queue) < original_length:
            self.save_queue(queue)
            return True
        
        return False
    
    def calculate_wait_time_and_cost(self, name: str, email: str, type_field: str, item_description: str, number: int) -> Dict:
        """Calculate estimated wait time and cost for a new entry"""
        queue = self.load_queue()
        
        # Get all pending and processing entries (entries ahead in queue)
        ahead_entries = [entry for entry in queue if entry["status"] in ["pending", "processing"]]
        
        # Calculate total processing time for entries ahead
        total_ahead_time = 0
        for entry in ahead_entries:
            entry_type = entry.get("type", "Foil")  # Default to Foil if not specified
            entry_item = entry["item_description"]
            
            # Get processing time from config
            if entry_type in self.config["processing_times_and_costs"] and entry_item in self.config["processing_times_and_costs"][entry_type]:
                item_time = self.config["processing_times_and_costs"][entry_type][entry_item]["time_per_item_minutes"]
            else:
                item_time = 3  # Default fallback
            
            total_ahead_time += item_time * entry["number"]
        
        # Calculate time and cost for current user's request
        if type_field in self.config["processing_times_and_costs"] and item_description in self.config["processing_times_and_costs"][type_field]:
            config_data = self.config["processing_times_and_costs"][type_field][item_description]
            user_processing_time = config_data["time_per_item_minutes"] * number
            user_total_cost = config_data["cost_per_item"] * number
        else:
            user_processing_time = 3 * number  # Default fallback
            user_total_cost = 15.00 * number  # Default fallback cost
        
        # Total wait time = time for entries ahead + user's processing time
        total_wait_time = total_ahead_time + user_processing_time
        
        return {
            "entries_ahead": len(ahead_entries),
            "total_wait_minutes": total_wait_time,
            "user_processing_minutes": user_processing_time,
            "ahead_processing_minutes": total_ahead_time,
            "user_total_cost": user_total_cost,
            "cost_per_item": user_total_cost / number,
            "currency": self.config.get("currency", "USD"),
            "formatted_wait_time": self._format_wait_time(total_wait_time),
            "formatted_cost": self._format_cost(user_total_cost)
        }
    
    def _format_wait_time(self, minutes: int) -> str:
        """Format wait time into human-readable string"""
        if minutes == 0:
            return "No wait - you're next!"
        elif minutes < 60:
            return f"{minutes} minute{'s' if minutes != 1 else ''}"
        else:
            hours = minutes // 60
            remaining_minutes = minutes % 60
            if remaining_minutes == 0:
                return f"{hours} hour{'s' if hours != 1 else ''}"
            else:
                return f"{hours} hour{'s' if hours != 1 else ''} and {remaining_minutes} minute{'s' if remaining_minutes != 1 else ''}"
    
    def _format_cost(self, cost: float) -> str:
        """Format cost into currency string"""
        currency = self.config.get("currency", "USD")
        if currency == "USD":
            return f"${cost:.2f}"
        else:
            return f"{cost:.2f} {currency}"