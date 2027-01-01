#!/usr/bin/env python3
"""Generate the country landing pages /fr/, /be/, /nl/ and robots.txt. Run after build.py."""
from pathlib import Path
from html import escape
from urllib.parse import quote
import json, re, hashlib

root = Path(__file__).resolve().parent.parent
cfg = json.loads((root / "config.json").read_text(encoding="utf-8"))
data = json.loads((root / "src/content.json").read_text(encoding="utf-8"))
images = json.loads((root / "assets/img/sources.json").read_text(encoding="utf-8"))
BASE = cfg["url"]
WA_NUM = cfg["whatsapp"]

build_src = (root / "build.py").read_text(encoding="utf-8")
def grab(name):
    m = re.search(name + r" = '(.*?)'\n", build_src, re.S)
    return m.group(1)
LOGO, WA, SHIELD = grab("LOGO"), grab("WA"), grab("SHIELD")

langs = ["fr", "nl", "en"]
plain = lambda s: s.replace("{{brand}}", cfg["brand"])
tr = {l: {k: plain(v[i]) for k, v in data["strings"].items()} for i, l in enumerate(langs)}
costs = {k: c for k, c, _, _ in data["trips"]}
packs = []
for p in data["packs"]:
    total = sum(costs[t] for t in p["trips"])
    packs.append({"key": p["key"], "image": p["image"], "trips": p["trips"], "total": total, "price": int(total * 0.9 + 0.5)})

def price(n, lang):
    return f"€ {n}" if lang == "nl" else f"{n} €"

def wa(msg):
    return "https://wa.me/" + WA_NUM + "?text=" + quote(msg, safe="")

def img(n, alt, prefix="../"):
    im = images[n]
    return (f'<img src="{prefix}assets/img/{n}.webp" srcset="{prefix}assets/img/{n}-sm.webp {im["small"]}w, {prefix}assets/img/{n}.webp {im["width"]}w" '
            f'sizes="(max-width: 650px) 100vw, (max-width: 1000px) 50vw, 33vw" width="{im["width"]}" height="{im["height"]}" '
            f'loading="lazy" decoding="async" alt="{escape(alt, quote=True)}">')

E = lambda s: escape(s, quote=False)

# ---------------------------------------------------------------- copy
FR = {
 "lang": "fr", "home": "../", "home_trips": "../#excursions", "home_packs": "../#packs", "home_early": "../#reservation",
 "skip": "Aller au contenu",
 "nav": [("Départ", "#depart"), ("Vacances 2027", "#vacances"), ("Packs", "#packs"), ("Réserver tôt", "#reserver"), ("Questions", "#faq")],
 "kicker": "France · Hurghada, Égypte · Mer Rouge",
 "title": "Excursions à Hurghada<br><em>depuis la France.</em>",
 "lead": "Vous partez de Paris, Lyon, Nantes, Marseille ou Bordeaux ? Préparez vos journées à Hurghada avant le départ : îles de la mer Rouge, snorkeling, safari en quad ou Louxor. Un contact en français sur WhatsApp, et aucun paiement à l’avance.",
 "cta": "Voir les packs", "chat": "Nous écrire sur WhatsApp",
 "msg": "Bonjour Hurghada Facile, je pars de France pour Hurghada et je souhaite des informations sur vos excursions.",
 "badge": "Aucun paiement<br>à l’avance",
 "strip": ["Contact en français", "Prise en charge à l’hôtel", "Paiement sur place", "Annulation gratuite jusqu’à 24 h avant"],
 "dep_kicker": "01 — Votre départ",
 "dep_title": "Des vols directs<br><em>vers Hurghada.</em>",
 "dep_intro": "Plusieurs aéroports français proposent des vols directs vers Hurghada. Les fréquences changent selon la saison : vérifiez toujours auprès de la compagnie avant de réserver.",
 "dep_cols": ["Aéroport de départ", "Compagnies avec vol direct", "Fréquence indicative"],
 "dep_rows": [
  ["Paris-Orly", "Transavia France", "Environ 1 vol par jour"],
  ["Paris-Charles de Gaulle", "easyJet, Air Cairo", "easyJet : environ 1 vol par jour · Air Cairo : 2 par semaine"],
  ["Lyon-Saint-Exupéry", "Transavia France, easyJet", "Plusieurs vols par semaine"],
  ["Nantes Atlantique", "Transavia France, easyJet", "Quelques vols par semaine"],
  ["Marseille Provence", "Transavia France", "Environ 1 vol par semaine"],
  ["Bordeaux-Mérignac", "easyJet", "Environ 2 vols par semaine"],
 ],
 "dep_note": "Source : horaires publiés sur FlightsFrom (décembre 2026). Depuis Lille ou Toulouse, il faut en général une escale ou un départ d’un autre aéroport. Beaucoup de voyageurs partent aussi en formule tout compris avec un voyagiste.",
 "hol_kicker": "02 — Vacances scolaires 2027",
 "hol_title": "Quand partir<br><em>en 2027 ?</em>",
 "hol_intro": "Les vacances d’hiver et de printemps sont décalées selon votre zone. Réservez vos excursions à l’avance pour les périodes les plus demandées, sans rien payer avant.",
 "hol_cols": ["Période", "Zone A", "Zone B", "Zone C"],
 "hol_rows": [
  ["Vacances d’hiver", "13 février – 1er mars", "20 février – 8 mars", "6 – 22 février"],
  ["Vacances de printemps", "10 – 26 avril", "17 avril – 3 mai", "3 – 19 avril"],
  ["Pont de l’Ascension", "6 – 9 mai (pas de cours le vendredi 7 mai)", "idem", "idem"],
  ["Vacances d’été", "À partir du 3 juillet", "À partir du 3 juillet", "À partir du 3 juillet"],
 ],
 "hol_note": "Dates officielles du ministère de l’Éducation nationale (année scolaire 2026-2027). Zone A : Lyon, Bordeaux, Grenoble… Zone B : Lille, Nantes, Strasbourg, Marseille, Nice… Zone C : Paris, Versailles, Toulouse, Montpellier…",
 "tips_title": "Bon à savoir avant de réserver",
 "tips": [
  ["Réservez vos journées, pas votre voyage", "Nos packs ne comprennent que des excursions d’une journée. Votre vol et votre hôtel restent séparés."],
  ["Comparez avec les excursions de l’hôtel", "Demandez-nous le prix final sur WhatsApp avant de décider : il est confirmé par écrit avant votre excursion."],
  ["En famille", "Le Pack Famille réunit trois journées en mer faciles à partager avec les enfants. Le tarif enfant dépend de l’âge et vous est confirmé sur WhatsApp."],
 ],
 "packs_kicker": "03 — Les packs", "packs_title": "Trois journées.<br><em>Un tarif avantageux.</em>",
 "packs_intro": "Chaque pack combine trois excursions d’une journée, environ 10 % moins cher que séparément. Nous répartissons les dates avec vous pendant votre séjour.",
 "early_kicker": "04 — Saison 2027", "early_title": "Réservez tôt.<br><em>Voyagez serein.</em>",
 "early_text": "Envoyez-nous vos dates de séjour, votre hôtel et le nombre de personnes, dès maintenant ou quelques semaines avant le départ. Votre demande est transmise en priorité à l’agence locale, sous réserve de disponibilité, et le prix convenu est confirmé par écrit sur WhatsApp.",
 "early_pay": "Aucun paiement à l’avance. Vous payez sur place directement à l’agence locale agréée.",
 "early_btn": "Pré-réserver sur le site", "early_wa": "Pré-réserver sur WhatsApp",
 "msg_early": "Bonjour Hurghada Facile, je pars de France pour Hurghada en 2027 et je souhaite faire une demande de pré-réservation. Mes dates : … / Hôtel : … / Personnes : …",
 "how_kicker": "05 — C’est tout simple", "how_title": "Trois étapes.<br><em>Et place à l’évasion.</em>",
 "faq_kicker": "Questions fréquentes", "faq_title": "Avant de<br><em>réserver.</em>",
 "faq": [
  ["Puis-je réserver avant mon départ de France ?", "Oui. Envoyez-nous vos dates, votre hôtel à Hurghada et le nombre de personnes sur WhatsApp. Nous confirmons les disponibilités et le prix final avant votre arrivée."],
  ["Quand et comment payer ?", "Aucun paiement à l’avance : vous payez sur place directement à l’agence locale. Ce site ne propose aucun paiement en ligne."],
  ["Qui organise les excursions ?", "Les excursions sont organisées et réalisées par des agences locales agréées à Hurghada. Hurghada Facile est un service de mise en relation et de coordination, et non une agence de voyages."],
  ["Puis-je annuler ?", "Annulation gratuite jusqu’à 24 h avant l’excursion via WhatsApp."],
 ],
 "final_kicker": "Hurghada vous attend", "final_title": "Une question sur vos excursions<br><em>depuis la France ?</em>",
 "final_text": "Écrivez-nous en français sur WhatsApp. Nous vous répondons avec les disponibilités et le prix final.",
 "final_btn": "Écrire sur WhatsApp",
}

