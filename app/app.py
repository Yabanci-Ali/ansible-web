import os
import smtplib
from email.message import EmailMessage
from flask import Flask, render_template, request

app = Flask(__name__)

DAGEN = {"dagen": 1, "maanden": 30, "jaren": 365}


def fmt(x):
    s = f"{x:,.1f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return s[:-2] if s.endswith(",0") else s


def stuur_mail(onderwerp, tekst, reply_to=None):
    host = os.environ.get("SMTP_HOST")
    ontvanger = os.environ.get("MAIL_TO")
    if not host or not ontvanger:
        return False, "Mail is niet ingesteld (SMTP_HOST of MAIL_TO ontbreekt)."
    msg = EmailMessage()
    msg["Subject"] = onderwerp
    msg["From"] = os.environ.get("MAIL_FROM", "panda-app@panda.local")
    msg["To"] = ontvanger
    if reply_to:
        msg["Reply-To"] = reply_to
    msg.set_content(tekst)
    try:
        with smtplib.SMTP(host, int(os.environ.get("SMTP_PORT", "1025")), timeout=10) as s:
            if os.environ.get("SMTP_USER"):
                s.starttls()
                s.login(os.environ["SMTP_USER"], os.environ["SMTP_PASS"])
            s.send_message(msg)
        return True, f"Mail verstuurd naar {ontvanger}."
    except Exception as e:
        return False, f"Mail versturen mislukt: {e}"


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "GET":
        return render_template("index.html")

    naam = request.form.get("naam", "").strip()[:50]
    email = request.form.get("email", "").strip()[:100]
    straat = request.form.get("straat", "").strip()[:100]
    postcode = request.form.get("postcode", "").strip()[:10]
    plaats = request.form.get("plaats", "").strip()[:60]
    try:
        leeftijd = int(request.form["leeftijd"])
        gewicht = float(request.form["gewicht"])
        kg_per_dag = float(request.form["kg_per_dag"])
        aantal = int(request.form["aantal"])
        eenheid = request.form["eenheid"]
        if not naam or eenheid not in DAGEN or min(leeftijd, gewicht, kg_per_dag, aantal) <= 0:
            raise ValueError
        if not (straat and postcode and plaats) or "@" not in email or any(c in email for c in " \r\n"):
            raise ValueError
    except (KeyError, ValueError):
        return render_template("index.html", fout="Vul alle velden correct in."), 400

    totaal = round(kg_per_dag * aantal * DAGEN[eenheid], 1)
    tekst = (
        f"Panda {naam} wil {fmt(totaal)} kg bamboe eten.\n\n"
        f"Leeftijd: {leeftijd} jaar\n"
        f"Gewicht: {fmt(gewicht)} kg\n"
        f"Bamboe per dag: {fmt(kg_per_dag)} kg\n"
        f"Periode: {aantal} {eenheid}\n"
        f"E-mail: {email}\n"
        f"Leveradres: {straat}, {postcode} {plaats}\n"
    )
    ok, status = stuur_mail(f"Bamboe-bestelling voor panda {naam}", tekst, reply_to=email)
    return render_template("resultaat.html", naam=naam, totaal=totaal, tekst=tekst, ok=ok, status=status)


@app.route("/version.txt")
def version():
    return (
        f"commit={os.environ.get('APP_COMMIT', 'onbekend')}\n"
        f"version={os.environ.get('APP_VERSION', '0.0.0')}\n",
        200,
        {"Content-Type": "text/plain"},
    )


@app.route("/health")
def health():
    return "ok"
