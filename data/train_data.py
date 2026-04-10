


def ann(text, *entity_pairs):
 
    entities = []
    for phrase, label in entity_pairs:
        idx = text.find(phrase)
        if idx == -1:
            raise ValueError(f"'{phrase}' introuvable dans '{text}'")
        entities.append((idx, idx + len(phrase), label))
    return (text, {"entities": entities})


TRAIN_DATA = [
    # ══════════════════════════════════════════════════════════
    # TUNISIEN — 25 exemples
    # ══════════════════════════════════════════════════════════
    ann("nheb nemchi hammamet ghodwa 18h",
        ("hammamet", "DESTINATION"), ("ghodwa", "DATE"), ("18h", "TIME")),

    ann("khodni lel matar tawwa",
        ("matar", "DESTINATION"), ("tawwa", "DATE")),

    ann("bch nemchi sousse el-jemaa fel sbeh",
        ("sousse", "DESTINATION"), ("el-jemaa", "DATE"), ("sbeh", "TIME")),

    ann("nemchi sfax min el-maktab el-khamis ba3d dhuhr",
        ("sfax", "DESTINATION"), ("el-maktab", "DEPARTURE"),
        ("el-khamis", "DATE"), ("ba3d dhuhr", "TIME")),

    ann("3aybni taxi men hne lel funduk el-ahad 3achiya",
        ("hne", "DEPARTURE"), ("funduk", "DESTINATION"),
        ("el-ahad", "DATE"), ("3achiya", "TIME")),

    ann("nheb nemchi aeroport ghodwa 8h30 min beit",
        ("aeroport", "DESTINATION"), ("ghodwa", "DATE"),
        ("8h30", "TIME"), ("beit", "DEPARTURE")),

    ann("khodni men dar lel matar el-itnin sbeh",
        ("dar", "DEPARTURE"), ("matar", "DESTINATION"),
        ("el-itnin", "DATE"), ("sbeh", "TIME")),
   ann("inheb nimchi hammamet from tunisia demain 6h",
        ("hammamet", "DESTINATION"), ("tunisia", "DEPARTURE"),
        ("demain", "DATE"), ("6h", "TIME")),
    ann("nemchi monastir ba3d ghodwa",
        ("monastir", "DESTINATION"), ("ba3d ghodwa", "DATE")),

    ann("taxi men ennasr lel lac tawwa",
        ("ennasr", "DEPARTURE"), ("lac", "DESTINATION"), ("tawwa", "DATE")),

    ann("wein bch nemchi lyoum el-lil",
        ("lyoum", "DATE"), ("el-lil", "TIME")),

    ann("nemchi nabeul el-talata sbeh",
        ("nabeul", "DESTINATION"), ("el-talata", "DATE"), ("sbeh", "TIME")),

    ann("3aybni men beit lel gare ghodwa",
        ("beit", "DEPARTURE"), ("gare", "DESTINATION"), ("ghodwa", "DATE")),

    ann("khodni lel funduk lyoum dhuhr",
        ("funduk", "DESTINATION"), ("lyoum", "DATE"), ("dhuhr", "TIME")),

    ann("nemchi bizerte el-arba3 3achiya",
        ("bizerte", "DESTINATION"), ("el-arba3", "DATE"), ("3achiya", "TIME")),

    ann("taxi men bureau lel matar el-jemaa sbeh",
        ("bureau", "DEPARTURE"), ("matar", "DESTINATION"),
        ("el-jemaa", "DATE"), ("sbeh", "TIME")),

    ann("nemchi kairouan ghodwa 10h",
        ("kairouan", "DESTINATION"), ("ghodwa", "DATE"), ("10h", "TIME")),

    ann("khodni lel marsa el-ahad leyl",
        ("marsa", "DESTINATION"), ("el-ahad", "DATE"), ("leyl", "TIME")),

    ann("taxi men dar lel hotel tawwa",
        ("dar", "DEPARTURE"), ("hotel", "DESTINATION"), ("tawwa", "DATE")),

    ann("nemchi sfax ba3d ghodwa 7h",
        ("sfax", "DESTINATION"), ("ba3d ghodwa", "DATE"), ("7h", "TIME")),

    ann("3aybni men el-maktab lel aeroport el-khamis 14h",
        ("el-maktab", "DEPARTURE"), ("aeroport", "DESTINATION"),
        ("el-khamis", "DATE"), ("14h", "TIME")),

    ann("nemchi djerba el-jemaa el-jaya",
        ("djerba", "DESTINATION"), ("el-jemaa el-jaya", "DATE")),

    ann("khodni lel mahatta ghodwa sbeh",
        ("mahatta", "DESTINATION"), ("ghodwa", "DATE"), ("sbeh", "TIME")),

    ann("taxi men beit lel centre el-itnin 9h30",
        ("beit", "DEPARTURE"), ("centre", "DESTINATION"),
        ("el-itnin", "DATE"), ("9h30", "TIME")),

    ann("nemchi sousse tawwa fel dhuhr",
        ("sousse", "DESTINATION"), ("tawwa", "DATE"), ("dhuhr", "TIME")),

    ann("wein bch taxi men dar lel matar",
        ("dar", "DEPARTURE"), ("matar", "DESTINATION")),

    # ══════════════════════════════════════════════════════════
    # FRANÇAIS — 20 exemples
    # ══════════════════════════════════════════════════════════
    ann("je veux aller a tunis demain matin",
        ("tunis", "DESTINATION"), ("demain", "DATE"), ("matin", "TIME")),

    ann("taxi de la marsa vers le centre demain a 14h",
        ("la marsa", "DEPARTURE"), ("centre", "DESTINATION"),
        ("demain", "DATE"), ("14h", "TIME")),

    ann("aller de bizerte a nabeul mercredi a 9h",
        ("bizerte", "DEPARTURE"), ("nabeul", "DESTINATION"),
        ("mercredi", "DATE"), ("9h", "TIME")),

    ann("taxi depuis mon bureau jusqu a sfax vendredi soir",
        ("bureau", "DEPARTURE"), ("sfax", "DESTINATION"),
        ("vendredi", "DATE"), ("soir", "TIME")),

    ann("aller a sousse ce soir a 20h",
        ("sousse", "DESTINATION"), ("ce soir", "DATE"), ("20h", "TIME")),

    ann("je pars de tunis vers monastir lundi matin",
        ("tunis", "DEPARTURE"), ("monastir", "DESTINATION"),
        ("lundi", "DATE"), ("matin", "TIME")),

    ann("reserver un taxi pour demain apres-midi a sfax",
        ("demain", "DATE"), ("apres-midi", "TIME"), ("sfax", "DESTINATION")),

    ann("aller a hammamet samedi a 11h",
        ("hammamet", "DESTINATION"), ("samedi", "DATE"), ("11h", "TIME")),

    ann("taxi de l aeroport vers la marsa jeudi matin",
        ("aeroport", "DEPARTURE"), ("la marsa", "DESTINATION"),
        ("jeudi", "DATE"), ("matin", "TIME")),

    ann("je dois aller a kairouan dimanche soir",
        ("kairouan", "DESTINATION"), ("dimanche", "DATE"), ("soir", "TIME")),

    ann("taxi depuis bizerte vers tunis ce soir",
        ("bizerte", "DEPARTURE"), ("tunis", "DESTINATION"), ("ce soir", "DATE")),

    ann("aller a djerba apres-demain",
        ("djerba", "DESTINATION"), ("apres-demain", "DATE")),

    ann("taxi de mon hotel vers la gare lundi a 8h",
        ("hotel", "DEPARTURE"), ("la gare", "DESTINATION"),
        ("lundi", "DATE"), ("8h", "TIME")),

    ann("je veux un taxi pour aller au centre ce matin",
        ("centre", "DESTINATION"), ("ce matin", "DATE")),

    ann("taxi de la marsa vers sfax vendredi 18h30",
        ("la marsa", "DEPARTURE"), ("sfax", "DESTINATION"),
        ("vendredi", "DATE"), ("18h30", "TIME")),

    ann("aller de sousse a monastir mardi apres-midi",
        ("sousse", "DEPARTURE"), ("monastir", "DESTINATION"),
        ("mardi", "DATE"), ("apres-midi", "TIME")),

    ann("taxi pour demain matin de mon bureau a l aeroport",
        ("demain", "DATE"), ("matin", "TIME"),
        ("bureau", "DEPARTURE"), ("aeroport", "DESTINATION")),

    ann("aller a nabeul maintenant depuis tunis",
        ("nabeul", "DESTINATION"), ("maintenant", "DATE"), ("tunis", "DEPARTURE")),

    ann("je dois arriver a sfax vendredi a 16h",
        ("sfax", "DESTINATION"), ("vendredi", "DATE"), ("16h", "TIME")),

    ann("taxi de carthage vers le centre mercredi soir",
        ("carthage", "DEPARTURE"), ("centre", "DESTINATION"),
        ("mercredi", "DATE"), ("soir", "TIME")),

    # ══════════════════════════════════════════════════════════
    # ANGLAIS — 20 exemples
    # ══════════════════════════════════════════════════════════
    ann("I need a taxi from sfax to sousse tomorrow at 8h30",
        ("sfax", "DEPARTURE"), ("sousse", "DESTINATION"),
        ("tomorrow", "DATE"), ("8h30", "TIME")),

    ann("take me to the airport tonight at 22h",
        ("airport", "DESTINATION"), ("tonight", "DATE"), ("22h", "TIME")),

    ann("drop me at the hotel from office friday morning",
        ("hotel", "DESTINATION"), ("office", "DEPARTURE"),
        ("friday", "DATE"), ("morning", "TIME")),

    ann("book a ride to monastir next monday at 7h",
        ("monastir", "DESTINATION"), ("next monday", "DATE"), ("7h", "TIME")),

    ann("I want to go to hammamet tomorrow evening",
        ("hammamet", "DESTINATION"), ("tomorrow", "DATE"), ("evening", "TIME")),

    ann("take me from my house to the station on saturday",
        ("house", "DEPARTURE"), ("station", "DESTINATION"), ("saturday", "DATE")),

    ann("I need a cab from the airport to tunis today",
        ("airport", "DEPARTURE"), ("tunis", "DESTINATION"), ("today", "DATE")),

    ann("go to nabeul on wednesday at noon",
        ("nabeul", "DESTINATION"), ("wednesday", "DATE"), ("noon", "TIME")),

    ann("please take me to sfax this friday at 15h",
        ("sfax", "DESTINATION"), ("this friday", "DATE"), ("15h", "TIME")),

    ann("I need a ride from home to the hospital tomorrow morning",
        ("home", "DEPARTURE"), ("hospital", "DESTINATION"),
        ("tomorrow", "DATE"), ("morning", "TIME")),

    ann("taxi from la marsa to carthage on sunday evening",
        ("la marsa", "DEPARTURE"), ("carthage", "DESTINATION"),
        ("sunday", "DATE"), ("evening", "TIME")),

    ann("I want a cab to djerba next thursday",
        ("djerba", "DESTINATION"), ("next thursday", "DATE")),

    ann("take me to the train station this saturday at 6h",
        ("train station", "DESTINATION"), ("this saturday", "DATE"), ("6h", "TIME")),

    ann("ride from office to airport tomorrow at 9h",
        ("office", "DEPARTURE"), ("airport", "DESTINATION"),
        ("tomorrow", "DATE"), ("9h", "TIME")),

    ann("I need to go to bizerte now",
        ("bizerte", "DESTINATION"), ("now", "DATE")),

    ann("drop me at the city center from hotel on monday",
        ("city center", "DESTINATION"), ("hotel", "DEPARTURE"), ("monday", "DATE")),

    ann("take me to kairouan tomorrow at 13h",
        ("kairouan", "DESTINATION"), ("tomorrow", "DATE"), ("13h", "TIME")),

    ann("can you pick me up from the airport and take me to tunis tonight",
        ("airport", "DEPARTURE"), ("tunis", "DESTINATION"), ("tonight", "DATE")),

    ann("I want to go to the hotel now from my office",
        ("hotel", "DESTINATION"), ("now", "DATE"), ("office", "DEPARTURE")),

    ann("ride to sousse saturday night",
        ("sousse", "DESTINATION"), ("saturday", "DATE"), ("night", "TIME")),

    # ══════════════════════════════════════════════════════════
    # ARABE — 15 exemples
    # ══════════════════════════════════════════════════════════
    ann("من هنا إلى سوسة غدا في المساء",
        ("هنا", "DEPARTURE"), ("سوسة", "DESTINATION"),
        ("غدا", "DATE"), ("المساء", "TIME")),

    ann("أريد سيارة إلى تونس الآن",
        ("تونس", "DESTINATION"), ("الآن", "DATE")),

    ann("من المطار إلى صفاقس يوم الجمعة صباحا",
        ("المطار", "DEPARTURE"), ("صفاقس", "DESTINATION"),
        ("الجمعة", "DATE"), ("صباحا", "TIME")),

    ann("احتاج تاكسي من المكتب إلى المطار غدا",
        ("المكتب", "DEPARTURE"), ("المطار", "DESTINATION"), ("غدا", "DATE")),

    ann("أريد الذهاب إلى الحمامات غدا صباحا",
        ("الحمامات", "DESTINATION"), ("غدا", "DATE"), ("صباحا", "TIME")),

    ann("من منزلي إلى المطار يوم الأحد",
        ("منزلي", "DEPARTURE"), ("المطار", "DESTINATION"), ("الأحد", "DATE")),

    ann("أريد تاكسي من سوسة إلى صفاقس يوم الاثنين",
        ("سوسة", "DEPARTURE"), ("صفاقس", "DESTINATION"), ("الاثنين", "DATE")),

    ann("خذني من المكتب إلى المحطة الآن",
        ("المكتب", "DEPARTURE"), ("المحطة", "DESTINATION"), ("الآن", "DATE")),

    ann("أريد الذهاب إلى تونس مساء الجمعة",
        ("تونس", "DESTINATION"), ("مساء الجمعة", "DATE")),

    ann("من الفندق إلى وسط المدينة غدا",
        ("الفندق", "DEPARTURE"), ("وسط المدينة", "DESTINATION"), ("غدا", "DATE")),

    ann("تاكسي من البيت إلى المطار يوم الخميس صباحا",
        ("البيت", "DEPARTURE"), ("المطار", "DESTINATION"),
        ("الخميس", "DATE"), ("صباحا", "TIME")),

    ann("أريد تاكسي إلى نابل الآن",
        ("نابل", "DESTINATION"), ("الآن", "DATE")),

    ann("خذني من محطة القطار إلى الحمامات يوم السبت",
        ("محطة القطار", "DEPARTURE"), ("الحمامات", "DESTINATION"), ("السبت", "DATE")),

    ann("أريد الذهاب من المطار إلى سوسة مساء",
        ("المطار", "DEPARTURE"), ("سوسة", "DESTINATION"), ("مساء", "TIME")),

    ann("تاكسي إلى بنزرت يوم الأربعاء في المساء",
        ("بنزرت", "DESTINATION"), ("الأربعاء", "DATE"), ("المساء", "TIME")),
]