NL = {
 "lang": "nl", "home": "../?lang=nl", "home_trips": "../?lang=nl#excursions", "home_packs": "../?lang=nl#packs", "home_early": "../?lang=nl#reservation",
 "skip": "Ga naar de inhoud",
 "nav": [("Vertrek", "#depart"), ("Vakanties 2027", "#vacances"), ("Pakketten", "#packs"), ("Vooraf boeken", "#reserver"), ("Vragen", "#faq")],
 "kicker": "Nederland · Hurghada, Egypte · Rode Zee",
 "title": "Excursies in Hurghada<br><em>vanuit Nederland.</em>",
 "lead": "Vertrek je vanaf Schiphol, Eindhoven of Maastricht? Plan je dagen in Hurghada al voor vertrek: de eilanden van de Rode Zee, snorkelen, een quadsafari of Luxor. Een Nederlandstalig aanspreekpunt via WhatsApp, en je betaalt niets vooraf.",
 "cta": "Bekijk de pakketten", "chat": "Stuur ons een WhatsApp",
 "msg": "Hallo Hurghada Facile, ik vertrek vanuit Nederland naar Hurghada en wil graag informatie over jullie excursies.",
 "badge": "Geen<br>vooruitbetaling",
 "strip": ["Contact in het Nederlands", "Ophalen bij je hotel", "Betalen ter plaatse", "Gratis annuleren tot 24 uur vooraf"],
 "dep_kicker": "01 — Jouw vertrek",
 "dep_title": "Rechtstreekse vluchten<br><em>naar Hurghada.</em>",
 "dep_intro": "Vanuit Nederland vlieg je rechtstreeks naar Hurghada vanaf drie luchthavens. De frequentie verschilt per seizoen: controleer altijd bij de maatschappij voordat je boekt.",
 "dep_cols": ["Vertrekluchthaven", "Maatschappijen met directe vlucht", "Frequentie (indicatief)"],
 "dep_rows": [
  ["Amsterdam Schiphol", "Corendon, Transavia, easyJet, TUI fly", "Meerdere vluchten per dag"],
  ["Eindhoven Airport", "TUI fly", "Ongeveer 2 vluchten per week"],
  ["Maastricht Aachen Airport", "TUI fly", "Ongeveer 2 vluchten per week, vanaf 31 januari 2027"],
 ],
 "dep_note": "Bron: dienstregelingen op FlightsFrom (december 2026). Vanaf Rotterdam The Hague Airport zijn er sinds eind 2025 geen rechtstreekse vluchten naar Hurghada meer; vlieg dan vanaf Schiphol. Veel reizigers boeken ook een all-inclusive pakketreis.",
 "hol_kicker": "02 — Schoolvakanties 2027",
 "hol_title": "Wanneer ga je<br><em>in 2027?</em>",
 "hol_intro": "De voorjaarsvakantie en de zomervakantie verschillen per regio. Boek je excursies vooraf voor de drukste periodes, zonder iets vooraf te betalen.",
 "hol_cols": ["Periode", "Regio Noord", "Regio Midden", "Regio Zuid"],
 "hol_rows": [
  ["Voorjaarsvakantie", "20 – 28 februari", "20 – 28 februari", "13 – 21 februari"],
  ["Meivakantie", "24 april – 2 mei", "24 april – 2 mei", "24 april – 2 mei"],
  ["Zomervakantie", "10 juli – 22 augustus", "17 juli – 29 augustus", "24 juli – 5 september"],
 ],
 "hol_note": "Data van de Rijksoverheid (schooljaar 2026-2027). Scholen mogen bij adviesdata afwijken. De kerstvakantie loopt in heel Nederland tot en met 3 januari 2027.",
 "tips_title": "Goed om te weten voor je boekt",
 "tips": [
  ["Boek je dagen, niet je reis", "Onze pakketten bevatten alleen dagexcursies. Je vlucht en hotel blijven apart."],
  ["Vergelijk met de excursies van je hotel of touroperator", "Vraag ons de definitieve prijs via WhatsApp voordat je beslist: je krijgt die schriftelijk bevestigd vóór je excursie."],
  ["Met het gezin", "Het Gezinspakket combineert drie makkelijke dagen op zee met kinderen. De kinderprijs hangt af van de leeftijd en wordt via WhatsApp bevestigd."],
 ],
 "packs_kicker": "03 — De pakketten", "packs_title": "Drie dagen.<br><em>Eén voordelig pakket.</em>",
 "packs_intro": "Elk pakket combineert drie dagexcursies, ongeveer 10 % voordeliger dan apart. Samen plannen we de dagen tijdens je verblijf.",
 "early_kicker": "04 — Seizoen 2027", "early_title": "Boek vooraf.<br><em>Vertrek met een gerust hart.</em>",
 "early_text": "Stuur ons de datums van je verblijf, je hotel en het aantal personen, nu al of een paar weken voor vertrek. Je aanvraag geven we met voorrang door aan het lokale reisbureau, afhankelijk van de beschikbaarheid, en de afgesproken prijs krijg je schriftelijk bevestigd via WhatsApp.",
 "early_pay": "Geen vooruitbetaling. Je betaalt ter plaatse rechtstreeks aan het erkende lokale reisbureau.",
 "early_btn": "Vooraf boeken op de website", "early_wa": "Vooraf boeken via WhatsApp",
 "msg_early": "Hallo Hurghada Facile, ik vertrek vanuit Nederland naar Hurghada in 2027 en wil graag een voorafboeking aanvragen. Mijn datums: … / Hotel: … / Personen: …",
 "how_kicker": "05 — Zo eenvoudig is het", "how_title": "Drie stappen.<br><em>En je bent er even uit.</em>",
 "faq_kicker": "Veelgestelde vragen", "faq_title": "Voordat je<br><em>boekt.</em>",
 "faq": [
  ["Kan ik boeken voordat ik uit Nederland vertrek?", "Ja. Stuur ons via WhatsApp je datums, je hotel in Hurghada en het aantal personen. We bevestigen de beschikbaarheid en de definitieve prijs vóór je aankomst."],
  ["Wanneer en hoe betaal ik?", "Je hoeft niets vooraf te betalen: je betaalt ter plaatse rechtstreeks aan het lokale reisbureau. Op deze website is geen online betaling mogelijk."],
  ["Wie organiseert de excursies?", "De excursies worden georganiseerd en uitgevoerd door erkende lokale reisbureaus in Hurghada. Hurghada Facile brengt reizigers en lokale aanbieders samen en coördineert de afspraken; Hurghada Facile is zelf geen reisbureau."],
  ["Kan ik annuleren?", "Gratis annuleren tot 24 uur voor de excursie via WhatsApp."],
 ],
 "final_kicker": "Hurghada wacht op je", "final_title": "Een vraag over je excursies<br><em>vanuit Nederland?</em>",
 "final_text": "Stuur ons een WhatsApp in het Nederlands. We antwoorden met de beschikbaarheid en de definitieve prijs.",
 "final_btn": "Stuur een WhatsApp",
}

