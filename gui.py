import customtkinter as ctk
import threading
from bot_logic import MSMBot
import sys  # noqa: F401
import os

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("MSM Auto Collector")
        self.geometry("500x800")
        
        # Set App Icon
        icon_path = os.path.join(os.path.dirname(__file__), 'assets', 'icon.ico')
        if os.path.exists(icon_path):
            self.iconbitmap(icon_path)
        
        self.bot = MSMBot()
        # Override bot log to print to GUI
        self.bot.log = self.log_message

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(5, weight=1) # Log area expands

        # --- Resources Section ---
        self.res_frame = ctk.CTkFrame(self, corner_radius=10)
        self.res_frame.grid(row=0, column=0, padx=20, pady=10, sticky="ew")
        
        ctk.CTkLabel(self.res_frame, text="Resources to Collect", font=("Arial", 14, "bold")).pack(pady=5)
        
        self.res_vars = {
            'money': ctk.BooleanVar(value=True),
            'gem': ctk.BooleanVar(value=True),
            'food': ctk.BooleanVar(value=False),
            'crystal': ctk.BooleanVar(value=False)
        }
        
        res_grid = ctk.CTkFrame(self.res_frame, fg_color="transparent")
        res_grid.pack(pady=5)
        
        for i, (key, var) in enumerate(self.res_vars.items()):
            cb = ctk.CTkCheckBox(res_grid, text=key.capitalize(), variable=var)
            cb.grid(row=0, column=i, padx=10)

        # --- Islands Section ---
        self.island_frame = ctk.CTkFrame(self, corner_radius=10)
        self.island_frame.grid(row=1, column=0, padx=20, pady=10, sticky="ew")
        
        ctk.CTkLabel(self.island_frame, text="Islands for Auto Collect", font=("Arial", 14, "bold")).pack(pady=5)
        
        self.island_vars = {}
        island_grid = ctk.CTkScrollableFrame(self.island_frame, height=150, fg_color="transparent")
        island_grid.pack(fill="x", padx=5, pady=5)
        
        # Get islands from bot config
        for i, island in enumerate(self.bot.islands.keys()):
            var = ctk.BooleanVar(value=True)
            self.island_vars[island] = var
            cb = ctk.CTkCheckBox(island_grid, text=island.capitalize(), variable=var)
            cb.grid(row=i//2, column=i%2, padx=10, pady=5, sticky="w")

        # --- Settings Section ---
        self.settings_frame = ctk.CTkFrame(self, corner_radius=10)
        self.settings_frame.grid(row=2, column=0, padx=20, pady=10, sticky="ew")
        
        ctk.CTkLabel(self.settings_frame, text="Settings", font=("Arial", 14, "bold")).pack(pady=5)
        
        # Confidence Slider
        conf_label_frame = ctk.CTkFrame(self.settings_frame, fg_color="transparent")
        conf_label_frame.pack(fill="x", padx=10, pady=(5, 0))
        ctk.CTkLabel(conf_label_frame, text="Image Confidence:", font=("Arial", 10)).pack(side="left")
        self.conf_value_label = ctk.CTkLabel(conf_label_frame, text="0.80", font=("Arial", 10))
        self.conf_value_label.pack(side="right")
        
        self.confidence_slider = ctk.CTkSlider(self.settings_frame, from_=0.0, to=1.0, number_of_steps=100, command=self.update_confidence)
        self.confidence_slider.set(0.80)
        self.confidence_slider.pack(fill="x", padx=10, pady=5)
        
        # Click Delay Slider
        delay_label_frame = ctk.CTkFrame(self.settings_frame, fg_color="transparent")
        delay_label_frame.pack(fill="x", padx=10, pady=(5, 0))
        ctk.CTkLabel(delay_label_frame, text="Delay Between Clicks (s):", font=("Arial", 10)).pack(side="left")
        self.delay_value_label = ctk.CTkLabel(delay_label_frame, text="0.30", font=("Arial", 10))
        self.delay_value_label.pack(side="right")
        
        self.delay_slider = ctk.CTkSlider(self.settings_frame, from_=0.0, to=2.0, number_of_steps=200, command=self.update_delay)
        self.delay_slider.set(0.30)
        self.delay_slider.pack(fill="x", padx=10, pady=5)

        # --- Actions Section ---
        self.action_frame = ctk.CTkFrame(self, corner_radius=10)
        self.action_frame.grid(row=3, column=0, padx=20, pady=10, sticky="ew")
        
        self.btn_collect_current = ctk.CTkButton(self.action_frame, text="Collect Current Island", command=self.start_collect_current)
        self.btn_collect_current.pack(pady=5, fill="x", padx=20)
        
        self.btn_auto_collect = ctk.CTkButton(self.action_frame, text="Auto Collect (All Selected)", command=self.start_auto_collect, fg_color="green")
        self.btn_auto_collect.pack(pady=5, fill="x", padx=20)
        
        self.btn_stop = ctk.CTkButton(self.action_frame, text="STOP", command=self.stop_bot, fg_color="red")
        self.btn_stop.pack(pady=5, fill="x", padx=20)

        # --- Log Section ---
        self.log_box = ctk.CTkTextbox(self, width=400)
        self.log_box.grid(row=5, column=0, padx=20, pady=(0, 20), sticky="nsew")
        self.log_box.insert("0.0", "Ready...\n")

    def log_message(self, message):
        self.log_box.insert("end", message + "\n")
        self.log_box.see("end")

    def update_confidence(self, value):
        rounded_value = round(float(value), 2)
        self.conf_value_label.configure(text=f"{rounded_value:.2f}")
        self.bot.confidence = rounded_value

    def update_delay(self, value):
        rounded_value = round(float(value), 2)
        self.delay_value_label.configure(text=f"{rounded_value:.2f}")
        self.bot.click_delay = rounded_value

    def get_selected_resources(self):
        return [k for k, v in self.res_vars.items() if v.get()]

    def get_selected_islands(self):
        return [k for k, v in self.island_vars.items() if v.get()]

    def start_collect_current(self):
        if self.bot.running:
            self.log_message("Bot is already running!")
            return
        
        resources = self.get_selected_resources()
        if not resources:
            self.log_message("Select at least one resource!")
            return

        threading.Thread(target=self.bot.collect_current_routine, args=(resources,), daemon=True).start()

    def start_auto_collect(self):
        if self.bot.running:
            self.log_message("Bot is already running!")
            return
            
        resources = self.get_selected_resources()
        islands = self.get_selected_islands()
        
        if not resources:
            self.log_message("Select at least one resource!")
            return
        if not islands:
            self.log_message("Select at least one island!")
            return

        threading.Thread(target=self.bot.auto_collect_routine, args=(islands, resources), daemon=True).start()

    def stop_bot(self):
        if self.bot.running:
            self.bot.stop()
            self.log_message("Stopping...")
        else:
            self.log_message("Bot is not running.")

if __name__ == "__main__":
    app = App()
    app.mainloop()
