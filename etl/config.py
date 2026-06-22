"""URLs oficiais dos dados abertos da Assembleia da República.

Fonte: https://www.parlamento.pt/Cidadania/Paginas/DadosAbertos.aspx
Os links 'doc.txt' são os ficheiros JSON oficiais publicados pela AR.
(URLs idênticos aos usados pelo projecto parlamentodb/votoaberto.org, AGPL.)
"""

LEGISLATURAS = {
    "L17": {
        "nome": "XVII Legislatura",
        "inicio": "2025-06-03",
        "iniciativas": "https://app.parlamento.pt/webutils/docs/doc.txt?path=vT4NKYCAcAkVhsxkek0X9GR7eZ0OofLhvaamIHFKZGIIYlhnxu7zKIsblH59KL72h98Zu1N1YTqN8DXZMgmt3EbdPgzlwhrmIMsaAAVbmHdJph0ajupa9JllbEogo%2fqScLfsVIOicGp1PUvXnG1iXa7YUCL7474EaFm4dv0QL6fNQlcFkI97C0SXv5ry3OgJC8HCmkJqINrPay1OF9uNI4iJaHCchWhK0Z2ojcLFwyJz7YF0bimXQgilgr3eE5OFAFyTax77Lv8ioecHw7ZXt%2fJppcfvF0%2bPRnNoPelExY4Q36mLd%2fmOQxfNwa3clarGoyTjcrzuDlexcc%2bpWM0RUy51EQt2FjJqLFwjbLFDw2E%3d&fich=IniciativasXVII_json.txt&Inline=true",
        "info_base": "https://app.parlamento.pt/webutils/docs/doc.txt?path=5zyAbVC5P5iHxLFX4dvvYn4459K3M9lWQH%2fDcO4IKLXMkN5Hq425yPeRcYFgb%2bc9DlwE0R6cUU5It3LijJBhLPUtaTjLFF9s8dGGHH0M4uqbYAe%2fs5fZg%2fUtcGhKciBr2UtOK4Ni3dUZ7gP9e5liyqHrAZAq7gSTC0sOd09nqPmhcE4irF1LnPUOWEkBTMZ0vShEUbCe7xVRvZrVB92ezvEC1kU%2bR97%2f0dzjL1wDss6Axa1dI2UbSwuzK3uQ3NGl%2feA6BlJaGr3k3zpVIsFoUskWmsgn6ZiIAfMLO1mKE8pmm%2bwMQT7ymW8%2bOSPw51PEFpUPFEU6KqvWL%2bkPKgv9qt4MytM%2fqFtBAbe4DDF%2f3sXzYYGU6GO2UASQhaA2ESwUMofHxV52YK52uXEunzHZZg%3d%3d&fich=InformacaoBaseXVII_json.txt&Inline=true",
    },
    "L16": {
        "nome": "XVI Legislatura",
        "inicio": "2024-03-26",
        "iniciativas": "https://app.parlamento.pt/webutils/docs/doc.txt?path=IIDQnqbDLG0A0muO1xMUgrs%2fPw6vFjR%2bW97rDQOmkvZbeKW4ZQ%2fM6wYlQCDss0%2f4%2fvXPNLBeth1oEAXy2vD2RcNhc%2bodqFDeNF%2fXBt5kdVV9v1nhDUmdUGhJCErURltdyfMszVP6fAeur32lcwl5B48p6J5Hr6MxxstVrDuntnOG0sXqhdg9E7I9tkxORKo%2fHwmWTPhn6kf7kwU%2bvvdnY40YolLKyFouuZG8CH0TFuwTHeT8rarQ%2bVH7Gx2AdAcqHa0NOWQqBsmHcWUuccR0yWOAKZar%2bOXJ77QPFMatmlHa2v3NpbCPhtwyLWNG6LVGRukBq5VW6fUw63DDIqi6QiwtQBHtyQfvnbI91xbVOk8%3d&fich=IniciativasXVI_json.txt&Inline=true",
        "info_base": "https://app.parlamento.pt/webutils/docs/doc.txt?path=4Sf%2bxPAhVpNaP72V4A4iR827KnpDLDkMYQNE9oZlXc1MZnlNq4dbG7iQtxDaIvcg%2fuJcSweOzCu%2fcnh4%2fW38SKiZpsyKLhixxeW7aqdvPBFAB9TjcIL%2f2xzZ0uhVt5S%2b%2bygk8bFneqEQZCn6afycBtYH6tLqpwfi%2ffntls6d%2fJaoNlGYhP%2bVp38jZKOXyGyyh%2bD7ZD6gr%2fd7HyUvWY692KJAx11fbcLI4jqWAoq0Wv4OT7b1owEhcx0Wyj6%2fmCVtoZ0o6OIjYiHf2KMMN6jR%2b64v5iTlzdnOPydP5QKWBu%2bpAPaKx3RDkHuDMzS0pxsYqDKNt47p8aIAWsLt7riwLQ7IwdOfgpJCmVQUmg1sLJ2%2bLGWaYwC0xujg3RkJuoMf6N0mGpNBcaKp0zooImL4OVK3WbpHvI0LmWQKClmkpmU%3d&fich=InformacaoBaseXVI_json.txt&Inline=true",
    },
    "L15": {
        "nome": "XV Legislatura",
        "inicio": "2022-03-29",
        "iniciativas": "https://app.parlamento.pt/webutils/docs/doc.txt?path=Q9pMXr%2bqmsb6iUuOjta9OFE7aYcC8azZAkR6W%2b02QwrKJNaPcHmZdjTTcRlbVxB9Mh91Mj0fVKExPiqZdvwU6BQRNlWwvsde%2bl0ZCIE6suWvw8i7cfYmRF4bOXl9qGdTzxAF2EBjAGBj29G86CW%2feYOHacU6CWLTdQOjXnXM1AWHxrkcDHNCLG16jt8tGKnJ7XFSF3yDmLlzs8qJZOJHHrRsUhgegcYnTlQANJetzeF3iXdPG0gXyHoZba0CL%2faQIlmBWYkzidqBifcY3HjCuJtByK0y1CTbUIkD68c2NiUrwvTLbp7mht5IWPtSKX4UFypRjT9xDURYk397798qmY6gWNvrLN20AGCAniw6fJwAklrpWnx0ct9XN%2bHXeDOU&fich=IniciativasXV_json.txt&Inline=true",
    },
    "L14": {
        "nome": "XIV Legislatura",
        "inicio": "2019-10-25",
        "iniciativas": "https://app.parlamento.pt/webutils/docs/doc.txt?path=MRjU53F1NvJNWzaXbrTaBwlRPxSTJfGM23hrjAbamr1%2fGkZByUQKA5KmsNdKx%2f37mLg%2f2Bg3YXydGBLd0NR8D1s7u%2fTjkiqHb%2fMlZvh8HRjiJPXUJsqSyDGWfccdQvIdFdbiW3GLj5%2f3C4%2blTfuiV4dM8DLzSF6r9H6rz3biARbJDOFsijstFhz4v8nn2jiY8ubvqJGnBNeHOGOPeMenz%2bgUlBbAIM4Cx8xTW2rhLuooDcO3beOQPpIG4RXMJdSE2hvyAG8aatvy87kttJVwi72DL3L6HbNH4lbb6nHcSuBwmFcdPF9Ri60XecvhFAk1KMyX7cEBpQXj%2fdk%2fX4%2fr6sdiINnBCO8ddonqxWe1TQQ%3d&fich=IniciativasXIV_json.txt&Inline=true",
    },
    "L13": {
        "nome": "XIII Legislatura",
        "inicio": "2015-10-23",
        "iniciativas": "https://app.parlamento.pt/webutils/docs/doc.txt?path=Ypnni2nk15MmdzsLUCNnzk3HqH%2bSpA06jaJQUGUlkHhFkNpwWtAseR2%2fd%2fQVRWbx96r0SNiptcYof4CH34vugxUX3aXWcEprwl0b2vpuWpxxbf%2bqX9W1gVYLF5vAWK12d89MrS4EcnxLGWyLVyQvU4QVTJEIXGqJB6PcKBNgr2aPLMI%2fd8AvgzfJxYz0a9rfWGWoZq7CFsIs9G5UMsCfYJuCXGm5KsA5ndK2M9%2br62dVqYEKj4hvA5iIK0MEIfEW0Gax8s0upE1xOfV080bIvhFmc1o%2bzHbteFNLrJ3apqXpx3nQ5j1f0UmwvIw5NfUC587ZLKtOXDllCzJhbcqbgeHa9el5f2lnLxk0aefDxtI%3d&fich=IniciativasXIII_json.txt&Inline=true",
    },
    "L12": {
        "nome": "XII Legislatura",
        "inicio": "2011-06-20",
        "iniciativas": "https://app.parlamento.pt/webutils/docs/doc.txt?path=zyxNy6XfmKouVw4gW132M69fs7ePxBrbN7OhOF3PiEoP%2fVGRHcL4Dp2ARz9nYTYa5NsNOPjJq0VB4S54w71Q3K4u4ActjglplrplzLFDrNrhCneQTaxAYZE%2bIoZb97DGmPLqO5t1KbFQ10kxBNNzpSfHDTJklgOff%2bYgStWUN%2bC3O6IPW0wYKyVtgb1DPeJQbYnEyQKXVXibOiAc76MIr%2bpUGtwqLZDDiOXfrbussTC0aACXO5A45d%2fU7sE5ewovOCDYgSlqi0iCHt%2bc3JMfUbodbUuRRmVX36mUb9r9Ch%2fa3vDLBBPzyF%2bmiRq5XfiATalqqtS%2b2wPocz6zHQDw5EV4YrEv51xLShLE5KaeeQs%3d&fich=IniciativasXII_json.txt&Inline=true",
    },
    "L11": {
        "nome": "XI Legislatura",
        "inicio": "2009-10-15",
        "iniciativas": "https://app.parlamento.pt/webutils/docs/doc.txt?path=oH33icRQ%2fw5wx5Hw6D%2fk29AqppoPRr2z8rS1SHU4anmUB5LaYAT8IiFiUfAOgOT9m6jGh4GtvxzmL%2ba57uTUIPnHYEp96%2bGUCfuEx4sfQYnXdnVVhczi1a6r%2fI4CKgK0zyTpu%2f%2fKk0PRFuRjceTQeW7CvqDUi0IzpPZ4X9dVWrZ3zEWiAubuPubyciSjhTCI5p01XLnNY1nQJv0Ym3hi12vm6kkxPGDB%2bLz6z3N4qH%2b2eLRr0l9edCSD6tXX1Gaqiivk8loq6EjEJofHhBqUotQeshbyS0c64p3ci2MdWeIWq3ZGlarzFPQxxsrQCP4zEUEgn%2fPRlH0Zzir28f3lyH9A36C9KIyRFtgJ%2f1GEdeiNsbuqdOjqh%2bLm2DbRsB5v&fich=IniciativasXI_json.txt&Inline=true",
    },
    "L10": {
        "nome": "X Legislatura",
        "inicio": "2005-03-10",
        "iniciativas": "https://app.parlamento.pt/webutils/docs/doc.txt?path=bAolJnKNjmdPvaEd%2bwuntptf7SdUWvnTWrQeuL2nY6PYa7p8A4e1yLzEn6Lan9wykPnz1YcseIhqCwa2GnFrfZ5vGiqTKs70j4ye7IpHnFBBxOq6YHtgPevWRcsKLXpumKT%2f5qf6QuGdnB%2fZOMtofJEnGxEpWLLf4QcQ1EiboSJ9f0G46QzMxwJ2fi5Uag9ziEZg%2bdIVdRCcLH7VvBQ%2bX4ZU853J%2fm2LVoZYfF68jcNuQkT%2fm7wjrQmkOWQl5NE1Rg8TOVs2iOZTOc2H2rFG81KdRu60u2ISfpHgTVy40ahTucMhe%2bMifuYF%2fNFMRgEG7oARtESDK0qdKtHkd3yTodD%2fCT1GLuGnv0VazpXCSjs%3d&fich=IniciativasX_json.txt&Inline=true",
    },
    "L9": {
        "nome": "IX Legislatura",
        "inicio": "2002-04-05",
        "iniciativas": "https://app.parlamento.pt/webutils/docs/doc.txt?path=j5886fsMCiRq1aA2UfXUjwQpRSxg33ksKZPZpHw2Ca9T6Br4jngLMxnqod%2bBZme35i8%2bGI4BS5W21CxLHzfy65QmKzrLfBHEP%2buurMzrw5poNhEasCvEi4smvuBp%2f84op3IerPCX4fg9U%2b47x3KJm0tsLpEAskrUAGZpMr3Beh7NAHWMxIRTjNw9ABb2I1njR%2bwtd7DjKEDnwlySN1bCDqWRmkTqFC%2fM0IhaVjgM12c3qKB4dEFgZd0aI0FGf6dSxKUfzeuxNiBk%2b8fquy6DerqPetYZJ3s%2fl2NLMI9bCr2E%2bUheHlf7hM4ja3ewWI6ji0RuFJjGndF%2bfL6H29G%2fXw%3d%3d&fich=IniciativasIX_json.txt&Inline=true",
    },
    "L8": {
        "nome": "VIII Legislatura",
        "inicio": "1999-10-25",
        "iniciativas": "https://app.parlamento.pt/webutils/docs/doc.txt?path=HsLW7tTBSx7VLpALnAsIsUF2c7Db0cifWAYbsTvRxRSTXlyE2ZYbRkTHH8%2bN%2fr3GP6bIPR2W6DCVvPu7TBRKgFTQ%2fKOaPh2IctZO%2bW3gwfpnT5rzQcf0ZCCvU3nEk203qzh8BrB6VBiJic%2fa3Rm5gMOofplwRJQSYZwb4PT7rinSEIgFgozdsrAuCZo9lXiRwy0HztYnFQ%2fIAOJjy%2fkRLd%2bVLhpwA01fH6KcZfnNLp4C1t14dG%2fKOqcErr79IcDjTJ%2fQCbSRVfnO4UnNjOfZeu4LU1vCPOgowQP7MF67%2fMy6jTKK0HBYs1fimtS6v2MmIBvtf8ooAGc6IRUpmTGxPFD%2fP702VOnrzPHL1oHD218%3d&fich=IniciativasVIII_json.txt&Inline=true",
    },
}

HTTP_TIMEOUT = 120
USER_AGENT = "Democracia-PT-ETL/0.1 (projecto cívico open-source)"
