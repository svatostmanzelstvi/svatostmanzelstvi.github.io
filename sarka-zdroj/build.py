#!/usr/bin/env python3
"""Sestaví web Šárky Valeškové. Texty upravujte tady, vzhled ve styl.css.

  python3 sarka-zdroj/build.py            zkušební verze do složky sarka/ (skrytá před vyhledávači)
  python3 sarka-zdroj/build.py --ostry X  ostrá verze pro sarkavaleskova.cz do složky X (indexovatelná, sitemap, robots.txt)
"""
import html, json, re, shutil, sys
from pathlib import Path

ZDROJ = Path(__file__).resolve().parent
NAHLED = ZDROJ.parent / "sarka"
OSTRY = "--ostry" in sys.argv
CIL = Path(sys.argv[sys.argv.index("--ostry") + 1]) if OSTRY else NAHLED
WEB = "https://sarkavaleskova.cz/" if OSTRY else "https://svatostmanzelstvi.github.io/sarka/"

TEL, TEL_H, MAIL = "+420776791882", "776 791 882", "info@sarkavaleskova.cz"
FB = "https://www.facebook.com/300227123436708"
KOJENI, PLACENTA, KURZ = "nabizim/laktacni-poradenstvi/", "nabizim/vyuziti-placenty/", "kurzy/predporodni-priprava-na-kojeni/"
MENU = [(KOJENI, "Kojení"), (PLACENTA, "Placenta"), (KURZ, "Předporodní kurz"), ("cenik/", "Ceník"),
        ("pribehy/", "Příběhy"), ("o-mne/", "O mně"), ("kontakt/", "Kontakt")]

VOLAT = f'<a class="tlacitko" href="tel:{TEL}">Zavolat {TEL_H}</a>'


def img(nazev, sirky, pomer, alt, sizes, hned=False):
    w = sirky[-1]
    srcset = ", ".join(f"@/obrazky/{nazev}-{s}.webp {s}w" for s in sirky)
    nac = 'fetchpriority="high"' if hned else 'loading="lazy"'
    return (f'<img src="@/obrazky/{nazev}-{w}.webp" srcset="{srcset}" sizes="{sizes}" '
            f'width="{w}" height="{round(w * pomer)}" alt="{alt}" {nac}>')


def faq(otazky):
    return "".join(f"<details><summary>{o}</summary><p>{a}</p></details>" for o, a in otazky)


def faq_ld(otazky):
    cisty = lambda s: html.unescape(re.sub("<[^>]+>", "", s))
    return {"@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": cisty(o), "acceptedAnswer": {"@type": "Answer", "text": cisty(a)}} for o, a in otazky]}


def sluzba_ld(nazev, popis, cesta, cena=None):
    s = {"@type": "Service", "name": nazev, "description": popis, "url": WEB + cesta,
         "provider": {"@id": WEB + "#firma"}, "areaServed": OBLAST}
    if cena:
        s["offers"] = {"@type": "Offer", "price": cena, "priceCurrency": "CZK"}
    return s


OBLAST = [{"@type": "City", "name": "Praha"}] + [{"@type": "Place", "name": n} for n in
          ("Neratovice", "Zdiby", "Přezletice", "Jenštejn", "Brandýs nad Labem", "Úvaly")]
FIRMA = {"@type": "ProfessionalService", "@id": WEB + "#firma", "name": "Šárka Valešková – Zrozeni v lásce",
         "description": "Laktační poradkyně a specialistka na zpracování placenty pro Prahu a okolí.",
         "url": WEB, "telephone": TEL, "email": MAIL, "image": WEB + "obrazky/og.jpg", "logo": WEB + "obrazky/logo.svg",
         "address": {"@type": "PostalAddress", "addressLocality": "Přezletice", "addressRegion": "Středočeský kraj", "addressCountry": "CZ"},
         "areaServed": OBLAST, "priceRange": "1000–4200 Kč", "sameAs": [FB], "founder": {"@id": WEB + "#sarka"}}
OSOBA = {"@type": "Person", "@id": WEB + "#sarka", "name": "Šárka Valešková", "jobTitle": "Laktační poradkyně",
         "url": WEB + "o-mne/", "worksFor": {"@id": WEB + "#firma"},
         "knowsAbout": ["kojení", "laktační poradenství", "zpracování placenty", "vázání dětí do šátku"]}

