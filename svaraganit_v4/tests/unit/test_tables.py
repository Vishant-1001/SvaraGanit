import pytest

from svaraganit.models import LocaleCode
from svaraganit.tables import TableError, compile_data_table as C, table_operation as op, verbalize_table_cell as say

MULTI = "<table><tr><th rowspan=2>State<th colspan=2>2023<th colspan=2>2024<tr><th>Boys<th>Girls<th>Boys<th>Girls<tr><th>Goa<td>10<td>20<td>30<td>45<tr><th>Assam<td>5<td>-<td>7<td>9</table>"


def test_multi_header_paths_and_speech():
    t = C("t", "T", MULTI)
    assert t.column_paths == [["2023", "Boys"], ["2023", "Girls"], ["2024", "Boys"], ["2024", "Girls"]]
    s = say(t, 0, 3, LocaleCode.EN)
    assert "Goa" in s and "2024" in s and "Girls" in s and "45" in s
    assert "no value" in say(t, 1, 1, LocaleCode.EN)


@pytest.mark.parametrize("name,refs,want", [("sum", [(0, 0), (0, 1)], "P = 10 + 20"), ("difference", [(0, 3), (0, 2)], "P = 45 - 30"), ("ratio", [(0, 0), (0, 1)], "P = 10/20"), ("percent_of", [(0, 0), (0, 1)], "P = (10/20)*100"),
                                             ("percent_change", [(0, 0), (0, 2)], "P = ((30 - 10)/10)*100"), ("average", [(0, 0), (0, 1)], "P = (10 + 20)/2")])
def test_operations_give_a_setup_not_an_answer(name, refs, want):
    assert op(C("t", "T", MULTI), name, refs)["setup"] == want


def test_missing_and_bad_cells():
    t = C("t", "T", MULTI)
    for refs, code in (([(1, 1), (0, 0)], "MISSING_VALUES"), ([(0, 0)], "NEEDS_CELLS")):
        with pytest.raises(TableError) as e:
            op(t, "difference", refs)
        assert e.value.code == code


@pytest.mark.parametrize("raw,issue", [("D,A\nM,1,2\nR,3", "RAGGED_ROWS"), ("D,A,A\nM,1,2\nR,3,4", "DUPLICATE_HEADERS"), ("D,A\nM,\nR,3", "MISSING_VALUES"), ("D,A\nM,1\nR,3\nTotal,9", "TOTAL_MISMATCH")])
def test_problems_are_disclosed(raw, issue):
    t = C("t", "T", raw)
    assert issue in t.issues and t.verification_tier.value != "TIER_1_VERIFIED"


def test_year_like_headers_are_headers():
    t = C("t", "T", "District,FY24,FY25\nMadurai,120,150")
    assert t.column_headers == ["FY24", "FY25"] and t.cells[1].numeric_value == 150


def test_formats_agree():
    a = C("t", "T", "D,A,B\nM,1,2\nR,3,4")
    b = C("t", "T", "| D | A | B |\n|---|---|---|\n| M | 1 | 2 |\n| R | 3 | 4 |")
    assert [c.numeric_value for c in a.cells] == [c.numeric_value for c in b.cells] == [1, 2, 3, 4]