BE_FR = dict(FR)
BE_FR.update({
 "home": "../", "home_trips": "../#excursions", "home_packs": "../#packs", "home_early": "../#reservation",
 "nav": [("Départ", "#depart"), ("Congés 2027", "#vacances"), ("Packs", "#packs"), ("Réserver tôt", "#reserver"), ("Questions", "#faq")],
 "kicker": "Belgique · Hurghada, Égypte · Mer Rouge",
 "title": "Excursions à Hurghada<br><em>depuis la Belgique.</em>",
 "lead": "Vous partez de Brussels Airport ou d’Ostende ? Préparez vos journées à Hurghada avant le départ : îles de la mer Rouge, snorkeling, safari en quad ou Louxor. Un contact en français ou en néerlandais sur WhatsApp, et aucun paiement à l’avance.",
 "msg": "Bonjour Hurghada Facile, je pars de Belgique pour Hurghada et je souhaite des informations sur vos excursions.",
 "dep_title": "Des vols directs<br><em>vers Hurghada.</em>",
 "dep_intro": "Depuis la Belgique, les vols directs vers Hurghada partent de Brussels Airport et d’Ostende. Les fréquences changent selon la saison : vérifiez toujours auprès de la compagnie avant de réserver.",
 "dep_cols": ["Aéroport de départ", "Compagnies avec vol direct", "Fréquence indicative"],
 "dep_rows": [
  ["Brussels Airport (Zaventem)", "Brussels Airlines, TUI fly Belgium", "Plusieurs vols par jour"],
  ["Brussels Airport (Zaventem)", "Corendon Airlines Europe", "À partir du 27 mars 2027"],
  ["Brussels Airport (Zaventem)", "Air Cairo", "À partir du 3 juin 2027"],
  ["Ostende-Bruges", "TUI fly Belgium", "Environ 1 vol par semaine"],
 ],
 "dep_note": "Source : horaires publiés sur FlightsFrom (décembre 2026). Il n’y a plus de vol direct vers Hurghada depuis Charleroi, et Liège n’a plus de vols vacances depuis janvier 2026. Beaucoup de voyageurs partent aussi en formule all-in avec un tour-opérateur.",
 "hol_kicker": "02 — Congés scolaires 2027",
 "hol_title": "Quand partir<br><em>en 2027 ?</em>",
 "hol_intro": "Les congés ne tombent pas aux mêmes dates en Wallonie, à Bruxelles et en Flandre. Réservez vos excursions à l’avance pour les périodes les plus demandées, sans rien payer avant.",
 "hol_cols": ["Période", "Wallonie & Bruxelles (FWB)", "Vlaanderen"],
 "hol_rows": [
  ["Carnaval / Krokus", "22 février – 7 mars", "8 – 14 février"],
  ["Printemps / Pasen", "26 avril – 9 mai", "29 mars – 11 avril"],
  ["Ascension", "Pendant les vacances de printemps", "6 – 7 mai (pont)"],
  ["Été", "3 juillet – 29 août", "1er juillet – 31 août"],
 ],
 "hol_note": "Sources : Fédération Wallonie-Bruxelles et Vlaanderen.be (année scolaire 2026-2027). Les vacances de Noël se terminent le 3 janvier 2027 dans tout le pays.",
 "tips": [
  ["Réservez vos journées, pas votre voyage", "Nos packs ne comprennent que des excursions d’une journée. Votre vol et votre hôtel restent séparés."],
  ["Comparez avec les excursions de l’hôtel ou du tour-opérateur", "Demandez-nous le prix final sur WhatsApp avant de décider : il est confirmé par écrit avant votre excursion."],
  ["En famille", "Le Pack Famille réunit trois journées en mer faciles à partager avec les enfants. Le tarif enfant dépend de l’âge et vous est confirmé sur WhatsApp."],
 ],
 "msg_early": "Bonjour Hurghada Facile, je pars de Belgique pour Hurghada en 2027 et je souhaite faire une demande de pré-réservation. Mes dates : … / Hôtel : … / Personnes : …",
 "faq": [
  ["Puis-je réserver avant mon départ de Belgique ?", "Oui. Envoyez-nous vos dates, votre hôtel à Hurghada et le nombre de personnes sur WhatsApp. Nous confirmons les disponibilités et le prix final avant votre arrivée."],
 ] + FR["faq"][1:],
 "final_title": "Une question sur vos excursions<br><em>depuis la Belgique ?</em>",
 "final_text": "Écrivez-nous en français ou en néerlandais sur WhatsApp. Nous vous répondons avec les disponibilités et le prix final.",
})

