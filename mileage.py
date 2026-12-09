import pandas as pd

pd.options.display.float_format = '{:.5f}'.format

# Files
LOAD = "./data_parsed/metadata.pq"
SAVE = "./data_parsed/mileage.pq"
CSV = "./data_parsed/mileage.csv"

# Replacements settings
replacements = {
        "A319": "A21N",
        "A320": "A21N",
        "A321": "B3XM",
        "B738": "B3XM",
        "B772": "B78X",
        "B77W": "B78X",
        "B38M": None,
        "A21N": None,
        "B789": None,
        "B788": "B789"
        }

reductions = {
        "A319": [0.659091, 0.659091, 0.704545, 0.704545],
        "A320": [0.854167, 0.854167, 1.0, 1.0],
        "A321": [0.123853, 0.123853, 0.165138, 0.284404],
        "B738": [0.247525, 0.247525, 0.247525, 0.554455],
        "B772": [1.0, 1.0, 1.0, 1.0],
        "B77W": [0.0, 0.0, 1.0, 1.0],
        "B788": [0.0, 0.0, 0.702703, 1.0]
        }

growthf = {
        "A21N": [1.188406, 1.188406, 1.118182, 1.118182],
        "B38M": [1.157303, 1.157303, 1.157303, 1.157303],
        "B3XM": [1.127451, 1.862745, 1.666667, 0.826087],
        "B789": [1.575758, 2.424242, 1.255932, 1.042857],
        "B78X": [1.382979, 1.382979, 0.970149, 0.970149]
        }


SCENARIOS = 4

df = pd.read_parquet(LOAD, filters=[[("aircraft_type_icao", "==", model)] for model in replacements])
res = df.groupby("aircraft_type_icao")["total_distance_km"].sum()

kms = {}
for i, o in res.items():
    if i not in reductions:
        if i not in kms:
            kms[i] = [o]*SCENARIOS
        else:
            j = 0
            while j < SCENARIOS:
                kms[i][j] += o
                j += 1
    else:
        kms[i] = [(1-j)*o for j in reductions[i]]
        if replacements[i] not in kms:
            kms[replacements[i]] = [j*o for j in reductions[i]]
        else:
            j = 0
            while j < SCENARIOS:
                kms[replacements[i]][j] += reductions[i][j]*o
                j += 1
    print(f"\n================\nCurrent: {i}\n")
    print(kms)

for gf in growthf:
    if gf in kms:
        kms[gf] = [kms[gf][j] * growthf[gf][j] for j in range(SCENARIOS)]

res = pd.DataFrame([[k, res.get(k, 0), *v] for k, v in kms.items()], columns=["Model", "Current case", *[f"Scenario {chr(k+65)}" for k in range(SCENARIOS)]]).set_index("Model")
print(res)

res.to_parquet(SAVE)
res.to_csv(CSV)
