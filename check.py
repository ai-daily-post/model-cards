"""Проверка cards.json перед пушем: python3 check.py. Те же правила, что у бота, плюс правила текста."""
import json, re, sys

TEXT = {"name": 80, "lab": 40, "date": 10, "kind": 20, "about_en": 150, "about_ua": 150, "use_en": 80, "use_ua": 80, "details_en": 170, "details_ua": 170,
        "price_in": 12, "price_out": 12, "price_src": 12, "context": 12, "weights": 8, "url": 300, "ref": 8}
KINDS = "general fast small coding voice image video security science other".split()
LABS = "anthropic openai deepmind google meta xai spacexsi nvidia microsoft amazon mistral deepseek moonshot qwen alibaba z.ai minimax tencent xiaomi stepfun iflytek thinking reflection upstage".split()


def slug(name):  # как у бота: Claude Opus 5.6 (High) -> claude-opus-5-6
    s = re.sub(r"[^a-z0-9]+", "-", re.sub(r"\([^)]*\)", "", name).lower()).strip("-")
    return re.sub(r"-20\d{6}$", "", s)


bad = []
cards = json.load(open("cards.json", encoding="utf-8"))
nums = lambda t: sorted(re.findall(r"\d+(?:\.\d+)?", t))
for key, c in cards.items():
    e = []
    extra = set(c) - {*TEXT, "rev"}
    if extra: e.append(f"лишние поля {extra}")
    if type(c.get("rev")) is not int: e.append("rev не целое число")
    for f, n in TEXT.items():
        if not isinstance(c.get(f, ""), str) or len(c.get(f, "")) > n: e.append(f"{f}: не строка или длиннее {n}")
    for f in ("name", "lab", "url", "about_en", "about_ua", "use_en", "use_ua", "details_en", "details_ua"):
        if not c.get(f): e.append(f"пусто: {f}")
    if slug(c.get("name", "")) != key: e.append(f"ключ должен быть {slug(c.get('name', ''))}")
    if not re.fullmatch(r'https://[^\s"<>]+', c.get("url", "")): e.append("url")
    if not re.fullmatch(r"(\d{4}-\d\d-\d\d)?", c.get("date", "")): e.append("date")
    if not all(re.fullmatch(r"(\d+(\.\d+)?)?", c.get(p, "")) for p in ("price_in", "price_out")): e.append("цена")
    if bool(c.get("price_in")) != bool(c.get("price_src")) or c.get("price_src", "official") not in ("official", "openrouter"): e.append("price_src")
    if c.get("kind") not in KINDS: e.append("kind")
    if c.get("weights", "") not in ("", "open", "closed"): e.append("weights")
    if c.get("ref", "other") != "other": e.append("ref")
    if not re.fullmatch(r"(\d+(\.\d+)?[KM])?", c.get("context", "")): e.append("context")
    if not any(l in c.get("lab", "").lower() for l in LABS): e.append("новая лаборатория: у бота нет её страны")
    if re.search("[ыэъё]", " ".join(c.get(f, "") for f in ("about_ua", "use_ua", "details_ua")), re.I): e.append("русские буквы")
    if nums(c.get("details_en", "")) != nums(c.get("details_ua", "")): e.append("числа в details_en и details_ua разные")
    if e: bad.append(f"{key}: {'; '.join(e)}")
labs = json.load(open("labs.json", encoding="utf-8"))
LAB = {"name": 40, "country": 2, "city_en": 40, "city_ua": 40, "since": 4, "weights": 8, "url": 200, "about_en": 160, "about_ua": 160, "people_en": 100,
       "people_ua": 100, "money_en": 140, "money_ua": 140, "staff_en": 40, "staff_ua": 40}
whole = lambda t: nums(re.sub(r"(?<=\d)[ ,](?=\d{3})", "", t))
for key, c in labs.items():
    e = []
    if set(c) - {*LAB, "rev", "aliases"}: e.append("лишние поля")
    if type(c.get("rev")) is not int: e.append("rev не целое число")
    e += [f"{f}: не строка или длиннее {n}" for f, n in LAB.items() if not isinstance(c.get(f, ""), str) or len(c.get(f, "")) > n]
    e += [f"пусто: {f}" for f in ("name", "country", "since", "url", "about_en", "about_ua", "people_en", "people_ua", "money_en", "money_ua") if not c.get(f)]
    if not c.get("aliases") or not all(isinstance(a, str) and 3 <= len(a) <= 40 for a in c["aliases"]): e.append("aliases")
    if c.get("country") not in ("US", "GB", "CN", "FR", "KR"): e.append("новая страна: у бота нет её названия")
    if c.get("weights") not in ("open", "closed", "mostly", "mixed"): e.append("weights")
    if not re.fullmatch(r'https://[^\s"<>]+', c.get("url", "")): e.append("url")
    if re.search("[ыэъё]", " ".join(v for f, v in c.items() if f.endswith("_ua")), re.I): e.append("русские буквы")
    e += [f"числа в {f}_en и {f}_ua разные" for f in ("about", "money", "staff") if whole(c.get(f + "_en", "")) != whole(c.get(f + "_ua", ""))]
    if e: bad.append(f"labs {key}: {'; '.join(e)}")
print("\n".join(bad) or f"OK, карточек: {len(cards)}, компаний: {len(labs)}")
sys.exit(bool(bad))
