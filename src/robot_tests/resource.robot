*** Settings ***
Library  AppLibrary.py

*** Keywords ***
Input Add Reference Command
    Input  1

Input List References Command
    Input  2

Input Delete Reference Command
    Input  3

Input Edit Reference Command
    Input  4

Input Exit Command
    Input  6

Input Reference Details
    [Arguments]    ${reference_type}    ${title}    ${author}    ${year}
    Input    ${reference_type}
    Input    ${title}
    Input    ${author}
    Input    ${year}

Input New Title
    [Arguments]  ${title}
    Input  1
    Input  ${title}

Input Exit Editing Command
    Input  5
