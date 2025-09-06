# Manipulação de dados
import pandas as pd
# planilhas
df = pd.read_csv("../dados/desafio_indicium_imdb - desafio_indicium_imdb.csv") #planilha principal do desafio
df_diretores = pd.read_csv("../dados/diretores_awards.csv") # planilha most awardaded directors
df_genre = pd.read_csv("../dados/Market_Share_for_Each_Genre_1995_2025.csv")  #Distribuição de Bilheteria por Gênero (1995-2025)


print(df_diretores.head())

# Visualização de dados
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
import seaborn as sns
from itertools import combinations
from collections import Counter
import re
# Para salvar o modelo
import pickle

# Testar versões
print("Seaborn:", sns.__version__)
print("Pandas:", pd.__version__)
print("Matplotlib:", matplotlib.__version__)
print("Pickle está disponível (não tem versão).")

# -------------------------
# Ajustes gerais das planilhas
# -------------------------
pd.set_option('display.max_columns', None)        # mostra todas as colunas
pd.set_option('display.width', 200)               # largura máxima do display
pd.set_option('display.max_colwidth', 50)        # largura máxima de cada coluna
pd.set_option('display.expand_frame_repr', True)  # evita quebra automática

# -------------------------
# Limpeza df principal
# -------------------------
df['Gross'] = pd.to_numeric(df['Gross'].str.replace(',', ''), errors='coerce')
df['Released_Year'] = pd.to_numeric(df['Released_Year'], errors='coerce')
df = df.drop(columns=[col for col in df.columns if 'Unnamed' in col])

df_genre = pd.read_csv(
    "../dados/Market_Share_for_Each_Genre_1995_2025.csv",
    skiprows=2  # pular linhas extras do topo
)

# Selecionar apenas as últimas 5 colunas relevantes
df_genre = df_genre.iloc[:, -5:]

# Renomear colunas
df_genre.columns = ['Rank', 'Genre', 'Total_Box_Office', 'Tickets', 'Share']

# Limpar colunas numéricas
df_genre['Total_Box_Office'] = df_genre['Total_Box_Office'].replace({r'\$':'', ',':''}, regex=True).astype(float)
df_genre['Tickets'] = df_genre['Tickets'].replace({',':''}, regex=True).astype(float)
df_genre['Share'] = df_genre['Share'].str.replace('%','').astype(float)

# Formatar números para exibição final
df_genre['Total_Box_Office'] = df_genre['Total_Box_Office'].apply(lambda x: f"${x:,.0f}")
df_genre['Tickets'] = df_genre['Tickets'].apply(lambda x: f"{x:,.0f}")
df_genre['Share'] = df_genre['Share'].apply(lambda x: f"{x:.2f}%")




df_genre.to_csv("../dados/Market_Share_for_Each_Genre_1995_2025_clean.csv", index=False)


#INICIO DO TRABALHO COM DIRETORES
# Média de IMDb por gênero
#Média de Meta_score por gênero
# gêneros mais comuns
generos_observados = ['Adventure', 'Action', 'Comedy','Animation','Drama','Mystery','Crime','Biography','Fantasy']

# Normalizar a coluna Genre
df_exp = df.copy()
df_exp['Genre'] = df_exp['Genre'].str.lower()  # tudo minúsculo
df_exp['Genre'] = df_exp['Genre'].str.replace(' / ', '/', regex=False).str.strip()

#  múltiplos gêneros
df_exp['Genre'] = df_exp['Genre'].str.split(',')
df_exp = df_exp.explode('Genre')
df_exp['Genre'] = df_exp['Genre'].str.strip()

# Filtrar apenas os gêneros observados (usando str.contains para pegar correspondências parciais)
mask = df_exp['Genre'].str.contains('|'.join([g.lower() for g in generos_observados]))
df_filtrado = df_exp[mask]

# Calcular médias
genre_ratings = df_filtrado.groupby('Genre')[['IMDB_Rating', 'Meta_score']].mean().round(2)
#print(genre_ratings)