FAQ_UVOD = [
    ("Kolik stojí laktační poradkyně v Praze?", 'Návštěva u vás doma nebo v porodnici stojí 1 600 Kč a trvá zhruba hodinu a půl. V ceně je i následná online podpora. K tomu se počítá doprava 15 Kč za kilometr. Všechny ceny najdete v <a href="@/cenik/">ceníku</a>.'),
    ("Přijedete i do porodnice?", "Ano, pokud to porodnice umožní. Čím dřív se uvidíme, tím snáz se počáteční potíže řeší."),
    ("Kam všude dojíždíte?", "Po celé Praze a do Středočeského kraje směrem na Neratovice, Zdiby, Přezletice, Jenštejn, Brandýs nad Labem a Úvaly. Mimo tuto oblast se můžeme spojit telefonicky nebo online."),
    ("Přispěje mi na poradenství pojišťovna?", "Mé služby lze nechat proplatit u zdravotních pojišťoven. Podmínky se liší, proto si je předem ověřte u té své. Fakturu vám ráda vystavím."),
]
FAQ_KOJENI = [
    ("Kdy laktační poradkyni zavolat?", "Když kojení bolí, miminko se nechce přisát, máte obavu, že nemáte dost mléka, nebo chcete odložit kloboučky či dokrm. Nemusíte čekat, až bude hůř."),
    ("Kolik návštěv budu potřebovat?", "Záleží na situaci. Na konci návštěvy se společně domluvíme, jestli je potřeba další, nebo bude stačit telefon."),
    ("Dá se konzultace vyřešit online?", "Ano, telefonicky i online, 200 Kč za 15 minut. Když je potřeba vidět přisátí zblízka, bývá lepší osobní návštěva."),
]
FAQ_PLACENTA = [
    ("Kolik zpracování placenty stojí?", f'Cena závisí na tom, které výrobky si vyberete. Ceník vám na požádání pošlu e-mailem, napište mi na <a href="mailto:{MAIL}?subject=Cen%C3%ADk%20zpracov%C3%A1n%C3%AD%20placenty">{MAIL}</a>.'),
    ("Kdy se kvůli zpracování ozvat?", "Nejlépe ještě v těhotenství, ať máme čas všechno v klidu domluvit před porodem."),
    ("Zpracováváte placentu jen v Praze?", "V Praze a jejím širším okolí. Když bydlíte dál, zavolejte a domluvíme se."),
]

PRIBEHY = [
    ("Příběh se šťastným koncem", "Klientka, která kojí desátý měsíc", ["Spolupráce s Šárkou byla perfektní, díky její podpoře, trpělivosti a ochotě pomoct jsem překonala prvotní potíže (a že jich nebylo málo) s kojením a kojím nyní už 10. měsíc. A to jsem ze začátku nevěřila, že zvládnu další týden.", "Šárka mi pomohla zbavit se poranění a tím pádem velké bolestivosti při kojení, naučila jednotlivé polohy, které mi hodně ulevily, konzultovaly jsme i zánět prsu a také jak se vypořádat s tím, když mě z porodnice pustili s umělým mlékem a pravidelným vážením dcery před a po kojení. Jediné, co bych příště udělala jinak, je, že bych Šárku zavolala ideálně ještě do porodnice."]),
    ("S Adámkem moc děkujeme", "Maminka Adámka", ["Přišla jste za pět minut dvanáct, kdy jsem už nějaký čas bojovala s bojkotem kojení. Brečela jsem každý den, bylo to strašně psychicky náročné a s kojením jsem chtěla skončit. Bohužel jsem kolem sebe měla spoustu lidí, kteří mě od kojení odrazovali…", "Díky vašim radám a péči jsem ale vydržela a vyplatilo se! Z malého Adámka je teď úplný prsomil. Konečně jsme mohli odbourat dokrmy. Teď zpětně vidím, jak to snažení mělo smysl, ale bez vaší podpory bych s tím už sekla."]),
    ("Konečně bez kloboučků", "Mirka", ["…V neděli nás pouštěli domů a tam to na mě spadlo, brečela jsem, že mám určitě málo mléka, že malá bude mít hlad… Na pondělí jsem se domluvila se Šárkou, která přijela hned ráno. Nejen, že mě uklidnila, že mléko mám, ale naučila se malou přisát i bez kloboučků.", "Teď jsme byly po týdnu na kontrole a malá přibrala 250 g a je to spokojené miminko, které pije i bez kloboučků. Také mě Šárka naučila vázat do šátků, z toho mám také velikou radost."]),
    ("Poděkování", "Karolína", ["Děkuji Šárce za veškerou péči a ochotu, kdy se mnou procházela ne úplně příjemným šestinedělím. Díky Šárce jsem se dala psychicky více do pohody a nakonec si užívala radostné chvíle při kojení. Ještě jednou děkuji a až bude další miminko, určitě se ozvu ještě v těhotenství."]),
    ("Podpora na dálku", "Anna", ["Šárka je moje laktační poradkyně „online“. Aniž jsme se někdy setkaly, vždy je ochotně a rychle k dispozici, s jakýmkoliv problémem poradí, pomůže, podělí se o své zkušenosti… Dodává mi při kojení sebedůvěru a často tolik potřebné povzbuzení."]),
    ("Vílo, děkuji", "Monika", ["Šárko, moc děkuji za tvou úžasnou pomoc a podporu, jak v kojení, tak i v jiných věcech. Myslím, že máš velikou zásluhu na tom, že stále kojím, a já i to moje batolátko jsme naprosto spokojení…"]),
]