BE_NL = dict(NL)
BE_NL.update({
 "home": "../?lang=nl", "home_trips": "../?lang=nl#excursions", "home_packs": "../?lang=nl#packs", "home_early": "../?lang=nl#reservation",
 "nav": [("Vertrek", "#depart"), ("Vakanties 2027", "#vacances"), ("Pakketten", "#packs"), ("Vooraf boeken", "#reserver"), ("Vragen", "#faq")],
 "kicker": "België · Hurghada, Egypte · Rode Zee",
 "title": "Uitstappen in Hurghada<br><em>vanuit België.</em>",
 "lead": "Vertrek je vanop Brussels Airport of Oostende? Plan je dagen in Hurghada al voor je vertrek: de eilanden van de Rode Zee, snorkelen, een quadsafari of Luxor. Een Nederlandstalig of Franstalig aanspreekpunt via WhatsApp, en je betaalt niets op voorhand.",
 "msg": "Hallo Hurghada Facile, ik vertrek vanuit België naar Hurghada en wil graag informatie over jullie uitstappen.",
 "strip": ["Contact in het Nederlands en Frans", "Ophalen aan je hotel", "Betalen ter plaatse", "Gratis annuleren tot 24 uur vooraf"],
 "dep_title": "Rechtstreekse vluchten<br><em>naar Hurghada.</em>",
 "dep_intro": "Vanuit België vertrekken de rechtstreekse vluchten naar Hurghada vanop Brussels Airport en Oostende. De frequentie verschilt per seizoen: controleer altijd bij de maatschappij voor je boekt.",
 "dep_cols": ["Vertrekluchthaven", "Maatschappijen met rechtstreekse vlucht", "Frequentie (indicatief)"],
 "dep_rows": [
  ["Brussels Airport (Zaventem)", "Brussels Airlines, TUI fly Belgium", "Meerdere vluchten per dag"],
  ["Brussels Airport (Zaventem)", "Corendon Airlines Europe", "Vanaf 27 maart 2027"],
  ["Brussels Airport (Zaventem)", "Air Cairo", "Vanaf 3 juni 2027"],
  ["Oostende-Brugge", "TUI fly Belgium", "Ongeveer 1 vlucht per week"],
 ],
 "dep_note": "Bron: dienstregelingen op FlightsFrom (december 2026). Vanop Charleroi zijn er geen rechtstreekse vluchten naar Hurghada meer, en Luik heeft sinds januari 2026 geen vakantievluchten meer. Veel reizigers boeken ook een all-in pakketreis bij een touroperator.",
 "hol_kicker": "02 — Schoolvakanties 2027",
 "hol_title": "Wanneer vertrek je<br><em>in 2027?</em>",
 "hol_intro": "De vakanties vallen niet op dezelfde dagen in Vlaanderen, Wallonië en Brussel. Boek je uitstappen op voorhand voor de drukste periodes, zonder iets op voorhand te betalen.",
 "hol_cols": ["Periode", "Vlaanderen", "Wallonië & Brussel (FWB)"],
 "hol_rows": [
  ["Krokus / Carnaval", "8 – 14 februari", "22 februari – 7 maart"],
  ["Pasen / Lente", "29 maart – 11 april", "26 april – 9 mei"],
  ["Hemelvaart", "6 – 7 mei (brugdag)", "Tijdens de lentevakantie"],
  ["Zomer", "1 juli – 31 augustus", "3 juli – 29 augustus"],
 ],
 "hol_note": "Bronnen: Vlaanderen.be en de Federatie Wallonië-Brussel (schooljaar 2026-2027). De kerstvakantie loopt in heel het land tot en met 3 januari 2027.",
 "tips_title": "Goed om te weten voor je boekt",
 "tips": [
  ["Boek je dagen, niet je reis", "Onze pakketten bevatten alleen daguitstappen. Je vlucht en hotel blijven apart."],
  ["Vergelijk met de uitstappen van je hotel of touroperator", "Vraag ons de definitieve prijs via WhatsApp voor je beslist: je krijgt die schriftelijk bevestigd vóór je uitstap."],
  ["Met het gezin", "Het Gezinspakket combineert drie makkelijke dagen op zee met kinderen. De kinderprijs hangt af van de leeftijd en wordt via WhatsApp bevestigd."],
 ],
 "packs_intro": "Elk pakket combineert drie daguitstappen, ongeveer 10 % voordeliger dan apart. Samen plannen we de dagen tijdens je verblijf.",
 "early_pay": "Geen vooruitbetaling. Je betaalt ter plaatse rechtstreeks aan het erkende lokale reisbureau.",
 "msg_early": "Hallo Hurghada Facile, ik vertrek vanuit België naar Hurghada in 2027 en wil graag een voorafboeking aanvragen. Mijn datums: … / Hotel: … / Personen: …",
 "faq": [
  ["Kan ik boeken voor ik uit België vertrek?", "Ja. Stuur ons via WhatsApp je datums, je hotel in Hurghada en het aantal personen. We bevestigen de beschikbaarheid en de definitieve prijs vóór je aankomst."],
 ] + NL["faq"][1:],
 "final_title": "Een vraag over je uitstappen<br><em>vanuit België?</em>",
 "final_text": "Stuur ons een WhatsApp in het Nederlands of Frans. We antwoorden met de beschikbaarheid en de definitieve prijs.",
})

