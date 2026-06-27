import sqlite3

#die Tabellen-Struktur für die Datenbank

_SQL_CREATE_PATIENTEN = '''
CREATE TABLE IF NOT EXISTS patienten (
    patientID     INTEGER PRIMARY KEY AUTOINCREMENT,
    name          TEXT NOT NULL,
    geburtsdatum  TEXT,
    zimmernummer  TEXT,
    kostform      TEXT
)
'''

_SQL_CREATE_ALLERGIEN = '''
CREATE TABLE IF NOT EXISTS allergien (
    allergieID   INTEGER PRIMARY KEY AUTOINCREMENT,
    patientID    INTEGER,
    allergieTyp  TEXT,
    beschreibung TEXT,
    FOREIGN KEY (patientID) REFERENCES patienten(patientID)
)
'''

_SQL_CREATE_GERICHTE = '''
CREATE TABLE IF NOT EXISTS gerichte (
    gerichtID     INTEGER PRIMARY KEY AUTOINCREMENT,
    name          TEXT NOT NULL,
    beschreibung  TEXT,
    vegetarisch   INTEGER DEFAULT 0,
    inhaltsstoffe TEXT,
    kategorie     TEXT
)
'''

_SQL_CREATE_SPEISEPLAN = '''
CREATE TABLE IF NOT EXISTS speiseplan (
    speiseplanID INTEGER PRIMARY KEY AUTOINCREMENT,
    datum        TEXT NOT NULL,
    mahlzeitTyp  TEXT NOT NULL,
    gerichtID    INTEGER,
    FOREIGN KEY (gerichtID) REFERENCES gerichte(gerichtID)
)
'''

_SQL_CREATE_BESTELLUNGEN = '''
CREATE TABLE IF NOT EXISTS bestellungen (
    bestellID        INTEGER PRIMARY KEY AUTOINCREMENT,
    patientID        INTEGER,
    speiseplanID     INTEGER,
    bestellDatum     TEXT,
    status           TEXT DEFAULT 'offen',
    bestellzeitpunkt TEXT,
    FOREIGN KEY (patientID)   REFERENCES patienten(patientID),
    FOREIGN KEY (speiseplanID) REFERENCES speiseplan(speiseplanID)
)
'''

# SQL-Befehle für Patienten

_SQL_ALL_PATIENTEN = 'SELECT * FROM patienten'
_SQL_PATIENT_BY_ID = 'SELECT * FROM patienten WHERE patientID = ?'

_SQL_INSERT_PATIENT = '''
INSERT INTO patienten (name, geburtsdatum, zimmernummer, kostform)
VALUES (?, ?, ?, ?)
'''

_SQL_DELETE_PATIENT = 'DELETE FROM patienten WHERE patientID = ?'

# SQL-Befehle für Allergien

_SQL_ALL_ALLERGIEN_PAT = 'SELECT * FROM allergien WHERE patientID = ?'

_SQL_INSERT_ALLERGIE = '''
INSERT INTO allergien (patientID, allergieTyp, beschreibung)
VALUES (?, ?, ?)
'''

_SQL_DELETE_ALLERGIE = 'DELETE FROM allergien WHERE allergieID = ?'

# SQL-Befehle für Gerichte

_SQL_ALL_GERICHTE = 'SELECT * FROM gerichte'

_SQL_INSERT_GERICHT = '''
INSERT INTO gerichte (name, beschreibung, vegetarisch, inhaltsstoffe, kategorie)
VALUES (?, ?, ?, ?, ?)
'''

# SQL-Befehle für den Speiseplan

# Alle Speiseplan-Einträge laden – ich hole dabei auch alle Gericht-Details dazu
_SQL_ALL_SPEISEPLAN = '''
SELECT s.speiseplanID, s.datum, s.mahlzeitTyp,
       g.gerichtID, g.name, g.beschreibung, g.vegetarisch, g.inhaltsstoffe, g.kategorie
FROM speiseplan s
JOIN gerichte g ON s.gerichtID = g.gerichtID
ORDER BY s.datum, s.mahlzeitTyp
'''

# die Einträge für ein bestimmtes Datum laden
_SQL_SPEISEPLAN_NACH_DATUM = '''
SELECT s.speiseplanID, s.datum, s.mahlzeitTyp,
       g.gerichtID, g.name, g.beschreibung, g.vegetarisch, g.inhaltsstoffe, g.kategorie
FROM speiseplan s
JOIN gerichte g ON s.gerichtID = g.gerichtID
WHERE s.datum = ?
ORDER BY s.mahlzeitTyp
'''

