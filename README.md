# ohtu-miniprojekti 

[![CI](https://github.com/petruslax/ohtu-miniprojekti/actions/workflows/main.yml/badge.svg?branch=main)](https://github.com/petruslax/ohtu-miniprojekti/actions/workflows/main.yml)
[![codecov](https://codecov.io/gh/petruslax/ohtu-miniprojekti/graph/badge.svg?token=MEAFJIFD2L)](https://codecov.io/gh/petruslax/ohtu-miniprojekti)

Ohjelmistotuotannon miniprojekti, syksy 2026.

Ryhmä 7: Petrus, Leo, Vili, Tia-Sofia, Luka

## Tavoite

Projektin tavoitteena on kehittää lähdeviitteiden hallintasovellus jolla käyttäjä voi tallentaa, hallita ja hakea lähdeviitteitä sekä viedä niitä BibTeX-muotoon.

Ominaisuudet tarkentuvat asiakkaan kanssa.

## Projektinhallinta

- Product backlog: [linkki](https://docs.google.com/spreadsheets/d/1pdlh-rOde1VTG8ahHbtjvErIwi0Nk5cS1Zb83f1axf8/edit?gid=0#gid=0)
- Sprint backlog: [linkki](https://docs.google.com/spreadsheets/d/1pdlh-rOde1VTG8ahHbtjvErIwi0Nk5cS1Zb83f1axf8/edit?gid=1222218005#gid=1222218005)
- CI (GitHub Actions): [linkki](https://github.com/petruslax/ohtu-miniprojekti/actions)
- Raportti: [linkki](https://drive.google.com/file/d/1KSj-Bm38Jgjy_3SE0tRaWgQ905WO_HDh/view?usp=sharing)

## Definition of Done

-  Vaatimus analysoitu
-  Toteutus suunniteltu
-  Vaatimus ohjelmoitu
-  Testattu
-  Integroitu ohjelmistoon

  
## Asennus ja käyttö

Asenna Python 3.14 ja kloonaa repositorio.

Käynnistä sovellus projektin juurihakemistosta.

```bash
python src/references/main.py
```

Valitse toiminto syöttämällä sen numero ja painamalla Enter.

1. Lisää uusi lähde.
2. Näytä tallennetut lähteet.
3. Poista lähde.
4. Muokkaa lähdettä.
5. Luo BibTeX-tiedosto.
6. Hae otsikolla, tekijällä tai julkaisuvuodella.
7. Lopeta ohjelma.

Viitteet tallennetaan projektin juurihakemistoon `references.db`-tietokantaan.
BibTeX-tiedosto luodaan pyynnöstä samaan kansioon `references.bib`-tiedostona.

## Kehittäminen ja testaus

Aja komennot projektin juurihakemistosta.

### Kehitysriippuvuuksien asennus

```bash
python -m pip install --group dev
```

### Yksikkötestit

```bash
python -m unittest discover -s src/tests -v
```

### Robot Framework -testit

```bash
python -m robot src/robot_tests
```

### Testikattavuus

```bash
python -m coverage run -m unittest discover -s src/tests -v
python -m coverage run --append -m robot src/robot_tests
python -m coverage report
```

### Pylint

```bash
python -m pylint src/references
```

GitHub Actions ajaa testit ja Pylintin jokaisen pushin yhteydessä.

## Lisenssi

Projekti on lisensoitu [MIT-lisenssillä](LICENSE).
