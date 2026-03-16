"""
ETL Pipeline com IA Generativa - Python
Autor: Gabriel Demetrios Lafis
Descrição: Pipeline ETL que utiliza a API da OpenAI (GPT-4) para
transformar dados extraídos de uma API REST, gerando mensagens
personalizadas de marketing para cada usuário.
"""

import json
import os
import logging
from typing import List, Dict, Optional
from abc import ABC, abstractmethod

import pandas as pd
import requests
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

# ============================================================
# EXTRACT
# ============================================================

class DataExtractor(ABC):
    @abstractmethod
    def extract(self) -> List[Dict]:
        pass

class CSVExtractor(DataExtractor):
    def __init__(self, filepath: str):
        self.filepath = filepath

    def extract(self) -> List[Dict]:
        logger.info(f"Extraindo dados do CSV: {self.filepath}")
        df = pd.read_csv(self.filepath)
        logger.info(f"{len(df)} registros extraídos com sucesso.")
        return df.to_dict(orient="records")

class APIExtractor(DataExtractor):
    def __init__(self, base_url: str, user_ids: List[int]):
        self.base_url = base_url
        self.user_ids = user_ids

    def extract(self) -> List[Dict]:
        users = []
        for uid in self.user_ids:
            try:
                resp = requests.get(f"{self.base_url}/users/{uid}", timeout=10)
                if resp.status_code == 200:
                    users.append(resp.json())
                    logger.info(f"Usuário {uid} extraído com sucesso.")
                else:
                    logger.warning(f"Falha ao extrair usuário {uid}: HTTP {resp.status_code}")
            except requests.RequestException as e:
                logger.error(f"Erro de conexão para usuário {uid}: {e}")
        return users

# ============================================================
# TRANSFORM
# ============================================================

class DataTransformer(ABC):
    @abstractmethod
    def transform(self, data: List[Dict]) -> List[Dict]:
        pass

class GenAITransformer(DataTransformer):
    def __init__(self, model: str = "gpt-4"):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.model = model

    def _generate_message(self, user: Dict) -> str:
        name = user.get("name", "Cliente")
        prompt = (
            f"Crie uma mensagem de marketing personalizada e motivacional "
            f"para o cliente {name}, incentivando o uso de serviços financeiros "
            f"digitais. A mensagem deve ser curta (máximo 2 frases), profissional "
            f"e em português do Brasil."
        )
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=100,
                temperature=0.7,
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            logger.error(f"Erro ao gerar mensagem para {name}: {e}")
            return f"Olá {name}! Descubra as vantagens dos nossos serviços digitais."

    def transform(self, data: List[Dict]) -> List[Dict]:
        logger.info(f"Transformando {len(data)} registros com IA Generativa...")
        for user in data:
            user["ai_message"] = self._generate_message(user)
            logger.info(f"Mensagem gerada para: {user.get('name', 'N/A')}")
        return data

# ============================================================
# LOAD
# ============================================================

class DataLoader(ABC):
    @abstractmethod
    def load(self, data: List[Dict]) -> bool:
        pass

class JSONLoader(DataLoader):
    def __init__(self, output_path: str = "output/enriched_users.json"):
        self.output_path = output_path

    def load(self, data: List[Dict]) -> bool:
        os.makedirs(os.path.dirname(self.output_path), exist_ok=True)
        with open(self.output_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        logger.info(f"Dados carregados em: {self.output_path}")
        return True

class APILoader(DataLoader):
    def __init__(self, base_url: str):
        self.base_url = base_url

    def load(self, data: List[Dict]) -> bool:
        success = 0
        for user in data:
            try:
                resp = requests.put(
                    f"{self.base_url}/users/{user.get('id')}",
                    json=user, timeout=10
                )
                if resp.status_code in (200, 201):
                    success += 1
            except requests.RequestException as e:
                logger.error(f"Erro ao carregar usuário {user.get('id')}: {e}")
        logger.info(f"{success}/{len(data)} registros carregados via API.")
        return success == len(data)

# ============================================================
# ETL PIPELINE ORCHESTRATOR
# ============================================================

class ETLPipeline:
    def __init__(self, extractor: DataExtractor, transformer: DataTransformer, loader: DataLoader):
        self.extractor = extractor
        self.transformer = transformer
        self.loader = loader

    def run(self) -> bool:
        logger.info("=" * 50)
        logger.info("Iniciando Pipeline ETL com IA Generativa")
        logger.info("=" * 50)

        # Extract
        logger.info("[1/3] EXTRACT - Extraindo dados...")
        raw_data = self.extractor.extract()
        if not raw_data:
            logger.error("Nenhum dado extraído. Pipeline abortado.")
            return False

        # Transform
        logger.info("[2/3] TRANSFORM - Enriquecendo dados com IA...")
        enriched_data = self.transformer.transform(raw_data)

        # Load
        logger.info("[3/3] LOAD - Carregando dados transformados...")
        result = self.loader.load(enriched_data)

        logger.info("=" * 50)
        logger.info("Pipeline ETL concluído com sucesso!")
        logger.info("=" * 50)
        return result


def main():
    # Configuração do pipeline
    extractor = CSVExtractor(filepath="data/users.csv")
    transformer = GenAITransformer(model="gpt-4")
    loader = JSONLoader(output_path="output/enriched_users.json")

    pipeline = ETLPipeline(extractor=extractor, transformer=transformer, loader=loader)
    pipeline.run()


if __name__ == "__main__":
    main()