_SQL_INSERT_SPEISEPLAN = '''
INSERT INTO speiseplan (datum, mahlzeitTyp, gerichtID)
VALUES (?, ?, ?)
'''

# SQL-Befehle für Bestellungen

_SQL_ALL_BESTELLUNGEN = '''
SELECT b.bestellID, p.name, g.name, s.datum, s.mahlzeitTyp, b.status
FROM bestellungen b
JOIN patienten p  ON b.patientID    = p.patientID
JOIN speiseplan s ON b.speiseplanID = s.speiseplanID
JOIN gerichte g   ON s.gerichtID    = g.gerichtID
ORDER BY b.bestellzeitpunkt DESC
'''

_SQL_BESTELLUNGEN_PAT = '''
SELECT b.bestellID, p.name, g.name, s.datum, s.mahlzeitTyp, b.status
FROM bestellungen b
JOIN patienten p  ON b.patientID    = p.patientID
JOIN speiseplan s ON b.speiseplanID = s.speiseplanID
JOIN gerichte g   ON s.gerichtID    = g.gerichtID
WHERE b.patientID = ?
ORDER BY b.bestellzeitpunkt DESC
'''

_SQL_INSERT_BESTELLUNG = '''
INSERT INTO bestellungen (patientID, speiseplanID, bestellDatum, status, bestellzeitpunkt)
VALUES (?, ?, date("now"), 'offen', datetime("now"))
'''

_SQL_UPDATE_BESTELLUNG_STATUS = 'UPDATE bestellungen SET status = ? WHERE bestellID = ?'


# jede Klasse steht für einen Datensatz in der Datenbank

class Patient:
    # Patient hat eine ID, einen Namen, ein Geburtsdatum, eine Zimmernummer und eine Kostform
    def __init__(self, patientID, name, geburtsdatum, zimmernummer, kostform):
        self.patientID    = patientID
        self.name         = name
        self.geburtsdatum = geburtsdatum
        self.zimmernummer = zimmernummer
        self.kostform     = kostform

class Allergie:
    # Eine Allergie gehört zu einem Patienten und hat einen Typ und eine Beschreibung
    def __init__(self, allergieID, patientID, allergieTyp, beschreibung):
        self.allergieID   = allergieID
        self.patientID    = patientID
        self.allergieTyp  = allergieTyp
        self.beschreibung = beschreibung

class Gericht:
    # Gericht hat einen Namen, eine Beschreibung, ein Vegetarisch-Flag, Inhaltsstoffe und eine Kategorie
    def __init__(self, gerichtID, name, beschreibung, vegetarisch, inhaltsstoffe, kategorie):
        self.gerichtID     = gerichtID
        self.name          = name
        self.beschreibung  = beschreibung
        self.vegetarisch   = vegetarisch
        self.inhaltsstoffe = inhaltsstoffe
        self.kategorie     = kategorie

class SpeiseplanEintrag:

    # man kann den Speiseplan direkt filtern kann (nach Kostform und Allergien)
    def __init__(self, speiseplanID, datum, mahlzeitTyp, gerichtID, gerichtName,
                 beschreibung, vegetarisch, inhaltsstoffe, kategorie):
        self.speiseplanID  = speiseplanID
        self.datum         = datum
        self.mahlzeitTyp   = mahlzeitTyp
        self.gerichtID     = gerichtID
        self.gerichtName   = gerichtName
        self.beschreibung  = beschreibung
        self.vegetarisch   = vegetarisch
        self.inhaltsstoffe = inhaltsstoffe
        self.kategorie     = kategorie

class Bestellung:
    # Bestellung speichert, wer was wann bestellt hat und welchen Status sie hat
    def __init__(self, bestellID, patientName, gerichtName, datum, mahlzeitTyp, status):
        self.bestellID   = bestellID
        self.patientName = patientName
        self.gerichtName = gerichtName
        self.datum       = datum
        self.mahlzeitTyp = mahlzeitTyp
        self.status      = status


