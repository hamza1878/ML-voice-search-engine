"""
MOVIROO — Pools de données
Centralise toutes les listes de valeurs par langue.
"""

# ─── Destinations ────────────────────────────────────────────
DESTINATIONS = {
    "TN": [
        "hammamet", "sousse", "sfax", "monastir", "nabeul", "bizerte",
        "kairouan", "djerba", "matar", "gare", "tunis", "ariana", "ben arous",
        "manouba", "zaghouan", "beja", "jendouba", "kef", "siliana", "mahdia",
        "kasserine", "sidi bouzid", "gabes", "medenine", "tataouine", "kebili",
        "tozeur", "gafsa", "sidi thabet", "carthage", "el aouina", "la marsa",
        "sidi bou said", "gammarth", "lac", "centre ville", "cite olimpik",
        "bardo", "ezzouhour", "mrezga", "yasmine hammamet",
    ],
    "FR": [
        "hammamet", "sousse", "sfax", "monastir", "nabeul", "bizerte",
        "kairouan", "djerba", "l'aéroport", "la gare", "tunis", "ariana",
        "ben arous", "manouba", "zaghouan", "béja", "jendouba", "le kef",
        "siliana", "mahdia", "kasserine", "sidi bouzid", "gabès", "médenine",
        "tataouine", "kébili", "tozeur", "gafsa", "sidi thabet", "carthage",
        "el aouina", "la marsa", "sidi bou saïd", "gammarth", "le lac",
        "le centre-ville", "la cité olympique", "le bardo", "ez-zouhour",
        "mrezga", "yasmine hammamet",
    ],
    "EN": [
        "hammamet", "sousse", "sfax", "monastir", "nabeul", "bizerte",
        "kairouan", "djerba", "the airport", "the station", "tunis",
        "ariana", "ben arous", "manouba", "zaghouan", "beja", "jendouba",
        "le kef", "siliana", "mahdia", "kasserine", "sidi bouzid", "gabes",
        "medenine", "tataouine", "kebili", "tozeur", "gafsa", "sidi thabet",
        "carthage", "el aouina", "la marsa", "sidi bou said", "gammarth",
        "the lake", "downtown", "the olympic city", "the bardo", "ez-zouhour",
        "mrezga", "yasmine hammamet",
    ],
    "AR": [
        "حمام الأنف", "سوسة", "صفاقس", "المنستير", "نابل", "بنزرت",
        "القيروان", "جربة", "المطار", "محطة القطار", "تونس", "أريانة",
        "بن عروس", "منوبة", "زغوان", "باجة", "جندوبة", "الكاف",
        "سليانة", "المهدية", "القصرين", "سيدي بوزيد", "قابس", "مدنين",
        "تطاوين", "قبلي", "توزر", "قفصة", "سيدي ثابت", "قرطاج",
        "العوينة", "المرسى", "سيدي بوسعيد", "قمرت", "البحيرة",
        "وسط المدينة", "المدينة الأولمبية", "باردو", "الزهور",
        "المرزكة", "ياسمين الحمامات",
    ],
}

# ─── Départs ─────────────────────────────────────────────────
DEPARTURES = {
    "TN": ["beit", "dar", "bureau", "el-maktab", "hotel", "marsa", "ennasr"],
    "FR": ["mon bureau", "mon hôtel", "la gare", "la marsa", "mon domicile"],
    "EN": ["home", "office", "the hotel", "la marsa", "the station"],
    "AR": ["المنزل", "المكتب", "الفندق", "المرسى", "المحطة"],
}

