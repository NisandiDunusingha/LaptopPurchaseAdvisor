
import customtkinter as ctk
from tkinter import messagebox

# ==========================================
# APPLICATION SETTINGS
# ==========================================

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

BG = ("#EDF3FA", "#0B1120")
PANEL = ("#FFFFFF", "#111C30")
CARD = ("#F1F5F9", "#17243B")
TEXT = ("#0F172A", "#F8FAFC")
MUTED = ("#64748B", "#94A3B8")
ACCENT = "#0284C7"
HOVER = "#0369A1"
BORDER = ("#DCE5EF", "#24334B")


class LaptopAdvisor(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("LaptopAdvisor | Smart Purchase Assistant")
        self.geometry("1200x800")
        self.minsize(950, 650)
        self.configure(fg_color=BG)

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.result_labels = {}

        self.create_sidebar()
        self.create_dashboard()

    # ======================================
    # SIDEBAR
    # ======================================

    def create_sidebar(self):

        sidebar = ctk.CTkFrame(
            self,
            width=220,
            corner_radius=0,
            fg_color=PANEL
        )
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)

        ctk.CTkLabel(
            sidebar,
            text="LAPTOP",
            font=("Segoe UI", 27, "bold"),
            text_color=ACCENT
        ).pack(pady=(35, 0))

        ctk.CTkLabel(
            sidebar,
            text="ADVISOR",
            font=("Segoe UI", 24, "bold"),
            text_color=TEXT
        ).pack()

        ctk.CTkLabel(
            sidebar,
            text="SMART PURCHASE SYSTEM",
            font=("Segoe UI", 10),
            text_color=MUTED
        ).pack(pady=(5, 35))

        ctk.CTkLabel(
            sidebar,
            text="WORKSPACE",
            font=("Segoe UI", 11, "bold"),
            text_color=MUTED
        ).pack(anchor="w", padx=25, pady=10)

        ctk.CTkButton(
            sidebar,
            text="Dashboard",
            height=45,
            corner_radius=10,
            fg_color=ACCENT,
            hover_color=HOVER,
            anchor="w",
            command=self.show_dashboard
        ).pack(fill="x", padx=15, pady=5)

        ctk.CTkButton(
            sidebar,
            text="Reset Preferences",
            height=45,
            corner_radius=10,
            fg_color="transparent",
            hover_color=CARD,
            text_color=TEXT,
            anchor="w",
            command=self.reset
        ).pack(fill="x", padx=15, pady=5)

        ctk.CTkButton(
            sidebar,
            text="About Application",
            height=45,
            corner_radius=10,
            fg_color="transparent",
            hover_color=CARD,
            text_color=TEXT,
            anchor="w",
            command=self.show_about
        ).pack(fill="x", padx=15, pady=5)

        bottom = ctk.CTkFrame(
            sidebar,
            fg_color="transparent"
        )
        bottom.pack(side="bottom", fill="x", padx=20, pady=25)

        ctk.CTkLabel(
            bottom,
            text="Appearance",
            text_color=MUTED,
            font=("Segoe UI", 12)
        ).pack(anchor="w", pady=8)

        self.theme_menu = ctk.CTkOptionMenu(
            bottom,
            values=["Dark", "Light", "System"],
            command=self.change_theme,
            fg_color=ACCENT,
            button_color=HOVER
        )
        self.theme_menu.pack(fill="x")
        self.theme_menu.set("Dark")

        ctk.CTkLabel(
            bottom,
            text="LaptopAdvisor v1.0",
            text_color=MUTED,
            font=("Segoe UI", 11)
        ).pack(pady=(25, 0))

    # ======================================
    # MAIN DASHBOARD
    # ======================================

    def create_dashboard(self):

        self.dashboard = ctk.CTkScrollableFrame(
            self,
            fg_color=BG,
            corner_radius=0
        )
        self.dashboard.grid(
            row=0, column=1,
            sticky="nsew",
            padx=15, pady=15
        )

        self.dashboard.grid_columnconfigure(0, weight=1)
        self.dashboard.grid_columnconfigure(1, weight=1)

        # Header
        header = ctk.CTkFrame(
            self.dashboard,
            fg_color="transparent"
        )
        header.grid(
            row=0, column=0,
            columnspan=2,
            sticky="ew", padx=10, pady=10
        )

        ctk.CTkLabel(
            header,
            text="Dashboard",
            font=("Segoe UI", 29, "bold"),
            text_color=TEXT
        ).pack(anchor="w")

        ctk.CTkLabel(
            header,
            text="Your intelligent laptop selection assistant",
            font=("Segoe UI", 13),
            text_color=MUTED
        ).pack(anchor="w")

        # Welcome banner
        banner = ctk.CTkFrame(
            self.dashboard,
            fg_color=("#DBEAFE", "#172B4D"),
            corner_radius=18
        )
        banner.grid(
            row=1, column=0,
            columnspan=2,
            sticky="ew", padx=10, pady=12
        )

        ctk.CTkLabel(
            banner,
            text="SMARTER TECHNOLOGY CHOICES",
            font=("Segoe UI", 11, "bold"),
            text_color=("#0369A1", "#38BDF8")
        ).pack(anchor="w", padx=25, pady=(25, 5))

        ctk.CTkLabel(
            banner,
            text="Find your perfect laptop.",
            font=("Segoe UI", 30, "bold"),
            text_color=TEXT
        ).pack(anchor="w", padx=25)

        ctk.CTkLabel(
            banner,
            text="Discover the right specifications for your needs.",
            font=("Segoe UI", 13),
            text_color=MUTED
        ).pack(anchor="w", padx=25, pady=(8, 25))

        # Preferences panel
        form = ctk.CTkFrame(
            self.dashboard,
            fg_color=PANEL,
            corner_radius=16,
            border_width=1,
            border_color=BORDER
        )
        form.grid(
            row=2, column=0,
            sticky="nsew", padx=10, pady=10
        )

        ctk.CTkLabel(
            form,
            text="Your Preferences",
            font=("Segoe UI", 21, "bold"),
            text_color=TEXT
        ).pack(anchor="w", padx=25, pady=(25, 5))

        ctk.CTkLabel(
            form,
            text="Tell us what you need from your laptop.",
            text_color=MUTED
        ).pack(anchor="w", padx=25, pady=(0, 15))

        self.usage = self.create_dropdown(
            form,
            "01  Primary Usage",
            [
                "Select usage",
                "Studying",
                "Office Work",
                "Programming",
                "Gaming",
                "Graphic Design"
            ]
        )

        self.budget = self.create_dropdown(
            form,
            "02  Budget Level",
            ["Select budget", "Low", "Medium", "High"]
        )

        self.portability = self.create_dropdown(
            form,
            "03  Portability",
            ["Select portability", "High", "Medium", "Low"]
        )

        ctk.CTkButton(
            form,
            text="Find My Laptop",
            height=48,
            corner_radius=12,
            fg_color=ACCENT,
            hover_color=HOVER,
            font=("Segoe UI", 15, "bold"),
            command=self.recommend
        ).pack(fill="x", padx=25, pady=(25, 10))

        ctk.CTkButton(
            form,
            text="Reset Preferences",
            height=40,
            corner_radius=10,
            fg_color="transparent",
            border_width=1,
            border_color=BORDER,
            text_color=TEXT,
            hover_color=CARD,
            command=self.reset
        ).pack(fill="x", padx=25, pady=(0, 25))

        # Recommendation panel
        results = ctk.CTkFrame(
            self.dashboard,
            fg_color=PANEL,
            corner_radius=16,
            border_width=1,
            border_color=BORDER
        )
        results.grid(
            row=2, column=1,
            sticky="nsew", padx=10, pady=10
        )

        results.grid_columnconfigure(0, weight=1)
        results.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            results,
            text="Your Recommendation",
            font=("Segoe UI", 21, "bold"),
            text_color=TEXT
        ).grid(
            row=0, column=0,
            columnspan=2,
            sticky="w", padx=20, pady=(25, 5)
        )

        ctk.CTkLabel(
            results,
            text="Personalized hardware specifications",
            text_color=MUTED
        ).grid(
            row=1, column=0,
            columnspan=2,
            sticky="w", padx=20, pady=(0, 15)
        )

        self.create_spec_card(
            results, "CPU", "Processor", 2, 0
        )
        self.create_spec_card(
            results, "RAM", "Memory", 2, 1
        )
        self.create_spec_card(
            results, "SSD", "Storage", 3, 0
        )
        self.create_spec_card(
            results, "GPU", "Graphics", 3, 1
        )

        self.status = ctk.CTkLabel(
            results,
            text="Complete your preferences to get started.",
            font=("Segoe UI", 12),
            text_color=MUTED,
            wraplength=320
        )
        self.status.grid(
            row=4, column=0,
            columnspan=2,
            padx=20, pady=25
        )

        # Footer
        ctk.CTkLabel(
            self.dashboard,
            text="Laptop Purchase Advisor  |  Prolog Expert System",
            font=("Segoe UI", 11),
            text_color=MUTED
        ).grid(
            row=3, column=0,
            columnspan=2, pady=15
        )

    # ======================================
    # REUSABLE UI COMPONENTS
    # ======================================

    def create_dropdown(self, parent, label, options):

        ctk.CTkLabel(
            parent,
            text=label,
            font=("Segoe UI", 13, "bold"),
            text_color=TEXT
        ).pack(anchor="w", padx=25, pady=(12, 7))

        dropdown = ctk.CTkComboBox(
            parent,
            values=options,
            height=43,
            corner_radius=9,
            border_width=1,
            border_color=BORDER,
            fg_color=CARD,
            text_color=TEXT,
            button_color=ACCENT,
            button_hover_color=HOVER,
            state="readonly",
            font=("Segoe UI", 13)
        )
        dropdown.pack(fill="x", padx=25, pady=(0, 8))
        dropdown.set(options[0])

        return dropdown

    def create_spec_card(
        self, parent, code, title, row, column
    ):

        card = ctk.CTkFrame(
            parent,
            fg_color=CARD,
            corner_radius=13
        )
        card.grid(
            row=row, column=column,
            sticky="nsew", padx=10, pady=8
        )

        ctk.CTkLabel(
            card,
            text=code,
            font=("Segoe UI", 15, "bold"),
            text_color=("#0369A1", "#38BDF8")
        ).pack(anchor="w", padx=15, pady=(15, 3))

        ctk.CTkLabel(
            card,
            text=title,
            font=("Segoe UI", 12),
            text_color=MUTED
        ).pack(anchor="w", padx=15)

        value = ctk.CTkLabel(
            card,
            text="--",
            font=("Segoe UI", 19, "bold"),
            text_color=TEXT,
            wraplength=140
        )
        value.pack(anchor="w", padx=15, pady=(8, 18))

        self.result_labels[code] = value

    # ======================================
    # APPLICATION FUNCTIONS
    # ======================================

    def change_theme(self, mode):
        ctk.set_appearance_mode(mode.lower())

    def show_dashboard(self):
        self.dashboard.focus_set()

    def recommend(self):

        usage = self.usage.get()
        budget = self.budget.get()
        portability = self.portability.get()

        if any(
            value.startswith("Select")
            for value in [usage, budget, portability]
        ):
            self.status.configure(
                text="Please complete all three preferences.",
                text_color="#EF4444"
            )
            return

        # Prolog integration will be connected here.
        # No recommendation rules are invented in the GUI.

        self.status.configure(
            text=(
                "Preferences validated successfully.\n"
                "Awaiting Prolog recommendation engine."
            ),
            text_color=("#15803D", "#4ADE80")
        )

    def display_recommendation(self, specifications):
        """Display results received from the Prolog engine."""

        for key, label in self.result_labels.items():
            label.configure(
                text=str(specifications.get(key, "--"))
            )

        self.status.configure(
            text="Your personalized recommendation is ready.",
            text_color=("#15803D", "#4ADE80")
        )

    def reset(self):

        self.usage.set("Select usage")
        self.budget.set("Select budget")
        self.portability.set("Select portability")

        for label in self.result_labels.values():
            label.configure(text="--")

        self.status.configure(
            text="Complete your preferences to get started.",
            text_color=MUTED
        )

    def show_about(self):

        messagebox.showinfo(
            "About LaptopAdvisor",
            "Laptop Purchase Advisor\n\n"
            "An intelligent laptop specification advisor.\n\n"
            "Interface: Python & CustomTkinter\n"
            "Expert System: SWI-Prolog\n\n"
            "Version 1.0"
        )


# ==========================================
# START APPLICATION
# ==========================================

if __name__ == "__main__":
    app = LaptopAdvisor()
    app.mainloop()
