"""Fetch an Indian Railways PNR status and email it. Config comes from env vars."""
import json, os, smtplib, ssl, sys
from email.message import EmailMessage
import requests

PNR = os.environ["PNR"]
HOST = os.environ.get("RAPIDAPI_HOST", "irctc1.p.rapidapi.com")
URL = os.environ.get("PNR_API_URL", f"https://{HOST}/api/v3/getPNRStatus")
PARAM = os.environ.get("PNR_API_PARAM", "pnrNumber")
KEY = os.environ["RAPIDAPI_KEY"]


def fetch():
    r = requests.get(
        URL,
        params={PARAM: PNR},
        headers={"x-rapidapi-key": KEY, "x-rapidapi-host": HOST},
        timeout=30,
    )
    r.raise_for_status()
    return r.json()


def pick(d, *names):
    """Return the first matching key, ignoring case/underscores."""
    norm = {k.lower().replace("_", ""): v for k, v in d.items()}
    for n in names:
        if n.lower() in norm and norm[n.lower()] not in (None, ""):
            return norm[n.lower()]
    return None


def summarise(payload):
    data = payload.get("data", payload) if isinstance(payload, dict) else {}
    if not isinstance(data, dict):
        return json.dumps(payload, indent=2)
    lines = [f"PNR: {PNR}"]
    for label, keys in [
        ("Train", ("trainname",)),
        ("Train no", ("trainnumber",)),
        ("Journey date", ("dateofjourney", "doj")),
        ("From", ("boardingpoint", "sourcestation", "from")),
        ("To", ("destinationstation", "reservationupto", "to")),
        ("Class", ("class", "journeyclass")),
        ("Chart", ("chartstatus",)),
    ]:
        v = pick(data, *keys)
        if v:
            lines.append(f"{label}: {v}")
    pax = pick(data, "passengerstatus", "passengerlist", "passengers") or []
    for i, p in enumerate(pax, 1):
        if isinstance(p, dict):
            book = pick(p, "bookingstatus") or "-"
            cur = pick(p, "currentstatus") or "-"
            seat = " ".join(str(x) for x in (pick(p, "coach"), pick(p, "berth")) if x)
            lines.append(f"Passenger {i}: booked {book} -> now {cur} {seat}".strip())
    if len(lines) <= 2:  # couldn't recognise the layout, so send everything
        lines.append(json.dumps(payload, indent=2))
    return "\n".join(lines)


def send(subject, body):
    msg = EmailMessage()
    msg["From"] = os.environ["SMTP_USER"]
    msg["To"] = os.environ.get("MAIL_TO", os.environ["SMTP_USER"])
    msg["Subject"] = subject
    msg.set_content(body)
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=ssl.create_default_context()) as s:
        s.login(os.environ["SMTP_USER"], os.environ["SMTP_PASS"])
        s.send_message(msg)


if __name__ == "__main__":
    try:
        body = summarise(fetch())
        send(f"PNR {PNR} status", body)
    except Exception as e:  # tell the user, so a silent failure isn't mistaken for "no change"
        send(f"PNR {PNR}: could not fetch status", f"{type(e).__name__}: {e}")
        sys.exit(1)
