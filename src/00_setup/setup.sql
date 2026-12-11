-- Objetivo: criar catálogo, schemas e o volume de chegada dos arquivos.
-- Pode rodar várias vezes. Uso: python tools/sql.py src/00_setup/setup.sql --catalogo electrolux

CREATE CATALOG IF NOT EXISTS ${catalogo}
  COMMENT 'Cenário fictício Electrolux, dados 100% sintéticos';

CREATE SCHEMA IF NOT EXISTS ${catalogo}.landing COMMENT 'Arquivos como chegaram das origens';
CREATE SCHEMA IF NOT EXISTS ${catalogo}.bronze COMMENT 'Cópia fiel das origens, em texto, com metadados de carga';
CREATE SCHEMA IF NOT EXISTS ${catalogo}.silver COMMENT 'Dados tipados, deduplicados e padronizados, com quarentena';
CREATE SCHEMA IF NOT EXISTS ${catalogo}.gold COMMENT 'Modelo dimensional de vendas, metas e assistência técnica';
CREATE SCHEMA IF NOT EXISTS ${catalogo}.gold_ai COMMENT 'Camada de negócio consultada pelo Genie';
-- sem comentário de propósito: o Genie lê metadados e a rodada R0 sairia inflada
CREATE SCHEMA IF NOT EXISTS ${catalogo}.baseline;

CREATE VOLUME IF NOT EXISTS ${catalogo}.landing.arquivos COMMENT 'Lotes CSV e JSON das origens';
