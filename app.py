"""Premium LaptopAdvisor GUI. No laptop recommendation rules are implemented here."""
from pathlib import Path
from collections.abc import Mapping
import argparse
from queue import Queue, Empty
from threading import Thread
from prolog_bridge import parse_preferences, query_prolog, PrologError
import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk
from PIL import Image

BASE = Path(__file__).resolve().parent
ASSETS = BASE / "assets"
BG = ("#EAF0F7", "#091322")
PANEL = ("#FFFFFF", "#111E30")
CARD = ("#F1F6FC", "#172A42")
TEXT = ("#10243D", "#F2F7FF")
MUTED = ("#475D77", "#A9BCD4")
BORDER = ("#D6E3F1", "#28415D")
ACCENT = ("#075DA8", "#0879C8")
HOVER = ("#064C8A", "#0968AC")
ICON = ("#075DA8", "#5CCBFF")
ERROR = ("#B42318", "#FF9A91")
SUCCESS = ("#176B43", "#79E1A9")
OPTIONS = {
    "usage": ("Select usage", "Studying", "Office Work", "Programming", "Gaming", "Graphic Design"),
    "portability": ("Select portability", "Yes", "No"),
}
SPECS = (("CPU", "Processor", "cpu"), ("RAM", "Memory", "ram"),
         ("SSD", "Storage", "ssd"), ("GPU", "Graphics", "gpu"))


def validate_preferences(values):
    try:
        parse_preferences(values.get("usage"), values.get("budget"), values.get("portability"))
    except ValueError:
        return False
    return True


def format_specifications(specifications):
    """Accept CPU, RAM, SSD and GPU keys; absent or empty values show a dash."""
    if not isinstance(specifications, Mapping):
        raise TypeError("Recommendation must be a mapping with CPU, RAM, SSD and GPU keys.")
    return {key: "—" if specifications.get(key) is None or str(specifications.get(key, "")).strip() == ""
            else str(specifications[key]) for key, _, _ in SPECS}


