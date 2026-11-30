*** Settings ***
Resource  resource.robot 

*** Test Cases ***
Added Reference Appears In The List
    Input Add Reference Command
    Input Reference Details  Ohjelmistotuotanto  Joku Nimi  2024
    Input List References Command
    Input Exit Command
    Run Application
    Output Should Contain  ID: 1 | Otsikko: Ohjelmistotuotanto | Tekijä: Joku Nimi | Vuosi: 2024