KURZY = [("2012", "Laktační liga: certifikace laktační poradkyně"), ("2015", "MAMILA: certifikace laktační poradkyně"),
         ("2015", "NAZEP: certifikace specialistky na zpracování placenty"), ("2015", "Jemné zrození: lektorský kurz hypnoporodu"),
         ("2015", "České duly"), ("2016", "V bavlnce: lektorka vázání dětí do šátku"),
         ("2016", "APODAC: cyklus pěti zahraničních seminářů světových porodních asistentek"),
         ("2016", "Rebozo: certifikace práce s rebozem v těhotenství, při porodu a po něm"),
         ("2016–2024", "MAMILA: pravidelné pokračovací kurzy"), ("2019", "Laktační liga: pokračovací kurz"),
         ("2021", "NAZEP: místopředsedkyně"), ("2022", "NAZEP: školitelka zpracování placenty"), ("2023", "NAZEP: předsedkyně")]

ORGANIZACE = """<ul class="organizace">
<li><b>NAZEP</b>Předsedkyně a školitelka nových specialistek na zpracování placenty</li>
<li><b>MAMILA</b>Certifikovaná laktační poradkyně od roku 2015</li>
<li><b>Laktační liga</b>Certifikovaná laktační poradkyně od roku 2012</li>
<li><b>V bavlnce</b>Lektorka vázání dětí do šátku</li></ul>"""


def radky(polozky):
    return '<table class="cenik"><tbody>' + "".join(f"<tr><td><strong>{n}</strong>{p}</td><td>{c}</td></tr>" for n, p, c in polozky) + "</tbody></table>"


def hlas(i, odst=0, konec=None):
    _, kdo, t = PRIBEHY[i]
    return f"<figure><blockquote><p>„{konec or t[odst]}“</p></blockquote><figcaption>{kdo}</figcaption></figure>"


def vyzva(nadpis, text):
    return f"""<section class="pas serik"><div class="kontakt"><div><h2>{nadpis}</h2>
<a class="telefon" href="tel:{TEL}">{TEL_H}</a>
<p>{text}</p><p><a href="mailto:{MAIL}">{MAIL}</a></p></div>
<img src="@/obrazky/logo.svg" width="768" height="1941" alt="" loading="lazy"></div></section>"""


def podstranka(nazev, h1, uvod, telo, konec=("Ozvěte se", "Zavolejte nebo napište.")):
    return f"""<div class="pas zahlavi"><nav class="drobky" aria-label="Drobečková navigace"><a href="@/">Úvod</a> / {nazev}</nav>
<h1>{h1}</h1><p class="uvod">{uvod}</p></div>{telo}{vyzva(*konec) if konec else ""}"""


VYZVA = ("Zavolejte, nebo napište", "Popište mi, co řešíte, a domluvíme se na návštěvě nebo rovnou po telefonu.")