PAGES = {
 "fr": {"blocks": [FR], "html_lang": "fr", "locale": "fr_FR",
        "title": "Excursions à Hurghada depuis la France : packs et réservation | Hurghada Facile",
        "desc": "Excursions à Hurghada pour les voyageurs de France : vols directs depuis Paris, Lyon, Nantes, Marseille et Bordeaux, vacances scolaires 2027, packs et pré-réservation sur WhatsApp sans paiement à l’avance.",
        "hreflang": [("fr-FR", "fr/"), ("fr", "")], "og_alt": "Vue au-dessus et au-dessous de la surface de la mer Rouge"},
 "be": {"blocks": [BE_FR, BE_NL], "html_lang": "fr", "locale": "fr_BE",
        "title": "Excursions à Hurghada depuis la Belgique | Uitstappen in Hurghada vanuit België | Hurghada Facile",
        "desc": "Excursions et uitstappen à Hurghada pour les voyageurs de Belgique : vols depuis Brussels Airport et Ostende, congés scolaires 2027, packs et pré-réservation sur WhatsApp. Contact en français et en néerlandais.",
        "hreflang": [("fr-BE", "be/"), ("nl-BE", "be/")], "og_alt": "Vue au-dessus et au-dessous de la surface de la mer Rouge"},
 "nl": {"blocks": [NL], "html_lang": "nl", "locale": "nl_NL",
        "title": "Excursies in Hurghada vanuit Nederland: pakketten en vooraf boeken | Hurghada Facile",
        "desc": "Excursies in Hurghada voor reizigers uit Nederland: rechtstreekse vluchten vanaf Schiphol, Eindhoven en Maastricht, schoolvakanties 2027, pakketten en vooraf boeken via WhatsApp zonder vooruitbetaling.",
        "hreflang": [("nl-NL", "nl/"), ("nl", "?lang=nl")], "og_alt": "Uitzicht boven en onder het wateroppervlak van de Rode Zee"},
}
ALL_ALT = [("fr-FR", "fr/"), ("fr-BE", "be/"), ("nl-BE", "be/"), ("nl-NL", "nl/"), ("fr", ""), ("nl", "?lang=nl"), ("en", "?lang=en"), ("x-default", "")]

COUNTRY_LINKS = [("fr/", "France", "fr"), ("be/", "Belgique · België", None), ("nl/", "Nederland", "nl")]

def country_nav(current, lang, prefix="../"):
    out = []
    for href, label, l in COUNTRY_LINKS:
        cur = ' aria-current="page"' if href == current + "/" else ""
        la = f' lang="{l}"' if l and l != lang else ""
        out.append(f'<a href="{prefix}{href}"{la}{cur}>{label}</a>')
    return "".join(out)

def table(cols, rows):
    head = "".join(f"<th scope=\"col\">{E(c)}</th>" for c in cols)
    body = "".join("<tr>" + f"<th scope=\"row\">{E(r[0])}</th>" + "".join(f'<td data-label="{escape(cols[j+1], quote=True)}">{E(c)}</td>' for j, c in enumerate(r[1:])) + "</tr>" for r in rows)
    return f'<div class="lp-table-wrap"><table class="lp-table"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'

def pack_cards(c):
    lang = c["lang"]
    t = tr[lang]
    cards = []
    for i, p in enumerate(packs):
        k = p["key"]
        items = "".join(f'<li><span class="pack-check" aria-hidden="true">✓</span><span>{E(t[x + "_t"])}</span></li>' for x in p["trips"])
        msg = (t["msg_pack"].replace("{pack}", t[k + "_t"]).replace("{trips}", ", ".join(t[x + "_t"] for x in p["trips"])).replace("{price}", price(p["price"], lang)))
        featured = " pack-featured" if k == "pack_family" else ""
        cards.append(f'''<article class="pack{featured}">
 <div class="pack-img">{img(p["image"], t[k + "_t"])}<span class="tag">{E(t["pack_count"])}</span><span class="card-num">{i+1:02d}</span></div>
 <div class="pack-body">
  <h3>{E(t[k + "_t"])}</h3>
  <p class="card-desc">{E(t[k + "_d"])}</p>
  <ul class="pack-list">{items}</ul>
  <div class="pack-pricing">
   <p class="pack-separate"><span>{E(t["pack_separate"])}</span> <s>{price(p["total"], lang)}</s></p>
   <div class="pack-price"><span>{E(t["from"])}</span><strong>{price(p["price"], lang)}</strong><small>{E(t["adult"])}</small></div>
   <p class="pack-indicative">{E(t["pack_indicative"])}</p>
  </div>
  <a class="card-btn" href="{escape(wa(msg), quote=True)}" target="_blank" rel="noopener noreferrer" aria-label="{escape(t["pack_book"] + " — " + t[k + "_t"], quote=True)}">{WA}<span>{E(t["pack_book"])}</span><span class="arrow">↗</span></a>
  <a class="pack-plan" href="{c["home_early"]}"><span>{E(t["pack_plan"])}</span> ↓</a>
 </div>
</article>''')
    return "\n".join(cards)