# QUAIS FILMES TEM MAIS DE UM GENERO E QUAIS SÃO OS TOP 5 MULTI-GENEROS EM METASCORE,IMDB E GROSS
def gerar_combinacoes(genres):
    lista = [g.strip() for g in genres.split(',')]
    if len(lista) > 1:
        return list(combinations(lista, 2))
    else:
        return []
df['Num_Generos'] = df['Genre'].apply(lambda x: len(x.split(',')))
multi_genero_count = df[df['Num_Generos'] > 1].shape[0]
def contar_combinacoes(df_top):
    combinacoes_list = []
    for g in df_top['Genre']:
        combinacoes_list.extend(gerar_combinacoes(g))
    contagem = Counter(combinacoes_list)
    return contagem.most_common()

print(f"Quantidade de filmes multi-gênero: {multi_genero_count}")
multi_df = df[df['Num_Generos'] > 1]
top5_gross = multi_df.sort_values('Gross', ascending=False).head(5)

# Top 5 por bilheteria
top5_gross = multi_df.sort_values('Gross', ascending=False).head(5)
combinacoes_gross = contar_combinacoes(top5_gross)
print("Top combinações no Top 5 bilheteria:")
for comb, qtd in combinacoes_gross[:5]:
 print(f"{comb}: {qtd} filmes")

# Top 5 por IMDb
top5_imdb = multi_df.sort_values('IMDB_Rating', ascending=False).head(5)
combinacoes_imdb = contar_combinacoes(top5_imdb)
print("\nTop combinações no Top 5 IMDb:")
for comb, qtd in contar_combinacoes(top5_imdb)[:5]:
 print(f"{comb}: {qtd} filmes")

# Top 5 por Metascore
top5_meta = multi_df.sort_values('Meta_score', ascending=False).head(5)
combinacoes_meta = contar_combinacoes(top5_meta)
print("\nTop 5 combinações no Top 5 Metascore:")
for comb, qtd in contar_combinacoes(top5_meta)[:5]:
 print(f"{comb}: {qtd} filmes")




# Filtrar últimos 20 anos e pegar top 20 bilheterias
top_filmes = df[df['Released_Year'] >= 2005].sort_values(by='Gross', ascending=False).head(10)

# Selecionar apenas colunas importantes
success_last_20_years = top_filmes[['Series_Title', 'Released_Year', 'Genre', 'Director', 'Star1', 'Star2', 'IMDB_Rating', 'Meta_score', 'Gross', 'Runtime']]

#print(success_last_20_years)


# Filtrar filmes com altas notas no IMDb e Metascore
df_last_20_years = df[df['Released_Year'] >= 2005].copy()
high_rating = df_last_20_years[
    (df_last_20_years['IMDB_Rating'] >= 8.5) &
    (df_last_20_years['Meta_score'] >= 80)
].copy()  # <- evita o SettingWithCopyWarning

# Criar coluna de média combinada
high_rating['Average_Score'] = (high_rating['IMDB_Rating']*10 + high_rating['Meta_score']) / 2

# Top 10 filmes combinando IMDb e Metascore
top_combined = high_rating.sort_values(by='Average_Score', ascending=False).head(10)

# Selecionar colunas relevantes
top_combined = top_combined[['Series_Title', 'Released_Year', 'Genre', 'IMDB_Rating', 'Meta_score', 'Gross', 'Average_Score']]

# Exibir resultado
#print(top_combined)


# INICIO DO TRABALHO COM DIRETORES
# 10 diretores mais rentáveis em termos de bilheteria

# Agrupar por diretor e calcular métricas
diretores_stats = df.groupby('Director').agg(
    Total_Gross=('Gross', 'sum'),
    Avg_IMDb=('IMDB_Rating', 'mean'),
    Avg_Metascore=('Meta_score', 'mean'),
    Filmes=('Series_Title', 'count')
).sort_values(by='Total_Gross', ascending=False).reset_index()

# Formatar valores para exibição
diretores_stats['Avg_IMDb'] = diretores_stats['Avg_IMDb'].apply(lambda x: f"{x:.1f}")
diretores_stats['Avg_Metascore'] = diretores_stats['Avg_Metascore'].apply(lambda x: f"{x:.0f}")