# ─── Dates ───────────────────────────────────────────────────
DATES = {
    "TN": [
        "lyoum", "ghodwa", "el-jemaa", "el-khamis", "el-ahad",
        "el-itnin", "ba3d ghodwa", "tawwa", "el-talata", "el-arba3",
        "el-sebt", "nhar el-itnin el-jay", "nhar el-jemaa el-jay",
        "el-jemaa el-fat", "waqt el-3outha", "el-usbu3 el-jay",
        "usbu3 el-fat", "ams", "awwal ams", "nhar el-ahad el-jay",
        # patterns JJ mois — exemples variés pour que le modèle généralise [1-31][mois]
        "3 mai", "15 juin", "28 juillet", "2 aout",
        "10 septembre", "7 octobre", "22 novembre", "1 janvier",
        "14 fevrier", "20 mars", "8 avril", "30 decembre",
    ],
    "FR": [
        "aujourd'hui", "demain", "vendredi", "lundi", "samedi",
        "après-demain", "ce soir", "mardi", "mercredi", "jeudi", "dimanche",
        "lundi prochain", "vendredi prochain", "vendredi dernier",
        "la semaine prochaine", "la semaine dernière", "hier", "avant-hier",
        "dimanche prochain", "ce week-end", "en fin de semaine",
        # patterns variés sur tous les mois et différentes positions du mois
        "le 3 mai", "le 15 juin", "le 28 juillet", "le 2 août",
        "le 10 septembre", "le 7 octobre", "le 22 novembre", "le 31 décembre",
        "le 1er janvier", "le 14 février", "le 20 mars", "le 8 avril",
    ],
    "EN": [
        "today", "tomorrow", "friday", "monday", "saturday",
        "day after tomorrow", "tonight", "tuesday", "wednesday", "thursday", "sunday",
        "next monday", "next friday", "last friday",
        "next week", "last week", "yesterday", "the day before yesterday",
        "next sunday", "this weekend", "end of the week",
        # patterns variés sur tous les mois et différentes positions du mois
        "may 3rd", "june 15th", "july 28th", "august 2nd",
        "september 10th", "october 7th", "november 22nd", "december 31st",
        "january 1st", "february 14th", "march 20th", "april 8th",
    ],
    "AR": [
        "اليوم", "غدا", "الجمعة", "الاثنين", "السبت",
        "الخميس", "الأحد", "الأربعاء", "الثلاثاء",
        "الاثنين القادم", "الجمعة القادمة", "الجمعة الماضية",
        "الأسبوع القادم", "الأسبوع الماضي", "أمس", "أول أمس",
        "الأحد القادم", "هذا الأسبوع", "نهاية الأسبوع",
        # patterns variés sur tous les mois
        "3 ماي", "15 جوان", "28 جويلية", "2 أوت",
        "10 سبتمبر", "7 أكتوبر", "22 نوفمبر", "31 ديسمبر",
        "1 جانفي", "14 فيفري", "20 مارس", "8 أفريل",
    ],
}

# ─── Heures ──────────────────────────────────────────────────
TIMES = {
   "TN": [
        "sbeh", "3achiya", "dhuhr", "ba3d dhuhr", "leyl",
        "8h", "9h", "14h", "18h", "20h", "7h30", "8h30", "10h", "12h",
        "6h", "6h30", "7h", "9h30", "10h30", "11h", "11h30",
        "12h30", "13h", "13h30", "15h", "15h30", "16h", "16h30",
        "17h", "17h30", "19h", "19h30", "21h", "22h", "23h",
        "noss el-leyl", "fejr", "3and el-mghreb", "waqt el-3isha",
    ],
    "FR": [
        "matin", "soir", "midi", "après-midi", "nuit",
        "8h", "9h", "14h", "18h", "20h", "8h30", "14h30", "11h", "16h",
        "6h", "6h30", "7h", "7h30", "9h30", "10h", "10h30",
        "11h30", "12h30", "13h", "13h30", "15h", "15h30",
        "16h30", "17h", "17h30", "19h", "19h30", "21h", "22h", "23h",
        "minuit", "à l'aube", "au crépuscule", "en fin de matinée",
    ],
    "EN": [
        "morning", "evening", "noon", "afternoon", "night",
        "8h", "9h", "14h", "18h", "22h", "7h", "8h30", "13h", "15h",
        "6h", "6h30", "7h30", "9h30", "10h", "10h30", "11h",
        "11h30", "12h30", "13h30", "14h30", "15h30", "16h",
        "16h30", "17h", "17h30", "19h", "19h30", "20h", "21h", "23h",
        "midnight", "at dawn", "at dusk", "late morning", "early afternoon",
    ],
    "AR": [
        "الصباح", "المساء", "الظهر", "الليل", "صباحا",
        "8h", "9h", "14h", "18h", "20h",
        "6h", "6h30", "7h", "7h30", "8h30", "9h30", "10h", "10h30",
        "11h", "11h30", "12h30", "13h", "13h30", "14h30", "15h",
        "15h30", "16h", "16h30", "17h", "17h30", "19h", "19h30",
        "21h", "22h", "23h", "منتصف الليل", "الفجر", "المغرب", "العشاء",
    ],
}

LANGUAGES = list(DESTINATIONS.keys())
