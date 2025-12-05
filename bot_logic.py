import pyautogui
import pygetwindow as gw
import time
import os
import threading # maybe needed later  # noqa: F401

class MSMBot:
    def __init__(self):
        self.running = False
        self.assets_dir = os.path.join(os.path.dirname(__file__), 'assets')
        self.confidence = 0.8
        self.click_delay = 0.3  # Delay between clicks in seconds
        self.window_title = "My Singing Monsters"
        
        # Asset Paths
        self.assets = {
            'money': os.path.join(self.assets_dir, 'money.png'),
            'gem': os.path.join(self.assets_dir, 'gem.png'),
            'food': os.path.join(self.assets_dir, 'food.png'),
            'crystal': os.path.join(self.assets_dir, 'crystal.png'),
            'map_button': os.path.join(self.assets_dir, 'map_button.png'),
            'go_button': os.path.join(self.assets_dir, 'go.png')
        }
        
        # Dynamically load all islands from assets folder
        self.islands = {}
        if os.path.exists(self.assets_dir):
            for filename in os.listdir(self.assets_dir):
                if filename.startswith("island_") and filename.endswith(".png"):
                    # Example: island_plant.png -> plant
                    name = filename.replace("island_", "").replace(".png", "")
                    self.islands[name] = os.path.join(self.assets_dir, filename)

    def log(self, message):
        print(message) # Override this in GUI to print to text widget

    def focus_window(self):
        try:
            windows = gw.getWindowsWithTitle(self.window_title)
            if windows:
                window = windows[0]
                if not window.isActive:
                    window.activate()
                return window
            return None
        except Exception as e:
            self.log(f"Error focusing window: {e}")
            return None

    def click_icons(self, resource_types):
        """
        resource_types: list of strings, e.g. ['money', 'gem']
        """
        if not self.running: 
            return

        for res in resource_types:
            if not self.running: 
                break
            
            path = self.assets.get(res)
            if not path or not os.path.exists(path):
                self.log(f"Skipping {res}: Asset not found.")
                continue

            consecutive_failures = 0
            while consecutive_failures < 3:
                if not self.running: 
                    break
                
                try:
                    # Locate all instances
                    locations = list(pyautogui.locateAllOnScreen(path, confidence=self.confidence))
                    
                    if locations:
                        self.log(f"Found {len(locations)} {res} icons.")
                        consecutive_failures = 0 # Reset failure count if we found something
                        
                        for loc in locations:
                            if not self.running: 
                                break
                            center_x, center_y = pyautogui.center(loc)
                            pyautogui.click(center_x, center_y)
                            time.sleep(self.click_delay)
                        
                        # Wait a bit for animations or new icons to appear/settle
                        time.sleep(0.5) 
                    else:
                        consecutive_failures += 1
                        # self.log(f"No {res} found. Failures: {consecutive_failures}/3")
                        time.sleep(0.2)
                        
                except pyautogui.ImageNotFoundException:
                    consecutive_failures += 1
                    time.sleep(0.2)
                except Exception as e:
                    self.log(f"Error collecting {res}: {e}")
                    consecutive_failures += 1 # Treat error as failure to find
            
            self.log(f"Finished collecting {res}.")

    def open_map(self):
        self.log("Opening Map...")
        path = self.assets['map_button']
        if not os.path.exists(path):
            self.log("Map button asset missing.")
            return False
            
        try:
            location = pyautogui.locateOnScreen(path, confidence=self.confidence)
            if location:
                x, y = pyautogui.center(location)
                pyautogui.click(x, y)
                return True
            self.log("Map button not found.")
            return False
        except Exception as e:
            self.log(f"Error opening map: {e}")
            return False

    def scroll_to_top_left(self, window):
        target_x = window.left + 100
        target_y = window.top + (window.height // 2)
        pyautogui.moveTo(target_x, target_y)
        time.sleep(0.2)
        pyautogui.scroll(2000)
        time.sleep(.825)

    def click_go_button(self):
        path = self.assets['go_button']
        if not os.path.exists(path):
            self.log("Go button asset missing.")
            return False
            
        try:
            location = pyautogui.locateOnScreen(path, confidence=self.confidence)
            if location:
                x, y = pyautogui.center(location)
                pyautogui.click(x, y)
                self.log("Clicked Go button.")
                return True
            self.log("Go button not found.")
            return False
        except Exception as e:
            self.log(f"Error clicking Go button: {e}")
            return False

    def find_and_click_island(self, island_name, window):
        path = self.islands.get(island_name)
        if not path or not os.path.exists(path):
            self.log(f"Asset missing for {island_name}")
            return False

        self.log(f"Looking for {island_name} island...")
        self.scroll_to_top_left(window)
        
        for _ in range(20): # Max scrolls
            if not self.running: 
                return False
            try:
                # High confidence for exact match as requested
                location = pyautogui.locateOnScreen(path, confidence=0.85)
                if location:
                    x, y = pyautogui.center(location)
                    pyautogui.click(x, y)
                    self.log(f"Clicked {island_name}.")
                    
                    time.sleep(1)
                    return self.click_go_button()
            except pyautogui.ImageNotFoundException:
                pass
            
            pyautogui.scroll(-300)
            time.sleep(0.5)
            
        self.log(f"Could not find {island_name}.")
        return False

    def collect_current_routine(self, resources):
        self.running = True
        self.log("--- Starting Collection (Current Island) ---")
        window = self.focus_window()
        if window:
            self.click_icons(resources)
        else:
            self.log("Game window not found.")
        self.log("--- Finished ---")
        self.running = False

    def auto_collect_routine(self, selected_islands, resources):
        self.running = True
        self.log("--- Starting Auto Collect (Multi-Island) ---")
        window = self.focus_window()
        if not window:
            self.log("Game window not found.")
            self.running = False
            return

        # Define preferred order
        island_order = [
            'cold', 'air', 'water', 'earth', 'shugabush', 
            'ethereal', 'ethereal workshop', 'fire heaven', 'fire', 
            'mythical', 'light', 'psychic', 'faerie', 'bone', 
            'magical', 'nexus', 'carnival', 'seasonal', 'amber', 
            'wublin', 'celestial', 'tribal', 'plant'
        ]
        
        # Sort selected islands based on the preferred order
        sorted_islands = [name for name in island_order if name in selected_islands]
        # Add any remaining selected islands that are not in the order list
        sorted_islands.extend([name for name in selected_islands if name not in sorted_islands])

        for island in sorted_islands:
            if not self.running: 
                break
            
            self.log(f"Switching to {island}...")
            if not self.open_map():
                continue
            
            time.sleep(2)
            
            if self.find_and_click_island(island, window):
                self.log("Waiting 5s for load...")
                time.sleep(5) # Wait for load
                self.click_icons(resources)
            
            time.sleep(1)

        self.log("--- Auto Collect Finished ---")
        self.running = False

    def stop(self):
        self.running = False
