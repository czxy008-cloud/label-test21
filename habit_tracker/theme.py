from typing import Dict, Any


LIGHT_THEME = {
    "name": "light",
    "bg": "#FAFAFA",
    "bg_secondary": "#FFFFFF",
    "bg_tertiary": "#F5F5F5",
    "bg_card": "#FFFFFF",
    "bg_input": "#FFFFFF",
    "text": "#212121",
    "text_secondary": "#616161",
    "text_hint": "#9E9E9E",
    "border": "#E0E0E0",
    "border_focus": "#4CAF50",
    "accent": "#4CAF50",
    "accent_hover": "#43A047",
    "accent_light": "#E8F5E9",
    "danger": "#F44336",
    "danger_light": "#FFEBEE",
    "warning": "#FF9800",
    "info": "#2196F3",
    "success": "#4CAF50",
    "calendar_checked": "#4CAF50",
    "calendar_checked_text": "#FFFFFF",
    "calendar_today": "#FFC107",
    "calendar_future": "#E0E0E0",
    "calendar_weekend": "#FAFAFA",
    "shadow": "#00000020",
}

DARK_THEME = {
    "name": "dark",
    "bg": "#121212",
    "bg_secondary": "#1E1E1E",
    "bg_tertiary": "#2C2C2C",
    "bg_card": "#1E1E1E",
    "bg_input": "#2C2C2C",
    "text": "#E0E0E0",
    "text_secondary": "#B0B0B0",
    "text_hint": "#757575",
    "border": "#424242",
    "border_focus": "#66BB6A",
    "accent": "#66BB6A",
    "accent_hover": "#81C784",
    "accent_light": "#2E4A2E",
    "danger": "#EF5350",
    "danger_light": "#3E1E1E",
    "warning": "#FFB74D",
    "info": "#64B5F6",
    "success": "#66BB6A",
    "calendar_checked": "#66BB6A",
    "calendar_checked_text": "#121212",
    "calendar_today": "#FFB74D",
    "calendar_future": "#2C2C2C",
    "calendar_weekend": "#1A1A1A",
    "shadow": "#00000040",
}


class ThemeManager:
    def __init__(self):
        self._current = "light"
        self._callbacks = []

    def get_theme(self, name: str = None) -> Dict[str, Any]:
        theme_name = name or self._current
        return DARK_THEME if theme_name == "dark" else LIGHT_THEME

    def current(self) -> Dict[str, Any]:
        return self.get_theme(self._current)

    @property
    def name(self) -> str:
        return self._current

    def set_theme(self, name: str):
        self._current = name
        for cb in self._callbacks:
            try:
                cb(self.current())
            except Exception:
                pass

    def toggle(self):
        self.set_theme("dark" if self._current == "light" else "light")

    def on_change(self, callback):
        self._callbacks.append(callback)

    def remove_callback(self, callback):
        if callback in self._callbacks:
            self._callbacks.remove(callback)