STRANKY = {
"": dict(
    titulek="Laktační poradkyně Praha a zpracování placenty | Šárka Valešková",
    popis="Laktační poradkyně pro Prahu a okolí. Přijedu k vám domů i do porodnice, pomohu s kojením, zpracuji placentu a naučím vás vázat šátek. Tel. 776 791 882.",
    ld=[faq_ld(FAQ_UVOD)],
    telo=f"""<section class="hero"><div>
<h1>Laktační poradkyně a zpracování placenty v Praze</h1>
<p class="uvod">Jsem Šárka Valešková. Přijedu k vám domů nebo do porodnice a pomohu vám s kojením, dokud si nebudete jistá.</p>
<div class="akce">{VOLAT}<a href="#sluzby">Co pro vás mohu udělat</a></div></div>
{img("sarka-valeskova-laktacni-poradkyne", (480, 800), 1.375, "Laktační poradkyně Šárka Valešková s miminkem v šátku a starším dítětem na zádech", "(max-width:820px) 100vw, 48vw", True)}
</section>
<section class="pas" id="sluzby"><h2>Od těhotenství po celé kojení</h2><div class="sluzby">
<article>{img("kojeni-miminka", (390,), 1.25, "Maminka kojí miminko a dívá se na něj", "(max-width:820px) 90vw, 370px")}
<h3><a href="@/{KOJENI}">Laktační poradenství</a></h3><p>Podívám se, jak se miminko přisává, probereme polohy i vaše otázky. Po návštěvě zůstáváme v kontaktu.</p><p class="cena">Návštěva 1 600 Kč + doprava</p></article>
<article>{img("zpracovani-placenty-levandule", (480, 960), 1, "Usušený pupečník stočený do nápisu Love a svazek levandule", "(max-width:820px) 90vw, 370px")}
<h3><a href="@/{PLACENTA}">Zpracování placenty</a></h3><p>Tobolky, esence, tinktura i další formy. Pracuji v čistém prostředí se zdravotnickým vybavením, podle postupů NAZEP.</p><p class="cena">Ceník pošlu e-mailem</p></article>
<article>{img("satky-na-noseni-deti", (480, 640), 1.25, "Složené šátky na nošení dětí", "(max-width:820px) 90vw, 370px")}
<h3><a href="@/{KURZ}">Předporodní kurz a šátkování</a></h3><p>Na kojení se připravíme ještě před porodem, u vás, u mě nebo online. Součástí osobního kurzu je i vázání šátku.</p><p class="cena">Kurz od 1 000 Kč</p></article>
</div></section>
<section class="pas tmavy"><div class="dva"><div><h2>S čím mi maminky nejčastěji volají</h2><p>Sama jsem měla s kojením starších synů potíže. Proto vím, jak moc záleží na tom, aby někdo přijel včas a v klidu poslouchal.</p><p><a href="@/{KOJENI}">Jak návštěva probíhá</a></p></div>
<ul class="potize"><li>Kojení bolí, mám ragády</li><li>Miminko se nechce přisát</li><li>Bojím se, že mám málo mléka</li><li>Chci odložit kloboučky</li><li>Miminko prso odmítá</li><li>Z porodnice máme dokrm</li><li>Mám zánět prsu</li><li>Chci kojit dlouhodobě</li></ul></div></section>
<section class="pas"><h2>Co říkají maminky</h2><div class="hlasy">
{hlas(1, konec="Přišla jste za pět minut dvanáct… Díky vašim radám a péči jsem ale vydržela a vyplatilo se!")}
{hlas(2, konec="Nejen, že mě uklidnila, že mléko mám, ale naučila se malou přisát i bez kloboučků.")}
{hlas(0, konec="Jediné, co bych příště udělala jinak, je, že bych Šárku zavolala ideálně ještě do porodnice.")}
</div><p><a href="@/pribehy/">Přečíst celé příběhy</a></p></section>
<section class="pas svetla"><h2>Kde působím a kde jsem se učila</h2>{ORGANIZACE}</section>
<section class="pas"><div class="dva"><div><h2>Na co se ptáte</h2></div><div>{faq(FAQ_UVOD)}</div></div></section>
{vyzva(*VYZVA)}"""),

KOJENI: dict(
    nazev="Laktační poradenství", titulek="Laktační poradenství Praha: pomoc s kojením doma | Šárka Valešková",
    popis="Laktační poradenství u vás doma i v porodnici, Praha a okolí. Pomoc s přisátím, bolestí, ragádami i nedostatkem mléka. Návštěva 1 600 Kč včetně online podpory.",
    ld=[sluzba_ld("Laktační poradenství", "Návštěva laktační poradkyně doma nebo v porodnici, Praha a okolí.", KOJENI, "1600"), faq_ld(FAQ_KOJENI)],
    telo=podstranka("Laktační poradenství", "Laktační poradenství v Praze a okolí", "Přijedu k vám domů nebo do porodnice, asi na hodinu a půl. Prohlédneme si, jak kojíte, a najdeme, co vám uleví.",
f"""<section class="pas"><div class="dva"><div>{img("kojeni-miminka", (390,), 1.25, "Maminka kojí miminko a dívá se na něj", "(max-width:820px) 90vw, 440px")}</div>
<div class="clanek"><h2>Co vás při návštěvě čeká</h2><ul>
<li>Poslechnu si příběh vašeho porodu i to, co přišlo po něm.</li><li>Podívám se na sání miminka a na polohu, ve které kojíte.</li><li>Společně zhodnotíme situaci. Když je potřeba něco změnit, projdeme možnosti, které máte.</li><li>Řekneme si, jak laktaci udržet, případně navýšit.</li><li>Probereme signály miminka a význam nočního kojení.</li><li>Když budete chtít, navážeme spolu šátek.</li><li>Zodpovím vaše otázky. S tím, co mi nepřísluší, vás nasměruji k odborníkovi.</li></ul>
<h2>Návštěvou to nekončí</h2><p>Domluvíme se na dalším termínu, nebo na telefonické konzultaci. A když budete mít pocit, že potřebujete něco probrat, zavolejte. Jsem tu pro vás po celou dobu kojení.</p>
<p><strong>1 600 Kč</strong> za návštěvu včetně následné online podpory, doprava 15 Kč/km. <a href="@/cenik/">Celý ceník</a></p>
<div class="poznamka"><p><strong>Kdy volat lékaře:</strong> při horečce a zimnici se zarudlým, bolavým prsem, nebo když je miminko nezvykle spavé, málo čurá či nepřibírá. Laktační poradenství lékařskou péči nenahrazuje.</p></div></div></div></section>
<section class="pas svetla"><div class="dva"><div><h2>Kojení není jen o mléce</h2></div><div><p>Mateřské mléko obsahuje bílkoviny, tuky, vitamíny, minerály i protilátky. Kojení ale také uklidňuje, tiší bolest a pomáhá usnout. Je to kontakt, láska a souznění.</p><p>Chci ženám pomáhat překonávat mýty a předsudky, které nás neustále provázejí. Nenechme si vzít ty nejkrásnější chvilky.</p></div></div></section>
<section class="pas"><div class="dva"><div><h2>Časté otázky</h2></div><div>{faq(FAQ_KOJENI)}</div></div></section>""", VYZVA)),

PLACENTA: dict(
    nazev="Zpracování placenty", titulek="Zpracování placenty Praha: tobolky, esence, tinktura | Šárka Valešková",
    popis="Zpracování placenty v Praze a okolí: enkapsulace (tobolky), esence, tinktura a další formy. Předsedkyně a školitelka NAZEP, specialistka od roku 2015.",
    ld=[sluzba_ld("Zpracování placenty", "Enkapsulace placenty, esence, tinktura a další formy zpracování. Praha a okolí.", PLACENTA), faq_ld(FAQ_PLACENTA)],
    telo=podstranka("Zpracování placenty", "Zpracování placenty v Praze a okolí", "Věnuji se mu od roku 2015. Od roku 2023 předsedám společnosti NAZEP a školím nové specialistky.",
f"""<section class="pas"><div class="dva"><div>{img("zpracovani-placenty", (640, 1200), .75, "Usušený pupečník stočený do nápisu Love a svazek levandule", "(max-width:820px) 90vw, 440px")}</div>
<div class="clanek"><h2>Co z placenty připravím</h2>{radky([
("Enkapsulace", "Sušená placenta v tobolkách, metodou podle tradiční čínské medicíny nebo klasicky", ""),
("Koktejl", "Placentový koktejl s ovocem, připravený hned po porodu", ""),
("Esence", "Kapky", ""), ("Tinktura", "Kapky", ""), ("Homeopatika", "V různých potencích", "")])}
<h2>Jak pracuji</h2><p>V naprosto čistém prostředí, se zdravotnickým materiálem a dezinfekcí a podle aktuálních postupů NAZEP. Zpracování placenty beru jako součást péče o ženu po porodu, proto se mu věnuji s láskou a pokorou.</p></div></div></section>
<section class="pas svetla"><div class="dva"><div><h2>Proč si ženy nechávají placentu zpracovat</h2></div><div><p>Placenta obsahuje železo a hormony vlastního těla. Ženy, které si ji nechávají zpracovat, od ní nejčastěji čekají víc energie, lepší náladu, podporu laktace a snazší zotavení po porodu.</p>
<p><strong>Co je dobré vědět:</strong> tyto účinky zatím nejsou spolehlivě vědecky prokázané. Výrobky z placenty nejsou léky a nenahrazují lékařskou péči. Poraďte se s lékařem nebo porodní asistentkou, hlavně pokud jste v těhotenství či při porodu měla infekci (včetně streptokoka GBS) nebo berete léky.</p>
<p>Víc se dočtete na <a href="http://www.zpracovaniplacenty.cz" rel="noopener">zpracovaniplacenty.cz</a>.</p>
<img src="@/obrazky/enkapsulace-a-zpracovani-placenty.webp" width="480" height="130" style="width:260px;margin-top:24px" alt="Enkapsulace a zpracování placenty" loading="lazy"></div></div></section>
<section class="pas"><div class="dva"><div><h2>Časté otázky</h2></div><div>{faq(FAQ_PLACENTA)}</div></div></section>""", ("Domluvte se před porodem", "Zavolejte nebo napište, probereme možnosti a pošlu vám ceník."))),

KURZ: dict(
    nazev="Předporodní kurz", titulek="Předporodní příprava na kojení Praha i online | Šárka Valešková",
    popis="Individuální předporodní kurz kojení v Praze, u vás doma, u mě nebo online. Přisátí, polohy, kontaktní rodičovství i vázání do šátku. Od 1 000 Kč.",
    ld=[sluzba_ld("Předporodní příprava na kojení", "Individuální předporodní kurz kojení, osobně i online.", KURZ, "1000")],
    telo=podstranka("Předporodní kurz", "Předporodní příprava na kojení", "Individuální kurz pro ženy, které chtějí kojit. Termín si domluvíme podle vás, sejdeme se u vás, u mě doma nebo online.",
f"""<section class="pas"><div class="dva"><div>{img("satky-na-noseni-deti", (480, 640), 1.25, "Složené šátky na nošení dětí", "(max-width:820px) 90vw, 440px")}</div>
<div class="clanek"><h2>Co spolu probereme</h2><ul><li>Jak porod ovlivňuje kojení</li><li>Samopřisátí a proč ho miminku po porodu dopřát</li><li>Kdy je nejlepší začít kojit</li><li>Polohy při kojení s praktickou ukázkou</li><li>Signály, které nám děti dávají, a noční kojení</li><li>Nošení a základy kontaktního rodičovství</li><li>Jak řešit případné komplikace</li><li>Mýty a pověry o kojení</li></ul>
<h2>Kolik kurz stojí</h2>{radky([("U vás doma", "2–3 hodiny včetně vázání do šátku, + doprava", "2 000 Kč"), ("U mě doma", "2–3 hodiny včetně vázání do šátku", "1 500 Kč"), ("Online", "Zkrácená verze, vhodná pro vícerodičky", "1 000 Kč")])}
<p>Když po kurzu využijete i návštěvu po porodu, máte slevu 5 %.</p></div></div></section>
<section class="pas svetla" id="satkovani"><div class="dva obr"><div>{img("sarka-valeskova-noseni-v-satku", (480, 960), 1.253, "Šárka Valešková s miminkem v šátku u přehrady", "(max-width:820px) 90vw, 440px")}</div>
<div><h2>Vázání do šátku</h2><p>Nošení ke kojení a kontaktnímu rodičovství patří. Úvazy vás naučím při návštěvě kvůli kojení, na předporodním kurzu, nebo samostatně.</p><p><strong>1 300 Kč</strong> za individuální lekci, asi hodina, + cestovné.</p></div></div></section>""", ("Domluvme si termín", "Kurzy jsou individuální, zavolejte nebo napište a najdeme čas, který vám sedne."))),

"cenik/": dict(
    nazev="Ceník", titulek="Ceník: laktační poradkyně, kurzy, šátkování Praha | Šárka Valešková",
    popis="Ceník platný od 1. 4. 2026: návštěva laktační poradkyně 1 600 Kč, balíček tří návštěv 4 200 Kč, online konzultace 200 Kč za 15 minut, předporodní kurz od 1 000 Kč.",
    ld=[], telo=podstranka("Ceník", "Ceník", "Platí od 1. dubna 2026. Zaplatit můžete v hotovosti nebo na fakturu.",
f"""<section class="pas"><div class="dva"><div><h2>Laktační poradenství</h2></div><div>{radky([
("Návštěva u vás doma nebo v porodnici", "Asi 1,5 hodiny, včetně následné online péče a podpory", "1 600 Kč"),
("Laktační balíček", "Tři poradenství: předporodní příprava, návštěva co nejdříve po porodu a návštěva v šestinedělí. Případně tři návštěvy bez přípravy. + cestovné", "4 200 Kč"),
("Telefonická a online konzultace", "Za každých 15 minut", "200 Kč"), ("Doprava k vám", "Za kilometr", "15 Kč")])}</div></div></section>
<section class="pas svetla"><div class="dva"><div><h2>Předporodní příprava na kojení</h2></div><div>{radky([
("U vás doma", "2–3 hodiny včetně vázání do šátku, + doprava", "2 000 Kč"), ("U mě doma", "2–3 hodiny včetně vázání do šátku", "1 500 Kč"), ("Online", "Zkrácená verze, vhodná pro vícerodičky", "1 000 Kč")])}<p>Při předporodní přípravě a následných návštěvách máte slevu 5 %.</p></div></div></section>
<section class="pas"><div class="dva"><div><h2>Šátkování a placenta</h2></div><div>{radky([("Vázání do šátku", "Individuální poradenství, asi hodina, + cestovné", "1 300 Kč"), ("Zpracování placenty", "Podle zvolených výrobků", f'<a href="mailto:{MAIL}?subject=Cen%C3%ADk%20zpracov%C3%A1n%C3%AD%20placenty">Poslat ceník</a>')])}
<div class="poznamka"><p><strong>Příspěvek od pojišťovny:</strong> mé služby lze nechat proplatit u zdravotních pojišťoven. Podmínky si prosím předem ověřte u té své.</p></div></div></div></section>""", VYZVA)),

"pribehy/": dict(
    nazev="Příběhy", titulek="Zkušenosti maminek s laktační poradkyní | Šárka Valešková",
    popis="Příběhy a zkušenosti maminek, kterým laktační poradkyně Šárka Valešková pomohla s kojením v Praze, okolí i na dálku.",
    ld=[], telo=podstranka("Příběhy", "Příběhy maminek", "O kojení, které nezačalo snadno. Děkuji všem, které se o svou zkušenost podělily.",
'<section class="pas pribehy">' + "".join(f'<figure class="dva"><div><h2>{n}</h2><figcaption style="margin-top:10px">{k}</figcaption></div><blockquote>' + "".join(f"<p>{o}</p>" for o in t) + "</blockquote></figure>" for n, k, t in PRIBEHY) + "</section>", ("Řešíte něco podobného?", VYZVA[1]))),

"o-mne/": dict(
    nazev="O mně", titulek="O mně: Šárka Valešková, laktační poradkyně Praha a NAZEP",
    popis="Šárka Valešková, certifikovaná laktační poradkyně od roku 2012 a předsedkyně NAZEP. Vzdělání, praxe a cesta k pomoci maminkám s kojením.",
    ld=[], telo=podstranka("O mně", "Šárka Valešková", "Laktační poradkyně, specialistka na zpracování placenty a lektorka vázání do šátku.",
f"""<section class="pas"><div class="dva"><div>{img("sarka-valeskova-noseni-v-satku", (480, 960), 1.253, "Šárka Valešková s miminkem v šátku u přehrady", "(max-width:820px) 90vw, 440px")}</div>
<div class="clanek"><h2>Proč to dělám</h2><p>Laktačnímu poradenství jsem se začala věnovat hlavně kvůli problémům s kojením svých dvou starších synů. Chci pomáhat ženám překonávat mýty a předsudky, které nás neustále provázejí a svazují.</p><p>Mateřství je nádherné období života. Kojení, nošení, spaní s dětmi, to vše k němu patří. Snažím se být na telefonu i v kritických chvílích, po celou dobu, kdy kojíte.</p>
<p>Od roku 2015 se věnuji také zpracování placenty. Jsem dlouholetou členkou společnosti NAZEP, od roku 2021 v jejím předsednictvu a od roku 2023 jí předsedám.</p></div></div></section>
<section class="pas svetla"><h2>Kde působím a kde jsem se učila</h2>{ORGANIZACE}</section>
<section class="pas"><div class="dva"><div><h2>Kurzy a certifikace</h2></div><ul class="kurzy" style="margin:0">{"".join(f"<li style='grid-template-columns:6em 1fr'><strong>{r}</strong><span>{t}</span></li>" for r, t in KURZY)}</ul></div></section>""", VYZVA)),

"kontakt/": dict(
    nazev="Kontakt", titulek="Kontakt: laktační poradkyně Praha 9 a okolí | Šárka Valešková",
    popis="Šárka Valešková, laktační poradkyně, Přezletice u Prahy. Tel. 776 791 882, info@sarkavaleskova.cz. Dojíždím po celé Praze a okolí.",
    ld=[], telo=podstranka("Kontakt", "Kontakt", "Nejrychlejší je zavolat. Když to nezvednu, napište SMS a ozvu se vám.",
f"""<section class="pas"><div class="dva"><div><h2>Zavolejte, nebo napište</h2><a class="telefon" href="tel:{TEL}">{TEL_H}</a><p><a href="sms:{TEL}">Napsat SMS</a><br><a href="mailto:{MAIL}">{MAIL}</a><br><a href="{FB}" rel="noopener">Facebook</a></p><p>Šárka Valešková<br>Přezletice, Praha-východ</p></div>
<div><h2>Kam dojíždím</h2><p>Po celé Praze a do Středočeského kraje směrem na:</p><ul><li>Neratovice</li><li>Zdiby</li><li>Přezletice a Jenštejn</li><li>Brandýs nad Labem</li><li>Úvaly</li></ul><p>Bydlíte jinde? Pomohu vám <a href="@/cenik/">telefonicky nebo online</a>.</p>
<div class="poznamka"><p><strong>Do zprávy napište,</strong> jak je miminko staré, co řešíte a kde bydlíte. Budu tak moct odpovědět rychleji.</p></div></div></div></section>""", None)),
}


