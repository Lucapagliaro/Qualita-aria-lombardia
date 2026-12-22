import pandas as pd
import requests

URL_STAZIONI = "https://www.dati.lombardia.it/resource/ib47-atvt.json?$limit=5000"
URL_MISURE = "https://www.dati.lombardia.it/resource/g2hp-ar79.json"
DIMENSIONE_PAGINA = 50000

def scarica_dataset(url):
    risposta = requests.get(url, timeout = 60)
    risposta.raise_for_status()
    dati = risposta.json()
    df = pd.DataFrame(dati)
    return df

def scarica_misure(anno, testo_id):
    offset = 0
    righe = []
    while True:
        parametri = {
            "$where" : f"idsensore in ({testo_id}) and data>='{anno}-01-01T00:00:00' and data<'{anno+1}-01-01T00:00:00'",
            "$limit" : DIMENSIONE_PAGINA,
            "$offset" : offset,
            "$order" : "idsensore, data"
        }
        risposta = requests.get(URL_MISURE, params=parametri, timeout= 60) #timeout=60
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

if __name__=="__main__":
    df = scarica_dataset(URL_STAZIONI)
    df.to_csv("data/raw/stazioni.csv", index=False)
    df = pd.read_csv("data/raw/stazioni.csv")
    inquinanti = ["Biossido di Azoto", "PM10 (SM2005)", "Particelle sospese PM2.5"]
    maschera = df["nometiposensore"].isin(inquinanti)
    sensori = df[maschera]
    id_sensori = sensori["idsensore"].tolist()
    testo_id = ", ".join(f"'{n}'" for n in id_sensori)
    totale = 0
    for anno in range(2018,2026):
        print(anno)
        righe = scarica_misure(anno, testo_id)
        tabella = pd.DataFrame(righe)
        tabella.to_csv(f"data/raw/misure_{anno}.csv", index=False)
        print(len(righe))
        totale += len(righe)
    print(totale)

     
