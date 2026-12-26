"""Build svaraganit/static/data/{lexicon,braille}.json - the single source of truth shared by the
Python engine and the offline JavaScript kernel. Run after editing any table here:

    python scripts/build_shared_data.py
"""

from __future__ import annotations

import json
import unicodedata
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "svaraganit" / "static" / "data"
LAB = OUT.parents[1] / "lab_data"  # used by the server only, so it is not part of the app download


def nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s)


# --------------------------------------------------------------------------- Hindi 0-99 (all irregular)
HI = """शून्य,ज़ीरो,जीरो|एक|दो|तीन|चार|पाँच,पांच|छह,छः,छ,छे|सात|आठ|नौ|दस|ग्यारह|बारह|तेरह|चौदह|पंद्रह,पन्द्रह|सोलह|सत्रह,सतरह
|अठारह,अट्ठारह|उन्नीस|बीस|इक्कीस|बाईस,बाइस|तेईस,तेइस|चौबीस|पच्चीस|छब्बीस|सत्ताईस,सत्ताइस|अट्ठाईस,अठ्ठाईस,अट्ठाइस,अठाईस|उनतीस,उन्तीस
|तीस|इकतीस,इकत्तीस|बत्तीस|तैंतीस,तेंतीस|चौंतीस|पैंतीस|छत्तीस|सैंतीस|अड़तीस|उनतालीस,उन्तालीस|चालीस|इकतालीस|बयालीस,ब्यालीस|तैंतालीस,तेंतालीस
|चौवालीस,चवालीस|पैंतालीस|छियालीस|सैंतालीस|अड़तालीस|उनचास|पचास|इक्यावन|बावन|तिरपन,तिरेपन|चौवन,चौअन|पचपन|छप्पन|सत्तावन|अट्ठावन,अठ्ठावन,अठावन
|उनसठ|साठ|इकसठ|बासठ|तिरसठ,तिरेसठ|चौंसठ,चौसठ|पैंसठ|छियासठ|सड़सठ,सरसठ|अड़सठ|उनहत्तर|सत्तर|इकहत्तर|बहत्तर|तिहत्तर|चौहत्तर|पचहत्तर
|छिहत्तर|सतहत्तर|अठहत्तर|उनासी,उन्नासी,उन्यासी|अस्सी|इक्यासी|बयासी|तिरासी|चौरासी|पचासी|छियासी|सत्तासी,सतासी|अट्ठासी,अठासी|नवासी|नब्बे
|इक्यानवे,इक्यानबे|बानवे,बानबे|तिरानवे,तिरानबे|चौरानवे,चौरानबे|पचानवे,पंचानवे,पचानबे,पंचानबे|छियानवे,छियानबे|सत्तानवे,सत्तानबे|अट्ठानवे,अट्ठानबे,अठानवे
|निन्यानवे,निन्यानबे""".replace("\n", "")
HI_ROMAN = """shunya,sifar|ek|do|teen|chaar,char|paanch,panch|chhah,chhe,chah|saat|aath|nau|das|gyarah|barah|terah|chaudah|pandrah|solah|satrah|atharah
|unnis|bees|ikkis|baees|teis|chaubees|pachchis,pachees|chhabbis|sattais|atthais|untees|tees|ikattis|battis|taintis|chauntis|paintis|chhattis
|saintis|adtis|untalis|chaalis,chalis|iktalis|bayalis|taintalis|chauvalis|paintalis|chhiyalis|saintalis|adtalis|unchas|pachaas,pachas|ikyavan
|bavan|tirpan|chauvan|pachpan|chhappan|sattavan|atthavan|unsath|saath|iksath|basath|tirsath|chaunsath|painsath|chhiyasath|sadsath|adsath
|unhattar|sattar|ikhattar|bahattar|tihattar|chauhattar|pachhattar|chhihattar|satahattar|athhattar|unasi|assi|ikyasi|bayasi|tirasi|chaurasi
|pachasi|chhiyasi|sattasi|atthasi|navasi|nabbe|ikyanve|banve|tiranve|chauranve|pachanve|chhiyanve|sattanve|atthanve|ninyanve""".replace("\n", "")

EN_U = "zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen".split("|")
EN_T = {20: "twenty", 30: "thirty", 40: "forty", 50: "fifty", 60: "sixty", 70: "seventy", 80: "eighty", 90: "ninety"}

