
import tkinter as tk
from tkinter import ttk

root = tk.Tk()
root.title("Laptop Purchase Advisor")
root.geometry("850x650")
root.configure(bg="#0F172A")

style = ttk.Style()
style.theme_use("clam")

style.configure(
    "TCombobox",
    padding=10,
    fieldbackground="#F1F5F9",
    font=("Segoe UI", 12)
)

# Header
tk.Label(
    root,
    text="LAPTOP ADVISOR",
    font=("Segoe UI", 30, "bold"),
    bg="#0F172A",
    fg="#38BDF8"
).pack(pady=(30, 5))

tk.Label(
    root,
    text="Find the perfect laptop for your lifestyle",
    font=("Segoe UI", 12),
    bg="#0F172A",
    fg="#94A3B8"
).pack(pady=(0, 25))

# Main panel
panel = tk.Frame(root, bg="#1E293B", padx=35, pady=25)
panel.pack(fill="x", padx=70)

def create_dropdown(label, options):
    tk.Label(
        panel,
        text=label,
        font=("Segoe UI", 12, "bold"),
        bg="#1E293B",
        fg="#E2E8F0"
    ).pack(anchor="w", pady=(10, 5))

    dropdown = ttk.Combobox(
        panel,
        values=options,
        state="readonly",
        font=("Segoe UI", 11)
    )
    dropdown.pack(fill="x", pady=(0, 10))
    dropdown.current(0)
    return dropdown

usage = create_dropdown(
    "Primary Usage",
    ["Select usage", "Studying", "Office Work",
     "Programming", "Gaming", "Graphic Design"]
)

budget = create_dropdown(
    "Budget",
    ["Select budget", "Low", "Medium", "High"]
)

portability = create_dropdown(
    "Portability",
    ["Select portability", "High", "Medium", "Low"]
)

def recommend():
    if any(box.current() == 0 for box in
           [usage, budget, portability]):
        result.config(text="Please select all your preferences.")
    else:
        result.config(
            text="Preferences received!\n"
                 "Recommendation engine coming soon."
        )

tk.Button(
    panel,
    text="FIND MY LAPTOP",
    font=("Segoe UI", 12, "bold"),
    bg="#38BDF8",
    fg="#0F172A",
    activebackground="#7DD3FC",
    relief="flat",
    cursor="hand2",
    pady=12,
    command=recommend
).pack(fill="x", pady=(20, 5))

result = tk.Label(
    root,
    text="Your personalized recommendation will appear here.",
    font=("Segoe UI", 11),
    bg="#0F172A",
    fg="#CBD5E1",
    wraplength=650
)
result.pack(pady=25)

root.mainloop()
