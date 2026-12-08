"""Password Tester: Streamlit version. Everything runs on the server you host it on;
nothing is stored or logged by this app."""
import math
import re
import secrets

import streamlit as st

st.set_page_config(page_title="Password Tester", page_icon="🔐")

COMMON = set("""password 123456 12345678 qwerty abc123 monkey letmein dragon 111111 baseball
iloveyou trustno1 sunshine master welcome shadow ashley football jesus michael ninja mustang
password1 123456789 qwerty123 admin login princess starwars passw0rd whatever freedom hello
charlie batman superman qazwsx 1q2w3e4r 666666 000000 121212 654321 access flower loveme cheese
secret summer qwertyuiop 1234567890 changeme welcome1 letmein1 administrator iloveu football1
monkey1 dragon1 computer internet soccer hockey pepper jordan hunter buster tigger thomas robert
matthew daniel andrew joshua pokemon minecraft asdfgh asdfghjkl zxcvbnm""".split())

_rows = ["qwertyuiop", "asdfghjkl", "zxcvbnm", "1234567890"]
ROWS = _rows + [r[::-1] for r in _rows]
LEET = str.maketrans({"0": "o", "1": "l", "3": "e", "4": "a", "5": "s", "7": "t",
                      "@": "a", "$": "s", "!": "i"})
TAIL = re.compile(r"[0-9!@#$%^&*._-]+$")

LEVELS = [
    (28, "Very weak", "Attackers would guess this almost immediately.", "red"),
    (40, "Weak", "Easy to crack with a basic attack.", "red"),
    (60, "Fair", "Holds up online, but not against a fast offline attack.", "orange"),
    (80, "Strong", "Good for most accounts.", "green"),
    (math.inf, "Excellent", "Out of reach for any realistic attack today.", "blue"),
]


def is_common(p: str) -> bool:
    low = p.lower()
    stripped = TAIL.sub("", low)
    if low in COMMON or stripped in COMMON:
        return True
    n = p.lower().translate(LEET)
    return n in COMMON or TAIL.sub("", n) in COMMON or stripped.translate(LEET) in COMMON


def analyze(p: str) -> dict:
    pool = 0
    pool += 26 if re.search(r"[a-z]", p) else 0
    pool += 26 if re.search(r"[A-Z]", p) else 0
    pool += 10 if re.search(r"[0-9]", p) else 0
    pool += 33 if re.search(r"[^A-Za-z0-9]", p) else 0
    eff, pattern, seen = 0.0, False, set()
    for i, c in enumerate(p):
        w = 1.0
        if i > 0 and c == p[i - 1]:
            w, pattern = 0.2, True
        elif i > 1 and abs(ord(c) - ord(p[i - 1])) == 1 and ord(c) - ord(p[i - 1]) == ord(p[i - 1]) - ord(p[i - 2]):
            w, pattern = 0.2, True
        elif i > 1 and any(p[i - 2:i + 1].lower() in r for r in ROWS):
            w, pattern = 0.3, True
        if w == 1.0 and c in seen:
            w = 0.6
        seen.add(c)
        eff += w
    common = is_common(p)
    bits = eff * math.log2(pool) if pool else 0.0
    if common:
        bits = min(bits, 14)
    return {
        "bits": bits, "common": common, "pattern": pattern,
        "len": len(p) >= 12,
        "mixed": bool(re.search(r"[a-z]", p) and re.search(r"[A-Z]", p)),
        "num": bool(re.search(r"[0-9]", p)),
        "sym": bool(re.search(r"[^A-Za-z0-9]", p)),
    }


def fmt(sec: float) -> str:
    if sec < 1:
        return "Instantly"
    if sec < 60:
        return f"{round(sec)} seconds"
    v = sec / 60
    if v < 60:
        return f"{round(v)} minutes"
    v /= 60
    if v < 24:
        return f"{round(v)} hours"
    v /= 24
    if v < 365:
        return f"{round(v)} days"
    v /= 365
    if v < 1e3:
        return f"{round(v)} years"
    if v < 1e6:
        return f"{round(v / 1e3)} thousand years"
    if v < 1e9:
        return f"{round(v / 1e6)} million years"
    if v < 1e12:
        return f"{round(v / 1e9)} billion years"
    return "Trillions of years"


def generate():
    chars = "abcdefghijkmnopqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789!@#$%^&*-_=+?"
    st.session_state["pw"] = "".join(secrets.choice(chars) for _ in range(st.session_state["length"]))
    st.session_state["show"] = True


st.title("🔐 How strong is your password?")
st.caption("Type one below and press Enter. Don't test a password you use on a real account.")

pw = st.text_input("Password to test", type="password", key="pw")
show = st.checkbox("Show password", key="show")
if show and pw:
    st.code(pw, language=None)  # has a built-in copy button

if pw:
    a = analyze(pw)
    _, name, sub, color = next(l for l in LEVELS if a["bits"] < l[0])
    st.progress(min(1.0, a["bits"] / 120))
    st.markdown(f"### :{color}[{name}]")
    st.write("This is a very common password, or a lightly changed version of one." if a["common"] else sub)

    guesses = 2 ** a["bits"] / 2
    c1, c2 = st.columns(2)
    c1.metric("Fast offline attack (10 billion/sec)", fmt(guesses / 1e10))
    c2.metric("Online attack (100/sec)", fmt(guesses / 100))

    items = [
        (a["len"], "At least 12 characters", f"Make it at least 12 characters (you have {len(pw)})"),
        (a["mixed"], "Upper and lower case letters", "Mix upper and lower case letters"),
        (a["num"], "Includes a number", "Add a number"),
        (a["sym"], "Includes a symbol", "Add a symbol such as ! or #"),
        (not a["common"], "Not a common password", "Avoid common passwords and simple swaps like “p@ssw0rd”"),
        (not a["pattern"], "No repeats, runs or keyboard patterns",
         "Remove repeats, runs like “abc” or “123”, and keyboard patterns like “qwe”"),
    ]
    for ok, good, fix in items:
        st.markdown(f"{'✅' if ok else '❌'} {good if ok else fix}")

st.divider()
st.slider("Generated length", 12, 32, 18, key="length")
st.button("Generate a strong password", on_click=generate)

     
