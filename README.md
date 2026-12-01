# Förutsäga vinnaren av en CS:GO-runda

En klassificeringsmodell som förutsäger vilket lag (CT eller T) som vinner en runda i CS:GO, utifrån en snapshot av rundans läge.

## Data

Datasetet ([CS:GO Round Winner Classification](https://www.kaggle.com/datasets/christianlillelund/csgo-round-winner-classification))  
Hämta det med kagglehub:

```powershell
pixi run python -c "import kagglehub; print(kagglehub.dataset_download('christianlillelund/csgo-round-winner-classification'))"
```

Kopiera sedan `csgo_round_snapshots.csv` från mappen som skrivs ut till `data/`.