TA_U = """பூஜ்ஜியம்,பூஜ்யம்,சுழியம்,பூச்சியம்|ஒன்று,ஒண்ணு,ஒன்னு|இரண்டு,ரெண்டு|மூன்று,மூணு|நான்கு,நாலு|ஐந்து,அஞ்சு|ஆறு|ஏழு|எட்டு|ஒன்பது,ஒம்பது|பத்து
|பதினொன்று,பதினொன்னு|பன்னிரண்டு,பன்னிரெண்டு|பதின்மூன்று,பதிமூன்று,பதிமூணு|பதினான்கு,பதினாலு|பதினைந்து,பதினஞ்சு|பதினாறு|பதினேழு|பதினெட்டு|பத்தொன்பது""".replace("\n", "")
TA_ROMAN = """poojyam,poojiyam|onru,ondru|irandu,rendu|moonru,moondru|naangu,naalu|aindhu,ainthu|aaru|ezhu|ettu|onbadhu,onbathu|pathu,paththu
|pathinonru|pannirandu|pathinmoonru|pathinaangu|pathinaindhu|pathinaaru|pathinezhu|pathinettu|paththonbadhu""".replace("\n", "")
# value -> (full form, combining stem without final u-sign, romanised)
TA_T = {
    20: ("இருபது", "இருபத்த", "irubadhu"), 30: ("முப்பது", "முப்பத்த", "muppadhu"),
    40: ("நாற்பது", "நாற்பத்த", "naarpadhu"), 50: ("ஐம்பது", "ஐம்பத்த", "aimbadhu"),
    60: ("அறுபது", "அறுபத்த", "arubadhu"), 70: ("எழுபது", "எழுபத்த", "ezhubadhu"),
    80: ("எண்பது", "எண்பத்த", "enbadhu"), 90: ("தொண்ணூறு", "தொண்ணூற்ற", "thonnooru"),
}
TA_H = {
    100: ("நூறு", "நூற்று"), 200: ("இருநூறு", "இருநூற்று"), 300: ("முந்நூறு,முன்னூறு", "முந்நூற்று,முன்னூற்று"),
    400: ("நானூறு", "நானூற்று"), 500: ("ஐநூறு,ஐந்நூறு", "ஐநூற்று,ஐந்நூற்று"), 600: ("அறுநூறு", "அறுநூற்று"),
    700: ("எழுநூறு", "எழுநூற்று"), 800: ("எண்ணூறு", "எண்ணூற்று"), 900: ("தொள்ளாயிரம்", "தொள்ளாயிரத்து"),
}
TA_TH = {
    1000: ("ஆயிரம்,ஓராயிரம்", "ஆயிரத்து,ஓராயிரத்து"), 2000: ("இரண்டாயிரம்,ஈராயிரம்", "இரண்டாயிரத்து,ஈராயிரத்து"),
    3000: ("மூவாயிரம்,மூன்றாயிரம்", "மூவாயிரத்து,மூன்றாயிரத்து"), 4000: ("நான்காயிரம்,நாலாயிரம்", "நான்காயிரத்து,நாலாயிரத்து"),
    5000: ("ஐயாயிரம்,ஐந்தாயிரம்", "ஐயாயிரத்து,ஐந்தாயிரத்து"), 6000: ("ஆறாயிரம்", "ஆறாயிரத்து"),
    7000: ("ஏழாயிரம்", "ஏழாயிரத்து"), 8000: ("எட்டாயிரம்", "எட்டாயிரத்து"), 9000: ("ஒன்பதாயிரம்", "ஒன்பதாயிரத்து"),
}
TA_VOWEL_SIGN = {"ஒ": "ொ", "இ": "ி", "ஐ": "ை", "ஆ": "ா", "ஏ": "ே", "எ": "ெ", "அ": ""}


def build_numbers() -> dict:
    """words: token -> [class, value].  classes: u (<100), t (combinable ten), h/th (multiplier), H/TH (fused)."""
    words: dict[str, list] = {}

    def put(w: str, cls: str, val: int) -> None:
        w = nfc(w.strip())
        if w and w not in words:
            words[w] = [cls, val]

    for table in (HI, HI_ROMAN):
        items = table.split("|")
        assert len(items) == 100, len(items)
        for v, variants in enumerate(items):
            for w in variants.split(","):
                put(w, "u", v)
    for v, w in enumerate(EN_U):
        put(w, "u", v)
    for v, w in EN_T.items():
        put(w, "t", v)
    for table in (TA_U, TA_ROMAN):
        items = table.split("|")
        assert len(items) == 20, len(items)
        for v, variants in enumerate(items):
            for w in variants.split(","):
                put(w, "u", v)
    ta_units = [variants.split(",") for variants in TA_U.split("|")]
    for v, (full, stem, roman) in TA_T.items():
        put(full, "t", v)
        put(roman, "t", v)
        put(stem + "ு", "t", v)
        put(stem + "ி", "t", v)
        for u in range(1, 10):
            for uw in ta_units[u]:
                sign = TA_VOWEL_SIGN.get(uw[0])
                if sign is not None:
                    put(stem + sign + uw[1:], "u", v + u)
                put(stem + "ு" + uw, "u", v + u)
                put(stem + "ி" + uw, "u", v + u)
    for tbl, cls in ((TA_H, "H"), (TA_TH, "TH")):
        for v, forms in tbl.items():
            for form in forms:
                for w in form.split(","):
                    put(w, cls, v)
    for w in ("सौ", "sau", "hundred", "nooru"):
        put(w, "h", 100)
    for w in ("हज़ार", "हजार", "hazaar", "hazar", "thousand", "aayiram"):
        put(w, "th", 1000)
    # Tamil case endings heard in commands: "நான்கை" (accusative), "நான்கால்" (by four)
    for w, (cls, val) in list(words.items()):
        if "\u0b80" <= w[0] <= "\u0bff" and w.endswith("ு") and cls in "ut":
            put(w[:-1] + "ால்", cls, val)
            put(w[:-1] + "ை", cls, val)
    canon = {
        "hi": {"u": [v.split(",")[0] for v in HI.split("|")], "h": "सौ", "th": "हज़ार"},
        "en": {"u": EN_U, "t": {str(k): v for k, v in EN_T.items()}, "h": "hundred", "th": "thousand"},
        "ta": {
            "u": [u[0] for u in ta_units],
            "t": {str(k): [v[0], v[1] + "ு"] for k, v in TA_T.items()},
            "h": {str(k): [v[0].split(",")[0], v[1].split(",")[0]] for k, v in TA_H.items()},
            "th": {str(k): [v[0].split(",")[0], v[1].split(",")[0]] for k, v in TA_TH.items()},
        },
    }
    canon["hi"]["u"] = [nfc(w) for w in canon["hi"]["u"]]
    canon["hi"]["th"] = nfc("हज़ार")
    return {"words": words, "canonical": canon}


