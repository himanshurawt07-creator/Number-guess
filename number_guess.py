#!/usr/bin/env python3
"""
Number Guessing Game
Run with: python number_guess.py
Then open http://localhost:5000 in your browser.
"""

from flask import Flask, session, request, redirect, url_for
import random, html

app = Flask(__name__)
app.secret_key = "guess-game-secret-2024"

MAX_ATTEMPTS = 7
DIFFICULTIES = {
    "easy":   {"min": 1,  "max": 50,  "label": "Easy   (1–50)"},
    "medium": {"min": 1,  "max": 100, "label": "Medium (1–100)"},
    "hard":   {"min": 1,  "max": 500, "label": "Hard   (1–500)"},
}

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;700;900&family=Crimson+Pro:ital,wght@0,400;0,600;1,400&display=swap');

:root {
    --cream: #f5f0e8;
    --paper: #ede8dc;
    --ink:   #1a1208;
    --rust:  #b84a1e;
    --gold:  #c89a3a;
    --sage:  #5a7a5a;
    --muted: #7a6a50;
    --border: #c8b89a;
}

*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

body {
    background: var(--paper);
    background-image:
        radial-gradient(ellipse at 20% 20%, rgba(200,154,58,0.08) 0%, transparent 60%),
        radial-gradient(ellipse at 80% 80%, rgba(184,74,30,0.06) 0%, transparent 60%),
        url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='4' height='4'%3E%3Crect width='4' height='4' fill='%23ede8dc'/%3E%3Ccircle cx='1' cy='1' r='0.4' fill='%23d0c8b8' opacity='0.5'/%3E%3C/svg%3E");
    min-height: 100vh;
    display: flex;
    align-items: flex-start;
    justify-content: center;
    padding: 40px 20px 60px;
    font-family: 'Crimson Pro', serif;
    color: var(--ink);
}

.page {
    width: 100%;
    max-width: 520px;
}

/* ── Header ── */
.masthead {
    text-align: center;
    padding-bottom: 20px;
    border-bottom: 2px solid var(--ink);
    margin-bottom: 6px;
    position: relative;
}

.masthead::before, .masthead::after {
    content: '◆';
    position: absolute;
    bottom: -10px;
    font-size: 12px;
    color: var(--rust);
}
.masthead::before { left: 0; }
.masthead::after  { right: 0; }

.issue-line {
    font-family: 'Crimson Pro', serif;
    font-size: 11px;
    letter-spacing: 4px;
    text-transform: uppercase;
    color: var(--muted);
    margin-bottom: 10px;
}

.title {
    font-family: 'Playfair Display', serif;
    font-size: clamp(42px, 10vw, 68px);
    font-weight: 900;
    line-height: 0.9;
    letter-spacing: -1px;
    color: var(--ink);
}

.title em {
    font-style: italic;
    color: var(--rust);
}

.subtitle {
    font-style: italic;
    font-size: 17px;
    color: var(--muted);
    margin-top: 8px;
    line-height: 1.4;
}

/* ── Rule ornament ── */
.rule {
    display: flex;
    align-items: center;
    gap: 10px;
    margin: 14px 0;
    color: var(--gold);
    font-size: 14px;
}
.rule::before, .rule::after { content: ''; flex: 1; height: 1px; background: var(--border); }

/* ── Difficulty bar ── */
.diff-strip {
    display: flex;
    border: 1px solid var(--border);
    border-radius: 2px;
    overflow: hidden;
    margin-bottom: 22px;
}

