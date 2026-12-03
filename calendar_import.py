# ==========================================================
# IMPORTS
# ==========================================================

from datetime import datetime
import sqlite3

from config import DATABASE


# ==========================================================
# CONNEXION SQLITE
# ==========================================================

def get_connection():

    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row

    return conn

# ==========================================================
# ENREGISTRER UN ÉVÉNEMENT IMPORTÉ
# ==========================================================

def save_imported_event(
    famille_id,
    membre_id,
    titre,
    description,
    date,
    heure,
    calendrier,
    type_agenda="legacy",
    created_by_admin_id=None,
    created_by_membre_id=None,
    recurrence_series_id=None,
    recurrence_index=0
):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO evenements (
            famille_id,
            membre_id,
            titre,
            description,
            date,
            heure,
            calendrier,
            rappel,
            type_agenda,
            created_by_admin_id,
            created_by_membre_id,
            recurrence_series_id,
            recurrence_index,
            statut_validation,
            valide_par_admin_id,
            valide_par_membre_id,
            concerne_admin
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        famille_id,
        membre_id,
        titre,
        description,
        date,
        heure,
        calendrier,
        1,
        type_agenda,
        created_by_admin_id,
        created_by_membre_id,
        recurrence_series_id,
        recurrence_index,
        "accepte",
        created_by_admin_id,
        created_by_membre_id,
        1 if created_by_admin_id is not None else 0
    ))

    conn.commit()
    conn.close()


# ==========================================================
# VÉRIFIER SI L'ÉVÉNEMENT EXISTE DÉJÀ
# ==========================================================


def event_exists(
    famille_id,
    membre_id,
    titre,
    date,
    heure,
    calendrier,
    type_agenda="legacy"
):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id
        FROM evenements
        WHERE famille_id = ?
        AND membre_id IS ?
        AND titre = ?
        AND date = ?
        AND heure = ?
        AND calendrier = ?
        AND type_agenda = ?
    """, (
        famille_id,
        membre_id,
        titre,
        date,
        heure,
        calendrier,
        type_agenda
    ))

    result = cursor.fetchone()

    conn.close()

    return result is not None

def update_imported_event_recurrence(
    famille_id, membre_id, titre, date, heure, calendrier, type_agenda,
    recurrence_series_id, recurrence_index
):
    """Ajoute les métadonnées de série à un événement Google déjà importé."""
    if not recurrence_series_id:
        return False
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE evenements
        SET recurrence_series_id = ?, recurrence_index = ?
        WHERE id = (
            SELECT id FROM evenements
            WHERE famille_id = ? AND membre_id IS ?
              AND titre = ? AND date = ? AND heure = ?
              AND calendrier = ? AND type_agenda = ?
            ORDER BY id LIMIT 1
        )
        AND (recurrence_series_id IS NULL OR recurrence_series_id = '')
    """, (
        recurrence_series_id, recurrence_index,
        famille_id, membre_id, titre, date, heure, calendrier, type_agenda
    ))
    changed = cursor.rowcount > 0
    conn.commit()
    conn.close()
    return changed


# ==========================================================
# IMPORTER UNE LISTE D'ÉVÉNEMENTS
# ==========================================================

def import_events(
    events,
    famille_id,
    membre_id,
    calendrier,
    type_agenda="legacy",
    created_by_admin_id=None,
    created_by_membre_id=None
):
    """
    Importe une liste d'événements sans doublons visibles
    selon famille, membre, titre, date, heure et agenda.
    """
    imported = 0
    skipped = 0

    for event in events:
        titre = event.get("titre") or "Sans titre"
        description = event.get("description") or ""
        date = event.get("date")
        heure = event.get("heure") or ""

        if not date:
            skipped += 1
            continue

        recurrence_series_id = event.get("recurrence_series_id")
        recurrence_index = int(event.get("recurrence_index") or 0)

        if event_exists(
            famille_id, membre_id, titre, date, heure, calendrier,
            type_agenda
        ):
            # Un import précédent peut avoir enregistré les occurrences sans
            # leur série. On complète alors les métadonnées sans dupliquer.
            update_imported_event_recurrence(
                famille_id, membre_id, titre, date, heure, calendrier,
                type_agenda, recurrence_series_id, recurrence_index
            )
            skipped += 1
            continue

        save_imported_event(
            famille_id=famille_id,
            membre_id=membre_id,
            titre=titre,
            description=description,
            date=date,
            heure=heure,
            calendrier=calendrier,
            type_agenda=type_agenda,
            created_by_admin_id=created_by_admin_id,
            created_by_membre_id=created_by_membre_id,
            recurrence_series_id=recurrence_series_id,
            recurrence_index=recurrence_index
        )
        imported += 1

    return {"imported": imported, "skipped": skipped}


