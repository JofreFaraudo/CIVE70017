import pandas as pd

pd.options.display.float_format = '{:.5f}'.format

# Files
LOAD = "./data_parsed/metadata.pq"
SAVE = "./data_parsed/LTOemissions.pq"
CSV = "./data_parsed/LTOscenarios.csv"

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
        "B788": None
        }

reductions = {
        "A319": [0.659091, 0.659091, 0.704545, 0.704545],
        "A320": [0.854167, 0.854167, 1.0, 1.0],
        "A321": [0.123853, 0.123853, 0.165138, 0.284404],
        "B738": [1.0, 1.0, 1.0, 1.0],
        "B772": [0.0, 0.0, 1.0, 1.0],
        "B77W": [0.0, 0.0, 0.702703, 1.0]
        }

growthf = {
        "A21N   (Airbus A-321 NEO) with LEAP-1A32 engines ***": [1.188406, 1.188406, 1.118182, 1.118182],
        "B38M   (Boeing 737 Max 8)": [1.157303, 1.157303, 1.157303, 1.157303],
        "B3XM   (Boeing 737 Max 10)": [1.127451, 1.862745, 1.666667, 0.826087],
        "B789   (Boeing 787-9 Dreamliner) with GEnx-1B64 engines": [1.575758, 2.424242, 1.255932, 1.042857],
        #"A339   (Airbus A-330-900) with Trent 7000-72D engines": [1.382979, 1.382979, 0.970149, 0.970149]
        "B78X   (Boeing 787-10 Dreamliner) with GEnx-1B74/P1 engines ***": [1.382979, 1.382979, 0.970149, 0.970149]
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
            print(kms[i])
            for j in kms[i]:
                j += o
            print(kms[i])
    else:
        kms[i] = [(1-j)*o for j in reductions[i]]
        print(f"{i}: {kms[i]}")
        if replacements[i] not in kms:
            kms[replacements[i]] = [j*o for j in reductions[i]]
        else:
            j = 0
            while j < SCENARIOS:
                kms[replacements[i]][j] += reductions[i][j]*o
                j += 1

print(kms)
res = pd.DataFrame([[k, res.get(k, 0), *v] for k, v in kms.items()], columns=["Model", "Current case", *[f"Scenario {chr(k+65)}" for k in range(SCENARIOS)]]).set_index("Model")
print(res)

"""

nmdata = []

def computeLTO(aircraft, airport, operation, factor, scenario):
    if _res[0] == None: # if one is none, all will be none
        sheet.range(AIRPORT).value = "Another airport in another state" # We will assume the problem is a non-european airport, which will happen on most cases.
        sleep(0)
        _res = sheet.range(LANDING if operation else TAKEOFF).value
        #print("Airpot {} not in Europe".format(airport))
        sleep(0)

    # Apply growth factor
    if aircraft in growthf:
        factor *= growthf[aircraft][scenario]

    if _res[0] < 0.1:
        print(f"zero row: {aicraft[:4]} {airport} {operation} {factor}")
    if factor < 0.1:
        print(f"factor is zro {factor}")

    return _res if factor == 1.0 else [i*factor for i in _res]

scenario = 0
while scenario < SCENARIOS:
    print(f"scenario {scenario}")
    for case in df.itertuples():
        if case.aircraft_type_icao in replacements:
            if reductions[case.aircraft_type_icao][scenario] != 0.0:
                emdata.append([case.Index, scenario] + computeLTO(case.aircraft_type_icao, case.Airport, case.is_landing, reductions[case.aircraft_type_icao][scenario], scenario))
            if reductions[case.aircraft_type_icao][scenario] != 1.0:
                emdata.append([case.Index, scenario] + computeLTO(replacements[case.aircraft_type_icao], case.Airport, case.is_landing, 1.0 - reductions[case.aircraft_type_icao][scenario], scenario))
        else:
            emdata.append([case.Index, scenario] + computeLTO(case.aircraft_type_icao, case.Airport, case.is_landing, 1.0, scenario))
        #if emdata[-1][2] < 0.1:
            #print(f"row with zeroes: {case.aircraft_type_icao[:4]} {case.Airport} {case.is_landing}")
            #print(emdata[-1])
    scenario += 1

# Saving new data into dataframe
results = pd.DataFrame(emdata, columns=["Index", "Scenario"] + sheet.range(HEADERS).value)

# Joining
res = results.join(df, on="Index", how="outer", validate="m:1").sort_values(["Index", "Scenario"], axis=0).reset_index(drop=True)
res.to_parquet(SAVE)
res.to_csv(CSV)"""
