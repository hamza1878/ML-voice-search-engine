"""
MOVIROO — Normalisation
Maps et fonctions pour normaliser date, heure, lieu.
"""

import re
from datetime import date, timedelta

# ─── Maps ────────────────────────────────────────────────────

DATE_MAP = {
    # TN
    "lyoum": "today", "lioum": "today", "tawwa": "now", "tawwali": "now",
    "ghodwa": "tomorrow", "ghodoa": "tomorrow",
    "ba3d ghodwa": "day_after_tomorrow",
    "el-jemaa": "friday", "jemaa": "friday", "el-jemaa el-jaya": "next_friday",
    "el-khamis": "thursday", "khamis": "thursday",
    "el-ahad": "sunday", "ahad": "sunday",
    "el-itnin": "monday", "itnin": "monday",
    "el-talata": "tuesday", "talata": "tuesday",
    "el-arba3": "wednesday", "arba3": "wednesday",
    "el-lil": "tonight",
    # FR
    "aujourd'hui": "today", "aujourdhui": "today",
    "demain": "tomorrow", "apres-demain": "day_after_tomorrow",
    "après-demain": "day_after_tomorrow",
    "maintenant": "now", "ce soir": "tonight", "ce matin": "today",
    "lundi": "monday", "mardi": "tuesday", "mercredi": "wednesday",
    "jeudi": "thursday", "vendredi": "friday", "samedi": "saturday", "dimanche": "sunday",
    # EN
    "today": "today", "tomorrow": "tomorrow", "now": "now", "tonight": "tonight",
    "monday": "monday", "tuesday": "tuesday", "wednesday": "wednesday",
    "thursday": "thursday", "friday": "friday", "saturday": "saturday", "sunday": "sunday",
    "next monday": "monday", "next tuesday": "tuesday", "next wednesday": "wednesday",
    "next thursday": "thursday", "next friday": "friday",
    "next saturday": "saturday", "next sunday": "sunday",
    "this friday": "friday", "this saturday": "saturday", "this sunday": "sunday",
    "day after tomorrow": "day_after_tomorrow",
    # AR
    "اليوم": "today", "غدا": "tomorrow", "غداً": "tomorrow",
    "بعد غد": "day_after_tomorrow", "الآن": "now",
    "الجمعة": "friday", "الخميس": "thursday", "الاثنين": "monday",
    "الأحد": "sunday", "الأربعاء": "wednesday", "السبت": "saturday",
    "الثلاثاء": "tuesday", "مساء الجمعة": "friday",
}

TIME_MAP = {
    # TN
    "sbeh": "morning", "fel sbeh": "morning",
    "3achiya": "evening", "fel 3achiya": "evening",
    "dhuhr": "noon", "fel dhuhr": "noon",
    "ba3d dhuhr": "afternoon", "leyl": "night", "el-lil": "night",
    "nouss el-lil": "midnight",
    # FR
    "matin": "morning", "soir": "evening", "midi": "noon", "nuit": "night",
    "apres-midi": "afternoon", "après-midi": "afternoon", "apres midi": "afternoon",
    # EN
    "morning": "morning", "evening": "evening", "noon": "noon",
    "night": "night", "afternoon": "afternoon", "midnight": "midnight",
    # AR
    "الصباح": "morning", "المساء": "evening", "صباحا": "morning",
    "مساءً": "evening", "مساء": "evening", "الليل": "night", "الظهر": "noon",
}