def block(c, slug, bilingual):
    lang = c["lang"]
    t = tr[lang]
    sid = (lambda s: s) if not bilingual or lang == "fr" else (lambda s: s)
    nav = "".join(f'<a href="{h}">{E(n)}</a>' for n, h in c["nav"])
    strip = "".join(f'<span><i>✦</i><span>{E(s)}</span></span>' for s in c["strip"])
    tips = "".join(f'<div><span class="lp-tip-num" aria-hidden="true">0{i+1}</span><h3>{E(a)}</h3><p>{E(b)}</p></div>' for i, (a, b) in enumerate(c["tips"]))
    steps = "".join(f'<li><span class="step-num">0{i}</span><h3>{E(t[f"step{i}_t"])}</h3><p>{E(t[f"step{i}_d"])}</p></li>' for i in (1, 2, 3))
    faq = "".join(f'<details><summary><span>{E(q)}</span><i aria-hidden="true"></i></summary><p>{E(a)}</p></details>' for q, a in c["faq"])
    hero_img = images["hero"]
    switch = ""
    if bilingual:
        other = "nl" if lang == "fr" else "fr"
        label = "Lees deze pagina in het Nederlands ↓" if lang == "fr" else "Lire cette page en français ↑"
        switch = f'<p class="lp-switch"><a class="underline" href="#{"nl" if lang == "fr" else "fr"}" lang="{other}" data-be-switch="{other}">{label}</a></p>'
    anchor = f' id="{lang}"' if bilingual else ' id="top"'
    return f'''<div class="lp-block" lang="{lang}"{anchor} data-be-block="{lang}">
<header class="header">
 <div class="wrap header-in">
  <a class="brand" href="{c["home"]}" aria-label="{escape(cfg["brand"], quote=True)}"><span class="logo">{LOGO}</span><span class="brand-name">{E(cfg["brand"])}</span></a>
  <nav class="nav" aria-label="{E(t["nav_label"])}">{nav}</nav>
  <div class="langs lp-countries" role="group" aria-label="France · Belgique · België · Nederland">{country_nav(slug, lang)}</div>
 </div>
</header>
<main{' id="main"' if not bilingual or lang == "fr" else ""}>
<div class="hero-outer">
 <section class="hero wrap">
  <div class="hero-copy">
   <p class="eyebrow light"><span class="dot"></span><span>{E(c["kicker"])}</span></p>
   <h1>{c["title"]}</h1>
   <p class="hero-text">{E(c["lead"])}</p>
   <div class="hero-actions">
    <a class="btn coral" href="#packs"><span>{E(c["cta"])}</span><span class="arrow">↓</span></a>
    <a class="textlink" href="{escape(wa(c["msg"]), quote=True)}" target="_blank" rel="noopener noreferrer">{WA}<span>{E(c["chat"])}</span></a>
   </div>
   {switch}
   <div class="hero-foot"><span>HURGHADA</span><span class="line"></span><span>27°15′ N &nbsp; 33°49′ E</span></div>
  </div>
  <div class="hero-media">
   <img src="../assets/img/hero.webp" srcset="../assets/img/hero-sm.webp 800w, ../assets/img/hero.webp 1800w" sizes="(max-width: 800px) 100vw, 55vw" width="{hero_img["width"]}" height="{hero_img["height"]}" alt="{escape(t["hero_alt"], quote=True)}" fetchpriority="high">
   <div class="hero-badge"><svg viewBox="0 0 40 40" aria-hidden="true"><path d="M20 3l4.3 12.7L37 20l-12.7 4.3L20 37l-4.3-12.7L3 20l12.7-4.3z" fill="currentColor"/></svg><span>{c["badge"]}</span></div>
   <div class="hero-caption"><span class="dot"></span><span>{E(t["hero_caption"])}</span></div>
  </div>
 </section>
</div>
<div class="strip"><div class="wrap strip-in">{strip}</div></div>

<section id="depart" class="section wrap lp-info">
 <div class="section-head"><div><p class="eyebrow">{E(c["dep_kicker"])}</p><h2>{c["dep_title"]}</h2></div><div class="head-side"><p>{E(c["dep_intro"])}</p></div></div>
 {table(c["dep_cols"], c["dep_rows"])}
 <p class="price-note"><span aria-hidden="true">✳</span><span>{E(c["dep_note"])}</span></p>
</section>

<section id="vacances" class="lp-holidays">
 <div class="wrap section">
  <div class="section-head"><div><p class="eyebrow">{E(c["hol_kicker"])}</p><h2>{c["hol_title"]}</h2></div><div class="head-side"><p>{E(c["hol_intro"])}</p></div></div>
  {table(c["hol_cols"], c["hol_rows"])}
  <p class="price-note"><span aria-hidden="true">✳</span><span>{E(c["hol_note"])}</span></p>
  <h3 class="lp-sub">{E(c["tips_title"])}</h3>
  <div class="lp-tips">{tips}</div>
 </div>
</section>

<section id="packs" class="packs">
 <div class="wrap section">
  <div class="section-head"><div><p class="eyebrow">{E(c["packs_kicker"])}</p><h2>{c["packs_title"]}</h2></div><div class="head-side"><p>{E(c["packs_intro"])}</p><p class="lp-more"><a class="underline" href="{c["home_trips"]}">{E(t["hero_cta"])} ↗</a></p></div></div>
  <div class="pack-grid">
  {pack_cards(c)}
  </div>
  <p class="price-note"><span aria-hidden="true">✳</span><span>{E(t["packs_note"])} {E(t["price_note"])} {E(t["giftun_fee"])}</span></p>
 </div>
</section>

<section id="reserver" class="section early wrap">
 <div class="early-in lp-early">
  <div class="early-copy">
   <p class="eyebrow light">{E(c["early_kicker"])}</p>
   <h2>{c["early_title"]}</h2>
   <p class="early-intro">{E(c["early_text"])}</p>
   <div class="early-perks">
    <div><span class="early-num" aria-hidden="true">01</span><div><h3>{E(t["early_perk1_t"])}</h3><p>{E(t["early_perk1_d"])}</p></div></div>
    <div><span class="early-num" aria-hidden="true">02</span><div><h3>{E(t["early_perk2_t"])}</h3><p>{E(t["early_perk2_d"])}</p></div></div>
   </div>
   <p class="early-pay"><span class="shield">{SHIELD}</span><span>{E(c["early_pay"])}</span></p>
   <div class="lp-early-actions">
    <a class="btn coral" href="{escape(wa(c["msg_early"]), quote=True)}" target="_blank" rel="noopener noreferrer">{WA}<span>{E(c["early_wa"])}</span></a>
    <a class="textlink lp-light" href="{c["home_early"]}">{E(c["early_btn"])} <span class="arrow">↗</span></a>
   </div>
  </div>
 </div>
</section>

<section class="how">
 <div class="wrap section">
  <div class="how-head"><div><p class="eyebrow light">{E(c["how_kicker"])}</p><h2>{c["how_title"]}</h2></div><div class="compass" aria-hidden="true">{LOGO}</div></div>
  <ol class="steps">{steps}</ol>
  <p class="operator"><span class="shield">{SHIELD}</span><span>{E(t["operator"])}</span></p>
 </div>
</section>

<section id="faq" class="faq">
 <div class="wrap section faq-in">
  <div><p class="eyebrow">{E(c["faq_kicker"])}</p><h2>{c["faq_title"]}</h2><a class="underline" href="{escape(wa(c["msg"]), quote=True)}" target="_blank" rel="noopener noreferrer">{E(c["final_btn"])} ↗</a></div>
  <div class="faq-list">{faq}</div>
 </div>
</section>

<section class="final wrap">
 <div class="final-in">
  <div class="sun" aria-hidden="true"></div>
  <p class="eyebrow">{E(c["final_kicker"])}</p>
  <h2>{c["final_title"]}</h2>
  <p>{E(c["final_text"])}</p>
  <a class="btn dark" href="{escape(wa(c["msg"]), quote=True)}" target="_blank" rel="noopener noreferrer">{WA}<span>{E(c["final_btn"])}</span><span class="arrow">↗</span></a>
 </div>
</section>
</main>
</div>'''