# Preparar top 10 para tabela e gráfico
top10_gross = diretores_stats.head(10).copy()
top10_gross['Total_Gross_Formatado'] = top10_gross['Total_Gross'].apply(lambda x: f"${x:,.0f}")

# Passo 1: Agrupar dados por diretor e calcular Equilibrio_Score (mantendo como antes)
diretores_stats = df.groupby('Director').agg(
    Total_Gross=('Gross', 'sum'),
    Avg_IMDb=('IMDB_Rating', 'mean'),
    Avg_Metascore=('Meta_score', 'mean'),
    Filmes=('Series_Title', 'count')
).reset_index()

# Normalização Min-Max
diretores_stats['Total_Gross_norm'] = (diretores_stats['Total_Gross'] - diretores_stats['Total_Gross'].min()) / (diretores_stats['Total_Gross'].max() - diretores_stats['Total_Gross'].min())
diretores_stats['Avg_IMDb_norm'] = (diretores_stats['Avg_IMDb'] - diretores_stats['Avg_IMDb'].min()) / (diretores_stats['Avg_IMDb'].max() - diretores_stats['Avg_IMDb'].min())
diretores_stats['Avg_Metascore_norm'] = (diretores_stats['Avg_Metascore'] - diretores_stats['Avg_Metascore'].min()) / (diretores_stats['Avg_Metascore'].max() - diretores_stats['Avg_Metascore'].min())

# Score equilibrado
diretores_stats['Equilibrio_Score'] = diretores_stats[['Total_Gross_norm', 'Avg_IMDb_norm', 'Avg_Metascore_norm']].mean(axis=1)

# Top 10 diretores equilibrados
top_diretores_equilibrados = diretores_stats.sort_values('Equilibrio_Score', ascending=False).head(10)

# Função para pegar os 2 gêneros mais comuns
def top_genres(diretor):
    filmes_diretor = df[df['Director'] == diretor]
    generos = filmes_diretor['Genre'].str.split(', ').explode()
    top2 = generos.value_counts().head(2).index.tolist()
    return ', '.join(top2)

# Aplicar aos top 10 diretores
top_diretores_equilibrados['Top_Genres'] = top_diretores_equilibrados['Director'].apply(top_genres)

# Mostrar o nome do diretor e os gêneros
#print(top_diretores_equilibrados[['Director', 'Top_Genres']])


#tabela relação diretor x star1 (ator principal)

# Criar tabela de contagem de Diretor x Star1
diretor_star_counts = df.groupby(['Director', 'Star1']).size().reset_index(name='Quantidade de Filmes')

# mostrar os 10 principais combos por quantidade
top_combos = diretor_star_counts.sort_values(by='Quantidade de Filmes', ascending=False).head(10)

# Exibir
#print(top_combos)


# NOMES QUE MAIS SE REPETEM NA Coluna Overview contexto geral

diretores_stats = df.groupby('Director').agg(
    Total_Gross=('Gross', 'sum'),
    Avg_IMDb=('IMDB_Rating', 'mean'),
    Avg_Metascore=('Meta_score', 'mean'),
    Filmes=('Series_Title', 'count')
).reset_index()



# --- Passo 2: Normalização Min-Max ---
diretores_stats['Total_Gross_norm'] = (diretores_stats['Total_Gross'] - diretores_stats['Total_Gross'].min()) / (diretores_stats['Total_Gross'].max() - diretores_stats['Total_Gross'].min())
diretores_stats['Avg_IMDb_norm'] = (diretores_stats['Avg_IMDb'] - diretores_stats['Avg_IMDb'].min()) / (diretores_stats['Avg_IMDb'].max() - diretores_stats['Avg_IMDb'].min())
diretores_stats['Avg_Metascore_norm'] = (diretores_stats['Avg_Metascore'] - diretores_stats['Avg_Metascore'].min()) / (diretores_stats['Avg_Metascore'].max() - diretores_stats['Avg_Metascore'].min())

# --- Passo 3: Equilibrio_Score ---
diretores_stats['Equilibrio_Score'] = diretores_stats[['Total_Gross_norm', 'Avg_IMDb_norm', 'Avg_Metascore_norm']].mean(axis=1)