# Spoken phrase -> math token. Longest phrase wins. Verbalizer output phrases are included so every
# spoken rendering can be parsed back to the same tree (tested as a round-trip property).
PHRASES = {
    "=": "बराबर है|बराबर|बराबर होता है|barabar hai|barabar|is equal to|equal to|equals to|equals|equal|is|சமம்|சமன்|samam|ஈக்வல்|इक्वल",
    "+": "जमा|धन|जोड़|प्लस|jama|jod|plus|கூட்டல்|கூட்டு|பிளஸ்|ப்ளஸ்|koottal",
    "-": "घटा|ऋण|माइनस|ghata|rin|minus|negative|கழித்தல்|கழி|மைனஸ்|குறை|kazhithal",
    "*": "गुणा|गुना|इंटू|guna|gunaa|times|into|multiplied by|பெருக்கல்|இன்டு|perukkal",
    "/": "बटा|बटे|बाय|भागा|bata|bate|over|upon|divided by|by|கீழ்|வகுத்தல்|பை|keezh",
    "^2": "का वर्ग|वर्ग|ka varg|squared|square|வர்க்கம்|ஸ்கொயர்|varkkam",
    "^3": "का घन|cubed|cube|கனம்",
    "^": "की घात|घात|ki ghat|to the power of|to the power|raised to|power|அடுக்கு",
    "(": "कोष्ठक में|कोष्ठक शुरू|कोष्ठक खोलो|ब्रैकेट शुरू|open bracket|open brackets|open parenthesis|bracket open|அடைப்புக்குறி தொடக்கம்|அடைப்புக்குறி திற",
    ")": "कोष्ठक बंद|कोष्ठक समाप्त|ब्रैकेट बंद|close bracket|close brackets|close parenthesis|bracket close|அடைப்புக்குறி முடிவு|அடைப்புக்குறி மூடு",
    "((": "अंश आरंभ|start fraction|தொகுதி தொடக்கம்",
    ")/(": "बटा हर|over denominator|கீழ் பகுதி",
    "))": "भिन्न समाप्त|end fraction|பின்னம் முடிவு",
    "^(": "की घात आरंभ|to the power start|அடுக்கு தொடக்கம்",
    ".": "दशमलव|पॉइंट|dashamlav|point|புள்ளி|pulli",
    "frac:1/2": "आधा|aadha|half|one half|அரை|பாதி",
    "frac:1/3": "तिहाई|tihai|third|thirds|மூன்றில் ஒன்று",
    "frac:1/4": "चौथाई|chauthai|quarter|quarters|fourth|fourths|கால்",
    "frac:3/4": "पौन|முக்கால்",
    "frac:1/5": "fifth|fifths", "frac:1/6": "sixth|sixths", "frac:1/8": "eighth|eighths",
    "frac:1/10": "tenth|tenths", "frac:1/12": "twelfth|twelfths",
    "mix:3/2": "डेढ़|dedh", "mix:5/2": "ढाई|dhai|அढாई",
    "sava": "सवा|sava", "sadhe": "साढ़े|साढे|sadhe|saadhe", "paune": "पौने|paune",
}
LETTERS = {
    "x": "एक्स|எக்ஸ்|ex", "y": "वाई|ஒய்|why", "z": "ज़ेड|जेड|இசட்", "R": "आर|ஆர்", "V": "वी|வி", "I": "आई|ஐ",
    "P": "पी|பி", "A": "ए|ஏ", "B": "बी", "C": "सी|சி", "T": "टी|டி", "angle": "कोण|kon|angle|கோணம்",
}
COMMANDS = {
    "both": "both the sides|both sides|both side|each side|दोनों पक्षों|दोनों पक्ष|दोनों तरफ|दोनों तरफ़|दोनों ओर|दोनो तरफ|दोनो पक्ष|दोनो पक्षों|dono taraf|dono side|dono sides|dono paksh|dono or"
            "|இரு பக்கமும்|இரு பக்கங்களிலும்|இரு பக்கங்களிலிருந்தும்|இரு பக்கத்திலும்|இரு பக்கங்களையும்|இரு பக்கத்தையும்|இரு பக்கத்திலிருந்தும்|இரண்டு பக்கங்களையும்|இருபுறமும்|இரு புறமும்|இரண்டு பக்கமும்|இரு பக்கம்|iru pakkamum",
    "SUB_BOTH_SIDES": "subtract|take away|minus|घटाओ|घटाएँ|घटाएं|घटाइए|घटा|कम करो|ghatao|ghata|ghataiye|கழிக்கவும்|கழிக்க|கழி|கழித்தல்|kazhi",
    "ADD_BOTH_SIDES": "add|plus|जोड़ो|जोड़ें|जोड़िए|जोड़|जमा करो|जमा|jodo|jod|jama|கூட்டவும்|கூட்டுக|கூட்டு|கூட்டல்|koottu",
    "DIV_BOTH_SIDES": "divide|भाग|विभाजित|bhaag|bhag|வகுக்கவும்|வகுக்க|வகு|வகுத்தல்|vagu",
    "MUL_BOTH_SIDES": "multiply|गुणा|गुना|guna|பெருக்கவும்|பெருக்க|பெருக்கு|பெருக்கல்|perukku",
    "INVERT_BOTH_SIDES": "invert|flip|take reciprocal|take the reciprocal|reciprocal|पलटो|पलटें|पलटिए|पलट|उलटो|उलट|उल्टा|उलटा|व्युत्क्रम|ulta|ulto|palat|palto|தலைகீழாக்கு|தலைகீழாக|தலைகீழ்|thalaikeezh",
    "SUBSTITUTE_GIVEN": "substitute|put the values|put values|put value|मान रखो|मान रखें|मान रखिए|मान रख|प्रतिस्थापित|value rakho|maan rakho|பிரதியிடவும்|பிரதியிடுக|பிரதியிடு|மதிப்பை இடு",
}
FILLERS = (
    "को|का|के|की|से|में|पर|सीधा|हल|करो|करें|कीजिए|कर|दीजिए|दें|कृपया|ओम|ओह्म|डिग्री|है|हैं|ohm|ohms|ampere|amperes|volt|volts|please|write|step|degree|degrees|the|of|from|to|with|now|all"
    "|given|givens|values|value|on|se|mein|ko|ka|ke|karo|kar|dijiye|hai|इन|இன்|ஐ|செய்|செய்க|செய்யவும்|கொண்டு|இருந்து|ஓம்|தயவுசெய்து|மதிப்பு|மதிப்பை|equation|समीकरण|சமன்பாட்டை|சமன்பாடு"
)
AUXILIARY = "दो|do|दे|கொடு"

