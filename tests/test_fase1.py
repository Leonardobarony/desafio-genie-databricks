"""Fase 1: os 10 agentes e as 10 skills do PRD, seção 10."""

import re
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]
AGENTES = RAIZ / ".claude" / "agents"
SKILLS = RAIZ / ".claude" / "skills"

TIME = {
    "fde": "conduzir-caso",
    "requisitos-projeto": "discovery-negocio",
    "arquiteto-dados": "modelagem-medalhao",
    "engenheiro-dados": "pipeline-lakeflow",
    "governanca-qualidade": "metadados-unity-catalog",
    "analista-dataviz": "metricas-e-gabarito",
    "ai-engineer": "genie-agent",
    "avaliador-benchmark": "benchmark-genie",
    "aiops-agentops": "adocao-e-operacao",
    "storyteller": "apresentacao-executiva",
}
SECOES = ["Quando usar", "Entradas", "Passos", "Entrega", "Pronto quando"]


def ler(caminho: Path) -> tuple[str, str]:
    """Devolve (frontmatter, corpo)."""
    texto = caminho.read_text(encoding="utf-8")
    partes = re.match(r"\A---\n(.*?)\n---\n(.*)\Z", texto, re.S)
    assert partes, f"{caminho} sem frontmatter"
    return partes.group(1), partes.group(2)


def campo(frontmatter: str, nome: str) -> str:
    achado = re.search(rf"^{nome}:[ \t]*(.+)$", frontmatter, re.M)
    return achado.group(1).strip() if achado else ""


def conferir(caminho: Path, nome: str) -> str:
    frontmatter, corpo = ler(caminho)
    assert campo(frontmatter, "name") == nome
    descricao = campo(frontmatter, "description")
    assert descricao, f"{caminho} sem description"
    # ": " sem aspas quebra o YAML
    assert ": " not in descricao, f"{caminho}: description com ': '"
    for secao in SECOES:
        assert re.search(rf"^## {secao}$", corpo, re.M), f"{caminho} sem '{secao}'"
    return frontmatter


def test_agentes_sao_exatamente_os_do_prd():
    assert {p.stem for p in AGENTES.glob("*.md")} == set(TIME)


# skills de apoio ao fluxo do usuário, fora do time de agentes do PRD
SKILLS_DE_APOIO = {"commit"}


def test_skills_sao_exatamente_as_do_prd():
    assert {p.parent.name for p in SKILLS.glob("*/SKILL.md")} == set(TIME.values()) | SKILLS_DE_APOIO


@pytest.mark.parametrize("skill", TIME.values())
def test_skill(skill):
    conferir(SKILLS / skill / "SKILL.md", skill)


@pytest.mark.parametrize("agente,skill", TIME.items())
def test_agente_carrega_sua_skill(agente, skill):
    frontmatter = conferir(AGENTES / f"{agente}.md", agente)
    assert re.search(rf"^skills:\n(?:  - .+\n?)*?  - {skill}$", frontmatter, re.M)