# --- Passo 4: Merge com df original ---
# Remover coluna caso já exista
if 'Equilibrio_Score' in df.columns:
    df = df.drop(columns=['Equilibrio_Score'])

# Merge seguro
df = df.merge(diretores_stats[['Director', 'Equilibrio_Score']], on='Director', how='left')

# --- Passo 5: Selecionar top 50 filmes de diretores mais equilibrados ---
top_n = 50
top_filmes = df.nlargest(top_n, 'Equilibrio_Score')

# --- Passo 6: Extrair palavras do Overview ---
texto = " ".join(top_filmes['Overview'].dropna().astype(str))
palavras = re.findall(r'\b\w+\b', texto.lower())
palavras_filtradas = [p for p in palavras if len(p) > 4 and p not in ["with"]]

# --- Passo 7: Contar frequência e top 10 ---
contador = Counter(palavras_filtradas)
top10 = contador.most_common(10)
df_top10 = pd.DataFrame(top10, columns=['Palavra', 'Frequência'])

# --- Passo 8: Mostrar tabela ---
print(df_top10)



# NOMES QUE MAIS SE REPETEM NA Coluna Overview LEVANDO EM CONTA O TOP 10 FILME EM BILHETERIA

# Normalizar nomes das colunas (minúsculo e sem espaços extras)
df.columns = df.columns.str.strip()

# Converter coluna Gross para numérico
df['Gross'] = pd.to_numeric(df['Gross'], errors='coerce')

# Selecionar top 10 filmes de maior bilheteria
top_filmes = df.nlargest(10, 'Gross')

# Juntar overview só dos top filmes
texto = " ".join(top_filmes['Overview'].dropna().astype(str))

# Extrair palavras em minúsculo
palavras = re.findall(r'\b\w+\b', texto.lower())

# Filtrar: apenas palavras com mais de 3 letras e remover "with"
palavras_filtradas = [p for p in palavras if len(p) > 3 and p not in ["with"]]

# Contar frequências
contador = Counter(palavras_filtradas)

# Top 10 palavras mais comuns
top10 = contador.most_common(10)

#print(top10)

# Agora levando em conta os votos
df.columns = df.columns.str.strip()

# Converter Votes para numérico
df['No_of_Votes'] = pd.to_numeric(df['No_of_Votes'], errors='coerce')

# Selecionar top N filmes pelo número de votos
top_n = 10
top_filmes = df.nlargest(top_n, 'No_of_Votes')

# Juntar Overview dos top filmes
texto = " ".join(top_filmes['Overview'].dropna().astype(str))

# Extrair palavras em minúsculo
palavras = re.findall(r'\b\w+\b', texto.lower())

# Filtrar: palavras maiores que 5 letras e remover "with"
palavras_filtradas = [p for p in palavras if len(p) > 4 and p not in ["with"]]

# Contar frequência
contador = Counter(palavras_filtradas)

# Top 10 palavras mais comuns
top10 = contador.most_common(10)

#print(f"Top 10 palavras mais comuns nos {top_n} filmes com mais votos:")
#print(top10)

# Normalizar colunas (remover espaços extras)
df.columns = df.columns.str.strip()

# Converter IMDB para numérico
df['IMDB_Rating'] = pd.to_numeric(df['IMDB_Rating'], errors='coerce')

# Selecionar top N filmes pela nota IMDb
top_n = 10
top_filmes = df.nlargest(top_n, 'IMDB_Rating')

# Juntar Overview dos top filmes
texto = " ".join(top_filmes['Overview'].dropna().astype(str))

# Extrair palavras em minúsculo
palavras = re.findall(r'\b\w+\b', texto.lower())

# Filtrar: palavras maiores que 5 letras e remover "with"
palavras_filtradas = [p for p in palavras if len(p) > 5 and p not in ["with"]]

# Contar frequência
contador = Counter(palavras_filtradas)

# Top 10 palavras mais comuns
top10 = contador.most_common(10)

#print(f"Top 10 palavras mais comuns nos {top_n} filmes com maior nota IMDb:")
#print(top10)