VOCAB = {
    "en": {
        "eq": "equals", "add": "plus", "sub": "minus", "mul": "times", "div_simple": "over", "frac_start": "start fraction",
        "frac_over": "over denominator", "frac_end": "end fraction", "pow": "to the power", "pow_start": "to the power start",
        "sq": "squared", "neg": "negative", "grp_open": "open bracket", "grp_close": "close bracket",
        "chunk_frac": "Fraction Chunk", "chunk_group": "Expression Group", "changed_to": "now", "is": "is", "both": "Both sides", "step_recorded": "Step recorded",
        "left": "Left side", "right": "Right side", "numerator": "numerator", "denominator": "denominator", "term": "term",
        "base": "base", "exponent": "exponent", "angle": "angle",
    },
    "hi": {
        "eq": "बराबर", "add": "जमा", "sub": "घटा", "mul": "गुणा", "div_simple": "बटा", "frac_start": "अंश आरंभ",
        "frac_over": "बटा हर", "frac_end": "भिन्न समाप्त", "pow": "की घात", "pow_start": "की घात आरंभ", "sq": "का वर्ग", "neg": "ऋण",
        "grp_open": "कोष्ठक में", "grp_close": "कोष्ठक बंद", "chunk_frac": "भिन्न खंड", "chunk_group": "व्यंजक समूह",
        "changed_to": "अब", "is": "यानी", "both": "दोनों पक्ष", "step_recorded": "चरण दर्ज", "left": "बायाँ पक्ष", "right": "दायाँ पक्ष", "numerator": "अंश",
        "denominator": "हर", "term": "पद", "base": "आधार", "exponent": "घात", "angle": "कोण",
    },
    "ta": {
        "eq": "சமம்", "add": "கூட்டல்", "sub": "கழித்தல்", "mul": "பெருக்கல்", "div_simple": "கீழ்", "frac_start": "தொகுதி தொடக்கம்",
        "frac_over": "கீழ் பகுதி", "frac_end": "பின்னம் முடிவு", "pow": "அடுக்கு", "pow_start": "அடுக்கு தொடக்கம்", "sq": "வர்க்கம்",
        "neg": "கழித்தல்", "grp_open": "அடைப்புக்குறி தொடக்கம்", "grp_close": "அடைப்புக்குறி முடிவு", "chunk_frac": "பின்னப் பகுதி",
        "chunk_group": "கோவைத் தொகுதி", "changed_to": "இப்போது", "is": "க்கு", "both": "இரு பக்கமும்", "step_recorded": "படி பதிவு", "left": "இடது பக்கம்", "right": "வலது பக்கம்",
        "numerator": "தொகுதி", "denominator": "பகுதி", "term": "உறுப்பு", "base": "அடிமானம்", "exponent": "அடுக்கு", "angle": "கோணம்",
    },
}

READBACK = {
    "en": {"ADD_BOTH_SIDES": "Add {op} to both sides", "SUB_BOTH_SIDES": "Subtract {op} from both sides", "MUL_BOTH_SIDES": "Multiply both sides by {op}",
           "DIV_BOTH_SIDES": "Divide both sides by {op}", "INVERT_BOTH_SIDES": "Invert both sides", "SUBSTITUTE_GIVEN": "Substitute {op}",
           "COMMIT_EXPRESSION": "{op}", "all": "all known values"},
    "hi": {"ADD_BOTH_SIDES": "दोनों पक्षों में {op} जोड़ें", "SUB_BOTH_SIDES": "दोनों पक्षों से {op} घटाएँ", "MUL_BOTH_SIDES": "दोनों पक्षों को {op} से गुणा करें",
           "DIV_BOTH_SIDES": "दोनों पक्षों को {op} से भाग दें", "INVERT_BOTH_SIDES": "दोनों पक्ष पलटें", "SUBSTITUTE_GIVEN": "{op} का मान रखें",
           "COMMIT_EXPRESSION": "{op}", "all": "सभी ज्ञात राशियों"},
    "ta": {"ADD_BOTH_SIDES": "இரு பக்கமும் {op} கூட்டவும்", "SUB_BOTH_SIDES": "இரு பக்கமும் {op} கழிக்கவும்", "MUL_BOTH_SIDES": "இரு பக்கத்தையும் {op} ஆல் பெருக்கவும்",
           "DIV_BOTH_SIDES": "இரு பக்கத்தையும் {op} ஆல் வகுக்கவும்", "INVERT_BOTH_SIDES": "இரு பக்கத்தையும் தலைகீழாக்கவும்", "SUBSTITUTE_GIVEN": "{op} மதிப்பைப் பிரதியிடவும்",
           "COMMIT_EXPRESSION": "{op}", "all": "தெரிந்த எல்லா மதிப்புகள்"},
}

