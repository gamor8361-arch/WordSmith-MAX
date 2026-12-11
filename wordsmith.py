#!/usr/bin/env python3
"""
WordSmith MAX (Simple Edition)
Génère une wordlist personnalisée à partir de toutes les infos fournies.
Usage autorisé uniquement (audit / récupération de mots de passe autorisée).
"""

import argparse
import itertools
import os
import re
import sys

PROFILE_QUESTIONS = [
    ("firstname", "Prénom(s)"),
    ("lastname", "Nom(s)"),
    ("nickname", "Surnom / pseudo"),
    ("pet", "Animal(aux)"),
    ("partner", "Conjoint(e) / proche(s)"),
    ("city", "Ville(s) / lieu(x)"),
    ("company", "Entreprise / école / marque"),
    ("hobby", "Loisir / sport / passion"),
    ("word", "Mot(s) favori(s)"),
    ("numbers", "Chiffres / années (ex: 1999, 07, 2025)"),
    ("dates", "Date(s) (ex: 12/05/1998)"),
]

LEET_MAP = {
    "a": "@",
    "e": "3",
    "i": "1",
    "o": "0",
    "s": "$",
    "t": "7",
}

COMMON_SUFFIXES = [
    "", "!", "!!", "1", "12", "123", "1234", "12345", "123456",
    "2023", "2024", "2025", "2026", "123!", "1234!", "2025!", "2026!",
    "@", "#", "?", "_", ".", "00", "01", "007", "99",
]


def split_items(text: str) -> list[str]:
    if not text:
        return []
    parts = re.split(r"[,;/|\n]+", text)
    items = []
    for p in parts:
        p = p.strip()
        if not p:
            continue
        items.append(p)
        for sub in re.split(r"[\s._-]+", p):
            sub = sub.strip()
            if len(sub) >= 2:
                items.append(sub)
    return list(dict.fromkeys(items))


def expand_dates(raw_dates: list[str]) -> list[str]:
    tokens = []
    for item in raw_dates:
        tokens.append(item)
        m = re.search(r"(\d{1,2})[/\-.](\d{1,2})[/\-.](\d{2,4})", item)
        if m:
            d, mo, y = m.group(1).zfill(2), m.group(2).zfill(2), m.group(3)
            yy = y[-2:]
            d1, m1 = str(int(d)), str(int(mo))
            tokens.extend([
                y, yy, d + mo, mo + d, d1 + m1, m1 + d1,
                d + mo + y, mo + d + y, d + mo + yy, mo + d + yy,
                f"{d}/{mo}/{y}", f"{d}-{mo}-{y}",
            ])
        for digits in re.findall(r"\d+", item):
            tokens.append(digits)
    return list(dict.fromkeys(t for t in tokens if t))


def word_forms(word: str, use_leet: bool) -> list[str]:
    forms = [word, word.lower(), word.capitalize(), word.upper()]
    if use_leet:
        leet_full = "".join(LEET_MAP.get(ch.lower(), ch) for ch in word)
        if leet_full != word:
            forms.extend([leet_full, leet_full.capitalize()])
    return list(dict.fromkeys(f for f in forms if f))


def ask_user_profile() -> dict[str, str]:
    print("=== WordSmith MAX - Assistant Rapide ===")
    print("Séparez plusieurs infos par des virgules. Appuyez sur Entrée pour passer.\n")
    data = {}
    for key, label in PROFILE_QUESTIONS:
        ans = input(f"  {label} : ").strip()
        if ans:
            data[key] = ans
    return data


