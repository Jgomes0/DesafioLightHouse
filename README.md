# Desafio Cientista de Dados - João Vítor Jardim Gomes de Alencar

Este projeto utiliza um **modelo Random Forest** para prever a nota de filmes no IMDb com base em características como ano de lançamento, duração, gênero, equilibrioScore(métrica criada durante o projeto) diretor, bilheteria e avaliação de críticos.

----
## Estrutura do Projeto

- `modelo_preditivo_rf.py` – Código principal para treinar o modelo, avaliar performance e fazer previsões.  
- `../dados/desafio_indicium_imdb - desafio_indicium_imdb.csv` – Dataset limpo com informações dos filmes.  
- `../dados/modelo_imdb.pkl` – Modelo treinado salvo para uso posterior.
- [Análise Exploratória dos Dados (EDA)](pdf/EDA.pdf)
## Pré-requisitos

- Python 3.10+  
-Bibliotecas listadas no arquivo requirements.txt



### Para treinar o modelo novamente, execute o script modelo_preditivo_rf.py:
Isso irá:

- Carregar os dados principais e auxiliares.

- Realizar pré-processamento e transformação das variáveis.

- Treinar um modelo Random Forest.

- Avaliar sua performance (RMSE, R²).

- Salvar o modelo final em ../dados/modelo_imdb.pkl.

### Exemplo de uso

Após treinar o modelo, ele é salvo no arquivo `../dados/modelo_imdb.pkl`.  
Você pode carregá-lo e fazer previsões em novos filmes da seguinte forma:

```python
import pandas as pd
import pickle

# Carregar modelo salvo
with open("../dados/modelo_imdb.pkl", "rb") as f:
    modelo_rf = pickle.load(f)

# Exemplo de novo filme
novo_filme = pd.DataFrame({
    "Released_Year": [2025],
    "Certificate": ["PG-13"],
    "Runtime": [120],
    "Genre": ["Action|Adventure"],
    "EquilibrioScore": [0.85],
    "Director": ["Nome do Diretor"],
    "BoxOffice": [5000000],
    "Critic_Score": [80]
})
# Fazer previsão
nota_predita = modelo_rf.predict(novo_filme)
print(f"Nota prevista no IMDb: {nota_predita[0]:.2f}")
```

### Dados adicionais

O projeto também utiliza outras planilhas para enriquecer a análise:

- `diretores_awards.csv` – Informações sobre prêmios recebidos pelos diretores.  
- `Fatores_sucesso_filmes_Brasil.csv` – Dados sobre fatores que impactam o sucesso de filmes no Brasil.  
- `Market_Share_for_Each_Genre_1995_2025_clean.csv` – Participação de mercado de cada gênero ao longo dos anos.

Estas planilhas são usadas principalmente para cálculos auxiliares, como o **Equilibrio_Score** dos diretores e análise de gênero.