# Hints deliberately contain no digits and no number words, so they cannot carry an answer. [nudge, concrete]
HINTS = {
    "PARALLEL_SERIES_CONFUSION": {
        "en": ["Look at how these resistors are joined. Is this a series path or parallel branches?", "Parallel resistors do not add directly. Add their reciprocals, then invert the sum."],
        "hi": ["देखिए ये प्रतिरोध कैसे जुड़े हैं। यह श्रेणीक्रम है या समानांतर शाखाएँ?", "समानांतर प्रतिरोध सीधे नहीं जुड़ते। उनके व्युत्क्रम जोड़िए, फिर योग को पलटिए।"],
        "ta": ["இந்த மின்தடைகள் எப்படி இணைக்கப்பட்டுள்ளன? தொடர் இணைப்பா, பக்க இணைப்பா?", "பக்க இணைப்பில் மின்தடைகளை நேராகக் கூட்டக் கூடாது. தலைகீழ் மதிப்புகளைக் கூட்டி, பிறகு தலைகீழாக்கவும்."]},
    "RECIPROCAL_INVERSION_OMITTED": {
        "en": ["The previous line had the reciprocal of the unknown. What happened to it?", "When you turn over the left side, turn over the right side as well."],
        "hi": ["पिछली पंक्ति में अज्ञात राशि का व्युत्क्रम था। उसका क्या हुआ?", "बायाँ पक्ष पलटने पर दायाँ पक्ष भी पलटिए।"],
        "ta": ["முந்தைய வரியில் தெரியாத மதிப்பின் தலைகீழ் இருந்தது. அது என்ன ஆனது?", "இடது பக்கத்தைத் தலைகீழாக்கினால், வலது பக்கத்தையும் தலைகீழாக்கவும்."]},
    "FRACTION_DENOMINATOR_ADD_ERROR": {
        "en": ["Check the denominators in this fraction sum.", "Denominators are not added. Rewrite the fractions with a common denominator, then add only the numerators."],
        "hi": ["इस भिन्न-योग में हर की जाँच कीजिए।", "हर को जोड़ा नहीं जाता। भिन्नों को समान हर में बदलिए, फिर केवल अंश जोड़िए।"],
        "ta": ["இந்தப் பின்னக் கூட்டலில் பகுதிகளைச் சரிபார்க்கவும்.", "பகுதிகளைக் கூட்டக் கூடாது. பொதுப் பகுதிக்கு மாற்றி, தொகுதிகளை மட்டும் கூட்டவும்."]},
    "SIGN_FLIP_ERROR": {
        "en": ["Check the sign of the term you moved across the equals sign.", "To remove an added term, subtract it from both sides. To remove a subtracted term, add it to both sides."],
        "hi": ["बराबर के पार ले जाए गए पद का चिह्न जाँचिए।", "जुड़े हुए पद को हटाने के लिए उसे दोनों पक्षों से घटाइए। घटे हुए पद के लिए दोनों पक्षों में जोड़िए।"],
        "ta": ["சமக்குறியைத் தாண்டி நகர்த்திய உறுப்பின் குறியைச் சரிபார்க்கவும்.", "கூட்டப்பட்ட உறுப்பை நீக்க இரு பக்கமும் கழிக்கவும். கழிக்கப்பட்ட உறுப்பை நீக்க இரு பக்கமும் கூட்டவும்."]},
    "DISTRIBUTIVE_EXPANSION_INCOMPLETE": {
        "en": ["Look at the bracket again. Did the outside factor reach every term?", "Multiply each term inside the bracket by the outside factor."],
        "hi": ["कोष्ठक को फिर देखिए। क्या बाहर का गुणक हर पद तक पहुँचा?", "कोष्ठक के भीतर के प्रत्येक पद को बाहर के गुणक से गुणा कीजिए।"],
        "ta": ["அடைப்புக்குறியை மீண்டும் பார்க்கவும். வெளியே உள்ள காரணி எல்லா உறுப்புகளையும் பெருக்கியதா?", "அடைப்புக்குறிக்குள் உள்ள ஒவ்வொரு உறுப்பையும் வெளிக் காரணியால் பெருக்கவும்."]},
    "DIVISION_ONE_TERM_ONLY": {
        "en": ["You divided, but did every term get divided?", "Divide every term on both sides, or first remove the added term."],
        "hi": ["आपने भाग दिया, पर क्या हर पद में भाग लगा?", "दोनों पक्षों के प्रत्येक पद में भाग दीजिए, या पहले जुड़ा हुआ पद हटाइए।"],
        "ta": ["வகுத்தீர்கள்; ஆனால் எல்லா உறுப்புகளையும் வகுத்தீர்களா?", "இரு பக்கங்களிலும் உள்ள ஒவ்வொரு உறுப்பையும் வகுக்கவும், அல்லது முதலில் கூட்டப்பட்ட உறுப்பை நீக்கவும்."]},
    "PERCENT_BASE_REVERSAL_DI": {
        "en": ["Which value is the starting value for this percentage change?", "Divide the change by the earlier value, not by the later value."],
        "hi": ["इस प्रतिशत परिवर्तन में आरंभिक मान कौन-सा है?", "परिवर्तन को पहले वाले मान से भाग दीजिए, बाद वाले मान से नहीं।"],
        "ta": ["இந்தச் சதவீத மாற்றத்தில் தொடக்க மதிப்பு எது?", "மாற்றத்தை முந்தைய மதிப்பால் வகுக்கவும், பிந்தைய மதிப்பால் அல்ல."]},
    "WRONG_GIVEN_SUBSTITUTION": {
        "en": ["Compare each substituted number with the list of givens.", "A value has gone to the wrong symbol. Match each symbol with its own given value."],
        "hi": ["रखे गए मानों को दी गई राशियों की सूची से मिलाइए।", "कोई मान गलत प्रतीक पर रखा गया है। हर प्रतीक के लिए उसी का दिया हुआ मान रखिए।"],
        "ta": ["பிரதியிட்ட எண்களைக் கொடுக்கப்பட்ட பட்டியலுடன் ஒப்பிடவும்.", "ஒரு மதிப்பு தவறான குறியீட்டில் இடப்பட்டுள்ளது. ஒவ்வொரு குறியீட்டிற்கும் அதற்குரிய மதிப்பை இடவும்."]},
    "DOMAIN_RESTRICTION_VIOLATED": {
        "en": ["Test this value in the earlier line. Is every denominator still allowed?", "This value makes a denominator vanish, so it cannot be a solution."],
        "hi": ["इस मान को पिछली पंक्ति में रखकर देखिए। क्या हर मान्य रहता है?", "इस मान पर भिन्न परिभाषित नहीं रहती, इसलिए यह हल नहीं हो सकता।"],
        "ta": ["இந்த மதிப்பை முந்தைய வரியில் இட்டுப் பார்க்கவும். பகுதி செல்லுபடியாகுமா?", "இந்த மதிப்பு பகுதியை மறையச் செய்கிறது; எனவே இது தீர்வாக முடியாது."]},
    "GENERAL_NON_EQUIVALENT_STEP": {
        "en": ["This line does not follow from the line before it. Compare them side by side.", "Check that exactly the same operation was applied to both sides."],
        "hi": ["यह पंक्ति पिछली पंक्ति से नहीं निकलती। दोनों पंक्तियों की तुलना कीजिए।", "जाँचिए कि दोनों पक्षों पर बिल्कुल समान संक्रिया की गई है।"],
        "ta": ["இந்த வரி முந்தைய வரியிலிருந்து வரவில்லை. வரிகளை ஒப்பிட்டுப் பார்க்கவும்.", "இரு பக்கங்களிலும் அதே செயல் செய்யப்பட்டதா எனச் சரிபார்க்கவும்."]},
    "NEXT_SUBSTITUTE": {
        "en": ["Some symbols in this line have known values.", "Substitute the known values from the givens list."],
        "hi": ["इस पंक्ति के कुछ प्रतीकों के मान दिए गए हैं।", "दी गई राशियों की सूची से ज्ञात मान रखिए।"],
        "ta": ["இந்த வரியில் சில குறியீடுகளின் மதிப்புகள் தெரியும்.", "கொடுக்கப்பட்ட பட்டியலிலிருந்து மதிப்புகளைப் பிரதியிடவும்."]},
    "NEXT_EXPAND_BRACKET": {
        "en": ["There is a factor outside a bracket.", "Either divide both sides by that factor, or expand the bracket fully."],
        "hi": ["कोष्ठक के बाहर कोई गुणक है।", "या तो दोनों पक्षों को उस गुणक से भाग दीजिए, या कोष्ठक पूरा खोलिए।"],
        "ta": ["அடைப்புக்குறிக்கு வெளியே ஒரு காரணி உள்ளது.", "இரு பக்கத்தையும் அந்தக் காரணியால் வகுக்கவும், அல்லது அடைப்புக்குறியை முழுவதும் விரிக்கவும்."]},
    "NEXT_GATHER_UNKNOWN": {
        "en": ["The unknown is on both sides.", "Subtract a term with the unknown from both sides, so that it disappears from its side."],
        "hi": ["अज्ञात दोनों ओर है।", "अज्ञात वाला कोई पद दोनों पक्षों से घटाएँ, ताकि वह अपनी ओर से हट जाए।"],
        "ta": ["தெரியாதது இரு பக்கங்களிலும் உள்ளது.", "தெரியாதது உள்ள உறுப்பை இரு பக்கங்களிலிருந்தும் கழிக்கவும்; அது அதன் பக்கத்திலிருந்து நீங்கும்."],
    },
    "NEXT_COMBINE_UNKNOWN": {
        "en": ["The unknown is in several terms on the same side.", "Combine those terms. If they are fractions, first multiply every term by a common denominator."],
        "hi": ["अज्ञात इसी ओर के कई पदों में है।", "उन पदों को मिलाएँ। अगर वे भिन्न हैं, तो पहले हर पद को समान हर से गुणा करें।"],
        "ta": ["அந்தப் பக்கத்தின் பல உறுப்புகளில் தெரியாதது உள்ளது.", "அந்த உறுப்புகளைச் சேர்க்கவும். அவை பின்னங்கள் என்றால், முதலில் ஒவ்வோர் உறுப்பையும் பொதுப் பகுதியால் பெருக்கவும்."],
    },
    "NEXT_REMOVE_TERM": {
        "en": ["Another term shares a side with the unknown.", "Undo that extra term by using the opposite operation on both sides."],
        "hi": ["अज्ञात राशि के साथ कोई और पद है।", "उस अतिरिक्त पद को हटाने के लिए दोनों पक्षों पर विपरीत संक्रिया कीजिए।"],
        "ta": ["தெரியாத மதிப்புடன் வேறொரு உறுப்பும் உள்ளது.", "அந்த உறுப்பை நீக்க இரு பக்கத்திலும் எதிர்ச் செயலைச் செய்யவும்."]},
    "NEXT_DIVIDE_COEFFICIENT": {
        "en": ["The unknown still has a multiplier.", "Divide both sides by the number that multiplies the unknown."],
        "hi": ["अज्ञात राशि के साथ अभी कोई गुणक है।", "दोनों पक्षों को अज्ञात के गुणक से भाग दीजिए।"],
        "ta": ["தெரியாத மதிப்பு இன்னும் பெருக்கப்பட்டுள்ளது.", "அதைப் பெருக்கும் எண்ணால் இரு பக்கத்தையும் வகுக்கவும்."]},
    "NEXT_INVERT": {
        "en": ["The unknown is in a denominator.", "Invert both sides to bring the unknown up."],
        "hi": ["अज्ञात राशि हर में है।", "अज्ञात को ऊपर लाने के लिए दोनों पक्ष पलटिए।"],
        "ta": ["தெரியாத மதிப்பு பகுதியில் உள்ளது.", "அதை மேலே கொண்டுவர இரு பக்கத்தையும் தலைகீழாக்கவும்."]},
    "NEXT_SIMPLIFY": {
        "en": ["The numbers on a side can still be combined.", "Work out the arithmetic on that side and write the result."],
        "hi": ["किसी पक्ष की संख्याएँ अभी जोड़ी या सरल की जा सकती हैं।", "उस पक्ष का अंकगणित हल करके परिणाम लिखिए।"],
        "ta": ["ஒரு பக்கத்தில் உள்ள எண்களை இன்னும் சுருக்கலாம்.", "அந்தப் பக்கத்தின் கணக்கைச் செய்து விடையை எழுதவும்."]},
    "NEXT_DONE": {
        "en": ["The unknown is alone. Check your result in the original problem.", "Read the question again and make sure this is the quantity it asks for."],
        "hi": ["अज्ञात राशि अकेली है। परिणाम को मूल प्रश्न में जाँचिए।", "प्रश्न फिर पढ़िए और देखिए कि यही राशि पूछी गई है।"],
        "ta": ["தெரியாத மதிப்பு தனியாக உள்ளது. மூலக் கேள்வியில் விடையைச் சரிபார்க்கவும்.", "கேள்வியை மீண்டும் படித்து, இதுவே கேட்கப்பட்டதா எனப் பார்க்கவும்."]},
    "NEXT_GENERAL": {
        "en": ["Find the unknown first, then ask what is being done to it.", "Undo the operations around the unknown, starting from the outside."],
        "hi": ["पहले अज्ञात राशि पहचानिए, फिर देखिए उस पर क्या संक्रिया हो रही है।", "अज्ञात के आस-पास की संक्रियाओं को बाहर से शुरू करके हटाइए।"],
        "ta": ["முதலில் தெரியாத மதிப்பைக் கண்டறியவும்; அதன் மீது என்ன செயல் நடக்கிறது எனப் பார்க்கவும்.", "வெளியிலிருந்து தொடங்கி, அதைச் சுற்றியுள்ள செயல்களை நீக்கவும்."]},
}

