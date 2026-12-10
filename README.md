# Förutsäga vinnaren av en CS:GO-runda

En klassificeringsmodell som förutsäger vilket lag (CT eller T) som vinner en runda i CS:GO,
utifrån en snapshot av rundans läge. Modellen (RandomForest i en Pipeline) når cirka 70 %
accuracy på rundor den aldrig sett, jämfört med 50 % för en baseline.


## Installation

Projektet använder [pixi](https://pixi.sh). Installera alla paket med:

```powershell
pixi install
```

## Data

Datasetet ([CS:GO Round Winner Classification](https://www.kaggle.com/datasets/christianlillelund/csgo-round-winner-classification))
hämtas med kagglehub (inget Kaggle-konto behövs):

```powershell
pixi run python -c "import kagglehub; print(kagglehub.dataset_download('christianlillelund/csgo-round-winner-classification'))"
```

Kopiera sedan `csgo_round_snapshots.csv` från mappen som skrivs ut till `data/`.

## Starta API:t

Från projektets rotmapp:

```powershell
pixi run python api/app.py
```

API:t körs på `http://127.0.0.1:5000`.

## Endpoints

| Metod | Endpoint      | Beskrivning                                         |
|-------|---------------|-----------------------------------------------------|
| GET   | `/health`     | Kontrollerar att API:t är igång                     |
| GET   | `/model-info` | Visar features och tillåtna kartor |
| POST  | `/predict`    | Förutsäger vinnare och sannolikhet  |

Felaktig input (saknat fält, fel typ, okänd karta eller omöjliga värden) ger **status 400**
med ett felmeddelande, t.ex. `{"error": "t_players_alive must be between 0 and 5"}`.

## Exempelanrop

Skicka ett anrop med valfritt verktyg:

- **Metod:** `POST`
- **URL:** `http://127.0.0.1:5000/predict`
- **Body:** JSON

```json
{
  "time_left": 40,
  "ct_score": 8,
  "t_score": 6,
  "map": "de_dust2",
  "bomb_planted": false,
  "ct_health": 300,
  "t_health": 100,
  "ct_armor": 300,
  "t_armor": 100,
  "ct_helmets": 3,
  "t_helmets": 1,
  "ct_money": 4000,
  "t_money": 2000,
  "ct_defuse_kits": 2,
  "ct_players_alive": 3,
  "t_players_alive": 1
}
```

Svar (status 200):

```json
{"winner": "CT", "probability": {"CT": 0.988, "T": 0.012}}
```

`probability` visar hur säker modellen är, alltså andelen av modellens träd som röstade på varje lag.

### Bruno

Mappen `bruno/` innehåller färdiga anrop, både lyckade och felfall
(saknat fält, fel typ, okänd karta, för många spelare, negativa pengar).