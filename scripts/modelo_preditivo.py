# modelo_preditivo_rf.py

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, r2_score
import pickle

# ----------------------------
# 1. Carregar dados limpos
# ----------------------------
df = pd.read_csv("../dados/desafio_indicium_imdb - desafio_indicium_imdb.csv")

# Converter colunas numéricas
df['Gross'] = pd.to_numeric(df['Gross'].str.replace(',', ''), errors='coerce')
df['Runtime'] = pd.to_numeric(df['Runtime'].str.replace(' min',''), errors='coerce')
df['Released_Year'] = pd.to_numeric(df['Released_Year'], errors='coerce')
df['IMDB_Rating'] = pd.to_numeric(df['IMDB_Rating'], errors='coerce')
df['Meta_score'] = pd.to_numeric(df['Meta_score'], errors='coerce')
df['No_of_Votes'] = pd.to_numeric(df['No_of_Votes'], errors='coerce')

# ----------------------------
# 2. Calcular Equilibrio_Score dos diretores
# ----------------------------
diretores_stats = df.groupby('Director').agg(
    Total_Gross=('Gross', 'sum'),
    Avg_IMDb=('IMDB_Rating', 'mean'),
    Avg_Metascore=('Meta_score', 'mean')
).reset_index()

# Normalização Min-Max
for col in ['Total_Gross', 'Avg_IMDb', 'Avg_Metascore']:
    diretores_stats[col + '_norm'] = (diretores_stats[col] - diretores_stats[col].min()) / \
                                     (diretores_stats[col].max() - diretores_stats[col].min())

diretores_stats['Equilibrio_Score'] = diretores_stats[['Total_Gross_norm','Avg_IMDb_norm','Avg_Metascore_norm']].mean(axis=1)

# Merge com df original
df = df.merge(diretores_stats[['Director','Equilibrio_Score']], on='Director', how='left')

# ----------------------------
# 3. Seleção de features
# ----------------------------
features = ['Released_Year', 'Certificate', 'Runtime', 'Genre', 'Meta_score',
            'No_of_Votes', 'Gross', 'Equilibrio_Score']

df_model = df[features + ['IMDB_Rating']].dropna()

# ----------------------------
# 4. One-hot encoding para categóricas
# ----------------------------
df_model_encoded = pd.get_dummies(df_model, columns=['Certificate','Genre'], drop_first=True)

X = df_model_encoded.drop('IMDB_Rating', axis=1)
y = df_model_encoded['IMDB_Rating']

# ----------------------------
# 5. Divisão treino/teste
# ----------------------------
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# ----------------------------
# 6. Treinar Random Forest
# ----------------------------
rf_model = RandomForestRegressor(
    n_estimators=200,
    max_depth=10,
    random_state=42,
    n_jobs=-1
)
rf_model.fit(X_train, y_train)

# ----------------------------
# 7. Avaliar performance
# ----------------------------
y_pred = rf_model.predict(X_test)
mse = mean_squared_error(y_test, y_pred)
r2 = r2_score(y_test, y_pred)
print(f"Mean Squared Error: {mse:.3f}")
print(f"R² Score: {r2:.3f}")

# ----------------------------
# 8. Salvar modelo
# ----------------------------
with open("../dados/modelo_imdb.pkl", "wb") as f:
    pickle.dump(rf_model, f)
print("Modelo salvo como modelo_imdb.pkl")

# ----------------------------
# 9. Função para prever novo filme
# ----------------------------
def prever_imdb(novo_filme):
    df_novo = pd.DataFrame([novo_filme])

    # One-hot encoding
    df_novo_encoded = pd.get_dummies(df_novo)

    # Criar todas as colunas faltantes de uma vez
    missing_cols = [col for col in X.columns if col not in df_novo_encoded.columns]
    if missing_cols:
        df_novo_encoded = pd.concat([df_novo_encoded, pd.DataFrame(0, index=df_novo_encoded.index, columns=missing_cols)], axis=1)

    # Reordenar colunas como no treino
    df_novo_encoded = df_novo_encoded[X.columns]

    # Previsão
    pred = rf_model.predict(df_novo_encoded)[0]

    # Garantir que fique entre 1 e 10
    pred = max(1, min(10, pred))

    return round(pred, 1)

# ----------------------------
# 10. Teste rápido
# ----------------------------
novo_filme = {
    'Released_Year': 1994,
    'Certificate': 'A',
    'Runtime': 142,
    'Genre': 'Drama',
    'Meta_score': 80,
    'No_of_Votes': 2343110,
    'Gross': 28341469,
    'Equilibrio_Score': 0.75
}
print("Predição IMDB:", prever_imdb(novo_filme))
