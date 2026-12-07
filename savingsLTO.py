import pandas as pd

# Files
LOAD = "./data_parsed/LTOfix.pq"
SAVE = "/data_parsed/LTOsavings.pq"
WORKBOOK = r".\lto3.xlsm"
SHEET = "LTO emissions calculator"

# Replacements settings
replacements = {
        "A319   (Airbus A-319) with CFM56-5B5/P engines ***": "A21N   (Airbus A-321 NEO) with LEAP-1A32 engines ***",
        "A320   (Airbus A-320) with CFM56-5B4/P engines": "A21N   (Airbus A-321 NEO) with LEAP-1A32 engines ***",
        "A321   (Airbus A-321) with V2533-A5 engines ***": "B3XM   (Boeing 737 Max 10)",
        "B738   (Boeing 737-800) with CFM56-7B26 engines ***": "B3XM   (Boeing 737 Max 10)",
        "B772   (Boeing 777-200) with GE90-94B engines ***": "A339   (Airbus A-330-900) with Trent 7000-72D engines",
        "B77W   (Boeing 777-300ER) with GE90-115B engines ***": "A339   (Airbus A-330-900) with Trent 7000-72D engines"
        #"B772   (Boeing 777-200) with GE90-94B engines ***": "B78X   (Boeing 787-10 Dreamliner) with GEnx-1B74/P1 engines ***",
        #"B77W   (Boeing 777-300ER) with GE90-115B engines ***": "B78X   (Boeing 787-10 Dreamliner) with GEnx-1B74/P1 engines ***"
        }

reductions = {
        "A319   (Airbus A-319) with CFM56-5B5/P engines ***": [0.659091, 0.659091, 0.704545, 0.704545],
        "A320   (Airbus A-320) with CFM56-5B4/P engines": [0.854167, 0.854167, 1.0, 1.0],
        "A321   (Airbus A-321) with V2533-A5 engines ***": [0.123853, 0.123853, 0.165138, 0.284404],
        "B738   (Boeing 737-800) with CFM56-7B26 engines ***": [1.0, 1.0, 1.0, 1.0],
        "B772   (Boeing 777-200) with GE90-94B engines ***": [0.0, 0.0, 1.0, 1.0],
        "B77W   (Boeing 777-300ER) with GE90-115B engines ***": [0.0, 0.0, 0.702703, 1.0]
        }

growthf = {
        "A21N   (Airbus A-321 NEO) with LEAP-1A32 engines ***": [1.188406, 1.188406, 1.118182, 1.118182],
        "B38M   (Boeing 737 Max 8)": [1.157303, 1.157303, 1.157303, 1.157303],
        "B3XM   (Boeing 737 Max 10)": [1.127451, 1.862745, 1.666667, 0.826087],
        "B789   (Boeing 787-9 Dreamliner) with GEnx-1B64 engines": [1.575758, 2.424242, 1.255932, 1.042857],
        "A339   (Airbus A-330-900) with Trent 7000-72D engines": [1.382979, 1.382979, 0.970149, 0.970149]
        #"B78X   (Boeing 787-10 Dreamliner) with GEnx-1B74/P1 engines ***": [1.382979, 1.382979, 0.970149, 0.970149]
        }

SCENARIOS = 4

# Sheets parameters
MODEL = "F14"
AIRPORT = "F24"
TAKEOFF = "V40:V48"
LANDING = "AK40:AK48"
HEADERS = "C40:C48"

# Excel setup
app = wg.App(visible=False, add_book=False)
app.screen_updating = False

df = pd.read_parquet(LOAD)
df.reset_index(inplace=True, drop=True)

wb = app.books.open(WORKBOOK)
sheet = wb.sheets[SHEET]

emdata = []

def computeLTO(aircraft, airport, operation, factor):
    sheet.range(MODEL).value = aircraft if aircraft[:4] != "B3XM" else "B38M   (Boeing 737 Max 8)" # Cutrada maxima al fallo
    sheet.range(AIRPORT).value = airport
    sleep(0)
    _res = sheet.range(LANDING if operation else TAKEOFF).value
    sleep(0)

    # Apply growth factor
    if aircraft in growthf:
        factor *= growthf[aircraft]

    return _res if factor == 1.0 else [i*factor for i in _res]

scenario = 0
while scenario < SCENARIOS:
    for case in df.itertuples():
        if case.aircraft_type_icao in replacements:
            if reductions[case.aircraft_type_icao][scenario] != 1.0:
                emdata.append([scenario] + computeLTO(case.aircraft_type_icao, case.Airport, case.is_landing, reductions[case.aircraft_type_icao][scenario]))
            if reductions[case.aircraft_type_icao][scenario] != 0.0:
                emdata.append([scenario] + computeLTO(replacements[case.aircraft_type_icao], case.Airport, case.is_landing, 1.0 - reductions[case.aircraft_type_icao][scenario]))
        else:
            emdata.append([scenario] + computeLTO(case.aircraft_type_icao, case.Airport, case.is_landing, 1.0))

    scenario += 1

# Closing excel file
wb.close()
app.quit()

# Saving new data into dataframe
#print(sheet.range(HEADERS).value)
results = pd.concat([df, pd.DataFrame(emdata, columns=["Scenario"] + sheet.range(HEADERS).value)], axis=1)
print(results)
#print(emdata)
results.to_parquet(SAVE)