TABLE = {
    "en": {"row": "Row", "col": "Column", "value": "Value", "missing": "no value given", "sum": "sum", "difference": "difference", "ratio": "ratio", "percent_of": "percent of", "percent_change": "percentage change", "average": "average"},
    "hi": {"row": "पंक्ति", "col": "स्तंभ", "value": "मान", "missing": "मान नहीं दिया गया", "sum": "योग", "difference": "अंतर", "ratio": "अनुपात", "percent_of": "का प्रतिशत", "percent_change": "प्रतिशत परिवर्तन", "average": "औसत"},
    "ta": {"row": "வரிசை", "col": "நெடுவரிசை", "value": "மதிப்பு", "missing": "மதிப்பு தரப்படவில்லை", "sum": "கூட்டுத்தொகை", "difference": "வித்தியாசம்", "ratio": "விகிதம்", "percent_of": "சதவீதம்", "percent_change": "சதவீத மாற்றம்", "average": "சராசரி"},
}


def cells(dots: str) -> str:
    return "".join(chr(0x2800 + sum(1 << (int(d) - 1) for d in part)) for part in dots.split("-"))


# Dot patterns cross-checked against liblouis devanagari.cti and ta-ta-g1.ctb (Bharati Braille).
DEVANAGARI = {
    "ँ": "3", "ं": "56", "ः": "6", "अ": "1", "आ": "345", "इ": "24", "ई": "35", "उ": "136", "ऊ": "1256", "ऋ": "5-1235", "ऍ": "34", "ए": "15",
    "ऐ": "34", "ऑ": "1346", "ओ": "135", "औ": "246", "क": "13", "ख": "46", "ग": "1245", "घ": "126", "ङ": "346", "च": "14", "छ": "16", "ज": "245",
    "झ": "356", "ञ": "25", "ट": "23456", "ठ": "2456", "ड": "1246", "ढ": "123456", "ण": "3456", "त": "2345", "थ": "1456", "द": "145", "ध": "2346",
    "न": "1345", "प": "1234", "फ": "124", "ब": "12", "भ": "45", "म": "134", "य": "13456", "र": "1235", "ल": "123", "ळ": "456", "व": "1236",
    "श": "146", "ष": "12346", "स": "234", "ह": "125", "ऽ": "2", "ा": "345", "ि": "24", "ी": "35", "ु": "136", "ू": "1256", "ृ": "5-1235",
    "ॅ": "1346", "े": "15", "ै": "34", "ॉ": "1346", "ो": "135", "ौ": "246", "्": "4", "।": "256", "॥": "256-256",
}
NUKTA = {"क": "5-13", "ख": "5-46", "ग": "5-1245", "ज": "5-245", "ड": "12456", "ढ": "5-12456", "फ": "5-124", "य": "5-13456"}
TAMIL = {
    "ஂ": "56", "ஃ": "6", "அ": "1", "ஆ": "345", "இ": "24", "ஈ": "35", "உ": "136", "ஊ": "1256", "எ": "26", "ஏ": "15", "ஐ": "34", "ஒ": "1346",
    "ஓ": "135", "ஔ": "246", "க": "13", "ங": "346", "ச": "14", "ஜ": "245", "ஞ": "25", "ட": "23456", "ண": "3456", "த": "2345", "ந": "1345",
    "ன": "56", "ப": "1234", "ம": "134", "ய": "13456", "ர": "1235", "ற": "12456", "ல": "123", "ள": "456", "ழ": "12356", "வ": "1236", "ஶ": "146",
    "ஷ": "12346", "ஸ": "234", "ஹ": "125", "ா": "345", "ி": "24", "ீ": "35", "ு": "136", "ூ": "1256", "ெ": "26", "ே": "15", "ை": "34",
    "ொ": "1346", "ோ": "135", "ௌ": "246", "்": "4",
}
LATIN = "1 12 14 145 15 124 1245 125 24 245 13 123 134 1345 135 1234 12345 1235 234 2345 136 1236 2456 1346 13456 1356".split()
PUNCT = {",": "2", ";": "23", ":": "25", ".": "256", "?": "236", "!": "235", "-": "36", "–": "36", "—": "36-36", "'": "3", '"': "2356", "(": "2356", ")": "2356",
         "=": "46-13", "+": "346", "*": "16", "×": "16", "⋅": "16", "/": "34", "%": "4-356", "°": "46-16", "₹": "4-1235", "|": "456", "^": "45", "_": "56"}