FOOT_LABEL = {"fr": ("Explorer", "Contact", "Par pays", "Photos illustratives : Unsplash et Pexels.", "Haut de page"),
              "nl": ("Ontdekken", "Contact", "Per land", "Illustratieve foto’s: Unsplash en Pexels.", "Naar boven")}

def footer(c, slug):
    lang = c["lang"]
    t = tr[lang]
    ex, co, pc, ph, top = FOOT_LABEL[lang]
    return f'''<footer class="footer" lang="{lang}">
 <div class="wrap">
  <div class="footer-top lp-footer-top">
   <div class="footer-brand">
    <a class="brand" href="{c["home"]}"><span class="logo">{LOGO}</span><span class="brand-name">{E(cfg["brand"])}</span></a>
    <p>{E(t["footer_text"])}</p>
    <p>{E(t["footer_loc"])}</p>
   </div>
   <div><h3>{ex}</h3><a href="{c["home_trips"]}">{E(t["nav_trips"])}</a><a href="{c["home_packs"]}">{E(t["nav_packs"])}</a><a href="{c["home_early"]}">{E(t["nav_early"])}</a></div>
   <div><h3>{pc}</h3>{country_nav(slug, lang)}<a href="{c["home"]}">{E(cfg["brand"])} — {"accueil" if lang == "fr" else "home"}</a></div>
   <div><h3>{co}</h3><a href="{escape(wa(c["msg"]), quote=True)}" target="_blank" rel="noopener noreferrer">WhatsApp</a><a href="{escape(wa(c["msg"]), quote=True)}" target="_blank" rel="noopener noreferrer">{E(cfg["phoneDisplay"])}</a><span>Français · Nederlands · English</span></div>
  </div>
  <div class="footer-bottom">
   <p>{E(t["operator"])}</p>
   <p>{E(t["footer_privacy"])}</p>
   <div class="footer-last"><span>© 2027 {E(cfg["brand"])}</span><a href="../assets/img/sources.json">{ph}</a><a href="#{"fr" if slug == "be" else "top"}"><span>{top}</span> ↑</a></div>
  </div>
 </div>
</footer>
<a class="floating" href="{escape(wa(c["msg"]), quote=True)}" target="_blank" rel="noopener noreferrer" aria-label="WhatsApp">{WA}<span>WhatsApp</span></a>'''

