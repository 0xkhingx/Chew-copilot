"""
Detect language from text: returns one of "en", "pcm", "yo", "ig", "ha".
Uses langdetect first for English; for Nigerian languages uses a BTL few-shot classifier.
"""

from agent.btl_client import chat

LANG_CODES = {"en", "pcm", "yo", "ig", "ha"}
LANG_NAMES = {"en": "English", "pcm": "Pidgin", "yo": "Yoruba", "ig": "Igbo", "ha": "Hausa"}

FEW_SHOT_CLASSIFIER = (
    "Classify the language of the following text into exactly one of these 5 codes:\n"
    "  en = English\n"
    "  pcm = Nigerian Pidgin\n"
    "  yo = Yoruba\n"
    "  ig = Igbo\n"
    "  ha = Hausa\n\n"
    "Examples:\n"
    "Text: How are you doing today?\n"
    "Code: en\n\n"
    "Text: How you dey? Wetin dey happen?\n"
    "Code: pcm\n\n"
    "Text: Bawo ni o se wa?\n"
    "Code: yo\n\n"
    "Text: Kedu ka i mere?\n"
    "Code: ig\n\n"
    "Text: Yaya dai? Ina kwana?\n"
    "Code: ha\n\n"
    "Text: Pikin get fever since morning\n"
    "Code: pcm\n\n"
    "Text: Omo mi n gbona pupo\n"
    "Code: yo\n\n"
    "Text: Yaro na yana da tari\n"
    "Code: ha\n\n"
    "Respond with ONLY the 2-letter code, nothing else.\n\n"
    "Text: {text}\n"
    "Code:"
)


def detect_language(text: str) -> str:
    text = text.strip()
    if not text or len(text) < 3:
        return "en"

    # First try langdetect for English detection
    try:
        from langdetect import detect, DetectorFactory
        DetectorFactory.seed = 0
        lang = detect(text)
        if lang == "en":
            # Verify it's not Pidgin by checking for common Pidgin markers
            pidgin_markers = ["dey", "na", "dem", "wetin", "abeg", "no be", "dey", "pikin", "sabi"]
            if any(m in text.lower() for m in pidgin_markers):
                return "pcm"
            return "en"
    except Exception:
        pass

    # Fall back to BTL few-shot classifier
    try:
        response = chat(
            messages=[{"role": "user", "content": FEW_SHOT_CLASSIFIER.format(text=text)}],
            system="You classify languages. Return only the 2-letter code.",
        )
        code = response.strip().lower()
        if code in LANG_CODES:
            return code
    except Exception:
        pass

    return "en"