def generate_passwords(profile: dict[str, str], extra: str, preset: str, min_len: int = 4, max_len: int = 30):
    words = []
    num_tokens = []

    for key, val in profile.items():
        if key in ("numbers", "dates"):
            num_tokens.extend(expand_dates(split_items(val)))
        else:
            words.extend(split_items(val))

    if extra:
        for item in split_items(extra):
            if item.isdigit():
                num_tokens.append(item)
            else:
                words.append(item)

    words = list(dict.fromkeys(w for w in words if w))
    suffixes = list(dict.fromkeys(expand_dates(num_tokens) + num_tokens + COMMON_SUFFIXES))

    use_leet = preset in ("balanced", "heavy")
    max_suffixes = {"fast": 15, "balanced": 35, "heavy": len(suffixes)}[preset]
    allow_pairs = preset in ("balanced", "heavy")
    allow_triples = preset == "heavy"

    seen = set()

    def yield_valid(candidates):
        batch = []
        for c in candidates:
            if not c or c in seen:
                continue
            seen.add(c)
            if min_len <= len(c) <= max_len:
                batch.append(c)
        if batch:
            yield batch

    # 1. Mots de base + suffixes courants (les plus probables en premier)
    for w in words:
        forms = word_forms(w, use_leet)
        cands = list(forms)
        for f in forms:
            for s in suffixes[:max_suffixes]:
                cands.append(f"{f}{s}")
                if s and not s.startswith(("!", "@", "#", "?", "_", ".")):
                    cands.append(f"{s}{f}")
        yield from yield_valid(cands)

    # 2. Combinaisons de 2 mots + suffixes
    if allow_pairs and len(words) >= 2:
        for a, b in itertools.permutations(words[:20], 2):
            for sep in ("", "_", ".", "-"):
                combo = f"{a}{sep}{b}"
                cands = word_forms(combo, use_leet)
                for f in word_forms(combo, False)[:3]:
                    for s in suffixes[: min(15, max_suffixes)]:
                        cands.append(f"{f}{s}")
                yield from yield_valid(cands)

    # 3. Combinaisons de 3 mots (mode heavy)
    if allow_triples and len(words) >= 3:
        for a, b, c in itertools.permutations(words[:10], 3):
            for sep in ("", ".", "_"):
                combo = f"{a}{sep}{b}{sep}{c}"
                cands = word_forms(combo, use_leet)
                for s in suffixes[:10]:
                    cands.append(f"{combo}{s}")
                yield from yield_valid(cands)


def main():
    parser = argparse.ArgumentParser(description="WordSmith MAX - Générateur simple de wordlist")
    parser.add_argument("-i", "--interactive", action="store_true", help="Poser les questions une par une")
    parser.add_argument("-w", "--words", default="", help="Mots clés séparés par des virgules (nom, pseudo, ville...)")
    parser.add_argument("-d", "--dates", default="", help="Dates ou années séparées par des virgules (ex: 1998, 14/07/2001)")
    parser.add_argument("-x", "--extra", default="", help="Infos supplémentaires séparées par des virgules")
    parser.add_argument("-p", "--preset", choices=["fast", "balanced", "heavy"], default="balanced",
                        help="Niveau : fast (rapide), balanced (équilibré), heavy (complet)")
    parser.add_argument("-n", "--limit", type=int, default=0, help="Limite max de mots de passe (0 = tout)")
    parser.add_argument("--min", dest="min_len", type=int, default=4, help="Longueur min (défaut: 4)")
    parser.add_argument("--max", dest="max_len", type=int, default=30, help="Longueur max (défaut: 30)")
    parser.add_argument("--sample", type=int, default=0, help="Afficher N exemples sans créer le fichier")
    parser.add_argument("-o", "--output", default="wordlist.txt", help="Nom du fichier de sortie (défaut: wordlist.txt)")

    args = parser.parse_args()
    profile = {}

    if args.words:
        profile["words"] = args.words
    if args.dates:
        profile["dates"] = args.dates

    if args.interactive or (not profile and not args.extra):
        profile.update(ask_user_profile())

    if not profile and not args.extra:
        parser.error("Aucune donnée fournie.")

    gen = generate_passwords(
        profile=profile,
        extra=args.extra,
        preset=args.preset,
        min_len=args.min_len,
        max_len=args.max_len,
    )

    if args.sample > 0:
        shown = 0
        for batch in gen:
            for item in batch:
                print(item)
                shown += 1
                if shown >= args.sample:
                    return
        return

    count = 0
    tmp_file = args.output + ".tmp"
    with open(tmp_file, "w", encoding="utf-8", errors="ignore") as out:
        stop = False
        for batch in gen:
            for pwd in batch:
                out.write(pwd + "\n")
                count += 1
                if count % 20000 == 0:
                    sys.stdout.write(f"\r[+] {count:,} mots de passe générés...")
                    sys.stdout.flush()
                if args.limit and count >= args.limit:
                    stop = True
                    break
            if stop:
                break

    os.replace(tmp_file, args.output)
    print(f"\r[OK] {count:,} mots de passe enregistrés dans {args.output}")


if __name__ == "__main__":
    main()
