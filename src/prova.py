import pandas as pd
import requests

df = pd.read_csv("data/raw/stazioni.csv")


inquinanti = ["Biossido di Azoto", "PM10 (SM2005)", "Particelle sospese PM2.5"]
maschera = df["nometiposensore"].isin(inquinanti)
sensori = df[maschera]
id_sensori = sensori["idsensore"].tolist()
#print(sensori[["idsensore","nometiposensore"]])

url = "https://www.dati.lombardia.it/resource/g2hp-ar79.json"
DIMENSIONE_PAGINA = 50000
testo_id = ", ".join(f"'{n}'" for n in id_sensori)
#parametri = {
#    "$select" : "count(*)",
#    "$where" : f"idsensore in ({testo_id}) and data>='2018-01-01T00:00:00' and data<'2026-01-01T00:00:00'"
#}

#risposta = requests.get(url, params = parametri)
def scarica_misure(anno):
    offset = 0
    righe = []
    while True:
        parametri = {
            "$where" : f"idsensore in ({testo_id}) and data>='{anno}-01-01T00:00:00' and data<'{anno+1}-01-01T00:00:00'",
            "$limit" : DIMENSIONE_PAGINA,
            "$offset" : offset,
            "$order" : "idsensore, data"
        }
        risposta = requests.get(url, params=parametri, timeout= 60) #timeout=60
        #significa che se per 60 secondi il server non risponde python restituisce errore
        risposta.raise_for_status()# se la risposta è un errore (400,500..) ferma il programma e indica l'errore
        pagina = risposta.json()
        if len(pagina) == 0:
            break
        else: 
            righe.extend(pagina)
            print(len(righe))
            offset += DIMENSIONE_PAGINA
    return righe

totale = 0
for anno in range(2018,2026):
    print(anno)
    righe = scarica_misure(anno)
    tabella = pd.DataFrame(righe)
    tabella.to_csv(f"data/raw/misure_{anno}.csv", index=False)
    print(len(righe))
    totale += len(righe)
print(totale)

