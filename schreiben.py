# Artikel-Macher: läuft nur auf deinem PC (http://localhost:8001).
# Veröffentlichen kann nur, wer in dein GitHub-Repo pushen darf, also nur du.
import html, json, os, re, datetime, webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs

ORDNER = os.path.dirname(os.path.abspath(__file__))
MARKE_LISTE = "<!-- NEUE-ARTIKEL -->"
MARKE_SUCHE = "// NEUE-ARTIKEL"

FORMULAR = """<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><title>Artikel schreiben</title>
<style>body{font-family:"Times New Roman",Times,serif;max-width:700px;margin:20px auto}</style></head><body>
<h1>Neuer Artikel</h1>%s
<form method="post">
<p>Titel:<br><input name="titel" size="60" required></p>
<p>Text (Leerzeile = neuer Absatz):<br><textarea name="text" rows="20" cols="80" required></textarea></p>
<p><input type="submit" value="Artikel speichern"></p>
</form></body></html>"""


def lesen(name):
    with open(os.path.join(ORDNER, name), encoding="utf-8") as f:
        return f.read()


def schreiben(name, inhalt):
    with open(os.path.join(ORDNER, name), "w", encoding="utf-8") as f:
        f.write(inhalt)


def slug(titel):
    t = titel.lower()
    for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss")):
        t = t.replace(a, b)
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-") or "artikel"


assert slug("Über Größe & Maß!") == "ueber-groesse-mass"
assert slug("???") == "artikel"


def artikel_anlegen(titel, text):
    titel = titel.strip()
    basis = "artikel-" + slug(titel)
    datei, n = basis + ".html", 2
    while os.path.exists(os.path.join(ORDNER, datei)):
        datei, n = "%s-%d.html" % (basis, n), n + 1

    datum = datetime.date.today().strftime("%d.%m.%Y")
    absaetze = [a.strip() for a in re.split(r"\n\s*\n", text.replace("\r", "")) if a.strip()]
    koerper = "\n".join("<p>%s</p>" % html.escape(a).replace("\n", "<br>") for a in absaetze)

    # Kopf (mit Navigation) und Fuß von index.html übernehmen, damit alle Seiten gleich aussehen
    vorlage = lesen("index.html")
    kopf = vorlage[:vorlage.index("<h1>")].replace("<title>daniel-oder-so393</title>",
                                                   "<title>%s</title>" % html.escape(titel))
    fuss = vorlage[vorlage.rindex("<hr>"):]
    schreiben(datei, "%s<h1>%s</h1>\n<p><small>%s</small></p>\n%s\n%s" % (
        kopf, html.escape(titel), datum, koerper, fuss))

    # Neuester Artikel oben in der Liste
    liste = lesen("artikel.html")
    eintrag = '%s\n<li><a href="%s">%s</a> (%s)</li>' % (MARKE_LISTE, datei, html.escape(titel), datum)
    schreiben("artikel.html", liste.replace(MARKE_LISTE, eintrag, 1))

    # In die Suche aufnehmen
    suche = lesen("suche.html")
    js_titel = json.dumps(titel).replace("</", "<\\/")
    schreiben("suche.html", suche.replace(MARKE_SUCHE, '"%s":%s,\n%s' % (datei, js_titel, MARKE_SUCHE), 1))
    return datei


class Handler(BaseHTTPRequestHandler):
    def seite(self, nachricht=""):
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write((FORMULAR % nachricht).encode("utf-8"))

    def do_GET(self):
        self.seite()

    def do_POST(self):
        laenge = int(self.headers.get("Content-Length", 0))
        daten = parse_qs(self.rfile.read(laenge).decode("utf-8"))
        titel = daten.get("titel", [""])[0]
        text = daten.get("text", [""])[0]
        if not titel.strip() or not text.strip():
            return self.seite("<p><b>Titel und Text dürfen nicht leer sein.</b></p>")
        datei = artikel_anlegen(titel, text)
        self.seite('<p><b>Gespeichert als %s.</b> Ansehen: <a href="http://localhost:8000/%s">'
                   'localhost:8000/%s</a></p>' % (datei, datei, datei))


if __name__ == "__main__":
    # Nur 127.0.0.1: von anderen Geräten im Netz nicht erreichbar
    server = HTTPServer(("127.0.0.1", 8001), Handler)
    print("Artikel-Macher läuft auf http://localhost:8001  (Beenden: Strg+C)")
    webbrowser.open("http://localhost:8001")
    server.serve_forever()
