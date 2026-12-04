# WordSmith MAX

**Custom wordlist generator** for authorized penetration testing and password audits. Written in pure Python with zero external dependencies.

---

## Features

- **Comprehensive OSINT Profile**: Names, dates, pets, partners, hobbies, street, phone numbers, and custom words.
-
---

## Quick Start

### Interactive Mode (Recommended)
```bash
python wordsmith.py -i -o wordlist.txt

# Basic profile generation
python wordsmith.py -f john -l doe -p rex -t paris -d 14/03/2000 -o john.txt

# Generation capped at 1,000,000 candidates
python wordsmith.py -f ahmed -l sam -p Rex -N 1000000 -o wordlist.txt
