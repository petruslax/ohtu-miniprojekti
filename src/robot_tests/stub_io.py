"""Testin syötteet ja sovelluksen tulosteet."""


class StubIO:
    """Lukee syötteet järjestyksessä ja tallentaa tulosteet listaan."""

    def __init__(self, inputs=None):
        self.inputs = inputs or []
        self.outputs = []

    def write(self, value):
        self.outputs.append(value)

    def read(self, prompt):
        if not self.inputs:
            raise AssertionError(f"Testistä puuttuu syöte: {prompt}")
        return self.inputs.pop(0)

    def add_input(self, value):
        self.inputs.append(value)
