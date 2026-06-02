import time
import pandas as pd
from textblob import TextBlob
from colorama import init, Fore

init(autoreset=True)

try:
    df = pd.read_csv("imdb_top_1000.csv")
except FileNotFoundError:
    print(Fore.RED + "Oops! I couldn't find the movie database file 'imdb_top_1000.csv'.")
    raise SystemExit

genres = sorted(
    {g.strip() for xs in df["Genre"].dropna().str.split(", ") for g in xs}
)

def dots():
    for _ in range(3):
        print(Fore.YELLOW + ".", end="", flush=True)
        time.sleep(0.5)

def senti(p):
    return "Positive 😊" if p > 0 else "Negative 😞" if p < 0 else "Neutral 😐"

def recommend(genre=None, mood=None, rating=None, n=5):
    d = df

    if genre:
        d = d[d["Genre"].str.contains(genre, case=False, na=False)]

    if rating is not None:
        d = d[d["IMDB_Rating"] >= rating]

    if d.empty:
        return "Sorry, I couldn't find any movies that match your preferences."

    d = d.sample(frac=1).reset_index(drop=True)
    need_nonneg = bool(mood)
    out = []

    for _, r in d.iterrows():
        ov = r.get("Overview")

        if pd.isna(ov):
            continue

        pol = TextBlob(ov).sentiment.polarity

        if (not need_nonneg) or pol >= 0:
            out.append((r["Series_Title"], pol))

            if len(out) == n:
                break

    return out if out else "Sorry, I couldn't find any movies that match your preferences."

def show(recs, name):
    print(Fore.YELLOW + f"\n🍿 Here are some movie picks specially selected for {name}:\n")

    for i, (title, polarity) in enumerate(recs, 1):
        print(
            f"{Fore.CYAN}{i}. 🎬 {title} | "
            f"Sentiment Score: {polarity:.2f} | {senti(polarity)}"
        )

def get_genre():
    print(Fore.GREEN + "🎭 Explore these genres:\n")

    for i, genre in enumerate(genres, 1):
        print(f"{Fore.CYAN}{i}. {genre}")

    print()

    while True:
        choice = input(
            Fore.YELLOW + "Choose a genre by number or name: "
        ).strip()

        if choice.isdigit() and 1 <= int(choice) <= len(genres):
            return genres[int(choice) - 1]

        choice = choice.title()

        if choice in genres:
            return choice

        print(Fore.RED + "That doesn't seem right. Please try again.\n")

def get_rating():
    while True:
        value = input(
            Fore.YELLOW +
            "Enter a minimum IMDb rating (7.6 - 9.3) or type 'skip': "
        ).strip()

        if value.lower() == "skip":
            return None

        try:
            rating = float(value)

            if 7.6 <= rating <= 9.3:
                return rating

            print(Fore.RED + "Please enter a rating between 7.6 and 9.3.\n")

        except ValueError:
            print(Fore.RED + "That doesn't seem right. Please try again.\n")

print(Fore.BLUE + "🎬 Welcome to Movie Matchmaker! Let's find your next favorite film.\n")

name = input(Fore.YELLOW + "What's your name? ").strip()

print(
    f"\n{Fore.GREEN}Nice to meet you, {name}! "
    "Let's discover some amazing movies.\n"
)

print(
    Fore.BLUE +
    "\n🎞️ Tell me what you're in the mood for, and I'll do the rest!\n"
)

genre = get_genre()

mood = input(
    Fore.YELLOW + "How are you feeling today? Describe your mood: "
).strip()

print(Fore.BLUE + "\n🧠 Understanding your mood", end="", flush=True)
dots()

mood_polarity = TextBlob(mood).sentiment.polarity

if mood_polarity > 0:
    mood_desc = "positive 😊"
elif mood_polarity < 0:
    mood_desc = "negative 😞"
else:
    mood_desc = "neutral 😐"

print(
    f"\n{Fore.GREEN}Mood detected: {mood_desc} | "
    f"Sentiment Score: {mood_polarity:.2f}\n"
)

rating = get_rating()

print(
    f"{Fore.BLUE}\n🎥 Searching for great movies for you",
    end="",
    flush=True
)
dots()

recommendations = recommend(
    genre=genre,
    mood=mood,
    rating=rating,
    n=5
)

if isinstance(recommendations, str):
    print(Fore.RED + recommendations + "\n")
else:
    show(recommendations, name)

while True:
    answer = input(
        Fore.YELLOW +
        "\nWould you like more recommendations? (yes/no): "
    ).strip().lower()

    if answer == "no":
        print(
            Fore.GREEN +
            f"\nEnjoy your movie marathon, {name}! 🍿✨\n"
        )
        break

    elif answer == "yes":
        recommendations = recommend(
            genre=genre,
            mood=mood,
            rating=rating,
            n=5
        )

        if isinstance(recommendations, str):
            print(Fore.RED + recommendations + "\n")
        else:
            show(recommendations, name)

    else:
        print(Fore.RED + "Please answer with 'yes' or 'no'.\n")