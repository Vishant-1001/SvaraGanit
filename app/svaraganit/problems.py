"""The product's problems: six skills in order, each in Hindi, Tamil and English. All written for this project.

Every skill has a worked example, a practice problem and an independent task with different numbers. Titles name the skill,
not a school class, because nobody has mapped these to a syllabus.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Dict, List, Tuple

from .ast_engine import parse_equation_to_ast, symbols_in
from .models import LocaleCode, PracticeItem, SvaraPack, WorkedStep

NOTE = "Original practice item written for this project."
Words = Dict[str, str]

WHY: Dict[str, Words] = {
    "sub": {"en": "Subtract the same number from both sides.", "hi": "दोनों पक्षों से वही संख्या घटाएँ।", "ta": "இரு பக்கங்களிலிருந்தும் அதே எண்ணைக் கழிக்கவும்."},
    "add": {"en": "Add the same number to both sides.", "hi": "दोनों पक्षों में वही संख्या जोड़ें।", "ta": "இரு பக்கங்களிலும் அதே எண்ணைக் கூட்டவும்."},
    "simplify": {"en": "Simplify both sides.", "hi": "दोनों पक्ष सरल करें।", "ta": "இரு பக்கங்களையும் சுருக்கவும்."},
    "divide": {"en": "Divide both sides by the number in front of the unknown.", "hi": "अज्ञात के साथ लिखी संख्या से दोनों पक्षों को भाग दें।", "ta": "தெரியாததின் முன் உள்ள எண்ணால் இரு பக்கங்களையும் வகுக்கவும்."},
    "expand": {"en": "Multiply every term inside the bracket.", "hi": "कोष्ठक के हर पद को बाहर की संख्या से गुणा करें।", "ta": "அடைப்புக்குள் உள்ள ஒவ்வோர் உறுப்பையும் வெளியே உள்ள எண்ணால் பெருக்கவும்."},
    "gather": {"en": "Subtract the same x term from both sides, so x is on one side only.", "hi": "दोनों पक्षों से x वाला वही पद घटाएँ, ताकि x एक ही ओर रहे।", "ta": "x ஒரு பக்கத்தில் மட்டும் இருக்க, அதே x உறுப்பை இரு பக்கங்களிலிருந்தும் கழிக்கவும்."},
    "clear": {"en": "Multiply every term by 6 to clear the fractions.", "hi": "भिन्न हटाने के लिए हर पद को 6 से गुणा करें।", "ta": "பின்னங்களை நீக்க ஒவ்வோர் உறுப்பையும் 6 ஆல் பெருக்கவும்."},
    "like": {"en": "Add the like terms.", "hi": "समान पद जोड़ें।", "ta": "ஒத்த உறுப்புகளைக் கூட்டவும்."},
    "times_x": {"en": "Multiply both sides by x. This needs x to be different from zero.", "hi": "दोनों पक्षों को x से गुणा करें। इसके लिए x शून्य नहीं होना चाहिए।", "ta": "இரு பக்கங்களையும் x ஆல் பெருக்கவும். இதற்கு x பூஜ்யமாக இருக்கக்கூடாது."},
}
SOLVE: Words = {"en": "Solve: {}", "hi": "हल करें: {}", "ta": "தீர்க்கவும்: {}"}

# skill, titles, ids kept from earlier versions, practice, worked (first line, steps), independent task
SKILLS = [
    ("1", {"en": "1. Two steps", "hi": "1. दो चरण", "ta": "1. இரண்டு படிகள்"}, {"ta": "tn_ta_algebra_09"},
     ("2*x + 4 = 18", None), ("3*x + 6 = 21", [("3*x + 6 - 6 = 21 - 6", "sub"), ("3*x = 15", "simplify"), ("x = 5", "divide")]),
     ("y/2 - 3 = 5", {"en": "Half of a number, less 3, is 5. Find the number y.", "hi": "किसी संख्या के आधे से 3 घटाने पर 5 मिलता है। वह संख्या y निकालें।", "ta": "ஒரு எண்ணின் பாதியிலிருந்து 3 ஐக் கழித்தால் 5 கிடைக்கும். அந்த எண் y ஐக் காண்க."})),
    ("2", {"en": "2. Brackets", "hi": "2. कोष्ठक", "ta": "2. அடைப்புக்குறிகள்"}, {"hi": "ncert_hi_algebra_09"},
     ("3*(x + 2) = 21", None), ("2*(x + 2) = 10", [("2*x + 4 = 10", "expand"), ("2*x = 6", "sub"), ("x = 3", "divide")]),
     ("5*(n + 4) = 60", {"en": "A rectangle is n + 4 long and 5 wide. Its area is 60. Find n.", "hi": "एक आयत की लंबाई n + 4 और चौड़ाई 5 है। क्षेत्रफल 60 है। n निकालें।", "ta": "ஒரு செவ்வகத்தின் நீளம் n + 4, அகலம் 5. அதன் பரப்பளவு 60. n ஐக் காண்க."})),
    ("3", {"en": "3. The unknown on both sides", "hi": "3. दोनों ओर अज्ञात", "ta": "3. இரு பக்கமும் தெரியாதது"}, {},
     ("5*x - 2 = 3*x + 8", None), ("7*x + 3 = 4*x + 15", [("3*x + 3 = 15", "gather"), ("3*x = 12", "sub"), ("x = 4", "divide")]),
     ("9*m - 5 = 6*m + 16", None)),
    ("4", {"en": "4. Fractions", "hi": "4. भिन्न", "ta": "4. பின்னங்கள்"}, {},
     ("x/2 + x/3 = 10", None), ("x/3 + x/6 = 4", [("2*x + x = 24", "clear"), ("3*x = 24", "like"), ("x = 8", "divide")]),
     ("k/4 + k/2 = 15", None)),
    ("5", {"en": "5. The unknown below the line", "hi": "5. हर में अज्ञात", "ta": "5. பகுதியில் தெரியாதது"}, {"en": "en_rational_algebra_10"},
     ("6/x + 1 = 4", None), ("10/x + 3 = 8", [("10/x = 5", "sub"), ("10 = 5*x", "times_x"), ("x = 2", "divide")]),
     ("60/s + 1 = 3", {"en": "A 60 km trip at speed s takes 1 hour less than 3 hours. Find s.", "hi": "s चाल से 60 किमी की यात्रा में 3 घंटे से 1 घंटा कम लगता है। s निकालें।", "ta": "s வேகத்தில் 60 கிமீ பயணத்திற்கு 3 மணி நேரத்தைவிட 1 மணி நேரம் குறைவாக ஆகும். s ஐக் காண்க."})),
    ("6", {"en": "6. From words to an equation", "hi": "6. शब्दों से समीकरण", "ta": "6. சொற்களிலிருந்து சமன்பாடு"}, {},
     ("2*n + 7 = 25", {"en": "Twice a number n, plus 7, is 25. Find n.", "hi": "किसी संख्या n के दोगुने में 7 जोड़ने पर 25 मिलता है। n निकालें।", "ta": "ஒரு எண் n இன் இரு மடங்குடன் 7 ஐக் கூட்டினால் 25 கிடைக்கும். n ஐக் காண்க."}),
     ("3*n - 4 = 20", [("3*n = 24", "add"), ("n = 8", "divide")], {"en": "Three times a number n, less 4, is 20. Find n.", "hi": "किसी संख्या n के तीन गुने से 4 घटाने पर 20 मिलता है। n निकालें।", "ta": "ஒரு எண் n இன் மூன்று மடங்கிலிருந்து 4 ஐக் கழித்தால் 20 கிடைக்கும். n ஐக் காண்க."}),
     ("p + 3*p = 48", {"en": "Meena is p years old. Her mother is three times as old. Together their ages make 48. Find p.", "hi": "मीना की आयु p वर्ष है। उसकी माँ की आयु उससे तीन गुनी है। दोनों की आयु का योग 48 है। p निकालें।", "ta": "மீனாவின் வயது p. அவளுடைய அம்மாவின் வயது அதன் மூன்று மடங்கு. இருவரின் வயதுகளின் கூடுதல் 48. p ஐக் காண்க."})),
]


@lru_cache(maxsize=1)
def _build() -> Tuple[SvaraPack, ...]:
    out: List[SvaraPack] = []
    for lang in ("hi", "ta", "en"):
        for no, titles, ids, practice, worked, own in SKILLS:
            pid = ids.get(lang, f"skill_{no}_{lang}")

            def item(kind: str, first: str, words, steps=()) -> PracticeItem:
                return PracticeItem(item_id=f"{pid}:{kind}", problem_statement=words[lang] if words else SOLVE[lang].format(first.replace("*", "")), allowed_symbols=symbols_in(parse_equation_to_ast(first)),
                                    initial_expression=first, steps=[WorkedStep(expression=e, reason=WHY[w][lang]) for e, w in steps])

            p = item("practice", *practice)
            ast = parse_equation_to_ast(p.initial_expression)
            out.append(SvaraPack(pack_id=pid, title=titles[lang], problem_statement=p.problem_statement, domain="algebra", locale=LocaleCode(lang), allowed_symbols=p.allowed_symbols, initial_expression=p.initial_expression, initial_ast=ast,
                                 target_symbol=p.allowed_symbols[0], source_note=NOTE, worked_example=item("worked", worked[0], worked[2] if len(worked) > 2 else None, worked[1]), transfer=item("transfer", *own)))
    return tuple(out)


def product_problems() -> List[SvaraPack]:
    return [p.model_copy(deep=True) for p in _build()]
