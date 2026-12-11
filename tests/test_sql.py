import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

from sql import preparar, separar  # noqa: E402


def test_separa_por_ponto_e_virgula():
    assert separar("select 1;\nselect 2;\n") == ["select 1", "select 2"]


def test_ignora_ponto_e_virgula_em_texto():
    assert separar("select 'a;b'; select 2") == ["select 'a;b'", "select 2"]


def test_preserva_bloco_yaml_de_metric_view():
    sql = 'create view v with metrics language yaml as $$\ncomment: "a; b"\n$$;\nselect 1'
    assert len(separar(sql)) == 2


def test_comentario_com_ponto_e_virgula_ou_apostrofo_nao_corta():
    assert separar("-- d'agua; teste\nselect 1;") == ["-- d'agua; teste\nselect 1"]


def test_trecho_so_com_comentario_e_descartado():
    assert separar("select 1;\n-- fim\n") == ["select 1"]


def test_troca_catalogo():
    assert preparar("select * from ${catalogo}.gold.x", "workspace") == [
        "select * from workspace.gold.x"
    ]


def test_catalogo_invalido_e_recusado():
    with pytest.raises(ValueError):
        preparar("select 1", "x; drop schema y")