CSS = '''<style>
.lp-countries{gap:2px}
.lp-countries a{display:inline-flex;align-items:center;min-height:32px;padding:0 9px;border-radius:99px;font-size:11px;font-weight:800;white-space:nowrap}
.lp-countries a[aria-current=page]{background:var(--deep);color:var(--paper)}
.lp-switch{margin-top:22px}
.lp-switch .underline{margin-top:0;color:var(--paper)}
.lp-table-wrap{overflow-x:auto;border:1px solid var(--line);border-radius:18px;background:var(--paper)}
.lp-table{width:100%;border-collapse:collapse;font-size:14px;min-width:520px}
.lp-table th,.lp-table td{padding:14px 18px;text-align:left;vertical-align:top;border-bottom:1px solid var(--line);line-height:1.55}
.lp-table thead th{font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:var(--coral-dark);font-weight:800;background:#f1e8d6}
.lp-table tbody th{font-weight:750;color:var(--ink)}
.lp-table tbody tr:last-child th,.lp-table tbody tr:last-child td{border-bottom:0}
.lp-holidays{background:#ebe2cf;border-block:1px solid #e0d5bf}
.lp-sub{font-size:clamp(28px,6vw,38px);margin:48px 0 20px}
.lp-tips{display:grid;gap:16px}
.lp-tips>div{background:var(--paper);border:1px solid var(--line);border-radius:18px;padding:22px}
.lp-tip-num{display:block;font-family:var(--serif);font-size:30px;color:var(--coral-dark);margin-bottom:8px}
.lp-tips h3{font-family:var(--sans);font-size:16px;font-weight:800;letter-spacing:0;line-height:1.4;margin-bottom:6px}
.lp-tips p{font-size:14px;color:var(--muted);line-height:1.7}
.lp-more .underline{margin-top:14px}
.lp-early{grid-template-columns:1fr!important}
.lp-early .early-copy{max-width:900px}
.lp-early-actions{display:flex;flex-wrap:wrap;align-items:center;gap:14px 24px;margin-top:28px}
.lp-light{color:var(--paper)}
.lp-block[hidden]{display:none!important}
@media(max-width:599px){.lp-table{min-width:0}.lp-table thead{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}.lp-table,.lp-table tbody,.lp-table tr,.lp-table th,.lp-table td{display:block;width:100%}.lp-table tr{padding:12px 16px;border-bottom:1px solid var(--line)}.lp-table tbody tr:last-child{border-bottom:0}.lp-table th,.lp-table td{border:0;padding:2px 0}.lp-table td:before{content:attr(data-label);display:block;font-size:10px;letter-spacing:.1em;text-transform:uppercase;color:var(--coral-dark);font-weight:800;margin-top:6px}}
@media(min-width:700px){.lp-tips{grid-template-columns:repeat(3,1fr)}}
@media(min-width:1024px){.lp-footer-top{grid-template-columns:1.6fr 1fr 1fr 1fr!important;gap:40px!important}}
@media(max-width:599px){.lp-countries a{padding:0 6px;font-size:10px}.header-in{flex-wrap:wrap}.lp-countries{margin-left:auto}}
</style>'''

BE_JS = '''<script>
(function(){
  var blocks = document.querySelectorAll("[data-be-block]");
  function show(lang, scroll){
    blocks.forEach(function(b){ b.hidden = b.dataset.beBlock !== lang; });
    document.querySelectorAll("[data-be-footer]").forEach(function(f){ f.hidden = f.dataset.beFooter !== lang; });
    document.documentElement.lang = lang;
    if (scroll) window.scrollTo(0, 0);
  }
  document.querySelectorAll("[data-be-switch]").forEach(function(a){
    a.addEventListener("click", function(e){ e.preventDefault(); var l = a.dataset.beSwitch; show(l, true); try { history.replaceState(null, "", l === "nl" ? "#nl" : "#fr"); } catch(_){} });
  });
  var want = (location.hash || "").replace("#", "");
  if (want !== "nl" && want !== "fr") want = (navigator.language || "").toLowerCase().indexOf("nl") === 0 ? "nl" : "fr";
  show(want, false);
})();
</script>'''

def page(slug):
    p = PAGES[slug]
    bilingual = slug == "be"
    v = hashlib.sha256((root / "assets/style.css").read_bytes()).hexdigest()[:10]
    alts = "\n".join(f'<link rel="alternate" hreflang="{h}" href="{BASE}{u}">' for h, u in ALL_ALT)
    blocks = "\n".join(block(c, slug, bilingual) for c in p["blocks"])
    if bilingual:
        foot = "\n".join(footer(c, slug).replace('<footer class="footer"', f'<footer data-be-footer="{c["lang"]}" class="footer"', 1) for c in p["blocks"])
    else:
        foot = footer(p["blocks"][0], slug)
    schema = {"@context": "https://schema.org", "@type": "WebPage", "name": p["title"], "description": p["desc"],
              "url": BASE + slug + "/", "inLanguage": ["fr-BE", "nl-BE"] if bilingual else p["html_lang"],
              "isPartOf": {"@type": "WebSite", "name": cfg["brand"], "url": BASE},
              "about": {"@type": "Place", "name": "Hurghada, Egypt"}}
    return f'''<!doctype html>
<html lang="{p["html_lang"]}">
<head>
<script>if(location.hostname.endsWith("github.io")){{location.replace("{BASE}"+location.pathname.replace(/^\\/hurghada-trips/,"")+location.search+location.hash);}}</script>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{E(p["title"])}</title>
<meta name="description" content="{escape(p["desc"], quote=True)}">
<meta name="robots" content="index, follow">
<meta name="author" content="{E(cfg["brand"])}">
<meta name="theme-color" content="#073744">
<link rel="canonical" href="{BASE}{slug}/">
{alts}
<meta property="og:type" content="website">
<meta property="og:site_name" content="{E(cfg["brand"])}">
<meta property="og:locale" content="{p["locale"]}">
<meta property="og:url" content="{BASE}{slug}/">
<meta property="og:title" content="{escape(p["title"], quote=True)}">
<meta property="og:description" content="{escape(p["desc"], quote=True)}">
<meta property="og:image" content="{BASE}assets/img/og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{escape(p["og_alt"], quote=True)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{escape(p["title"], quote=True)}">
<meta name="twitter:description" content="{escape(p["desc"], quote=True)}">
<meta name="twitter:image" content="{BASE}assets/img/og.jpg">
<link rel="icon" type="image/svg+xml" href="../assets/favicon.svg">
<link rel="preload" href="../assets/fonts/serif.woff" as="font" type="font/woff" crossorigin>
<link rel="preload" href="../assets/fonts/sans.woff" as="font" type="font/woff" crossorigin>
<link rel="stylesheet" href="../assets/style.css?v={v}">
{CSS}
<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False).replace("</", "<\\/")}</script>
</head>
<body>
<a class="skip" href="#main">{E(p["blocks"][0]["skip"])}</a>
{blocks}
{foot}
{BE_JS if bilingual else ""}
</body>
</html>
'''

for slug in PAGES:
    d = root / slug
    d.mkdir(exist_ok=True)
    (d / "index.html").write_text(page(slug), encoding="utf-8")
    print("wrote", d / "index.html")

(root / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n", encoding="utf-8")
urls = [BASE, BASE + "fr/", BASE + "be/", BASE + "nl/"]
(root / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' +
    "".join(f"<url><loc>{escape(u)}</loc><lastmod>2027-01-01</lastmod></url>" for u in urls) + "</urlset>\n", encoding="utf-8")
print("robots + sitemap written")
