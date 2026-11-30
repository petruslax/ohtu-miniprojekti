*** Settings ***
Resource  resource.robot

*** Test Cases ***
Only The Selected Reference Is Deleted
    Input Add Reference Command
    Input Reference Details  Poistettava lähde  Joku Nimi  2024
    Input Add Reference Command
    Input Reference Details  Säilytettävä lähde  Toinen Nimi  2025
    Input Delete Reference Command
    Input  1
    Input List References Command
    Input Exit Command
    Run Application
    Listed References Should Be  ID: 2 | Otsikko: Säilytettävä lähde | Tekijä: Toinen Nimi | Vuosi: 2025
