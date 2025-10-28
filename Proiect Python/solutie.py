import pandas as pd
import numpy as np

# PASUL 1. CITIRE SI OVERVIEW DATE

# Citim fisierul intr-un dataFrame, folosind biblioteca pandas
df_products = pd.read_parquet("input/veridion_product_deduplication.parquet")

# Cream un fisier CSV pe baza fisierului initial, pentru vizualizare mai usoara a datelor
df_products.to_csv('input/veridion_product_deduplication.csv', index=False)

# Initial vom realiza un data overview, pentru o intelegere generala a datelor
print("\nInformatii generale:\n")
df_products.info()
''' Avem 31 coloane si 21945 inregistrari'''

print("Coloanele din setul de date:\n", df_products.columns.tolist())

print("\nTipuri de date:\n")
print(df_products.dtypes)  # aproape toate coloanele sunt de tip object, in afara de manufacturing_year, care e intreg

print("\nExemplu de date:\n")
print(df_products.head(5))

# Pentru o perspectiva de ansamblu asupra datelor, ne intereseaza si cate valori lipsa exista in setul de date
print("\nProcentajul de valori lipsa:\n", df_products.isna().mean().sort_values(ascending=False))

''' Coloanele pentru care avem valori lipsa sunt:
energy_efficiency                       0.991935 => 99% din produse au valoarea NULL pe coloana energy_efficiency  
eco_friendly                            0.955846 => 95% din produse au valoarea NULL pe coloana eco_friendly
brand                                   0.678210 =>  etc.
product_summary                         0.053996
description                             0.053358
product_name                            0.001640

 Observam deci ca majoritatea coloanelor sunt completate cu valori, exceptie facand coloanele
  mentionate mai sus (6 coloane din 31).
'''

# PASUL 2. COLOANA FOLOSITA PENTRU DEDUPLICARE
''' Pentru a decide ce coloana vom folosi pentru deduplicare, va trebui sa alegem o coloana
sau o combinatie de coloane pentru care toate produsele au valoare nenula.  '''

print("\nColoane ce pot fi folosite ca identificatori unici:\n"
      ,df_products[["product_name", "brand", "product_identifier","page_url"]].isna().mean())

''' Output:
product_name          0.00164 => 0.1% din produse au NULL pe coloana product_name
brand                 0.67821 => 67.82% din produse au NULL pe coloana brand
product_identifier    0.00000 => toate produsele au valoare nenula pe coloana product_identifier
page_url              0.00000 => asemenea
 => VOM FOLOSI COLOANELE product_identifier SI page_url PENTRU DEDUPLICARE
'''

# PASUL 3. DEDUPLICAREA PRODUSELOR

# Lista de coloane dupa care facem deduplicarea
# Combinatia de coloane va contine cate o valoare unica pentru fiecare produs
group_cols = ["product_identifier", "page_url"]
'''
Coloana product_identifier nu este de ajuns pentru un identificator unic, deoarece fiecare brand are un alt sistem de
identificare al produselor, iar acestea pot coincide intre 2 produse de la brand-uri diferite.
 De aceea, am ales si page_url, pentru ca acesta va contine si brand-ul specific al produsului. (nu am ales coloana "brand" deoarece
 mai mult de 67% din produse au valoare nula pentru aceasta coloana)
'''

# Convertim orice list/ndarray de pe coloanele product_identifier
# si page_url la string (pt a putea face gruparea dupa aceste atribute)
df_products['product_identifier'] = (df_products['product_identifier']
                                     .apply(lambda x: str(x) if isinstance(x, (list, np.ndarray)) else x))
df_products['page_url'] = (df_products['page_url']
                           .apply(lambda x: str(x) if isinstance(x, (list, np.ndarray)) else x))

# Agregare pentru consolidarea datelor
df_dedup = df_products.groupby(group_cols, dropna=False, as_index=False).first()
'''
Codul de mai sus este cel care realizeaza efectiv deduplicarea.
 Functia .first() pastreaza prima valoare nenula din grup pentru fiecare coloana.
'''

# Pentru fiecare produs, adaugam si numarul de duplicate gasit in setul de date initial
counts = (df_products.groupby(group_cols)
          .size().reset_index(name="product_quantity"))
# Variabila counts este un dataFrame cu 2 coloane:
# product_identifier, product_quantity

# Adaugam coloana care arata numarul de produse identice din datasetul initial, la dataset-ul deduplicat
df_dedup = df_dedup.merge(counts, on=group_cols,how="left")
'''
   Mai sus am facut o concatenare intre 2 dataFrame-uri: df_dedup si counts, unde coloana/ele unice ale counts vor 
 aparea la final. Altfel spus, in df_dedup adaugam o noua coloana la sfarsit, care contine, pentru 
 fiecare produs unic, numarul de bucati/duplicate.
'''

# PASUL 4. SALVAREA OUTPUT-ULUI FINAL
df_dedup.to_parquet("output/veridion_deduplicated_products.parquet", index=False)

# Salvam si ca fisier CSV, pentru o vizualizare mai usoara
df_dedup.to_csv("output/veridion_deduplicated_products.csv")

# Vedem cate linii are output-ul in comparatie cu input-ul
print("\nInitial: ", len(df_products))  # 21946
print("Dupa deduplicare: ", len(df_dedup))  # 21408