.diff-btn {
    flex: 1;
    background: var(--cream);
    border: none;
    border-right: 1px solid var(--border);
    padding: 9px 4px;
    font-family: 'Crimson Pro', serif;
    font-size: 14px;
    letter-spacing: 1px;
    color: var(--muted);
    cursor: pointer;
    text-align: center;
    text-transform: uppercase;
    font-weight: 600;
    transition: background 0.15s, color 0.15s;
}
.diff-btn:last-child { border-right: none; }
.diff-btn:hover { background: #e8e0d0; color: var(--ink); }
.diff-btn.active {
    background: var(--ink);
    color: var(--cream);
}

/* ── Status card ── */
.status-card {
    background: var(--cream);
    border: 1px solid var(--border);
    border-radius: 2px;
    padding: 16px 20px;
    margin-bottom: 22px;
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.stat { text-align: center; }
.stat-num {
    font-family: 'Playfair Display', serif;
    font-size: 28px;
    font-weight: 700;
    line-height: 1;
    color: var(--rust);
}
.stat-label {
    font-size: 11px;
    letter-spacing: 2px;
    text-transform: uppercase;
    color: var(--muted);
    margin-top: 3px;
}

.divider-v { width: 1px; background: var(--border); align-self: stretch; }

/* ── Progress bar ── */
.progress-wrap {
    height: 5px;
    background: #ddd5c5;
    border-radius: 0;
    overflow: hidden;
    margin-bottom: 22px;
}
.progress-fill {
    height: 100%;
    background: var(--rust);
    transition: width 0.3s ease;
}

/* ── Input form ── */
.guess-form {
    display: flex;
    gap: 10px;
    margin-bottom: 24px;
}

.guess-input {
    flex: 1;
    background: var(--cream);
    border: 1.5px solid var(--border);
    border-radius: 2px;
    font-family: 'Playfair Display', serif;
    font-size: 24px;
    font-weight: 700;
    color: var(--ink);
    padding: 10px 14px;
    outline: none;
    width: 100%;
    transition: border-color 0.2s, box-shadow 0.2s;
}
.guess-input:focus {
    border-color: var(--rust);
    box-shadow: 0 0 0 3px rgba(184,74,30,0.12);
}
.guess-input::placeholder { color: var(--border); font-weight: 400; }

.guess-submit {
    background: var(--ink);
    color: var(--cream);
    border: none;
    border-radius: 2px;
    font-family: 'Playfair Display', serif;
    font-size: 16px;
    font-weight: 700;
    letter-spacing: 1px;
    padding: 0 24px;
    cursor: pointer;
    transition: background 0.15s;
    white-space: nowrap;
}
.guess-submit:hover { background: var(--rust); }

/* ── Error ── */
.error-msg {
    background: #fdf0ec;
    border-left: 3px solid var(--rust);
    padding: 10px 14px;
    font-size: 15px;
    color: var(--rust);
    font-style: italic;
    margin-bottom: 18px;
    border-radius: 0 2px 2px 0;
    animation: fadeIn 0.3s ease;
}

/* ── Guess history ── */
.history-label {
    font-size: 11px;
    letter-spacing: 3px;
    text-transform: uppercase;
    color: var(--muted);
    margin-bottom: 10px;
    font-family: 'Crimson Pro', serif;
    font-weight: 600;
}

.guess-list { list-style: none; display: flex; flex-direction: column; gap: 7px; }

.guess-row {
    display: flex;
    align-items: center;
    background: var(--cream);
    border: 1px solid var(--border);
    border-radius: 2px;
    padding: 10px 16px;
    gap: 14px;
    animation: slideDown 0.3s ease;
}
@keyframes slideDown {
    from { opacity: 0; transform: translateY(-6px); }
    to   { opacity: 1; transform: translateY(0); }
}

.guess-row-num {
    font-family: 'Playfair Display', serif;
    font-size: 22px;
    font-weight: 700;
    min-width: 56px;
    color: var(--ink);
}

.guess-row-bar {
    flex: 1;
    height: 3px;
    background: #ddd5c5;
    border-radius: 2px;
    overflow: hidden;
    position: relative;
}

.guess-row-fill {
    height: 100%;
    border-radius: 2px;
    position: absolute;
    top: 0;
}

.hint-low  { color: var(--sage); }
.hint-high { color: var(--rust); }
.hint-win  { color: var(--gold); }

.guess-row-hint {
    font-size: 12px;
    letter-spacing: 2px;
    text-transform: uppercase;
    font-weight: 600;
    min-width: 80px;
    text-align: right;
}

/* ── Result ── */
.result-box {
    border-radius: 2px;
    padding: 28px 24px;
    text-align: center;
    margin-top: 20px;
    animation: fadeIn 0.5s ease;
}
@keyframes fadeIn {
    from { opacity:0; transform: scale(0.97); }
    to   { opacity:1; transform: scale(1); }
}

.result-won  { background: #eef5ee; border: 1.5px solid var(--sage); }
.result-lost { background: #fdf0ec; border: 1.5px solid var(--rust); }

.result-headline {
    font-family: 'Playfair Display', serif;
    font-size: 36px;
    font-weight: 900;
    margin-bottom: 4px;
}
.result-won  .result-headline { color: var(--sage); }
.result-lost .result-headline { color: var(--rust); }

.result-sub {
    font-style: italic;
    font-size: 17px;
    color: var(--muted);
    margin-bottom: 18px;
}

.play-again {
    display: inline-block;
    background: var(--ink);
    color: var(--cream);
    border: none;
    border-radius: 2px;
    font-family: 'Playfair Display', serif;
    font-size: 16px;
    font-weight: 700;
    letter-spacing: 1px;
    padding: 11px 32px;
    cursor: pointer;
    text-decoration: none;
    transition: background 0.15s;
}
.play-again:hover { background: var(--rust); }
"""

def make_page(secret, guesses, status, difficulty, error=""):
    diff = DIFFICULTIES[difficulty]
    lo, hi = diff["min"], diff["max"]
    attempts_used = len(guesses)
    attempts_left = MAX_ATTEMPTS - attempts_used
    pct = int(attempts_used / MAX_ATTEMPTS * 100)

    # Build guess rows
    rows_html = ""
    for g in reversed(guesses):
        val, hint = g["value"], g["hint"]
        if hint == "low":
            fill_pct = int((val - lo) / (hi - lo) * 100)
            fill_style = f"left:0;width:{fill_pct}%;background:#5a7a5a;"
            hint_cls, hint_txt, arrow = "hint-low",  "▲ Too Low",  ""
        elif hint == "high":
            fill_pct = int((val - lo) / (hi - lo) * 100)
            fill_style = f"left:{fill_pct}%;right:0;width:{100-fill_pct}%;background:#b84a1e;"
            hint_cls, hint_txt, arrow = "hint-high", "▼ Too High", ""
        else:
            fill_style = "left:0;width:100%;background:#c89a3a;"
            hint_cls, hint_txt = "hint-win", "✦ Correct"

        rows_html += f"""
        <li class="guess-row">
            <span class="guess-row-num">{val}</span>
            <div class="guess-row-bar">
                <div class="guess-row-fill" style="{fill_style}"></div>
            </div>
            <span class="guess-row-hint {hint_cls}">{hint_txt}</span>
        </li>"""

    # Error message
    error_html = f'<div class="error-msg">{html.escape(error)}</div>' if error else ""

    # Input / result
    if status == "playing":
        action_html = f"""
        {error_html}
        <form class="guess-form" method="POST" action="/guess">
            <input type="hidden" name="difficulty" value="{difficulty}">
            <input class="guess-input" type="number" name="guess"
                   min="{lo}" max="{hi}" placeholder="{lo}–{hi}"
                   autofocus required>
            <button class="guess-submit" type="submit">Guess</button>
        </form>"""
    elif status == "won":
        action_html = f"""
        <div class="result-box result-won">
            <div class="result-headline">Victory!</div>
            <div class="result-sub">
                You cracked it in {attempts_used} {"guess" if attempts_used == 1 else "guesses"}.
            </div>
            <a class="play-again" href="/new?difficulty={difficulty}">Play Again</a>
        </div>"""
    else:
        action_html = f"""
        <div class="result-box result-lost">
            <div class="result-headline">Defeated.</div>
            <div class="result-sub">The number was <strong>{secret}</strong>. Better luck next time.</div>
            <a class="play-again" href="/new?difficulty={difficulty}">Try Again</a>
        </div>"""

    # Difficulty buttons
    diff_btns = ""
    for key, d in DIFFICULTIES.items():
        active = "active" if key == difficulty else ""
        diff_btns += f"""
        <a href="/new?difficulty={key}" class="diff-btn {active}">{key.capitalize()}</a>"""

    history_html = ""
    if guesses:
        history_html = f"""
        <div class="history-label">Guess History</div>
        <ul class="guess-list">{rows_html}</ul>"""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>The Guessing Gazette</title>
<style>{CSS}</style>
</head>
<body>
<div class="page">
    <div class="masthead">
        <div class="issue-line">Est. Today &nbsp;·&nbsp; One Round Per Issue</div>
        <div class="title">The <em>Guessing</em><br>Gazette</div>
        <div class="subtitle">Can you deduce the hidden number?</div>
    </div>

    <div class="rule">◆</div>

    <div class="diff-strip">
        {diff_btns}
    </div>

    <div class="status-card">
        <div class="stat">
            <div class="stat-num">{lo}–{hi}</div>
            <div class="stat-label">Range</div>
        </div>
        <div class="divider-v"></div>
        <div class="stat">
            <div class="stat-num">{attempts_left}</div>
            <div class="stat-label">Attempts Left</div>
        </div>
        <div class="divider-v"></div>
        <div class="stat">
            <div class="stat-num">{attempts_used}</div>
            <div class="stat-label">Guesses Made</div>
        </div>
    </div>

    <div class="progress-wrap">
        <div class="progress-fill" style="width:{pct}%"></div>
    </div>

    {action_html}

    {history_html}
</div>
</body>
</html>"""


def init_game(difficulty):
    d = DIFFICULTIES[difficulty]
    session["secret"] = random.randint(d["min"], d["max"])
    session["guesses"] = []
    session["difficulty"] = difficulty
    session["status"] = "playing"


@app.route("/")
def index():
    if "secret" not in session:
        init_game("medium")
    return make_page(
        session["secret"],
        session["guesses"],
        session["status"],
        session["difficulty"],
    )


@app.route("/new")
def new_game():
    diff = request.args.get("difficulty", "medium").lower()
    if diff not in DIFFICULTIES:
        diff = "medium"
    init_game(diff)
    return redirect(url_for("index"))


@app.route("/guess", methods=["POST"])
def guess():
    if session.get("status") != "playing":
        return redirect(url_for("index"))

    difficulty = session["difficulty"]
    d = DIFFICULTIES[difficulty]
    lo, hi = d["min"], d["max"]
    raw = request.form.get("guess", "")

    try:
        val = int(raw)
    except ValueError:
        return make_page(session["secret"], session["guesses"],
                         session["status"], difficulty,
                         error=f"Please enter a whole number between {lo} and {hi}.")

    if val < lo or val > hi:
        return make_page(session["secret"], session["guesses"],
                         session["status"], difficulty,
                         error=f"{val} is out of range. Guess between {lo} and {hi}.")

    already = [g["value"] for g in session["guesses"]]
    if val in already:
        return make_page(session["secret"], session["guesses"],
                         session["status"], difficulty,
                         error=f"You already guessed {val}. Try another number.")

    secret = session["secret"]
    if val < secret:
        hint = "low"
    elif val > secret:
        hint = "high"
    else:
        hint = "correct"

    guesses = session["guesses"] + [{"value": val, "hint": hint}]
    session["guesses"] = guesses

    if hint == "correct":
        session["status"] = "won"
    elif len(guesses) >= MAX_ATTEMPTS:
        session["status"] = "lost"

    return make_page(session["secret"], session["guesses"],
                     session["status"], session["difficulty"])


if __name__ == "__main__":
    print("=" * 50)
    print("  The Guessing Gazette")
    print("  Open http://localhost:5000 in your browser")
    print("=" * 50)
    app.run(debug=True, port=5000)
