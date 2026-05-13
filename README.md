# Lore 📖

> Chat with fictional characters, powered by Groq

## Quickstart

```bash
# 1. Clone and enter the project
cd lore

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set your Groq API key
cp .env.example .env
# Edit .env and add your key

# 4. Run
python main.py
```

## Characters included

| Character | From |
|---|---|
| 🔍 Sherlock Holmes | Conan Doyle's detective stories |
| 📚 Hermione Granger | Harry Potter |
| 🦾 Tony Stark | Marvel / Iron Man |
| 🌿 Yoda | Star Wars |
| 🪭 Elizabeth Bennet | Pride & Prejudice |

## CLI commands

| Command | Action |
|---|---|
| `/switch` | Switch to a different character |
| `/clear` | Clear conversation history |
| `/history` | Show message count |
| `/help` | Show commands |
| `/quit` | Exit |

## Adding a character

Edit `characters/definitions.py` and add a new `Character` entry to the `CHARACTERS` dict:

```python
"your_character": Character(
    id="your_character",
    name="Character Name",
    description="One-line description shown in the menu.",
    avatar="🎭",
    system_prompt="""You are ...""",
),
```

## Project structure

```
lore/
├── main.py                    # CLI entry point
├── requirements.txt
├── .env.example
├── characters/
│   └── definitions.py         # All character definitions
└── core/
    ├── groq_client.py         # Groq streaming wrapper
    └── session.py             # Conversation history
```