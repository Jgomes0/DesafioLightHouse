# Ler CSV
import pandas as pd

df = pd.read_csv("desafio_indicium_imdb - desafio_indicium_imdb.csv")
# Ajudes gerais da planilha
pd.set_option('display.max_columns', None)      # mostra todas as colunas
pd.set_option('display.width', 200)             # largura máxima do display
pd.set_option('display.max_colwidth', 50)      # largura máxima de cada coluna
pd.set_option('display.expand_frame_repr', True)  # evita quebra automática
df['Gross'] = pd.to_numeric(df['Gross'].str.replace(',', ''), errors='coerce')
df['Released_Year'] = pd.to_numeric(df['Released_Year'], errors='coerce')
df = df.drop(columns=[col for col in df.columns if 'Unnamed' in col])




# Filtrar últimos 20 anos e pegar top 20 bilheterias
top_filmes = df[df['Released_Year'] >= 2005].sort_values(by='Gross', ascending=False).head(10)

# Selecionar apenas colunas importantes
success_last_20_years = top_filmes[['Series_Title', 'Released_Year', 'Genre', 'Director', 'Star1', 'Star2', 'IMDB_Rating', 'Meta_score', 'Gross', 'Runtime']]
#print(success_last_20_years)

print(df[['Series_Title', 'IMDB_Rating', 'Meta_score', 'Genre']].head(10))