BRF = " A1B'K2L@CIF/MSP\"E3H9O6R^DJG>NTQ,*5<-U8V.%[$+X!&;:4\\0Z7(_?W]#Y)="


def build_braille() -> dict:
    bh = {k: cells(v) for k, v in {**DEVANAGARI, **TAMIL, **PUNCT}.items()}
    return {
        "bharati": {nfc(k): v for k, v in bh.items()},
        "nukta": {k: cells(v) for k, v in NUKTA.items()},
        "conjuncts": {"क्ष": cells("12345"), "ज्ञ": cells("156"), "க்ஷ": cells("12345")},
        "virama": ["्", "்"],
        "latin": "".join(cells(d) for d in LATIN),
        "digits": "".join(cells(d) for d in "245 1 12 14 145 15 124 1245 125 24".split()),
        "number_sign": cells("3456"), "capital": cells("6"), "letter_sign": cells("56"),
        "nemeth_digits": "".join(cells(d) for d in "356 2 23 25 256 26 235 2356 236 35".split()),
        "nemeth": {"decimal": cells("46"), "minus": cells("36"), "plus": cells("346"), "dot": cells("16"), "equals": cells("46-13"), "open": cells("12356"),
                   "close": cells("23456"), "frac_open": cells("1456"), "frac_over": cells("34"), "frac_close": cells("3456"), "complex": cells("6"),
                   "sup": cells("45"), "sub": cells("56"), "base": cells("5"), "space": "\u2800"},
        "brf": BRF,
    }