class LaptopAdvisor(ctk.CTk):
    def __init__(self, recommendation_provider=None, demo=False):
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        super().__init__()
        self.title("LaptopAdvisor 2.0 | Premium Edition")
        self.geometry("1200x780")
        self.minsize(900, 620)
        self.configure(fg_color=BG)
        self.provider = recommendation_provider if recommendation_provider is not None else query_prolog
        self.requests = Queue()
        self.request_id = 0
        self.is_busy = False
        self.demo = demo
        self.result_labels = {}
        self.fields = {}
        self.images = {}
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.protocol("WM_DELETE_WINDOW", self.destroy)
        try:
            self.iconbitmap(str(ASSETS / "app.ico"))
        except tk.TclError:
            pass
        self.create_sidebar()
        self.create_dashboard()
        self.reset()
        self.budget_var.trace_add("write", self.preference_changed)
        self.after(80, self.poll_results)

    def image(self, name, size):
        key = name, size
        if key not in self.images:
            if name in ("logo", "laptop"):
                with Image.open(ASSETS / (name + ".png")) as src:
                    light = src.convert("RGBA")
                dark = light
            else:
                with Image.open(ASSETS / (name + "_light.png")) as src:
                    light = src.convert("RGBA")
                with Image.open(ASSETS / (name + "_dark.png")) as src:
                    dark = src.convert("RGBA")
            self.images[key] = ctk.CTkImage(light_image=light, dark_image=dark, size=size)
        return self.images[key]

    def label(self, parent, text, size=13, bold=False, color=TEXT, **kwargs):
        return ctk.CTkLabel(parent, text=text, text_color=color,
                            font=("Segoe UI", size, "bold" if bold else "normal"), **kwargs)

    def create_sidebar(self):
        side = ctk.CTkFrame(self, width=208, corner_radius=0, fg_color=PANEL)
        side.grid(row=0, column=0, sticky="nsew")
        side.grid_propagate(False)
        brand = ctk.CTkFrame(side, fg_color="transparent")
        brand.pack(fill="x", padx=18, pady=(30, 28))
        ctk.CTkLabel(brand, text="", image=self.image("logo", (46, 46))).pack(anchor="w")
        self.label(brand, "LaptopAdvisor", 20, True).pack(anchor="w", pady=(10, 0))
        self.label(brand, "Premium Edition", 12, color=MUTED).pack(anchor="w")
        for title, icon, action, selected in [
            ("Dashboard", "dashboard", self.show_dashboard, True),
            ("Reset preferences", "reset", self.reset, False),
            ("About", "info", self.show_about, False),
        ]:
            button = ctk.CTkButton(side, text=title, image=self.image(icon, (20, 20)),
                compound="left", anchor="w", height=44, corner_radius=10,
                fg_color=CARD if selected else "transparent", hover_color=BORDER,
                text_color=TEXT, font=("Segoe UI", 13, "bold" if selected else "normal"),
                command=action)
            button.pack(fill="x", padx=12, pady=4)
        bottom = ctk.CTkFrame(side, fg_color="transparent")
        bottom.pack(side="bottom", fill="x", padx=16, pady=24)
        self.label(bottom, "Appearance", 12, True, MUTED).pack(anchor="w", pady=(0, 8))
        self.theme_menu = ctk.CTkOptionMenu(bottom, values=["Dark", "Light", "System"],
            height=38, fg_color=ACCENT, button_color=HOVER, button_hover_color=HOVER,
            text_color="#FFFFFF", command=self.change_theme)
        self.theme_menu.pack(fill="x")
        self.theme_menu.set("Dark")
        self.label(bottom, "Version 2.0", 11, color=MUTED).pack(anchor="w", pady=(18, 0))

    def create_dashboard(self):
        self.dashboard = ctk.CTkScrollableFrame(self, fg_color=BG, corner_radius=0)
        self.dashboard.grid(row=0, column=1, sticky="nsew", padx=18, pady=14)
        self.dashboard.grid_columnconfigure((0, 1), weight=1, uniform="main")
        header = ctk.CTkFrame(self.dashboard, fg_color="transparent")
        header.grid(row=0, column=0, columnspan=2, sticky="ew", padx=6, pady=(0, 14))
        self.label(header, "Laptop finder", 28, True).pack(anchor="w")
        self.label(header, "Choose your needs. Compare the recommended hardware.", 13,
                   color=MUTED).pack(anchor="w")
        banner = ctk.CTkFrame(self.dashboard, fg_color=("#DCEEFF", "#132C49"),
                              corner_radius=18)
        banner.grid(row=1, column=0, columnspan=2, sticky="ew", padx=6, pady=(0, 16))
        banner.grid_columnconfigure(0, weight=1)
        text_area = ctk.CTkFrame(banner, fg_color="transparent")
        text_area.grid(row=0, column=0, sticky="w", padx=22, pady=22)
        self.label(text_area, "Find the right laptop\nfor your next move.", 27, True,
                   justify="left").pack(anchor="w")
        self.label(text_area, "Personalized specifications for your\nusage, budget and mobility.",
                   13, color=MUTED, justify="left").pack(anchor="w", pady=(10, 0))
        self.hero = ctk.CTkLabel(banner, text="", image=self.image("laptop", (245, 138)))
        self.hero.grid(row=0, column=1, padx=(0, 14), pady=8, sticky="e")
        form = ctk.CTkFrame(self.dashboard, fg_color=PANEL, corner_radius=16,
                            border_width=1, border_color=BORDER)
        form.grid(row=2, column=0, sticky="nsew", padx=6)
        self.label(form, "Your preferences", 20, True).pack(anchor="w", padx=20, pady=(22, 4))
        self.label(form, "Choose usage, enter a budget, and select portability.", 12, color=MUTED).pack(anchor="w", padx=20)
        self.fields["usage"] = self.create_dropdown(form, "Primary usage", OPTIONS["usage"])
        self.label(form, "Budget amount", 13, True).pack(anchor="w", padx=20, pady=(13, 5))
        self.budget_var = tk.StringVar(value="")
        self.fields["budget"] = ctk.CTkEntry(form, textvariable=self.budget_var, height=40,
            corner_radius=9, fg_color=CARD, border_color=BORDER, text_color=TEXT,
            font=("Segoe UI", 13))
        self.fields["budget"].pack(fill="x", padx=20)
        self.label(form, "Enter a whole number, e.g. 200000.", 11, color=MUTED).pack(anchor="w", padx=20)
        self.fields["portability"] = self.create_dropdown(form, "Is portability important?", OPTIONS["portability"])
        self.usage = self.fields["usage"]
        self.budget = self.fields["budget"]
        self.portability = self.fields["portability"]
        self.find_button = ctk.CTkButton(form, text="Find my laptop", height=44,
            corner_radius=10, fg_color=ACCENT, hover_color=HOVER, text_color="#FFFFFF",
            font=("Segoe UI", 14, "bold"), command=self.recommend)
        self.find_button.pack(fill="x", padx=20, pady=(20, 8))
        ctk.CTkButton(form, text="Reset", height=37, corner_radius=10,
            fg_color="transparent", hover_color=CARD, border_width=1,
            border_color=BORDER, text_color=TEXT, command=self.reset).pack(
                fill="x", padx=20, pady=(0, 20))
        results = ctk.CTkFrame(self.dashboard, fg_color=PANEL, corner_radius=16,
                              border_width=1, border_color=BORDER)
        results.grid(row=2, column=1, sticky="nsew", padx=6)
        results.grid_columnconfigure((0, 1), weight=1, uniform="spec")
        self.label(results, "Your recommendation", 20, True).grid(
            row=0, column=0, columnspan=2, sticky="w", padx=18, pady=(22, 4))
        self.label(results, "Recommended hardware", 12, color=MUTED).grid(
            row=1, column=0, columnspan=2, sticky="w", padx=18, pady=(0, 12))
        for i, (code, title, icon) in enumerate(SPECS):
            self.create_spec_card(results, code, title, icon, 2 + i // 2, i % 2)
        self.status = self.label(results, "", 12, color=MUTED, wraplength=280,
                                 justify="left", anchor="w")
        self.status.grid(row=4, column=0, columnspan=2, sticky="ew", padx=18, pady=(14, 20))
        self.footer = self.label(self.dashboard, "Laptop Purchase Advisor  ·  SWI-Prolog expert system",
                                 11, color=MUTED)
        self.footer.grid(row=3, column=0, columnspan=2, pady=18)
        # Adapt to the available dashboard area, including result text wrapping.
        self.dashboard.bind("<Configure>", self.resize_dashboard, add="+")
        self.form, self.results = form, results
        self.stacked = False
        self.after(150, self.resize_dashboard)

    def resize_dashboard(self, event=None):
        if not hasattr(self, "form"):
            return
        # winfo_width() is in physical pixels; CTk wraplength is in
        # logical units. Convert before computing widths (e.g. Windows 125%).
        scale = self.hero._get_widget_scaling()
        width = self.dashboard.winfo_width() / scale
        if width < 100:
            return
        stacked = width < 740
        if stacked != self.stacked:
            self.stacked = stacked
            self.form.grid_configure(columnspan=2 if stacked else 1)
            self.results.grid_configure(row=3 if stacked else 2, column=0 if stacked else 1,
                columnspan=2 if stacked else 1, pady=(12, 0) if stacked else 0)
            self.footer.grid_configure(row=4 if stacked else 3)
        hero_size = (180, 101) if width < 740 else (245, 138)
        self.hero.configure(image=self.image("laptop", hero_size))
        panel_width = width if stacked else width / 2
        self.status.configure(wraplength=max(100, int(panel_width - 65)))
        # Reserve room for panel/card margins, text padding, and a safety gap.
        # The label can expand vertically when the recommendation wraps.
        for label in self.result_labels.values():
            label.configure(wraplength=max(60, int(panel_width / 2 - 58)))

    def create_dropdown(self, parent, label, choices):
        self.label(parent, label, 13, True).pack(anchor="w", padx=20, pady=(13, 5))
        box = ctk.CTkComboBox(parent, values=list(choices), state="readonly", height=40,
            corner_radius=9, fg_color=CARD, border_color=BORDER, text_color=TEXT,
            button_color=ACCENT, button_hover_color=HOVER,
            dropdown_fg_color=PANEL, dropdown_text_color=TEXT, dropdown_hover_color=CARD,
            font=("Segoe UI", 13), command=self.preference_changed)
        box.pack(fill="x", padx=20)
        box.set(choices[0])
        return box

    def create_spec_card(self, parent, code, title, icon, row, column):
        card = ctk.CTkFrame(parent, fg_color=CARD, corner_radius=12)
        card.grid(row=row, column=column, sticky="nsew", padx=7, pady=7)
        ctk.CTkLabel(card, text="", image=self.image(icon, (29, 29))).pack(
            anchor="w", padx=12, pady=(13, 2))
        self.label(card, title, 12, color=MUTED).pack(anchor="w", padx=12)
        value = self.label(card, "—", 16, True, wraplength=120,
                           justify="left", anchor="w")
        value.pack(fill="x", anchor="w", padx=12, pady=(6, 13))
        self.result_labels[code] = value

    def change_theme(self, mode):
        ctk.set_appearance_mode(mode.lower())

    def show_dashboard(self):
        # Both preferences and results remain visible on the dashboard.
        self.dashboard.focus_set()

    def clear_results(self):
        for label in self.result_labels.values():
            label.configure(text="—")

    def invalidate_request(self):
        self.request_id += 1
        self.is_busy = False
        self.find_button.configure(state="normal", text="Find my laptop")

    def preference_changed(self, *_args):
        self.invalidate_request()
        self.clear_results()
        self.status.configure(text="Preferences changed. Select Find my laptop to continue.",
                              text_color=MUTED)

    def recommend(self):
        if self.is_busy:
            return
        self.clear_results()
        values = {key: field.get() for key, field in self.fields.items()}
        args = (values["usage"], values["budget"], values["portability"])
        try:
            parse_preferences(*args)
        except ValueError as exc:
            self.status.configure(text=str(exc), text_color=ERROR)
            return
        if self.demo:
            self.display_recommendation({key: "Sample " + key for key, _, _ in SPECS})
            self.status.configure(text="DEMO ONLY — example card labels, not real recommendations.",
                                  text_color=ICON)
            return
        self.request_id += 1
        request_id = self.request_id
        self.is_busy = True
        self.find_button.configure(state="disabled", text="Finding recommendation...")
        self.status.configure(text="Checking your preferences with Prolog...", text_color=ICON)
        Thread(target=self.run_provider, args=(request_id, args), daemon=True).start()

    def run_provider(self, request_id, args):
        # Worker never interacts with Tk widgets.
        try:
            result = self.provider(*args)
            self.requests.put((request_id, result, None))
        except Exception as exc:
            self.requests.put((request_id, None, exc))

    def poll_results(self):
        while True:
            try:
                request_id, result, exc = self.requests.get_nowait()
            except Empty:
                break
            if request_id != self.request_id:
                continue
            self.is_busy = False
            self.find_button.configure(state="normal", text="Find my laptop")
            if exc is not None:
                print(f"Recommendation error: {exc}")
                message = str(exc) if isinstance(exc, PrologError) else "Could not retrieve a recommendation. See terminal for details."
                # Keep long diagnostic messages in terminal, not in the cards.
                self.status.configure(text=message.splitlines()[0][:220], text_color=ERROR)
                continue
            try:
                self.display_response(result)
            except (TypeError, KeyError, ValueError) as exc:
                print(f"Invalid recommendation: {exc}")
                self.status.configure(text="Unexpected recommendation format. See terminal for details.", text_color=ERROR)
        self.after(80, self.poll_results)

    def display_response(self, response):
        if not isinstance(response, Mapping):
            raise TypeError("Expected a recommendation mapping.")
        status = response.get("status")
        if status == "ok":
            self.display_recommendation({"CPU": response["cpu"], "RAM": response["ram"],
                                         "SSD": response["storage"], "GPU": response["gpu"]})
            category = str(response["class"]).replace("_", " ").title()
            self.status.configure(text=f"Recommended class: {category}  |  Rule: {str(response['rule']).upper()}",
                                  text_color=SUCCESS)
        elif status == "warning":
            self.clear_results()
            reason = str(response.get("reason", "warning"))
            message = ("Your budget is too low for the selected usage."
                       if reason == "budget_too_low" else reason.replace("_", " ").capitalize())
            self.status.configure(text=f"{message} Rule: {str(response.get('rule', '')).upper()}",
                                  text_color=ERROR)
        elif status == "invalid_input":
            self.clear_results()
            self.status.configure(text="Prolog rejected the inputs. Check your preferences.", text_color=ERROR)
        elif status is None:
            # Retain the original GUI integration method for a custom provider.
            self.display_recommendation(response)
        else:
            raise ValueError("Unrecognized status.")

    def display_recommendation(self, specifications):
        """Existing integration method. Call on the GUI thread with CPU/RAM/SSD/GPU mapping."""
        values = format_specifications(specifications)
        for key, value in values.items():
            self.result_labels[key].configure(text=value)
        self.status.configure(
            text="Your personalized recommendation is ready." if all(v != "—" for v in values.values())
            else "Recommendation received. Some specifications are unavailable.",
            text_color=SUCCESS if all(v != "—" for v in values.values()) else MUTED)

    def reset(self):
        self.invalidate_request()
        for key in ("usage", "portability"):
            self.fields[key].set(OPTIONS[key][0])
        self.budget_var.set("")
        self.clear_results()
        self.status.configure(text="Demo mode: sample labels only." if self.demo else
                              "Complete your preferences to get started.", text_color=MUTED)

    def show_about(self):
        messagebox.showinfo("About LaptopAdvisor",
            "LaptopAdvisor 2.0 — Premium Edition\n\n"
            "Python / CustomTkinter interface for a SWI-Prolog expert system.\n"
            "Recommendation rules are maintained separately by the project team.\n\n"
            "Demo mode: " + ("on" if self.demo else "off"), parent=self)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="LaptopAdvisor Premium GUI")
    parser.add_argument("--demo", action="store_true", help="Show clearly labelled sample results")
    args = parser.parse_args()
    LaptopAdvisor(demo=args.demo).mainloop()
