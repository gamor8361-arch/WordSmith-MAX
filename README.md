# WordSmith MAX

**Custom wordlist generator** for authorized penetration testing and password audits. Written in pure Python with zero external dependencies.

---

## Features

- **Comprehensive OSINT Profile**: Names, dates, pets, partners, hobbies, street, phone numbers, and custom words.
-# WordSmith MAX

A simple, human-friendly custom wordlist generator designed for authorized penetration testing, security audits, and password strength checks. 

Written in **100% pure Python** with **zero external dependencies**—just clone and run!

---

## Why WordSmith MAX?

Generic wordlists (like `rockyou.txt`) are great, but people rarely use completely random dictionary words. In the real world, passwords are often built from personal details: a pet's name, a birth year, a favorite city, or a partner's nickname combined with numbers and symbols.

**WordSmith MAX** takes basic OSINT (Open-Source Intelligence) details about a target and intelligently combines them into realistic password candidates—helping you test how resilient an account really is against targeted attacks.

---

## Features

- **Zero Setup Hassle:** Uses only Python's built-in standard library. No `pip install` or virtual environments needed.
- **Comprehensive OSINT Profiling:** Generates combinations using first/last names, birthdates, pets, partners, hobbies, street names, phone numbers, and custom keywords.
- **Interactive Mode:** Not a fan of memorizing command-line flags? Just run the interactive wizard and answer simple prompts.
- **Smart Candidate Cap (`-N`):** Prevent your hard drive from filling up by limiting the maximum number of generated passwords.

---

## Installation

1. **Make sure Python 3 is installed** on your machine:
   ```bash
   python3 --version
---

## Quick Start

### Interactive Mode (Recommended)
```bash
python wordsmith.py -i -o wordlist.txt

# Basic profile generation
python wordsmith.py -f john -l doe -p rex -t paris -d 14/03/2000 -o john.txt

# Generation capped at 1,000,000 candidates
python wordsmith.py -f ahmed -l sam -p Rex -N 1000000 -o wordlist.txt
