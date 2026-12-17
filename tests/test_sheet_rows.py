from sheets_handler import get_pending_rows
from config import DEFAULT_NEGATIVE


class FakeSheet:
    def __init__(self, rows):
        self.rows = rows

    def get_all_values(self):
        return self.rows


HEADER = ["#", "Positive Prompt", "Negative Prompt", "Status", "Output File", "Timestamp"]


def test_only_pending_and_blank_status_rows_with_a_prompt_are_returned():
    ws = FakeSheet([
        HEADER,
        ["1", "fox", "bad", "Pending", "", ""],
        ["2", "owl", "", "", "", ""],
        ["3", "cat", "", "Done", "a.png", "t"],
        ["4", "", "", "Pending", "", ""],
        ["5", "dog", "", "Error: x", "", ""],
        ["6", "wolf", "", "pending"],
    ])
    rows = get_pending_rows(ws)
    assert [r["number"] for r in rows] == ["1", "2", "6"]
    assert [r["row_index"] for r in rows] == [2, 3, 7]


def test_empty_negative_uses_the_default():
    rows = get_pending_rows(FakeSheet([HEADER, ["1", "fox", "", "Pending", "", ""]]))
    assert rows[0]["negative"] == DEFAULT_NEGATIVE
    rows = get_pending_rows(FakeSheet([HEADER, ["1", "fox", "mine", "Pending", "", ""]]))
    assert rows[0]["negative"] == "mine"
