# ETL Pipeline com IA Generativa - Python

Pipeline ETL (Extract, Transform, Load) que utiliza IA Generativa (OpenAI GPT-4) para enriquecer dados de usuarios com mensagens personalizadas de marketing.

## Arquitetura

```
CSV/API (Extract) -> GPT-4 (Transform) -> JSON/API (Load)
```

## Tecnologias

- **Python 3.10+**
- **Pandas** - Manipulacao e extracao de dados
- **OpenAI API (GPT-4)** - Geracao de mensagens personalizadas
- **Requests** - Comunicacao com APIs REST
- **python-dotenv** - Gerenciamento de variaveis de ambiente

## Estrutura do Projeto

```
etl-pipeline-generative-ai-python/
|-- data/
|   |-- users.csv
|-- output/
|   |-- enriched_users.json
|-- etl_pipeline.py
|-- requirements.txt
|-- README.md
|-- LICENSE
```

## Como Executar

1. Clone o repositorio:
```bash
git clone https://github.com/galafis/etl-pipeline-generative-ai-python.git
cd etl-pipeline-generative-ai-python
```

2. Instale as dependencias:
```bash
pip install -r requirements.txt
```

3. Configure a variavel de ambiente:
```bash
cp .env.example .env
# Adicione sua OPENAI_API_KEY no arquivo .env
```

4. Execute o pipeline:
```bash
python etl_pipeline.py
```

## Funcionalidades

- **Extract**: Extracao de dados via CSV ou API REST
- **Transform**: Enriquecimento com IA Generativa (GPT-4) para mensagens personalizadas
- **Load**: Carregamento em arquivo JSON ou via API REST
- **Design Patterns**: Strategy Pattern para extensibilidade
- **Logging**: Sistema completo de logs para monitoramento

## Autor

**Gabriel Demetrios Lafis**
- [LinkedIn](https://www.linkedin.com/in/gabriel-demetrios-lafis/)
- [GitHub](https://github.com/galafis)

## Licenca

MIT License
