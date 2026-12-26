# Flight Booking

Авиабилет брондайтын шағын сайт. Python, Flask және SQLite арқылы жасалған.
Оқу практикасы, 6-практикалық жұмыс, 16-нұсқа.

## Мүмкіндіктері

- рейстер тізімі, қала немесе рейс коды бойынша іздеу
- ұшақ схемасынан орын таңдап брондау
- броньдар тізімі және броньды жою
- жаңа рейс қосу (орын саны `config.py` ішіндегі `MAX_SEATS` мәнінен аспайды)

## Іске қосу (Windows, Git Bash)

```bash
python -m venv .venv
source .venv/Scripts/activate
pip install -r requirements.txt
python app.py
```

Браузерде http://127.0.0.1:5000 мекенжайын ашыңыз.

## Файлдар

| Файл | Міндеті |
| --- | --- |
| `models.py` | `Flight` класы және `reserve()` әдісі |
| `config.py` | `MAX_SEATS` тұрақтысы |
| `database.py` | SQLite базасымен жұмыс |
| `app.py` | сайт беттері мен маршруттары |
| `templates/`, `static/` | HTML беттер және CSS |
| `tests.py` | `reserve()` тексерулері: `python tests.py` |
