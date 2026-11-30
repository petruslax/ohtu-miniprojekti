"""Robot Frameworkin avainsanat komentorivisovellukselle."""

from app_runner import AppRunner
from stub_io import StubIO


class AppLibrary:
    """Ajaa sovelluksen tilapäisellä tietokannalla."""

    def __init__(self):
        self._io = StubIO()
        self._runner = AppRunner(self._io)

    def input(self, value):
        self._io.add_input(value)

    def output_should_contain(self, value):
        outputs = self._io.outputs
        if value not in outputs:
            raise AssertionError(
                f'Tulosteesta puuttuu "{value}". Saadut tulosteet olivat {outputs}.'
            )

    def run_application(self):
        self._runner.run()

    def listed_references_should_be(self, expected_references):
        last_listing = None
        for line in self._io.outputs:
            if line.strip() == "Tallennetut lähteet":
                last_listing = []
            elif last_listing is not None and line.startswith("ID: "):
                last_listing.append(line)
                
        if last_listing != [expected_references]:
            raise AssertionError(
                f"Odotetut lähteet olivat {expected_references}, "
                f"mutta viimeisin listaus sisälsi {last_listing}."
            )
        
       
