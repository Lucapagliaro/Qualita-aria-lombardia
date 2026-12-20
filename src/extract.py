import pandas as pd
import requests

def scarica_dataset(url):
    risposta = requests.get(url)
    dati = risposta.json()
    df = pd.DataFrame(dati)
    return df

if __name__=="__main__":
    url = "https://www.dati.lombardia.it/resource/ib47-atvt.json"
    df = scarica_dataset(url)
    print(df.shape)
    print(df.columns)
    print(df.head())
    df.to_csv("data/raw/stazioni.csv", index=False)


     