# ==========================================================
# SUPPRIMER LES ÉVÉNEMENTS D'UN AGENDA IMPORTÉ
# ==========================================================

def delete_imported_events(
    famille_id,
    membre_id,
    calendrier
):
    """
    Supprime tous les événements importés
    depuis un agenda spécifique.
    """

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM evenements
        WHERE famille_id = ?
        AND membre_id IS ?
        AND calendrier = ?
    """, (
        famille_id,
        membre_id,
        calendrier
    ))

    deleted = cursor.rowcount

    conn.commit()
    conn.close()

    return deleted

# ==========================================================
# LISTE DES AGENDAS IMPORTÉS
# ==========================================================

def get_imported_calendars(
    famille_id,
    membre_id
):
    """
    Retourne la liste des agendas externes
    déjà importés pour un membre.
    """

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT DISTINCT calendrier
        FROM evenements
        WHERE famille_id = ?
        AND membre_id IS ?
        ORDER BY calendrier
    """, (
        famille_id,
        membre_id
    ))

    calendars = [
        row["calendrier"]
        for row in cursor.fetchall()
    ]

    conn.close()

    return calendars

# ==========================================================
# NOMBRE D'ÉVÉNEMENTS IMPORTÉS PAR AGENDA
# ==========================================================

def count_imported_events(
    famille_id,
    membre_id,
    calendrier
):
    """
    Retourne le nombre d'événements importés
    pour un agenda donné.
    """

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM evenements
        WHERE famille_id = ?
        AND membre_id IS ?
        AND calendrier = ?
    """, (
        famille_id,
        membre_id,
        calendrier
    ))

    total = cursor.fetchone()["total"]

    conn.close()

    return total

# ==========================================================
# RÉINITIALISER UNE SYNCHRONISATION
# ==========================================================

def reset_calendar_import(
    famille_id,
    membre_id,
    calendrier
):
    """
    Supprime tous les événements importés
    d'un agenda afin de permettre
    une nouvelle synchronisation complète.
    """

    deleted = delete_imported_events(
        famille_id,
        membre_id,
        calendrier
    )

    return {
        "success": True,
        "deleted": deleted
    }

# ==========================================================
# STATISTIQUES DES IMPORTS
# ==========================================================

def get_import_statistics(
    famille_id,
    membre_id
):
    """
    Retourne les statistiques des agendas importés
    pour un membre.
    """

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            calendrier,
            COUNT(*) AS total
        FROM evenements
        WHERE famille_id = ?
        AND membre_id IS ?
        GROUP BY calendrier
        ORDER BY calendrier
    """, (
        famille_id,
        membre_id
    ))

    stats = []

    for row in cursor.fetchall():

        stats.append({
            "calendrier": row["calendrier"],
            "total": row["total"]
        })

    conn.close()

    return stats

# ==========================================================
# VÉRIFIER SI UN AGENDA EST DÉJÀ CONNECTÉ
# ==========================================================

def is_calendar_connected(
    famille_id,
    membre_id,
    calendrier
):
    """
    Vérifie si un agenda externe est déjà
    synchronisé pour ce membre.
    """

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM evenements
        WHERE famille_id = ?
        AND membre_id IS ?
        AND calendrier = ?
    """, (
        famille_id,
        membre_id,
        calendrier
    ))

    connected = cursor.fetchone()["total"] > 0

    conn.close()

    return connected

