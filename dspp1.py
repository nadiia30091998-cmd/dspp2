from dspp_datenbank import DSpPDatenbank

# "date" wird importiert, damit man das heutige Datum für die Bestellung abrufen kann
from datetime import date


def beispiel_patienten_anlegen(db):
    # zwei Testpatienten zum Ausprobieren
    if len(db.ladePatienten()) == 0:
        db.insertPatient("Sophia Muster", "1990-01-01", "204", "vegetarisch")
        db.insertPatient("Felix Muster", "1985-05-12", "112", "normal")

        print("Beispiel-Patienten wurden angelegt:")
        print("  Patientennummer 1 -> Sophia Muster (vegetarisch)")
        print("  Patientennummer 2 -> Felix Muster (normal)\n")


def beispiel_gerichte_anlegen(db):
    # Beispiel-Gerichte für Montag eintragen, falls die Tabelle noch leer ist
    if len(db.ladeGerichte()) == 0:
        # insertGericht(name, beschreibung, vegetarisch, inhaltsstoffe, kategorie)
        # inhaltsstoffe ist eine Liste von Allergenen
        db.insertGericht("Schweinebraten mit Soße", "Klassischer Schweinebraten mit Soße", 0, "gluten", "Classic")
        db.insertGericht("Gedünstetes Lachsfilet", "Leicht gedünstetes Lachsfilet mit Gemüse", 0, "fisch", "Leicht")
        db.insertGericht("Gegrillte Hähnchenbrust", "Mediterran gewürzte, gegrillte Hähnchenbrust", 0, "", "Mediterran")
        db.insertGericht("Gemüselasagne", "Lasagne mit buntem Gemüse und Käse", 1, "gluten,ei,milch", "Vegetarisch")


def beispiel_speiseplan_anlegen(db):

    heute = date.today().isoformat()

    # alle Gerichte aus der Datenbank laden
    gerichte = db.ladeGerichte()

    # alle Speiseplan-Einträge laden, die heute schon vorhanden sind
    alle_eintraege = db.ladeSpeiseplan()

    # ich merke mir, welche GerichtIDs heute schon im Speiseplan eingetragen sind
    bereits_vorhanden = []
    for eintrag in alle_eintraege:
        if eintrag.datum == heute:
            bereits_vorhanden.append(eintrag.gerichtID)

    # für jedes Gericht einzeln prüfen: ist es heute schon im Speiseplan?
    for gericht in gerichte:
        if gericht.gerichtID not in bereits_vorhanden:
            # noch kein Eintrag für dieses Gericht heute – also einfügen
            db.insertSpeiseplanEintrag(heute, "Mittagessen", gericht.gerichtID)
        # wenn der Eintrag schon vorhanden ist, passiert nichts – kein Duplikat


def patient_einloggen(db):
    # Patientennummer und Name werden abgefragt und geprüft, ob dieser Patient existiert
    print("--- Einloggen ---")

    # Patientennummer abfragen
    eingabe_nummer = input("Bitte gib deine Patientennummer ein: ")

    # ist die Eingabe wirklich eine Zahl?
    if not eingabe_nummer.isdigit():
        print("Das war keine gültige Patientennummer (es muss eine Zahl sein).")
        return None

    # Text in eine Zahl umwandeln
    patientennummer = int(eingabe_nummer)

    # Namen abfragen
    eingabe_name = input("Bitte gib deinen Namen ein: ")

    # Patienten mit dieser Nummer in der Datenbank suchen
    patient = db.ladePatientNachID(patientennummer)

    # kein Patient gefunden -None zurückgeben
    if patient is None:
        print("Es wurde kein Patient mit dieser Nummer gefunden.\n")
        return None

    # Namen vergleichen, ohne Groß/Kleinschreibung zu beachten
    if patient.name.strip().lower() != eingabe_name.strip().lower():
        print("Der Name passt nicht zu dieser Patientennummer.\n")
        return None

    # Login erfolgreich
    print(f"Login erfolgreich! Willkommen, {patient.name}.\n")
    return patient


def bestellungen_anzeigen(db, patient):
    # alle bisherigen Bestellungen des Patienten anzeigen
    print("--- Deine bisherigen Bestellungen ---")

    # Bestellungen des Patienten aus der Datenbank laden
    bestellungen = db.ladeBestellungenFuerPatient(patient.patientID)

    # wenn die Liste leer ist, hat der Patient noch nichts bestellt
    if len(bestellungen) == 0:
        print("Du hast noch keine Bestellungen aufgegeben.\n")
        return

    # jede Bestellung mit Datum, Mahlzeit und Gerichtname ausgeben
    for bestellung in bestellungen:
        print(f"  {bestellung.datum} - {bestellung.mahlzeitTyp}: {bestellung.gerichtName} (Status: {bestellung.status})")

    print()


