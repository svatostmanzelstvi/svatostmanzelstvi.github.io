# Svátost manželství · web přípravy snoubenců

Jednoduchý statický web (HTML + CSS) pro GitHub Pages.

- `index.html` – veškerý obsah. Místa k úpravě jsou označena `✏️ UPRAVIT` / `✏️ DOPLNIT`.
- `styl.css` – barvy a vzhled.

Úpravy dělá Claude na požádání přes chat.

## Zkušební web Šárky Valeškové

- `sarka/` – hotové stránky (zkušební verze, skrytá před vyhledávači). Needitovat ručně.
- `sarka-zdroj/` – texty (`build.py`) a vzhled (`styl.css`). Po úpravě spustit `python3 sarka-zdroj/build.py`.
- Ostrá verze pro sarkavaleskova.cz: `python3 sarka-zdroj/build.py --ostry SLOZKA`.