def split(d: dict) -> dict:
    return {k: [nfc(p) for p in v.split("|")] for k, v in d.items()}


def build_locales() -> None:
    """interface_text.txt -> static/locales/{en,hi,ta}.json. Fails on a missing translation or a lost {placeholder}."""
    import re

    out = {"en": {}, "hi": {}, "ta": {}}
    for n, line in enumerate((Path(__file__).parent / "interface_text.txt").read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip() or line.startswith("#"):
            continue
        cells = [c.strip() for c in line.split("||")]
        if len(cells) != 4 or not all(cells) or cells[0] in out["en"]:
            raise SystemExit(f"interface_text.txt line {n}: needs a unique key and three texts")
        if len({tuple(sorted(re.findall(r"{\w+}", c))) for c in cells[1:]}) != 1:
            raise SystemExit(f"interface_text.txt line {n}: placeholders differ between languages")
        for lang, text in zip(out, cells[1:]):
            out[lang][cells[0]] = nfc(text)
    folder = OUT.parent / "locales"
    folder.mkdir(exist_ok=True)
    for lang, d in out.items():
        (folder / f"{lang}.json").write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":"), sort_keys=True), encoding="utf-8", newline="\n")


def build_packs() -> None:
    """The bundled problems for offline use, exactly as the API serves them."""
    import sys

    sys.path.insert(0, str(OUT.parents[2]))
    from svaraganit.curriculum_packs import public_pack
    from svaraganit.problems import product_problems

    packs = [public_pack(p) for p in product_problems()]
    (OUT / "packs.json").write_text(json.dumps(packs, ensure_ascii=False, separators=(",", ":"), sort_keys=True), encoding="utf-8", newline="\n")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    LAB.mkdir(exist_ok=True)
    assert len(BRF) == 64
    lexicon = {
        "version": "5.1.0",
        "numbers": build_numbers(),
        "phrases": split(PHRASES),
        "letters": split(LETTERS),
        "commands": split(COMMANDS),
        "fillers": [nfc(w) for w in FILLERS.split("|")],
        "auxiliary": [nfc(w) for w in AUXILIARY.split("|")],
        "vocab": {k: {a: nfc(b) for a, b in v.items()} for k, v in VOCAB.items()},
        "readback": READBACK,
        "hints": HINTS,
        "table": TABLE,
    }
    for name, data in (("lexicon", lexicon), ("braille", build_braille())):
        ((LAB if name == "braille" else OUT) / f"{name}.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":"), sort_keys=True), encoding="utf-8", newline="\n")
    build_locales()
    build_packs()
    print("numbers:", len(lexicon["numbers"]["words"]), "bytes:", sum(p.stat().st_size for p in OUT.glob("*.json")))


if __name__ == "__main__":
    main()
