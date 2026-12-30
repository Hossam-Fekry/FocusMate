from tkinter import messagebox
import json
from customtkinter import *
from PIL import Image
from screens.base_screen import BaseScreen
class ShopScreen(BaseScreen):
    def setup_ui(self):

        self.settings_file = "data/settings.json"
        self.settings = self.load_settings()

        # Icons
        self.back_icon = CTkImage(
            dark_image=Image.open("./assets/icons/back.png"),
            size=(25, 25)
        )

        coins_icon = CTkImage(
            light_image=Image.open("assets/icons/coins.png"),
            dark_image=Image.open("assets/icons/coins.png"),
            size=(30, 30)
        )

        # Window settings
        self.controller.resizable(False, False)

        # Header
        self.back_button = CTkButton(
            self,
            text="",
            image=self.back_icon,
            fg_color="transparent",
            hover_color="#333333",
            command=self.go_back,
            width=40,
            height=40
        )
        self.back_button.place(x=10, y=10)

        CTkLabel(
            self,
            text="Theme Shop",
            font=("Arial", 36, "bold")
        ).pack(pady=30)

        self.coins_label = CTkLabel(
            self,
            text=f"{self.settings['coins']} coins",
            image=coins_icon,
            compound="left",
            font=("Arial", 16, "bold")
        )
        self.coins_label.place(relx=0.98, y=25, anchor="ne")

        # Scrollable Themes Container
        self.themes_frame = CTkScrollableFrame(
            self,
            corner_radius=15,
            fg_color="transparent"
        )

        self.themes_frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=(10, 20)
        )

        # Configure Grid Columns
        self.themes_frame.grid_columnconfigure(
            0, weight=1, uniform="theme_columns"
        )
        self.themes_frame.grid_columnconfigure(
            1, weight=1, uniform="theme_columns"
        )

        # Theme Definitions
        themes = [
            {
                "name": "Dark Blue Theme",
                "key": "dark-blue",
                "price": 0,
                "border": "#1E3A8A",
                "button": "#2563EB",
                "hover": "#1D4ED8"
            },
            {
                "name": "Forest Theme",
                "key": "forest_theme",
                "price": 30,
                "border": "#1B4332",
                "button": "#02960C",
                "hover": "#015606"
            },
            {
                "name": "Coffee Theme",
                "key": "coffee_theme",
                "price": 50,
                "border": "#3C2A21",
                "button": "#02960C",
                "hover": "#015606"
            },
            {
                "name": "Ocean Theme",
                "key": "ocean_theme",
                "price": 15,
                "border": "#0A2647",
                "button": "#02960C",
                "hover": "#015606"
            },
            {
                "name": "Golden Theme",
                "key": "golden_theme",
                "price": 80,
                "border": "#9D9200",
                "button": "#02960C",
                "hover": "#015606"
            }
        ]

        # Create Theme Cards
        self.theme_buttons = {}

        for index, theme in enumerate(themes):

            row = index // 2
            column = index % 2

            card = CTkFrame(
                self.themes_frame,
                height=250,
                corner_radius=25,
                border_width=3,
                border_color=theme["border"]
            )

            card.grid(
                row=row,
                column=column,
                padx=15,
                pady=15,
                sticky="nsew"
            )

            # Prevent card height from changing
            card.grid_propagate(False)

            # Theme Name
            CTkLabel(
                card,
                text=theme["name"],
                font=("Arial", 20, "bold"),
                text_color="#FFFFFF"
            ).pack(pady=(35, 20))

            # Theme Price
            price_text = (
                "Price: Free"
                if theme["price"] == 0
                else f"Price: {theme['price']} coins"
            )

            CTkLabel(
                card,
                text=price_text,
                font=("Arial", 16),
                text_color="#FFFFFF"
            ).pack(pady=15)

            # Buy / Equip Button
            button = CTkButton(
                card,
                text=self.get_theme_status(theme["key"]),
                fg_color=theme["button"],
                hover_color=theme["hover"],
                text_color="white",
                font=("Arial", 16, "bold"),
                corner_radius=25,
                command=lambda t=theme: self.proccess_Theme(
                    t["key"], t["price"]
                )
            )

            button.pack(pady=15)

            self.theme_buttons[theme["key"]] = button

        # Allow rows to have consistent spacing
        for row in range(3):
            self.themes_frame.grid_rowconfigure(row, weight=1)

    # Load Settings
    def load_settings(self):
        try:
            with open(self.settings_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return {"coins": 0}

    # Go Back
    def go_back(self):
        from screens.home import HomeScreen
        self.controller.show_frame(HomeScreen)

    # Get Theme Status
    def get_theme_status(self, theme_name):

        owned_themes = self.settings.get("Owned_themes", [])
        equipped_theme = self.settings.get(
            "Equipped_theme", "dark-blue"
        )

        if theme_name in owned_themes:
            if theme_name == equipped_theme:
                return "Equipped"

            return "Equip"

        return "Buy"

    # Update All Theme Buttons
    def update_buttons(self):

        for theme_name, button in self.theme_buttons.items():
            button.configure(
                text=self.get_theme_status(theme_name)
            )

    # Process Theme Purchase / Equip
    def proccess_Theme(self, theme_name, price):

        owned_themes = self.settings.get("Owned_themes", [])

        # Already Owned: Equip Theme
        if theme_name in owned_themes:

            self.controller.save_settings({
                "Equipped_theme": theme_name
            })

            self.settings = self.load_settings()

            self.controller.reload_theme()

            self.update_buttons()

        # Not Owned: Purchase Theme
        else:

            coins = self.settings.get("coins", 0)

            if coins >= price:

                complete_payment = messagebox.askyesno(
                    "Complete Payment Check",
                    f"Do you want to spend {price} coins for this theme?\n\n"
                    f"Your balance will change from {coins} "
                    f"to {coins - price} coins."
                )

                if complete_payment:

                    coins -= price
                    owned_themes.append(theme_name)

                    self.controller.save_settings({
                        "coins": coins,
                        "Owned_themes": owned_themes
                    })

                    self.settings = self.load_settings()

                    self.coins_label.configure(
                        text=f"{coins} coins"
                    )

                    self.controller.reload_theme()

                    self.update_buttons()

            else:

                messagebox.showerror(
                    "Not Enough Coins",
                    "You don't have enough coins to buy this theme. "
                    "Try to study harder!"
                )
