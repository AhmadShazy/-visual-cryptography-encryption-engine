import tkinter as tk
from tkinter import ttk

# Colors for Light Theme (Slate/Indigo/Sky Blue)
BG_DARK = "#F8FAFC"        # Main background (Slate-50)
CARD_BG = "#FFFFFF"        # Card background (White)
ALT_BG = "#F1F5F9"         # Alt / active highlight background (Slate-100)
CYAN_ACCENT = "#0EA5E9"    # Accent Sky Blue (highlights, cyan replacement)
PURPLE_ACCENT = "#4F46E5"  # Accent Indigo (encryption, primary buttons)
GREEN_ACCENT = "#10B981"   # Accent Emerald (success status)
RED_ACCENT = "#EF4444"     # Accent Red (decryption, errors)
ORANGE_ACCENT = "#F59E0B"  # Accent Amber (warning / processing)
TEXT_PRIMARY = "#0F172A"   # Primary text color (Slate-900)
TEXT_MUTED = "#64748B"     # Muted secondary text (Slate-500)
BORDER_COLOR = "#E2E8F0"   # Border separators (Slate-200)

# Fonts
FONT_FAMILY = "Segoe UI"
FONT_TITLE = (FONT_FAMILY, 22, "bold")
FONT_HEADING = (FONT_FAMILY, 14, "bold")
FONT_SUBHEADING = (FONT_FAMILY, 11, "bold")
FONT_BODY = (FONT_FAMILY, 10)
FONT_BODY_BOLD = (FONT_FAMILY, 10, "bold")
FONT_MONO = ("Courier New", 9)
FONT_MONO_BOLD = ("Courier New", 9, "bold")

def setup_ttk_styles():
    style = ttk.Style()
    
    # Use 'clam' style as base if available for better control on Windows/Linux
    if "clam" in style.theme_names():
        style.theme_use("clam")
        
    # Configure main background and panel structures
    style.configure(".", background=BG_DARK, foreground=TEXT_PRIMARY, font=FONT_BODY)
    
    # Configure Notebook (Tabs container)
    style.configure("TNotebook", background=BG_DARK, borderwidth=0, padding=0)
    style.configure("TNotebook.Tab", 
                    background=CARD_BG, 
                    foreground=TEXT_MUTED, 
                    padding=[20, 8], 
                    font=(FONT_FAMILY, 11, "bold"), 
                    borderwidth=1, 
                    bordercolor=BORDER_COLOR)
    
    style.map("TNotebook.Tab",
              background=[("selected", ALT_BG), ("active", ALT_BG)],
              foreground=[("selected", PURPLE_ACCENT), ("active", PURPLE_ACCENT)],
              focuscolor=[("selected", "flat")])
              
    # Configure Frame style
    style.configure("TFrame", background=BG_DARK)
    style.configure("Card.TFrame", background=CARD_BG, borderwidth=1, relief="solid")
    
    # Configure Separator
    style.configure("TSeparator", background=BORDER_COLOR)
    
    # Label styling
    style.configure("TLabel", background=BG_DARK, foreground=TEXT_PRIMARY)
    style.configure("Muted.TLabel", background=BG_DARK, foreground=TEXT_MUTED)
    style.configure("Card.TLabel", background=CARD_BG, foreground=TEXT_PRIMARY)
    style.configure("CardMuted.TLabel", background=CARD_BG, foreground=TEXT_MUTED)
    
    # Button styling (fallback)
    style.configure("TButton", 
                    background=PURPLE_ACCENT, 
                    foreground="#FFFFFF",
                    font=FONT_BODY_BOLD, 
                    borderwidth=0, 
                    padding=[12, 6])
    style.map("TButton",
              background=[("active", ALT_BG)],
              foreground=[("active", TEXT_PRIMARY)])
              
    # Scrollbars
    style.configure("TScrollbar", 
                    troughcolor=BG_DARK, 
                    background=ALT_BG, 
                    arrowcolor=PURPLE_ACCENT, 
                    borderwidth=0)