# Hauptklasse, die alles rund um die Datenbank verwaltet
class DSpPDatenbank:

    def __init__(self):
        # verbindung mit der Datenbank – falls die Datei noch nicht existiert, wird sie neu angelegt
        self.connection = sqlite3.connect("dspp.db")

        # alle Tabellen , falls sie noch nicht vorhanden sind
        cursor = self.connection.cursor()
        cursor.execute(_SQL_CREATE_PATIENTEN)
        cursor.execute(_SQL_CREATE_ALLERGIEN)
        cursor.execute(_SQL_CREATE_GERICHTE)
        cursor.execute(_SQL_CREATE_SPEISEPLAN)
        cursor.execute(_SQL_CREATE_BESTELLUNGEN)
        self.connection.commit()
        cursor.close()

    # Patienten

    def ladePatienten(self):
        # alle Patienten aus der Datenbank auslesen
        cursor = self.connection.cursor()
        rows = cursor.execute(_SQL_ALL_PATIENTEN).fetchall()
        cursor.close()
        # jede Zeile aus der Datenbank wird in ein Patient-Objekt umgewandelt
        ergebnis = []
        for r in rows:
            ergebnis.append(Patient(*r))
        return ergebnis

    def insertPatient(self, name, geburtsdatum, zimmernummer, kostform):
        # einen neuen Patienten in die Datenbank einfügen
        cursor = self.connection.cursor()
        cursor.execute(_SQL_INSERT_PATIENT, (name, geburtsdatum, zimmernummer, kostform))
        self.connection.commit()
        cursor.close()

    def deletePatient(self, patientID):
        # einen Patienten anhand seiner ID löschen
        cursor = self.connection.cursor()
        cursor.execute(_SQL_DELETE_PATIENT, (patientID,))
        self.connection.commit()
        cursor.close()

    def ladePatientNachID(self, patientID):
        # einen Patienten anhand seiner Nummer suchen – gibt None zurück, wenn er nicht gefunden wird
        cursor = self.connection.cursor()
        row = cursor.execute(_SQL_PATIENT_BY_ID, (patientID,)).fetchone()
        cursor.close()
        if row is None:
            return None
        return Patient(*row)

    # Allergien

    def ladeAllergienFuerPatient(self, patientID):
        # alle Allergien, die bei einem bestimmten Patienten gespeichert sind
        cursor = self.connection.cursor()
        rows = cursor.execute(_SQL_ALL_ALLERGIEN_PAT, (patientID,)).fetchall()
        cursor.close()
        # jede Zeile wird in ein Allergie-Objekt umgewandelt
        ergebnis = []
        for r in rows:
            ergebnis.append(Allergie(r[0], r[1], r[2], r[3]))
        return ergebnis

    def insertAllergie(self, patientID, allergieTyp, beschreibung):
        # eine neue Allergie für einen Patienten in der Datenbank speichern
        cursor = self.connection.cursor()
        cursor.execute(_SQL_INSERT_ALLERGIE, (patientID, allergieTyp, beschreibung))
        self.connection.commit()
        cursor.close()

    def deleteAllergie(self, allergieID):
        # eine Allergie anhand ihrer ID löschen
        cursor = self.connection.cursor()
        cursor.execute(_SQL_DELETE_ALLERGIE, (allergieID,))
        self.connection.commit()
        cursor.close()

    # Gerichte

    def ladeGerichte(self):
        # alle Gerichte aus der Datenbank lesen
        cursor = self.connection.cursor()
        rows = cursor.execute(_SQL_ALL_GERICHTE).fetchall()
        cursor.close()
        # jede Zeile wird in ein Gericht-Objekt umgewandelt
        ergebnis = []
        for r in rows:
            ergebnis.append(Gericht(*r))
        return ergebnis

    def insertGericht(self, name, beschreibung, vegetarisch, inhaltsstoffe, kategorie):
        # ein neues Gericht in die Datenbank einfügen
        cursor = self.connection.cursor()
        cursor.execute(_SQL_INSERT_GERICHT, (name, beschreibung, vegetarisch, inhaltsstoffe, kategorie))
        self.connection.commit()
        cursor.close()

    # Speiseplan

    def ladeSpeiseplan(self):
        # den gesamten Speiseplan aus der Datenbank lesen
        cursor = self.connection.cursor()
        rows = cursor.execute(_SQL_ALL_SPEISEPLAN).fetchall()
        cursor.close()
        # jede Zeile wird in ein SpeiseplanEintrag-Objekt umgewandelt
        ergebnis = []
        for r in rows:
            ergebnis.append(SpeiseplanEintrag(*r))
        return ergebnis

    def ladeSpeiseplanFuerPatient(self, patientID, datum):
        # den Speiseplan für ein bestimmtes Datum laden und filter
        # nach Kostform und Allergien des Patienten
        cursor = self.connection.cursor()
        patient_row = cursor.execute(_SQL_PATIENT_BY_ID, (patientID,)).fetchone()
        allergien   = cursor.execute(_SQL_ALL_ALLERGIEN_PAT, (patientID,)).fetchall()
        eintraege   = cursor.execute(_SQL_SPEISEPLAN_NACH_DATUM, (datum,)).fetchall()
        cursor.close()

        # die Kostform des Patienten auslesen (z.B. vegetarisch oder normal)
        # patient_row[4] ist die fünfte Spalte der Patienten-Tabelle: kostform
        kostform = patient_row[4] if patient_row else None

        # alle Allergene des Patienten in einer Liste sammeln (kleingeschrieben zum Vergleichen)
        allergieTypen = []
        for a in allergien:
            # a[2] ist die Spalte "allergieTyp" in der Allergien-Tabelle
            if a[2]:
                allergieTypen.append(a[2].strip().lower())

        passende = []
        for r in eintraege:
            eintrag = SpeiseplanEintrag(*r)

            # alle Inhaltsstoffe dieses Gerichts in eine Liste schreiben
            # inhaltsstoffe ist ein Text wie "gluten,ei,milch" – ich splitte ihn an den Kommas
            inhaltsstoffe = []
            for s in (eintrag.inhaltsstoffe or '').split(','):
                if s.strip():
                    inhaltsstoffe.append(s.strip().lower())

            # prüfen, ob ein Inhaltsstoff des Gerichts in der Allergie-Liste des Patienten vorkommt
            gefaehrlich = False
            for stoff in inhaltsstoffe:
                if stoff in allergieTypen:
                    gefaehrlich = True
            # wenn das Gericht ein Allergen enthält, überspringe es
            if gefaehrlich:
                continue

            # Kostform-Filter: hier vergleicht man den Text "vegetarisch"/"normal" mit dem
            # Integer-Flag vegetarisch (0 = nicht vegetarisch, 1 = vegetarisch)
            if kostform is not None and kostform.lower() == "vegetarisch":
                # vegetarischer Patient: nur Gerichte mit vegetarisch = 1 sind erlaubt
                if eintrag.vegetarisch != 1:
                    continue
            # wenn kostform "normal" ist: alle Gerichte sind erlaubt, auch vegetarische

            passende.append(eintrag)
        return passende

    def insertSpeiseplanEintrag(self, datum, mahlzeitTyp, gerichtID):
        # einen neuen Eintrag in den Speiseplan einfügen
        cursor = self.connection.cursor()
        cursor.execute(_SQL_INSERT_SPEISEPLAN, (datum, mahlzeitTyp, gerichtID))
        self.connection.commit()
        # die ID des neuen Eintrags merken– man braucht sie  für die Bestellung
        neue_id = cursor.lastrowid
        cursor.close()
        return neue_id

    # Bestellungen

    def ladeBestellungen(self):
        # alle Bestellungen aus der Datenbank lesen
        cursor = self.connection.cursor()
        rows = cursor.execute(_SQL_ALL_BESTELLUNGEN).fetchall()
        cursor.close()
        # jede Zeile wird in ein Bestellung-Objekt umgewandelt
        ergebnis = []
        for r in rows:
            ergebnis.append(Bestellung(r[0], r[1], r[2], r[3], r[4], r[5]))
        return ergebnis

    def ladeBestellungenFuerPatient(self, patientID):
        # alle Bestellungen eines einzelnen Patienten laden
        cursor = self.connection.cursor()
        rows = cursor.execute(_SQL_BESTELLUNGEN_PAT, (patientID,)).fetchall()
        cursor.close()
        # jede Zeile wird in ein Bestellung-Objekt umgewandelt
        ergebnis = []
        for r in rows:
            ergebnis.append(Bestellung(r[0], r[1], r[2], r[3], r[4], r[5]))
        return ergebnis

    def insertBestellung(self, patientID, speiseplanID):
        # eine neue Bestellung in der Datenbank speichern
        cursor = self.connection.cursor()
        cursor.execute(_SQL_INSERT_BESTELLUNG, (patientID, speiseplanID))
        self.connection.commit()
        cursor.close()

    def updateBestellungStatus(self, bestellID, status):
        # den Status einer Bestellung  ändern (offen auf geliefert)
        cursor = self.connection.cursor()
        cursor.execute(_SQL_UPDATE_BESTELLUNG_STATUS, (status, bestellID))
        self.connection.commit()
        cursor.close()

    def schliessen(self):
        # die Verbindung zur Datenbank wieder schlißen
        self.connection.close()
