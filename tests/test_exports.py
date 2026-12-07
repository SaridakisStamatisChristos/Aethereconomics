import json
from aethereconomics import Project, run
from aethereconomics.exports import export_result, read_values_csv, values_csv
from aethereconomics.contracts import canonical, ContractError
import pytest


def test_report_roundtrip(tmp_path):
    result = run(Project(model_id="diagnostic_sum", parameters={"a": 2, "b": 3}))
    info = export_result(result, tmp_path/"report")
    root = tmp_path/"report"
    assert info["charts"] == 1
    assert (root/"result.json").read_bytes() == canonical(result)
    values, units = read_values_csv((root/"values.csv").read_bytes())
    assert values == result.values
    assert (root/"chart-01.png").read_bytes().startswith(b"\x89PNG")
    assert b"<svg" in (root/"chart-01.svg").read_bytes()
    assert b"data:image/png;base64," in (root/"report.html").read_bytes()
    with pytest.raises(ContractError):
        export_result(result, root)


def test_typed_csv():
    result = run(Project(model_id="diagnostic_sum", parameters={"a": 2, "b": 3}))
    assert read_values_csv(values_csv(result))[0] == result.values
    with pytest.raises(ContractError):
        read_values_csv(b'path_json,value_json,unit_json\n[],1,null\n[],2,null\n')
