import unittest

from bs4 import BeautifulSoup
from nbformat.v4 import new_notebook
from traitlets.config import Config

from e2xgrader.config import configure_feedback
from e2xgrader.exporters import SubmissionExporter
from e2xgrader.tests.test_utils.cells import new_multiplechoice_cell, new_singlechoice_cell

CHOICE_SOURCE = "Pick an answer\n\n- A\n- B\n- C\n"
RESOURCES = {"hashcode": "abcd-1234", "timestamp": "2026-12-07 12:00:00"}


def export_choice_inputs(cell, config=None):
    """Export a notebook with a single cell and return the rendered choice inputs."""
    exporter = SubmissionExporter(config=config or Config())
    html, _ = exporter.from_notebook_node(new_notebook(cells=[cell]), resources=dict(RESOURCES))
    form = BeautifulSoup(html, "html.parser").find("form", class_="hbrs_checkbox")
    assert form is not None, "choice cell was not rendered as a form"
    return form.find_all("input")


class TestSubmissionExporter(unittest.TestCase):
    def assert_choices(self, inputs, input_type, checked):
        assert [box["type"] for box in inputs] == [input_type] * 3
        assert [i for i, box in enumerate(inputs) if box.has_attr("checked")] == checked

    def test_singlechoice_cell_is_rendered_as_radio_buttons(self):
        cell = new_singlechoice_cell(source=CHOICE_SOURCE, choice=["1"])
        self.assert_choices(export_choice_inputs(cell), "radio", [1])

    def test_multiplechoice_cell_is_rendered_as_checkboxes(self):
        cell = new_multiplechoice_cell(source=CHOICE_SOURCE, choice=["0", "2"], num_of_choices=2)
        self.assert_choices(export_choice_inputs(cell), "checkbox", [0, 2])

    def test_choice_cell_is_rendered_with_e2xgrader_config(self):
        config = Config()
        configure_feedback(config)
        cell = new_singlechoice_cell(source=CHOICE_SOURCE, choice=["2"])
        self.assert_choices(export_choice_inputs(cell, config), "radio", [2])
