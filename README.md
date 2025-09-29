# 1E1/Stackoverflow x Test-Correct
## Teamleden
- [Emiel](https://github.com/Emiel-1092988)
- [Errol](https://github.com/Errol-0950548)
- [Jeffrey](https://github.com/JeffreyDoornbos)
- [Jeremy](https://github.com/Jeremy-1052559)
- [Thomas](https://github.com/thomas-2402548)

## Projectbeschrijving

Dit project is een CRUD-applicatie die werkt volgens het MVC-patroon. De applicatie stelt redacteuren in staat om toetsvragen te taxonomeren op basis van de Taxonomie van Bloom of RTTI met behulp van een LLM (zoals Llama of ChatGPT). Dit project helpt Test-Correct bij het ontwikkelen van goede prompts door bij te houden hoe prompts presteren bij het taxonomeren van verschillende toetsvragen.

## Functionaliteiten

* **Authenticatie**  
Gebruikers kunnen alleen inloggen met de gegevens die zijn opgeslagen in de database. Als de inloggegevens niet overeenkomen, krijgen ze geen toegang tot de andere pagina's van de applicatie. Alleen gebruikers met adminrechten hebben toegang tot bepaalde pagina's en functionaliteiten, zoals:
   * Het bekijken van het redacteurenoverzicht en de bijbehorende pagina's.
   * Het verwijderen van prompts.
 
* **Security**  
Wachtwoorden worden gesalt en gehasht  voordat deze worden opgeslagen in de database.

* **Aangepaste foutpagina's**  
Bij de volgende HTTP-codes krijgt de gebruiker een aangepaste foutpagina te zien:  
    * 403  
    * 404  
    * 500

* **Pop-up notificaties**  
Bij bepaalde acties wordt de gebruiker geïnformeerd over het resultaat via een van de volgende meldingen:  
    * Succes  
    * Informatie  
    * Fout

* **Dynamische Weergave van Elementen**  
Deze elementen worden alleen weergegeven als de gebruiker een admin is:  
    * "Redacteuren" link in de navigatiebalk 
    * "Verwijderen" knop bij promptdetails

* **Vraagoverzicht**  
In dit overzicht worden alle toetsvragen weergegeven die nog getaxonomeerd moeten worden. Daarnaast kunnen gebruikers ook:
    * Toetsvragen importeren uit een .JSON bestand; Toetsvragen die al staan in de database worden niet vervangen.
    * Getaxonomeerde toetsvragen exporteren naar een .JSON bestand; Wanneer vragen worden geëxporteerd blijven deze in de database en verandert "exported" naar TRUE. Alleen vragen die getaxonomeerd zijn voor Bloom én RTTI én nog niet zijn geëxporteerd, kunnen worden geëxporteerd.

* **Vraagdetails**  
Weergave van alle informatie met betrekking tot de geselecteerde vraag. Gebruikers kunnen kiezen uit verschillende opties met betrekking tot de taxonomie, prompt en LLM (AI-model). Als de vraag al een taxonomie heeft voor Bloom of RTTI, kan de gebruiker geen nieuwe taxonomie laten genereren voor deze getaxonomeerde categorie.

* **Resultaat**  
Weergave van alle informatie met betrekking tot het gegenereerde voorstel. De gebruiker krijgt de keuze om het voorstel af te wijzen of te accepteren. Beide keuzes worden verwerkt in het slagingspercentage van de prompt. Bij acceptatie ontvangt de vraag de voorgestelde taxonomie.

* **Promptoverzicht**  
In dit overzicht worden alle prompts weergegeven. Daarnaast kunnen gebruikers het slagingspercentage zien van elk prompt, deze wordt berekend op basis van: aantal geaccepteerde voorstellen ÷ aantal keren gebruikt. Ook kunnen gebruikers nieuwe prompts toevoegen.

* **Promptdetails**  
Weergave van alle informatie met betrekking tot het geselecteerde prompt. Alleen admins krijgen de optie om een prompt te verwijderen.

* **Redacteurenoverzicht**  
In dit overzicht worden alle redacteuren weergegeven en alleen admins hebben toegang. Admins kunnen:
    * Redacteuren zoeken op login of naam.
    * De lijst filteren op basis van rol (bijv. admin of redacteur).
    * De redacteurenlijst oplopend of aflopend sorteren op user_id.
    * Nieuwe redacteuren toevoegen.

* **Redacteurdetails**  
Weergave van alle informatie met betrekking tot de geselecteerde redacteur. Admins kunnen:
    * Gegevens wijzigen
    * Redacteur verwijderen

## Waar we trots op zijn

* **Thomas**
    * Ik ben het meest trots op de implementatie van de Pop-up notificaties op de pagina's, waardoor de gebruiker direct feedback krijgt of een actie mislukt of voltooid is.
 
* **Errol**
    * Ik vind het project best okay.

## Instructies

***Let op: Zorg ervoor dat je de naam van het meegeleverde env bestand verandert naar .env en dat je deze in de projectfolder plaatst (zie locatie .env.example).***

***Let op: Om de applicatie via PyCharm te starten, moet de working directory worden aangepast naar de hoofdmap van het project (de projectfolder) in plaats van de src-map. Als dit geen oplossing biedt, raden wij aan de onderstaande stappen te volgen en de applicatie via de CLI te starten.***

Volg de onderstaande stappen om deze applicatie correct in te stellen:

### 1. Maak een virtual environment aan:

Zorg ervoor dat je Python geïnstalleerd hebt. We raden versie 3.11 of 3.12 aan. Maak een Virtual Environment aan met dit command:

```bash
python -m venv venv
```

### 2. Activeer de virtual environment
Afhankelijk van je besturingssysteem voer je een van de onderstaande commands uit:

**Windows:**
```bash
venv\Scripts\activate
```

**MacOS/Linux:**
```bash
source venv/bin/activate
```

### 3. Installeer de vereiste python packages

```bash
pip install -r requirements.txt
```

### 4. Start de applicatie

Na het installeren van de vereiste python packages kun je de applicatie starten met dit command:

```bash
python src/app.py
```

## Inloggegevens

**Admin**\
alex.karlas@test-correct.nl\
testcorrect

**Admin**\
admin@test-correct.nl\
admin

**Redacteur**\
user@test-correct.nl\
user

## Bronnen

#### Code

* [File Upload](https://flask.palletsprojects.com/en/stable/patterns/fileuploads/)
* [JSON Import & Export](https://docs.python.org/3/library/json.html)
* [Authenticatie](https://github.com/Rac-Software-Development/wp-demos/blob/main/wp2-flask-sessions/app.py)
* [Factory Method](https://realpython.com/factory-method-python/)
* [Gebruik Static Method](https://www.geeksforgeeks.org/class-method-vs-static-method-python/)
* [Bootstrap](https://getbootstrap.com/)
* [Terugknop van browser history detecteren](https://www.reddit.com/r/learnjavascript/comments/1b6ngqx/detect_page_reenter_after_back_button_press/)

#### Fonts

* [Nunito](https://fonts.google.com/specimen/Nunito) [©️](https://fonts.google.com/specimen/Nunito/license)
* [Zilla Slab](https://fonts.google.com/specimen/Zilla+Slab) [©️](https://fonts.google.com/specimen/Zilla+Slab/license)

#### Afbeeldingen

* [Test-Correct logo](https://welcome.test-correct.nl/svg/logos/Logo-Test-Correct-2.svg)
* [Test-Correct icon](https://welcome.test-correct.nl/img/icons/Logo-Test-Correct-recolored-icon-only.svg)
* [Test-Correct backup_icon](https://26318898.fs1.hubspotusercontent-eu1.net/hubfs/26318898/3396b8f7-06dd-422d-984e-483680fc7791.png)
