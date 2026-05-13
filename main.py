import os
import sys
from dotenv import load_dotenv

# Allow imports from the lore/ directory
sys.path.insert(0, os.path.dirname(__file__))

from characters.definitions import list_characters, get_character
from core.groq_client import LoreClient
from core.session import Session

load_dotenv()

# ── ANSI colours ──────────────────────────────────────────────
RESET  = "\033[0m"
BOLD   = "\033[1m"
DIM    = "\033[2m"
CYAN   = "\033[36m"
YELLOW = "\033[33m"
GREEN  = "\033[32m"
RED    = "\033[31m"
MAGENTA= "\033[35m"


def clear_line() -> None:
    print("\r\033[K", end="", flush=True)


def print_banner() -> None:
    print(f"""
{CYAN}{BOLD}
  ██╗      ██████╗ ██████╗ ███████╗
  ██║     ██╔═══██╗██╔══██╗██╔════╝
  ██║     ██║   ██║██████╔╝█████╗  
  ██║     ██║   ██║██╔══██╗██╔══╝  
  ███████╗╚██████╔╝██║  ██║███████╗
  ╚══════╝ ╚═════╝ ╚═╝  ╚═╝╚══════╝
{RESET}{DIM}  Chat with fictional characters, powered by Groq
{RESET}""")


def print_character_list() -> None:
    characters = list_characters()
    print(f"\n{BOLD}Choose a character:{RESET}\n")
    for i, char in enumerate(characters, 1):
        print(f"  {CYAN}{i}.{RESET} {char.avatar}  {BOLD}{char.name}{RESET}")
        print(f"      {DIM}{char.description}{RESET}\n")


def select_character():
    characters = list_characters()
    while True:
        print_character_list()
        try:
            raw = input(f"{YELLOW}Enter number (1-{len(characters)}): {RESET}").strip()
            idx = int(raw) - 1
            if 0 <= idx < len(characters):
                return characters[idx]
            print(f"{RED}  ✗ Out of range, try again.{RESET}\n")
        except (ValueError, KeyboardInterrupt):
            print(f"{RED}  ✗ Invalid input.{RESET}\n")


def print_help() -> None:
    print(f"""
{DIM}  Commands:
    /help     — show this message
    /clear    — clear conversation history
    /switch   — switch to a different character
    /history  — show message count
    /quit     — exit Lore
{RESET}""")


def chat_loop(client: LoreClient, session: Session) -> str | None:
    """
    Run the chat loop for the current session.
    Returns "switch" if user wants to change character, None to quit.
    """
    char = session.character
    print(f"\n{GREEN}✓ Now chatting with {char.avatar}  {BOLD}{char.name}{RESET}")
    print(f"{DIM}  Type /help for commands{RESET}\n")

    while True:
        # Prompt
        try:
            user_input = input(f"{CYAN}You:{RESET} ").strip()
        except (KeyboardInterrupt, EOFError):
            print()
            return None

        if not user_input:
            continue

        # Commands
        if user_input.startswith("/"):
            cmd = user_input.lower()
            if cmd in ("/quit", "/exit", "/q"):
                return None
            elif cmd == "/switch":
                return "switch"
            elif cmd == "/clear":
                session.clear()
                print(f"{DIM}  ✓ Conversation cleared.{RESET}\n")
                continue
            elif cmd == "/history":
                print(f"{DIM}  {session.message_count} messages in this conversation.{RESET}\n")
                continue
            elif cmd == "/help":
                print_help()
                continue
            else:
                print(f"{RED}  Unknown command. Type /help for options.{RESET}\n")
                continue

        # Add user message to history
        session.add_user_message(user_input)

        # Stream response
        print(f"\n{MAGENTA}{char.avatar}  {BOLD}{char.name}:{RESET} ", end="", flush=True)

        full_response = ""
        try:
            for token in client.stream_response(
                system_prompt=char.system_prompt,
                messages=session.get_messages(),
            ):
                print(token, end="", flush=True)
                full_response += token
        except Exception as e:
            print(f"\n{RED}  ✗ Error: {e}{RESET}")
            session.history.pop()  # remove the failed user message
            continue

        print("\n")  # newline after streamed response

        # Save assistant response to history
        session.add_assistant_message(full_response)


def main() -> None:
    print_banner()

    # Load API key
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        print(f"{RED}✗ GROQ_API_KEY not set.{RESET}")
        print(f"{DIM}  Add it to a .env file or export it:  export GROQ_API_KEY=your_key{RESET}\n")
        sys.exit(1)

    # Init Groq client
    try:
        client = LoreClient(api_key=api_key)
        print(f"{GREEN}✓ Connected to Groq{RESET}")
    except Exception as e:
        print(f"{RED}✗ Failed to init Groq client: {e}{RESET}")
        sys.exit(1)

    # Main loop
    while True:
        character = select_character()
        session = Session(character=character)
        result = chat_loop(client, session)
        if result != "switch":
            break

    print(f"\n{DIM}Goodbye. 📖{RESET}\n")


if __name__ == "__main__":
    main()