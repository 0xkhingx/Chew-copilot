"""
Translate Nigerian language medical queries to English keywords for RAG retrieval.
"""

from agent.btl_client import chat

# Simple dictionary fallback for common medical terms
TERM_MAP = {
    "yo": {
        "iba": "fever",
        "igbe": "diarrhea stool",
        "gbuuru": "watery",
        "eebi": "vomiting",
        "tari": "cough",
        "ikun": "stomach",
        "inu": "abdomen inside",
        "omi": "water",
        "ara": "body",
        "oju": "eye",
        "owo": "hand",
        "ese": "leg",
        "orun": "neck",
        "igbona": "fever hot",
        "otutu": "cold",
        "eti": "ear",
        "imu": "nose",
        "enu": "mouth",
        "pa": "kill hurt",
        "ku": "die",
        "sun": "sleep",
        "jeun": "eat",
        "mu": "drink",
        "lo": "go",
        "wa": "come",
        "fún": "give",
        "ní": "have",
        "nira": "difficult hard irritable",
        "bi": "vomit give birth",
        "dabi": "seem like",
        "pupo": "much many",
        "diẹ": "a little",
        "kò sí": "none",
        "omo": "child",
        "mi": "my",
        "rẹ": "your his her",
        "ọmọ": "child",
        "ń": "is are",
        "sì": "and also",
        "sugbon": "but",
        "tabi": "or",
        "ko sí": "no none absent",
        "ko si": "no none absent",
        "ọwọ": "hand",
        "omi": "water",
        "ọfun": "throat",
        "àrùn": "illness disease",
        "àìsàn": "sickness",
        "ehin": "back",
        "eto": "ear",
        "imú": "nose",
        "ẹnu": "mouth",
        "eje": "blood",
        "eso": "stool fruit",
        "ngbiya": "thirsty eager drink",
        "gbígbóná": "hot feverish",
        "agbara": "strength energy",
        "okun": "strength",
        "alailagbara": "weak",
    },
    "ha": {
        "zazzabi": "fever",
        "tari": "cough",
        "gudawa": "diarrhea",
        "amai": "vomiting",
        "jinjiri": "baby infant",
        "yaro": "child",
        "yara": "room",
        "ciwo": "pain sick",
        "kai": "head",
        "ciki": "stomach inside",
        "nonon": "breast",
        "ruwa": "water",
        "jiki": "body",
        "ido": "eye",
        "hannu": "hand",
        "kafa": "leg",
        "numfashi": "breathing",
        "daurayi": "fever malaria",
        "mara": "little",
        "babu": "none",
        "da": "with",
        "ba": "no not",
        "ina": "where",
        "me": "what",
        "sun": "they",
        "yana": "he has",
        "tana": "she has",
    },
    "ig": {
        "iba": "fever",
        "afọ": "diarrhea stomach",
        "ọgbụgbọ": "vomiting",
        "ụkwara": "cough",
        "nwa": "child",
        "ime": "inside stomach",
        "anya": "eye",
        "aka": "hand",
        "ụkwụ": "leg",
        "isi": "head",
        "ahụ": "body",
        "mmiri": "water",
        "ị he": "eat",
        "ụra": "sleep",
        "ike": "strength difficult",
        "mgbu": "pain",
        "ọkụ": "fever hot",
        "ọbara": "blood",
        "enweghị": "no none",
        "nwere": "have",
        "na": "and with",
        "ọ bụ": "it is",
    },
}


import re


def _dictionary_translate(text: str, lang: str) -> str:
    """Simple dictionary-based translation for common medical terms.
    Uses word-boundary matching to avoid false substring matches.
    """
    tokens = re.split(r"(\W+)", text.lower())
    terms = TERM_MAP.get(lang, {})
    # Sort longer keys first for greedy matching
    sorted_terms = sorted(terms, key=len, reverse=True)
    result = []
    for tok in tokens:
        if re.match(r"^\w+$", tok) and tok in terms:
            result.append(terms[tok])
        else:
            result.append(tok)
    return "".join(result)


def _extract_keywords_via_btl(text: str, detected_lang: str) -> str | None:
    """Use BTL to extract clean English keywords from a messy dictionary-translated string."""
    try:
        lang_name = {"yo": "Yoruba", "ha": "Hausa", "ig": "Igbo"}.get(detected_lang, detected_lang)

        prompt = (
            f"The following is a rough word-by-word translation of a {lang_name} medical query. "
            f"Extract the most important English medical keywords (3-8 terms) that would be useful "
            f"for searching a medical protocol database for IMCI (Integrated Management of Childhood Illness).\n\n"
            f"Rough translation: {text}\n\n"
            f"Examples:\n"
            f"  'child diarrhea stool watery' → diarrhea, child, watery stool\n"
            f"  'child fever hot vomit give birth' → fever, child, vomiting\n"
            f"  'cough child fever nose' → child, cough, fever\n"
            f"  'eye sunken none none water drink difficult irritable' → sunken eyes, thirsty, irritable, dehydration\n\n"
            f"Keywords:"
        )

        response = chat(
            messages=[{"role": "user", "content": prompt}],
            system="You extract medical keywords. Return only the comma-separated keywords.",
        )
        kw = response.strip().strip('"').strip("'")
        if kw and len(kw) > 5:
            return kw
    except Exception:
        pass
    return None


def translate_query(text: str, detected_lang: str) -> str:
    """Translate a medical query to English keywords for RAG retrieval.
    
    For English/Pidgin, returns as-is.
    For yo/ha/ig: dictionary word-boundary translation, then BTL cleanup for better keyword extraction.
    """
    if detected_lang in ("en", "pcm"):
        return text

    # Step 1: Word-boundary dictionary translation
    dict_result = _dictionary_translate(text, detected_lang)

    # Step 2: Use BTL to clean up the dictionary result into clean English keywords
    btl_result = _extract_keywords_via_btl(dict_result, detected_lang)

    return btl_result or dict_result