def allergien_erfassen(db, patient):
    # der Patient kann seine Allergien eingeben, die dann gespeichert werden
    print("--- Allergien erfassen ---")

    # zuerst fragen, ob überhaupt eine Allergie eingetragen werden soll
    weiter = input("Möchtest du eine Allergie eintragen? (j/n): ")

    # solange der Patient "j" eingibt, nach weiteren Allergien fragen
    while weiter.strip().lower() == "j":
        # Name des Allergens abfragen
        allergie_typ = input("Welches Allergen? (z.B. Gluten, Nüsse, Sellerie, Ei): ")

        # kurze Beschreibung abfragen
        beschreibung = input("Kurze Beschreibung (z.B. starke Reaktion): ")

        # Allergie in der Datenbank speichern
        db.insertAllergie(patient.patientID, allergie_typ, beschreibung)

        print("Allergie wurde gespeichert.\n")

        # fragen, ob noch eine weitere Allergie eingetragen werden soll
        weiter = input("Noch eine Allergie eintragen? (j/n): ")

    print()


def speise_auswaehlen(db, patient):
    # den fertigen Speiseplan von heute anzeigen, gefiltert nach Kostform und Allergien des Patienten
    print("--- Speise auswählen ---")

    heute = date.today().isoformat()

    # Speiseplan für heute laden, gefiltert nach Kostform und Allergien
    eintraege = db.ladeSpeiseplanFuerPatient(patient.patientID, heute)

    # wenn keine passenden Einträge vorhanden sind, kann man nichts auswählen
    if len(eintraege) == 0:
        print("Es sind heute keine passenden Gerichte im Speiseplan.\n")
        return None

    # Speiseplan-Einträge nummeriert anzeigen – statt Mahlzeit jetzt die Kategorie,

    print(f"Speiseplan für heute ({heute}):")
    for nummer, eintrag in enumerate(eintraege, start=1):
        print(f"  {nummer}. {eintrag.kategorie}: {eintrag.gerichtName} – {eintrag.beschreibung}")

    # auf eine gültige Eingabe warten
    while True:
        auswahl = input("Bitte die Nummer deiner Speise eingeben: ")

        # prüfen, ob die Zahl im gültigen Bereich liegt
        if auswahl.isdigit() and 1 <= int(auswahl) <= len(eintraege):
            # gewählten Eintrag zurückgeben (minus 1, weil Listen bei 0 beginnen)
            gewaehlter_eintrag = eintraege[int(auswahl) - 1]
            print(f"Du hast '{gewaehlter_eintrag.gerichtName}' ({gewaehlter_eintrag.mahlzeitTyp}) ausgewählt.\n")
            return gewaehlter_eintrag

        print("Ungültige Auswahl, bitte erneut versuchen.")


def bestellung_abschicken(db, patient, eintrag):
    # die Bestellung direkt mit der speiseplanID speicghern

    print("--- Bestellung abschicken ---")

    # Bestellung in der Datenbank speichern
    db.insertBestellung(patient.patientID, eintrag.speiseplanID)

    print(f"Deine Bestellung wurde gespeichert: '{eintrag.gerichtName}' für {eintrag.mahlzeitTyp} am {eintrag.datum}.\n")


def hauptprogramm():
    # Programm starten und Verbindung mit der Datenbank herstellen
    db = DSpPDatenbank()

    # Testdaten anlegen, damit das Programm direkt ausprobiert werden kann
    beispiel_patienten_anlegen(db)
    beispiel_gerichte_anlegen(db)
    beispiel_speiseplan_anlegen(db)  # festen Speiseplan für heute anlegen

    print("===== Willkommen bei der Digitalen Speiseplanung (DSpP) =====\n")

    # Schleife ,so lange versuchen, bis der Login klappt oder der Patient abbricht
    patient = None
    while patient is None:
        patient = patient_einloggen(db)

        if patient is None:
            erneut = input("Erneut versuchen? (j/n): ")
            if erneut.strip().lower() != "j":
                db.schliessen()
                print("Programm wurde beendet.")
                return
            print()

    # bisherige Bestellungen anzeigen
    bestellungen_anzeigen(db, patient)

    # Allergien des Patienten erfassen
    allergien_erfassen(db, patient)

    # Patient kann eine oder mehrere Speisen bestellen
    noch_eine_bestellung = "j"
    while noch_eine_bestellung.strip().lower() == "j":
        eintrag = speise_auswaehlen(db, patient)

        # Bestellung abschicken, wenn ein Eintrag ausgewählt wurde
        if eintrag is not None:
            bestellung_abschicken(db, patient, eintrag)

        noch_eine_bestellung = input("Möchtest du noch eine Bestellung aufgeben? (j/n): ")

    # Datenbankverbindung schließen, wenn alles fertig ist
    db.schliessen()
    print("\nVielen Dank! Das Programm wird beendet.")


# Hier startet das Programm – aber nur, wenn diese Datei direkt ausgeführt wird
if __name__ == "__main__":
    hauptprogramm()
