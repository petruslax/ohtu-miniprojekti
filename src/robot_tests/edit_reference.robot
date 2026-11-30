*** Settings ***
Resource  resource.robot

*** Test Cases ***
Edited Reference Shows The New Title
    Input Add Reference Command
    Input Reference Details  Vanha otsikko  Joku Nimi  2024
    Input Edit Reference Command
    Input  1
    Input New Title  Uusi otsikko
    Input Exit Editing Command
    Input List References Command
    Input Exit Command
    Run Application
    Listed References Should Be  ID: 1 | Otsikko: Uusi otsikko | Tekijä: Joku Nimi | Vuosi: 2024