def stranka(cesta, s):
    koren = "../" * cesta.count("/")
    menu = "".join(f'<li><a href="@/{c}"{" aria-current=page" if c == cesta else ""}>{n}</a></li>' for c, n in MENU)
    graf = [FIRMA, OSOBA, {"@type": "WebPage", "@id": WEB + cesta, "url": WEB + cesta, "name": s["titulek"], "inLanguage": "cs", "about": {"@id": WEB + "#firma"}}, *s["ld"]]
    if cesta:
        graf.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Úvod", "item": WEB},
            {"@type": "ListItem", "position": 2, "name": s["nazev"], "item": WEB + cesta}]})
    ld = json.dumps({"@context": "https://schema.org", "@graph": graf}, ensure_ascii=False).replace("</", "<\\/")
    robots = f'<link rel="canonical" href="{WEB}{cesta}">' if OSTRY else '<meta name="robots" content="noindex">'
    out = f"""<!DOCTYPE html>
<html lang="cs">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{s["titulek"]}</title>
<meta name="description" content="{s["popis"]}">
{robots}
<meta property="og:type" content="website">
<meta property="og:locale" content="cs_CZ">
<meta property="og:site_name" content="Šárka Valešková – Zrozeni v lásce">
<meta property="og:title" content="{s["titulek"]}">
<meta property="og:description" content="{s["popis"]}">
<meta property="og:url" content="{WEB}{cesta}">
<meta property="og:image" content="{WEB}obrazky/og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#e6c5e8">
<link rel="icon" href="@/obrazky/ikona.png" type="image/png">
<link rel="apple-touch-icon" href="@/obrazky/ikona.png">
<link rel="preload" href="@/pisma/alegreya-latin-500-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="@/styl.css">
<script type="application/ld+json">{ld}</script>
</head>
<body>
<a class="skok" href="#obsah">Přejít na obsah</a>
<header><a class="znacka" href="@/"><img src="@/obrazky/logo-znak.svg" width="560" height="600" alt=""><span>Šárka Valešková<small>Zrozeni v lásce</small></span></a>
<nav aria-label="Hlavní menu"><ul>{menu}</ul></nav></header>
<main id="obsah">
{s["telo"]}
</main>
<footer><p>Šárka Valešková, laktační poradkyně<br>Přezletice, Praha a okolí</p><p><a href="tel:{TEL}">{TEL_H}</a><br><a href="mailto:{MAIL}">{MAIL}</a></p><p><a href="{FB}" rel="noopener">Facebook</a><br><a href="@/cenik/">Ceník</a></p></footer>
</body>
</html>
"""
    # pevné mezery: předložky, čísla s jednotkami
    hlava, telo = out.split("<body>")
    telo = re.sub(r"(?<=[\s>(„])([kKsSvVzZoOuUaAiI]) (?=[^\s<])", "\\1\u00a0", telo)
    telo = telo.replace("+ doprava", "+\u00a0doprava").replace("+ cestovné", "+\u00a0cestovné")
    telo = re.sub(r"(\d) (?=(\d{3}\b|Kč|hodin|minut|měsíc|%|g\b))", "\\1\u00a0", telo)
    out = hlava + "<body>" + telo
    # odkaz na úvod musí fungovat i z úvodní stránky samé
    return out.replace('href="@/"', f'href="{koren or "./"}"').replace("@/", koren)


if OSTRY:
    for slozka in ("obrazky", "pisma"):
        shutil.copytree(NAHLED / slozka, CIL / slozka, dirs_exist_ok=True)
    CIL.mkdir(parents=True, exist_ok=True)
    (CIL / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {WEB}sitemap.xml\n", "utf-8")
    (CIL / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"<url><loc>{WEB}{c}</loc></url>\n" for c in STRANKY) + "</urlset>\n", "utf-8")
for cesta, s in STRANKY.items():
    (CIL / cesta).mkdir(parents=True, exist_ok=True)
    (CIL / cesta / "index.html").write_text(stranka(cesta, s), "utf-8")
shutil.copy(ZDROJ / "styl.css", CIL / "styl.css")
print(f"Hotovo: {len(STRANKY)} stránek → {CIL}")