LOCATION_MAP = {
    # Hammamet
    "7amaamt": "Hammamet", "hamamet": "Hammamet", "hammamet": "Hammamet",
    "الحمامات": "Hammamet",
    # Sousse
    "sousse": "Sousse", "soussa": "Sousse", "سوسة": "Sousse",
    # Sfax
    "sfax": "Sfax", "صفاقس": "Sfax",
    # Tunis
    "tunis": "Tunis", "tnis": "Tunis", "تونس": "Tunis",
    # Monastir
    "monastir": "Monastir", "المنستير": "Monastir",
    # Nabeul
    "nabeul": "Nabeul", "نابل": "Nabeul",
    # Bizerte
    "bizerte": "Bizerte", "بنزرت": "Bizerte",
    # Kairouan
    "kairouan": "Kairouan", "القيروان": "Kairouan",
    # Djerba
    "djerba": "Djerba", "جربة": "Djerba",
    # Quartiers / zones
    "la marsa": "La Marsa", "marsa": "La Marsa",
    "carthage": "Carthage", "ennasr": "Ennasr", "lac": "Lac",
    # Transport
    "matar": "Airport", "aeroport": "Airport", "airport": "Airport",
    "l'aéroport": "Airport", "المطار": "Airport",
    "gare": "Train Station", "la gare": "Train Station",
    "mahatta": "Train Station", "station": "Train Station",
    "train station": "Train Station", "the station": "Train Station",
    "المحطة": "Train Station", "محطة القطار": "Train Station",
    # Lieux génériques
    "centre": "City Center", "center": "City Center",
    "city center": "City Center", "وسط المدينة": "City Center",
    "funduk": "Hotel", "hotel": "Hotel", "the hotel": "Hotel", "الفندق": "Hotel",
    "beit": "Home", "dar": "Home", "البيت": "Home", "منزلي": "Home",
    "home": "Home", "house": "Home", "maison": "Home",
    "bureau": "Office", "maktab": "Office", "el-maktab": "Office",
    "المكتب": "Office", "office": "Office", "mon bureau": "Office",
    "hospital": "Hospital", "مستشفى": "Hospital",
    "هنا": "current_location", "hne": "current_location",
}

DATE_DELTA = {
    "today": 0, "now": 0, "tomorrow": 1,
    "day_after_tomorrow": 2, "tonight": 0,
}

DAY_NAMES = {
    "monday": 0, "tuesday": 1, "wednesday": 2, "thursday": 3,
    "friday": 4, "saturday": 5, "sunday": 6,
}

# ─── Règles fallback (regex) ──────────────────────────────────

FALLBACK_RULES = [
    (re.compile(r"\b(\d{1,2}h\d{0,2}|\d{1,2}:\d{2}|\d{1,2}(?:am|pm))\b", re.I), "time"),
    (re.compile(r"\ble\s*\d{1,2}\b|\b\d{1,2}[/\-]\d{1,2}\b", re.I), "date"),
]


# ─── Fonctions ───────────────────────────────────────────────

def normalize_date(raw: str | None) -> str | None:
    if not raw:
        return None
    key = raw.lower().strip()
    mapped = DATE_MAP.get(key, key)
    today = date.today()
    if mapped in DATE_DELTA:
        return (today + timedelta(days=DATE_DELTA[mapped])).isoformat()
    if mapped == "tonight":
        return today.isoformat()
    if mapped in DAY_NAMES:
        ahead = (DAY_NAMES[mapped] - today.weekday()) % 7
        if ahead == 0:
            ahead = 7
        return (today + timedelta(days=ahead)).isoformat()
    m = re.match(r"(\d{1,2})[/\-](\d{1,2})(?:[/\-](\d{4}))?$", key)
    if m:
        try:
            d = date(int(m.group(3) or date.today().year), int(m.group(2)), int(m.group(1)))
            return d.isoformat()
        except ValueError:
            pass
    return mapped


def normalize_time(raw: str | None) -> str | None:
    if not raw:
        return None
    key = raw.lower().strip()
    if key in TIME_MAP:
        return TIME_MAP[key]
    m = re.match(r"(\d{1,2})h(\d{0,2})$", key)
    if m:
        return f"{int(m.group(1)):02d}:{int(m.group(2) or 0):02d}"
    m = re.match(r"(\d{1,2}):(\d{2})$", key)
    if m:
        return f"{int(m.group(1)):02d}:{m.group(2)}"
    m = re.match(r"(\d{1,2})(am|pm)$", key)
    if m:
        h = int(m.group(1))
        if m.group(2) == "pm" and h != 12:
            h += 12
        elif m.group(2) == "am" and h == 12:
            h = 0
        return f"{h:02d}:00"
    return raw


def normalize_location(raw: str | None) -> str | None:
    if not raw:
        return None
    key = raw.lower().strip()
    return LOCATION_MAP.get(key, raw.title())


def postprocess(raw: dict, text: str = "") -> dict:
    """Post-traitement : fallback regex + normalisation de tous les champs."""
    if text:
        for pattern, field in FALLBACK_RULES:
            if not raw.get(field):
                m = pattern.search(text)
                if m:
                    raw[field] = m.group(0)

    dep = normalize_location(raw.get("departure"))
    result = {
        "destination": normalize_location(raw.get("destination")),
        "departure":   dep if dep and dep != "Current_Location" else "current_location",
        "date":        normalize_date(raw.get("date")),
        "time":        normalize_time(raw.get("time")),
    }
    result["missing_fields"] = [
        f for f in ["destination", "date", "time"] if not result.get(f)
    ]
    return result
