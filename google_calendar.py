{% extends "base.html" %}

{% block content %}
<div class="calendar-page">
    <header class="calendar-header">
        <div>
            <h1>Mes agendas</h1>
            <p>Retrouvez vos rendez-vous dans vos deux agendas personnels.</p>
        </div>
        <a href="{{ url_for('add_event_page') }}" class="calendar-button">Ajouter un événement</a>
    </header>

    <section class="agenda-reminder-notifications" id="agenda-reminder-notifications" aria-label="Notifications de rappel" {% if not notifications_agenda %}hidden{% endif %}>
        <h3>Rappels de l'agenda</h3>
        <ul id="agenda-reminder-list">
            {% for notification in notifications_agenda %}
            <li><strong>{{ notification["titre"] }}</strong> <span>{{ notification["message"] }}</span></li>
            {% endfor %}
        </ul>
    </section>


    <div class="calendar-import-links" aria-label="Importer des événements">
        <span>Importer des événements depuis :</span>
        <a href="#google-import-panel" class="calendar-import-link" data-import-panel="google-import-panel">Google Agenda</a>
        <span class="calendar-import-separator">|</span>
        <a href="#apple-import-panel" class="calendar-import-link" data-import-panel="apple-import-panel">Apple / iCloud</a>
    </div>

    <section class="calendar-import-panel" id="google-import-panel" hidden>
        <button type="button" class="calendar-import-close" data-close-panel="google-import-panel" aria-label="Fermer">×</button>
        <h3>Google Agenda</h3>

        {% if google_connections %}
            <p>Comptes Google connectés :</p>
            <ul class="google-account-list">
                {% for account in google_connections %}
                <li>{{ account['google_email'] }}</li>
                {% endfor %}
            </ul>

            <form method="POST" action="{{ url_for('google_connect') }}" class="google-add-account-form">
                <label for="google_email">Ajouter un autre compte Google</label>
                <input type="email" id="google_email" name="google_email" autocomplete="email" placeholder="nouveau.compte@gmail.com" required>
                <button type="submit" class="calendar-button">Connecter un autre compte</button>
            </form>

            {% if google_error %}<p>{{ google_error }}</p>{% endif %}
            <form method="POST" action="{{ url_for('calendar_import') }}">
                <label for="google-connection-select">Compte Google à importer</label>
                <select id="google-connection-select" name="google_connection_id" onchange="window.location.href='{{ url_for('calendar') }}?google_account_id='+this.value">
                    {% for account in google_connections %}
                    <option value="{{ account['id'] }}" {% if account['id'] == google_connection_id %}selected{% endif %}>{{ account['google_email'] }}</option>
                    {% endfor %}
                </select>
                <label for="google-type-agenda">Importer dans</label>
                <select id="google-type-agenda" name="type_agenda">
                    <option value="perso">Mon agenda PERSO</option>
                    {% if afficher_pro %}<option value="pro">Mon agenda PRO</option>{% endif %}
                </select>
                <p>Sélectionnez jusqu'à deux agendas Google :</p>
                {% for google_cal in google_calendars %}
                <label class="calendar-checkbox">
                    <input type="checkbox" name="calendar_ids" value="{{ google_cal['id'] }}" {% if google_cal['principal'] %}checked{% endif %}>
                    {{ google_cal['nom'] or 'Agenda sans nom' }}{% if google_cal['principal'] %} (principal){% endif %}
                </label>
                {% else %}
                <p>Aucun agenda Google disponible pour ce compte.</p>
                {% endfor %}
                <button type="submit" class="calendar-button" {% if not google_calendars %}disabled{% endif %}>Importer les agendas sélectionnés</button>
            </form>
        {% else %}
            <p>Indiquez votre adresse Gmail pour continuer vers Google et autoriser l'import de vos événements.</p>
            <form method="POST" action="{{ url_for('google_connect') }}">
                <label for="google_email">Adresse e-mail Google</label>
                <input type="email" id="google_email" name="google_email" autocomplete="email" placeholder="exemple@gmail.com" required>
                <button type="submit" class="calendar-button">Continuer avec Google</button>
            </form>
            <p class="calendar-import-note">Votre mot de passe Google sera saisi uniquement sur le site officiel de Google.</p>
        {% endif %}
    </section>

    <section class="calendar-import-panel" id="apple-import-panel" hidden>
        <button type="button" class="calendar-import-close" data-close-panel="apple-import-panel" aria-label="Fermer">×</button>
        <h3>Apple / iCloud</h3>
        <p>Apple nécessite un mot de passe spécifique d’application. Il n'est pas enregistré dans Dis-moi tout.</p>
        <p>
            <a href="https://account.apple.com/" class="calendar-button"
               target="_blank" rel="noopener noreferrer">
                Créer mon mot de passe Apple
            </a>
        </p>
        <p class="calendar-import-note">Après avoir créé votre mot de passe spécifique sur le site Apple, revenez ici pour le saisir.</p>
        <form method="POST" action="{{ url_for('apple_import') }}">
            <label for="apple_id">Identifiant Apple</label>
            <input type="email" id="apple_id" name="apple_id" autocomplete="username" required>
            <label for="apple_app_password">Mot de passe spécifique d’application</label>
            <input type="password" id="apple_app_password" name="apple_app_password" autocomplete="off" required>
            <label for="apple-type-agenda">Importer dans</label>
            <select id="apple-type-agenda" name="type_agenda">
                <option value="perso">Mon agenda PERSO</option>
                {% if afficher_pro %}<option value="pro">Mon agenda PRO</option>{% endif %}
            </select>
            <button type="submit" class="calendar-button">Connecter et importer Apple</button>
        </form>
    </section>

    <section class="calendar-switcher" aria-label="Choisir un agenda">
        <button type="button" class="agenda-tab {% if active_agenda != 'pro' %}active{% endif %}" data-agenda="perso">AGENDA PERSO</button>
        {% if afficher_pro %}
        <button type="button" class="agenda-tab {% if active_agenda == 'pro' %}active{% endif %}" data-agenda="pro">AGENDA PRO</button>
        {% endif %}
    </section>

        {% if propositions %}
    <section class="calendar-card proposals-card">
        <h2>Demandes d'ajout à valider</h2>
        <p>Ces événements ne seront ajoutés à votre agenda que si vous les acceptez.</p>
        {% for proposition in propositions %}
        <article class="proposal-item">
            <div class="proposal-details">
                <h3>{{ proposition['titre'] }}</h3>
                <p><strong>Proposé par :</strong> {{ proposition['proposeur'] or 'Un membre de la famille' }}</p>
                <p><strong>Date :</strong> {{ proposition['date'] }}{% if proposition['heure'] %} à {{ proposition['heure'] }}{% endif %}</p>
                {% if proposition['description'] %}<p>{{ proposition['description'] }}</p>{% endif %}
                <p><strong>Agenda :</strong> {{ 'PRO' if proposition['type_agenda'].endswith('_pro') else 'PERSO' }}</p>
            </div>
            <div class="proposal-actions">
                <form method="POST" action="{{ url_for('validate_event', event_id=proposition['id']) }}">
                    <button type="submit" class="calendar-button">Accepter</button>
                </form>
                <form method="POST" action="{{ url_for('refuse_event', event_id=proposition['id']) }}" onsubmit="return confirm('Refuser cette proposition ? Rien ne sera ajouté à votre agenda.');">
                    <button type="submit" class="calendar-delete">Refuser</button>
                </form>
            </div>
        </article>
        {% endfor %}
    </section>
    {% endif %}

    <section class="calendar-view-card" id="calendar-view-card">
        <div class="calendar-toolbar">
            <div class="calendar-toolbar-left">
                <button type="button" id="calendar-prev" class="calendar-button calendar-small">‹</button>
                <button type="button" id="calendar-today" class="calendar-button calendar-small">Suivant</button>
                <button type="button" id="calendar-next" class="calendar-button calendar-small">›</button>
                <h2 id="calendar-period-title"></h2>
            </div>
            <label class="view-picker">
                Affichage
                <select id="calendar-view">
                    <option value="month" {% if calendar_view == 'month' %}selected{% endif %}>Mois</option>
                    <option value="week" {% if calendar_view == 'week' %}selected{% endif %}>Semaine</option>
                    <option value="day" {% if calendar_view == 'day' %}selected{% endif %}>Jour</option>
                </select>
            </label>
        </div>
        <div class="calendar-agenda-list" id="calendar-agenda-list" aria-live="polite"></div>
        <p class="calendar-legend">
            <span><i class="legend-dot" style="background:#4f8fc9"></i> Bleu</span>
            <span><i class="legend-dot" style="background:#A52D68"></i> Fuchsia</span>
            <span><i class="legend-dot" style="background:#54a66b"></i> Vert</span>
            <span><i class="legend-dot" style="background:#e2a43b"></i> Doré</span>
        </p>
    </section>




    {% if not est_admin %}
    <section class="member-account-delete" id="delete-account">
        <a href="#delete-account-form" class="member-delete-link">Supprimer mon compte</a>
        <form id="delete-account-form" method="POST"
              action="{{ url_for('delete_account') }}"
              onsubmit="return confirm('Confirmez-vous la suppression définitive de votre compte et de vos données ? Cette action est irréversible.');">
            <label for="delete-account-confirmation">Pour confirmer, saisissez SUPPRIMER :</label>
            <input id="delete-account-confirmation" name="confirmation"
                   type="text" autocomplete="off" required>
            <button type="submit" class="calendar-delete">Confirmer la suppression de mon compte</button>
        </form>
    </section>
    {% endif %}
</div>

<dialog id="calendar-event-dialog" class="calendar-event-dialog">
    <form id="calendar-edit-form" method="POST">
        <input type="hidden" name="return_agenda" id="edit-return-agenda" value="{{ active_agenda }}">
        <input type="hidden" name="return_view" id="edit-return-view" value="{{ calendar_view }}">
        <h2>Modifier l'événement</h2>
        <label for="event-edit-title">Titre</label>
        <input id="event-edit-title" name="titre" type="text" required>
        <label for="event-edit-description">Description</label>
        <textarea id="event-edit-description" name="description" rows="3"></textarea>
        <label for="event-edit-date">Du</label>
        <input id="event-edit-date" name="date" type="date" required>
        <label for="event-edit-date-fin">Au</label>
        <input id="event-edit-date-fin" name="date_fin" type="date" required>
        <label for="event-edit-time">Heure</label>
        <input id="event-edit-time" name="heure" type="time">
        <label for="event-edit-color">Couleur de l'événement</label>
        <select id="event-edit-color" name="couleur_evenement">
            <option value="#4f8fc9">Bleu</option>
            <option value="#A52D68">Fuchsia</option>
            <option value="#54a66b">Vert</option>
            <option value="#e2a43b">Doré</option>
        </select>
        <div class="calendar-reminder-block">
            <label class="calendar-checkbox" for="event-edit-rappel"><input type="checkbox" id="event-edit-rappel" name="rappel" value="oui"> Activer un rappel</label>
            <div id="event-edit-rappel-container" hidden>
                <label for="event-edit-rappel-delai">Quand souhaitez-vous recevoir le rappel ?</label>
                <select id="event-edit-rappel-delai" name="rappel_delai_minutes">
                    <option value="60">1 heure avant</option>
                    <option value="1440">1 jour avant</option>
                    <option value="21600">15 jours avant</option>
                    <option value="43200">1 mois avant</option>
                </select>
            </div>
        </div>
        <div id="event-series-scope-container" hidden>
            <label for="event-series-scope">Appliquer la modification à</label>
            <select id="event-series-scope" name="series_scope">
                <option value="single" id="event-series-single">Uniquement cet événement</option>
                <option value="future" id="event-series-future">Cet événement et les suivants</option>
                <option value="all" id="event-series-all">Toute la série</option>
            </select>
        </div>
        <div class="calendar-event-dialog-actions">
            <button type="submit" class="calendar-button">Enregistrer</button>
            <button type="button" id="calendar-event-delete" class="calendar-delete">Supprimer</button>
            <button type="button" id="calendar-event-close" class="calendar-button">Fermer</button>
        </div>
    </form>
    <form id="calendar-delete-form" method="POST" hidden>
        <input type="hidden" name="return_agenda" id="delete-return-agenda" value="{{ active_agenda }}">
        <input type="hidden" name="return_view" id="delete-return-view" value="{{ calendar_view }}">
        <input type="hidden" name="series_scope" id="delete-series-scope" value="single">
    </form>
</dialog>

<style>
.calendar-page { max-width:1000px; margin:0 auto; padding:25px 15px; }
.calendar-header { margin-bottom:25px; display:flex; justify-content:space-between; align-items:center; gap:15px; }
.calendar-card, .calendar-view-card { background:var(--bleu-fonce,#17324d); color:white; padding:25px; border-radius:12px; margin-bottom:22px; }
.calendar-card h2,.calendar-card h3,.calendar-card p,.calendar-card label,.calendar-view-card h2 { color:white; }
.calendar-button { display:inline-block; background:#c5a15b; color:#172b40; padding:12px 20px; border:0; border-radius:7px; text-decoration:none; font-weight:bold; cursor:pointer; }
.calendar-button:hover { background:#dfbd78; }
.calendar-small { padding:8px 13px; }
.calendar-switcher { display:flex; gap:12px; margin:0 0 18px; }
.agenda-tab { flex:1; border:2px solid #A52D68; border-radius:10px; padding:15px; font-weight:bold; cursor:pointer; background:#A52D68; color:white; }
.agenda-tab[data-agenda="pro"] { background:#4f8fc9; border-color:#A52D68; }
.agenda-tab.active { outline:3px solid #c5a15b; outline-offset:2px; }
.calendar-view-card { background:#A52D68; }
.calendar-view-card.pro-mode { background:#4f8fc9; }

.calendar-agenda-list { display:flex; flex-direction:column; gap:9px; }
.agenda-date-group { margin:0; }
.agenda-date-heading {
    display:flex; align-items:center; justify-content:space-between; gap:12px;
    width:100%; border:0; border-radius:7px; padding:9px 13px;
    background:#17324d; color:#fff; font-weight:bold; text-align:left;
    cursor:pointer;
}
.agenda-date-heading:hover { background:#244b6d; }
.agenda-date-events { display:flex; flex-direction:column; gap:7px; padding:7px 0 3px; }
.agenda-event-row {
    display:flex; align-items:stretch; gap:0; width:100%; min-width:0;
    padding:0; border:1px solid rgba(23,50,77,.18); border-radius:8px;
    background:rgba(255,255,255,.96); color:#17324d; text-align:left;
    overflow:hidden; cursor:pointer;
}
.agenda-event-row:focus { outline:2px solid #c5a15b; outline-offset:2px; }
.agenda-event-color { flex:0 0 5px; width:5px; }
.agenda-event-time {
    flex:0 0 82px; display:flex; align-items:center; justify-content:center;
    padding:12px 8px; color:#17324d; font-weight:bold; border-right:1px solid #d8e0e8;
}
.agenda-event-content { min-width:0; flex:1; padding:10px 13px; }
.agenda-event-title { display:block; font-weight:bold; color:#17324d; }
.agenda-event-description { display:block; margin-top:3px; color:#52677a; font-size:13px; white-space:pre-wrap; overflow-wrap:anywhere; }
.agenda-no-events { padding:18px 12px; border-radius:8px; background:rgba(255,255,255,.92); color:#17324d; text-align:center; }
.agenda-date-add { font-size:12px; font-weight:normal; opacity:.85; white-space:nowrap; }

.calendar-toolbar,.calendar-toolbar-left { display:flex; align-items:center; gap:12px; flex-wrap:wrap; }
.calendar-toolbar { justify-content:space-between; margin-bottom:18px; }
.calendar-toolbar h2 { margin:0; }
.view-picker { display:flex; align-items:center; gap:8px; color:white; }
.view-picker select { padding:8px; border-radius:6px; border:1px solid #ccc; }
.calendar-weekdays,.calendar-grid { display:grid; grid-template-columns:repeat(7,minmax(0,1fr)); gap:5px; }
.calendar-weekdays span { text-align:center; font-weight:bold; padding:8px 2px; color:white; }
.calendar-day { min-height:88px; background:rgba(255,255,255,.94); color:#17324d; border-radius:6px; padding:7px; overflow:hidden; }
.calendar-day.outside { opacity:.48; }
.calendar-day.today { outline:3px solid #c5a15b; }
.calendar-day-number { font-weight:bold; margin-bottom:5px; }
.calendar-day-event { display:block; font-size:12px; line-height:1.3; color:white; padding:3px 5px; margin:3px 0; border-radius:4px; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }
.calendar-legend { display:flex; gap:16px; flex-wrap:wrap; margin:14px 0 0; }
.calendar-legend span { display:flex; align-items:center; gap:6px; color:white; }
.legend-dot { width:11px; height:11px; border-radius:50%; display:inline-block; }
.calendar-recurrence-field select,#recurrence_end { width:100%; box-sizing:border-box; padding:9px 11px; border:1px solid #ccc; border-radius:6px; margin-bottom:6px; }
#recurrence-end-container[hidden] { display:none !important; }
.calendar-form-grid { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:16px; margin:20px 0; }
.calendar-form-grid label,.calendar-description label { display:block; margin-bottom:7px; }
.calendar-form-grid input,.calendar-form-grid select,.calendar-description textarea,.event-actions input,.event-actions textarea,.event-actions select { width:100%; box-sizing:border-box; padding:11px; border:1px solid #ccc; border-radius:6px; margin-bottom:12px; }
.calendar-checkbox { display:flex; align-items:center; gap:10px; margin:15px 0; }
.calendar-checkbox input { width:auto; }
.voice-command { background:rgba(255,255,255,.88); color:#17324d; padding:14px; border-radius:8px; margin-bottom:16px; }
.voice-command h3,.voice-command p { color:#17324d; }
.event-item { display:flex; gap:13px; align-items:flex-start; padding:18px 0; border-bottom:1px solid rgba(255,255,255,.2); }
.event-item:last-child { border-bottom:none; }
.event-color { flex:0 0 10px; width:10px; min-height:55px; border-radius:6px; }
.event-details { flex:1; min-width:0; }
.event-item h3 { margin-top:0; }
.event-actions { display:flex; flex-wrap:wrap; align-items:flex-start; gap:15px; margin-top:12px; }
.event-actions details { flex:1; min-width:150px; }
.event-actions summary { cursor:pointer; color:#dfbd78; margin-bottom:12px; }
.event-actions form { margin-top:10px; }
.calendar-delete { background:#a94442; color:white; border:0; border-radius:6px; padding:10px 15px; cursor:pointer; }
.member-account-delete { margin:24px 0 10px; text-align:center; }
.member-delete-link { color:#a93226; font-weight:bold; text-decoration:underline; }
#delete-account-form { max-width:420px; margin:16px auto 0; text-align:left; }
#delete-account-form label { display:block; margin-bottom:7px; }
#delete-account-form input { width:100%; box-sizing:border-box; padding:10px; border:1px solid #bbb; border-radius:6px; margin-bottom:10px; }
.calendar-messages { margin-bottom:15px; }
.proposal-item { display:flex; justify-content:space-between; gap:18px; align-items:flex-start; padding:16px 0; border-bottom:1px solid rgba(255,255,255,.25); }
.proposal-item:last-child { border-bottom:0; }
.proposal-details { min-width:0; flex:1; }
.proposal-details h3 { margin:0 0 8px; }
.proposal-details p { margin:5px 0; }
.proposal-actions { display:flex; flex-wrap:wrap; gap:8px; }
.proposal-actions form { margin:0; }
.calendar-import-links { display:flex; align-items:center; justify-content:center; flex-wrap:wrap; gap:10px; margin:0 0 18px; padding:0; color:#17324d; font-size:15px; }
.calendar-import-link { color:#17324d; font-weight:bold; text-decoration:underline; text-decoration-color:#c5a15b; text-underline-offset:4px; cursor:pointer; }
.calendar-import-link:hover { color:#a8792f; }
.calendar-import-separator { color:#c5a15b; }
.calendar-import-panel { background:rgba(23,50,77,.08); border:1px solid rgba(23,50,77,.18); border-radius:8px; padding:16px 20px; margin:0 0 18px; color:#17324d; }
.calendar-import-panel[hidden] { display:none; }
.calendar-import-panel { position:relative; padding-top:42px; }
.calendar-import-close { position:absolute; top:10px; right:12px; width:34px; height:34px; border:0; border-radius:50%; background:#087bd5; color:#fff; font-size:26px; line-height:1; font-weight:bold; cursor:pointer; }
.google-account-list { margin:6px 0 16px; padding-left:22px; }
.google-account-list li { margin:5px 0; }
.google-add-account-form { padding:12px; margin:12px 0 18px; background:rgba(255,255,255,.72); border-radius:8px; }
.calendar-import-panel h3,.calendar-import-panel p,.calendar-import-panel label { color:#17324d; }
.calendar-import-panel form { max-width:560px; }
.calendar-import-panel input:not([type="checkbox"]),.calendar-import-panel select { width:100%; box-sizing:border-box; padding:10px; border:1px solid #b8cce0; border-radius:6px; margin:5px 0 12px; }
.calendar-import-panel .calendar-checkbox { justify-content:flex-start; }
.calendar-day-event { cursor:pointer; border:0; text-align:left; width:100%; }
.calendar-day-event:focus { outline:2px solid #c5a15b; outline-offset:2px; }
.calendar-event-dialog { width:min(520px,calc(100% - 32px)); border:0; border-radius:12px; padding:22px; color:#17324d; box-shadow:0 12px 40px rgba(0,0,0,.3); }
.calendar-event-dialog::backdrop { background:rgba(0,0,0,.55); }
.calendar-event-dialog h2 { margin-top:0; }
.calendar-event-dialog label { display:block; margin:12px 0 5px; font-weight:bold; }
.calendar-event-dialog input,.calendar-event-dialog textarea { width:100%; box-sizing:border-box; padding:10px; border:1px solid #b8cce0; border-radius:6px; }
.calendar-event-dialog-actions { display:flex; flex-wrap:wrap; gap:8px; margin-top:18px; }
/* ORDINATEUR — calendrier légèrement plus compact pour mieux voir les semaines */
@media (min-width: 651px) {
 .calendar-page { padding:10px 15px 25px; }
 .calendar-header { margin-bottom:12px; gap:12px; }
 .calendar-header h1 { font-size:28px; margin:0 0 6px; }
 .calendar-header p { font-size:14px; margin:0; }
 .calendar-messages { margin-bottom:8px; font-size:14px; }
 .calendar-import-links { font-size:14px; gap:8px; margin-bottom:12px; }
 .calendar-button { padding:9px 15px; font-size:14px; }
 .calendar-small { padding:6px 10px; font-size:13px; }
 .calendar-switcher { gap:10px; margin:0 0 13px; }
 .agenda-tab { padding:11px 12px; font-size:14px; }
 .calendar-view-card { padding:16px; margin-bottom:18px; }
 .calendar-toolbar { margin-bottom:10px; gap:9px; }
 .calendar-toolbar-left { gap:9px; }
 .calendar-toolbar h2 { font-size:22px; }
 .view-picker { font-size:14px; }
 .view-picker select { padding:6px; font-size:14px; }
 .calendar-weekdays span { padding:5px 2px; font-size:14px; }
 .calendar-day { min-height:70px; padding:5px; }
 .calendar-day-number { margin-bottom:3px; font-size:13px; }
 .calendar-day-event { font-size:11px; line-height:1.2; padding:2px 4px; margin:2px 0; }
 .calendar-legend { font-size:12px; margin-top:10px; }
}

@media(max-width:650px) {
 .agenda-event-time { flex-basis:62px; padding:10px 5px; font-size:12px; }
 .agenda-event-content { padding:9px 10px; }
 .agenda-event-title { font-size:13px; }
 .agenda-event-description { font-size:12px; }
 .agenda-date-heading { padding:9px 10px; font-size:12px; }
 .agenda-date-add { font-size:10px; }
 .calendar-page { padding:15px 10px; }
 .calendar-card,.calendar-view-card { padding:18px; }
 .calendar-form-grid { grid-template-columns:1fr; }
 .calendar-day { min-height:65px; padding:4px; }
 .calendar-day-event { font-size:10px; }
 .calendar-toolbar { align-items:flex-start; }
 .event-item { flex-wrap:wrap; }
 .proposal-item { flex-direction:column; }
 .proposal-actions { width:100%; }
 .event-actions { width:100%; }
}


/* ======================================================
   MOBILE UNIQUEMENT — CALENDRIER PLUS LISIBLE ET COMPACT
   ====================================================== */
@media (max-width: 650px) {
    .calendar-page {
        padding: 7px 6px !important;
    }

    .calendar-header {
        gap: 7px !important;
        margin-bottom: 12px !important;
    }

    .calendar-header h1 {
        font-size: 21px !important;
        margin: 0 0 4px !important;
    }

    .calendar-header p {
        font-size: 12px !important;
        line-height: 1.3 !important;
        margin: 0 !important;
    }

    .calendar-header > .calendar-button {
        padding: 8px 11px !important;
        font-size: 12px !important;
    }

    .calendar-import-links {
        gap: 6px !important;
        margin: 0 0 11px !important;
        font-size: 12px !important;
    }

    .calendar-switcher {
        gap: 7px !important;
        margin-bottom: 11px !important;
    }

    .agenda-tab {
        padding: 10px 5px !important;
        font-size: 11px !important;
        border-width: 2px !important;
    }

    .calendar-view-card {
        padding: 10px 8px !important;
        margin-bottom: 14px !important;
        border-radius: 14px !important;
    }

    /* Première ligne : navigation. Deuxième ligne : mois et affichage. */
    .calendar-toolbar {
        display: grid !important;
        grid-template-columns: 38px minmax(0, 1fr) 38px !important;
        align-items: center !important;
        gap: 5px !important;
        margin-bottom: 7px !important;
    }

    .calendar-toolbar-left {
        display: contents !important;
    }

    #calendar-prev { grid-column: 1; grid-row: 1; }
    #calendar-today { grid-column: 2; grid-row: 1; justify-self: center; }
    #calendar-next { grid-column: 3; grid-row: 1; }

    .calendar-toolbar .calendar-small {
        min-width: 34px !important;
        padding: 6px 8px !important;
        font-size: 12px !important;
        line-height: 1.2 !important;
    }

    .calendar-toolbar h2 {
        grid-column: 1 / 3 !important;
        grid-row: 2 !important;
        font-size: 17px !important;
        line-height: 1.2 !important;
        margin: 3px 0 0 !important;
        white-space: normal !important;
    }

    .view-picker {
        grid-column: 3 !important;
        grid-row: 2 !important;
        display: flex !important;
        flex-direction: column !important;
        align-items: flex-end !important;
        gap: 2px !important;
        font-size: 10px !important;
        margin-top: 3px !important;
        white-space: nowrap !important;
    }

    .view-picker select {
        width: 78px !important;
        max-width: 78px !important;
        padding: 4px 3px !important;
        margin: 0 !important;
        font-size: 12px !important;
    }

    .calendar-weekdays, .calendar-grid {
        gap: 3px !important;
    }

    .calendar-weekdays span {
        padding: 5px 0 !important;
        font-size: 11px !important;
    }

    .calendar-day {
        min-height: 54px !important;
        padding: 4px 3px !important;
        border-radius: 5px !important;
    }

    .calendar-day-number {
        font-size: 11px !important;
        line-height: 1.1 !important;
        margin-bottom: 2px !important;
    }

    .calendar-day-event {
        font-size: 9px !important;
        line-height: 1.15 !important;
        padding: 2px !important;
        margin: 2px 0 !important;
    }

    .calendar-legend {
        justify-content: center !important;
        gap: 7px 10px !important;
        margin-top: 9px !important;
        font-size: 11px !important;
    }

    .legend-dot {
        width: 8px !important;
        height: 8px !important;
    }
}


.calendar-inline-add[hidden] { display:none; }
.calendar-inline-add { margin-top:0; }
.calendar-inline-add-header { display:flex; justify-content:space-between; align-items:center; gap:10px; }
.calendar-inline-add-header h2 { margin:0 0 10px; }
.calendar-inline-add .voice-command { background:rgba(255,255,255,.9); color:#17324d; padding:10px 13px; border-radius:8px; margin:8px 0 12px; }
.calendar-inline-add .voice-command h3,.calendar-inline-add .voice-command p { color:#17324d; margin:4px 0; }
.calendar-inline-add .calendar-form-grid { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:10px 16px; margin:12px 0; }
.calendar-inline-add .calendar-form-grid label,.calendar-inline-add .calendar-description label { display:block; margin:0 0 5px; color:white; }
.calendar-inline-add .calendar-form-grid input,.calendar-inline-add .calendar-form-grid select,.calendar-inline-add .calendar-description textarea,.calendar-inline-add #rappel-delai_minutes { width:100%; box-sizing:border-box; padding:9px; border:1px solid #b8cce0; border-radius:6px; margin:0 0 8px; }
.calendar-inline-add .destinataires-list { display:flex; flex-wrap:wrap; gap:6px 12px; }
.calendar-inline-add .destinataire-option,.calendar-inline-add .calendar-checkbox { color:white; display:flex; align-items:center; gap:6px; margin:5px 0; }
.calendar-inline-add .calendar-description textarea { min-height:55px; }
.calendar-inline-add #rappel-delai-container { max-width:360px; margin:5px 0 12px 26px; }
.calendar-inline-add #rappel-delai-container label { display:block; color:white; margin-bottom:5px; }
.calendar-day { cursor:pointer; }
.calendar-day:focus { outline:2px solid #c5a15b; outline-offset:2px; }
@media(max-width:650px) { .calendar-inline-add .calendar-form-grid { grid-template-columns:1fr; gap:5px; } .calendar-inline-add { padding:12px !important; } }


.voice-assistant { background:rgba(255,255,255,.92); color:#17324d; padding:10px 13px; border-radius:8px; margin:8px 0 12px; }
.voice-assistant h3,.voice-assistant h4,.voice-assistant p,.voice-assistant label { color:#17324d !important; }
.voice-assistant h3 { margin:2px 0 5px; } .voice-controls { display:flex; gap:8px; flex-wrap:wrap; }
.voice-preview { margin-top:10px; padding:10px; border:1px solid #c5a15b; border-radius:8px; background:#fff; }
.voice-preview[hidden] { display:none; } .voice-preview label { display:block; margin:7px 0 3px; font-weight:bold; }
.voice-preview input,.voice-preview textarea { width:100%; box-sizing:border-box; padding:8px; border:1px solid #bbb; border-radius:5px; color:#17324d; }
.voice-preview button { margin:8px 6px 0 0; padding:8px 12px; font-size:14px; }
.voice-transcript { font-size:13px; }


/* FINITION ÉLÉGANTE DES AGENDAS — styles limités à cette page */
html body .calendar-page .calendar-header h1 {
    color: #45647F !important;
    font-family: Georgia, "Times New Roman", serif;
    font-size: 30px !important;
    font-weight: 600;
    letter-spacing: .2px;
    margin: 0 0 5px !important;
}
html body .calendar-page .calendar-header p {
    color: #45647F !important;
}
html body .calendar-page .calendar-switcher {
    justify-content: center !important;
    gap: 14px !important;
    margin: 12px 0 16px !important;
}
html body .calendar-page .agenda-tab {
    flex: 0 1 245px !important;
    min-height: 39px !important;
    padding: 8px 18px !important;
    border: 1px solid #A52D68 !important;
    border-radius: 9px !important;
    box-shadow: 0 2px 6px rgba(36,73,103,.08);
    font-size: 14px !important;
    font-weight: 600 !important;
    letter-spacing: .25px;
    transition: background-color .18s ease, box-shadow .18s ease, transform .18s ease;
}
html body .calendar-page .agenda-tab[data-agenda="perso"] {
    background: #f8e3ed !important;
    color: #9f2f68 !important;
    border-color: #A52D68 !important;
}
html body .calendar-page .agenda-tab[data-agenda="pro"] {
    background: #e5f0fa !important;
    color: #315f86 !important;
    border-color: #7eadd5 !important;
}
html body .calendar-page .agenda-tab[data-agenda="perso"].active {
    background: #A52D68 !important;
    color: #ffffff !important;
    box-shadow: 0 3px 9px rgba(217,79,155,.22);
}
html body .calendar-page .agenda-tab[data-agenda="pro"].active {
    background: #4f8fc9 !important;
    color: #ffffff !important;
    border-color: #4f8fc9 !important;
    box-shadow: 0 3px 9px rgba(79,143,201,.22);
}
html body .calendar-page .agenda-tab.active {
    outline: 2px solid #c5a15b !important;
    outline-offset: 2px;
}
html body .calendar-page .agenda-tab:hover {
    transform: translateY(-1px);
}
html body .calendar-page .calendar-view-card {
    background: #f8e7ef !important;
    color: #244967 !important;
    border: 1px solid rgba(165,45,104,.12);
    border-radius: 15px !important;
    box-shadow: 0 5px 18px rgba(69,100,127,.09);
}
html body .calendar-page .calendar-view-card.pro-mode {
    background: #e8f1fa !important;
    border-color: rgba(79,143,201,.18);
}
html body .calendar-page .calendar-view-card h2,
html body .calendar-page .calendar-view-card .view-picker {
    color: #244967 !important;
}
html body .calendar-page .agenda-date-heading {
    background: #c9def0 !important;
    color: #244967 !important;
    border: 1px solid rgba(79,143,201,.18) !important;
    border-radius: 7px !important;
    padding: 9px 13px !important;
}
html body .calendar-page .agenda-event-row {
    border: 1px solid rgba(36,73,103,.12) !important;
    border-radius: 8px !important;
    box-shadow: 0 1px 3px rgba(36,73,103,.07);
    transition: filter .15s ease, transform .15s ease;
}
html body .calendar-page .agenda-event-row:hover {
    filter: brightness(.97);
    transform: translateY(-1px);
}
html body .calendar-page .agenda-no-events {
    background: rgba(255,255,255,.78) !important;
    color: #45647F !important;
}
@media (max-width: 650px) {
    html body .calendar-page .calendar-header h1 { font-size: 23px !important; }
    html body .calendar-page .calendar-switcher { gap: 8px !important; }
    html body .calendar-page .agenda-tab {
        flex: 1 1 0 !important;
        min-width: 0 !important;
        min-height: 36px !important;
        padding: 8px 5px !important;
        font-size: 11px !important;
    }
    html body .calendar-page .calendar-view-card { padding: 12px 9px !important; }
}



/* FINITION ÉLÉGANTE — AJUSTEMENTS DEMANDÉS (page agendas uniquement) */
.calendar-page .calendar-switcher {
    justify-content: center !important;
    align-items: center !important;
    gap: 12px !important;
    margin: 10px 0 15px !important;
}
.calendar-page .agenda-tab {
    flex: 0 1 215px !important;
    min-width: 0 !important;
    min-height: 34px !important;
    padding: 6px 13px !important;
    border-width: 1px !important;
    border-radius: 8px !important;
    font-size: 13px !important;
    letter-spacing: .2px !important;
    box-shadow: 0 1px 4px rgba(36,73,103,.08) !important;
}
.calendar-page .agenda-tab.active {
    outline: 1px solid #c5a15b !important;
    outline-offset: 2px !important;
}
.calendar-page .calendar-toolbar {
    position: relative !important;
    display: flex !important;
    justify-content: space-between !important;
    align-items: center !important;
    min-height: 42px !important;
}
.calendar-page .calendar-toolbar-left {
    display: flex !important;
    align-items: center !important;
    gap: 9px !important;
    flex: 1 1 auto !important;
}
.calendar-page .calendar-toolbar h2 {
    position: absolute !important;
    left: 50% !important;
    top: 50% !important;
    transform: translate(-50%, -50%) !important;
    width: max-content !important;
    max-width: calc(100% - 260px) !important;
    margin: 0 !important;
    text-align: center !important;
    font-size: 21px !important;
    line-height: 1.2 !important;
    pointer-events: none;
}
.calendar-page .view-picker {
    position: relative !important;
    z-index: 1 !important;
    flex: 0 0 auto !important;
}
.calendar-page .calendar-inline-add {
    max-width: 900px !important;
    margin: 0 auto 16px !important;
    padding: 15px 18px !important;
    border-radius: 13px !important;
}
.calendar-page .calendar-inline-add-header {
    margin-bottom: 7px !important;
}
.calendar-page .calendar-inline-add-header h2 {
    margin: 0 !important;
    font-size: 21px !important;
    letter-spacing: .1px;
}
.calendar-page .calendar-inline-add .voice-command {
    padding: 8px 11px !important;
    margin: 6px 0 9px !important;
    border: 1px solid rgba(36,73,103,.10);
}
.calendar-page .calendar-inline-add form#calendar-add-event-form {
    padding: 12px 14px !important;
    margin: 0 !important;
    border-radius: 10px !important;
}
.calendar-page .calendar-inline-add .calendar-form-grid {
    gap: 7px 13px !important;
    margin: 8px 0 !important;
}
.calendar-page .calendar-inline-add .calendar-form-grid label,
.calendar-page .calendar-inline-add .calendar-description label {
    margin-bottom: 3px !important;
    font-size: 13px !important;
}
.calendar-page .calendar-inline-add .calendar-form-grid input,
.calendar-page .calendar-inline-add .calendar-form-grid select,
.calendar-page .calendar-inline-add .calendar-description textarea,
.calendar-page .calendar-inline-add #rappel-delai_minutes {
    padding: 7px 9px !important;
    margin: 0 0 5px !important;
    min-height: 34px !important;
    border-radius: 6px !important;
}
.calendar-page .calendar-inline-add .calendar-description textarea {
    min-height: 44px !important;
    height: 44px !important;
}
.calendar-page .calendar-inline-add .destinataires-list {
    padding: 6px 9px !important;
    gap: 5px 11px !important;
}
.calendar-page .calendar-inline-add .calendar-checkbox,
.calendar-page .calendar-inline-add .destinataire-option {
    margin: 3px 0 !important;
}
.calendar-page .calendar-inline-add .calendar-reminder-block {
    margin: 6px 0 !important;
}
.calendar-page .calendar-inline-add .calendar-button {
    padding: 7px 12px !important;
    font-size: 13px !important;
    border-radius: 7px !important;
}
@media (max-width: 650px) {
    .calendar-page .agenda-tab {
        flex: 1 1 0 !important;
        min-height: 32px !important;
        padding: 6px 4px !important;
        font-size: 11px !important;
    }
    .calendar-page .calendar-toolbar {
        display: grid !important;
        grid-template-columns: 36px minmax(0,1fr) 36px !important;
        min-height: 0 !important;
    }
    .calendar-page .calendar-toolbar-left { display: contents !important; }
    .calendar-page #calendar-prev { grid-column:1; grid-row:1; }
    .calendar-page #calendar-today { grid-column:2; grid-row:1; justify-self:center; }
    .calendar-page #calendar-next { grid-column:3; grid-row:1; }
    .calendar-page .calendar-toolbar h2 {
        position: static !important;
        transform: none !important;
        grid-column: 1 / -1 !important;
        grid-row: 2 !important;
        justify-self: center !important;
        width: 100% !important;
        max-width: 100% !important;
        text-align: center !important;
        font-size: 17px !important;
        margin: 6px 0 3px !important;
    }
    .calendar-page .view-picker {
        grid-column: 1 / -1 !important;
        grid-row: 3 !important;
        justify-self: center !important;
        flex-direction: row !important;
        margin: 2px 0 4px !important;
    }
    .calendar-page .calendar-inline-add {
        padding: 10px 11px !important;
    }
    .calendar-page .calendar-inline-add form#calendar-add-event-form {
        padding: 9px 10px !important;
    }
}


/* CORRECTION CIBLEE — présentation des demandes d'ajout */
.proposals-card {
    display: block !important;
    width: 100%;
    box-sizing: border-box;
}
.proposals-card > h2,
.proposals-card > p {
    display: block;
    width: 100%;
}
.proposals-card .proposal-item {
    display: grid !important;
    grid-template-columns: minmax(0, 1fr) auto;
    align-items: center !important;
    column-gap: 22px;
    row-gap: 12px;
    width: 100%;
    min-width: 0;
    box-sizing: border-box;
}
.proposals-card .proposal-details {
    display: block !important;
    min-width: 0 !important;
    width: 100%;
    overflow-wrap: anywhere;
    word-break: normal;
}
.proposals-card .proposal-details h3 {
    max-width: 100%;
    overflow-wrap: anywhere;
    word-break: break-word;
    white-space: normal;
}
.proposals-card .proposal-details p {
    max-width: 100%;
    overflow-wrap: anywhere;
    white-space: normal;
}
.proposals-card .proposal-actions {
    display: flex !important;
    flex-direction: row;
    flex-wrap: nowrap;
    align-items: center;
    justify-content: flex-end;
    gap: 8px;
    width: auto !important;
    min-width: max-content;
}
.proposals-card .proposal-actions form {
    display: block !important;
    width: auto !important;
    margin: 0 !important;
    padding: 0 !important;
    background: transparent !important;
    border: 0 !important;
    box-shadow: none !important;
}
.proposals-card .proposal-actions button {
    display: inline-block;
    width: auto !important;
    min-width: 0;
    margin: 0 !important;
    padding: 9px 14px;
    white-space: nowrap;
}
@media (max-width: 650px) {
    .proposals-card .proposal-item {
        grid-template-columns: minmax(0, 1fr);
        row-gap: 10px;
    }
    .proposals-card .proposal-actions {
        justify-content: flex-start;
        flex-wrap: wrap;
        min-width: 0;
    }
}

</style>

<script>
document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll(".calendar-import-link").forEach(link => {
        link.addEventListener("click", function (event) {
            event.preventDefault();
            const targetId = this.dataset.importPanel;
            const target = document.getElementById(targetId);
            document.querySelectorAll(".calendar-import-panel").forEach(panel => {
                if (panel !== target) panel.hidden = true;
            });
            target.hidden = !target.hidden;
            if (!target.hidden) target.scrollIntoView({ behavior: "smooth", block: "nearest" });
        });
    });
    document.querySelectorAll("[data-close-panel]").forEach(button => {
        button.addEventListener("click", function () {
            const panel = document.getElementById(this.dataset.closePanel);
            if (panel) panel.hidden = true;
        });
    });

    // Après le retour OAuth Google, ouvrir automatiquement le formulaire
    // d'importation sans demander un second clic à l'utilisateur.
    const params = new URLSearchParams(window.location.search);
    if (params.get("google_import") === "1") {
        const googlePanel = document.getElementById("google-import-panel");
        if (googlePanel) {
            document.querySelectorAll(".calendar-import-panel").forEach(panel => {
                panel.hidden = panel !== googlePanel;
            });
            googlePanel.scrollIntoView({ behavior: "smooth", block: "nearest" });
        }
        params.delete("google_import");
        const cleanQuery = params.toString();
        const cleanUrl = window.location.pathname + (cleanQuery ? "?" + cleanQuery : "") + window.location.hash;
        window.history.replaceState({}, document.title, cleanUrl);
    }

    const events = [
        {% for evenement in evenements_perso %}
        {id: {{ evenement['id']|tojson }}, date: {{ evenement['date']|tojson }}, rangeStart: {{ (evenement.get('event_range_start') or evenement['date'])|tojson }}, rangeEnd: {{ (evenement.get('event_range_end') or evenement['date'])|tojson }}, title: {{ evenement['titre']|tojson }}, description: {{ (evenement['description'] or '')|tojson }}, reminder: {{ (evenement['rappel'] or 0)|tojson }}, reminderDelay: {{ (evenement['rappel_delai_minutes'] or 60)|tojson }}, time: {{ (evenement['heure'] or '')|tojson }}, endTime: {{ (evenement['heure_fin'] or '')|tojson }}, agenda: "perso", editable: {{ evenement['peut_gerer']|tojson }}, recurring: {{ ((evenement['recurrence_series_id'] is not none) or (evenement.get('recurrence_rule') not in (none, '')))|tojson }}, eventType: {{ (evenement['type_evenement'] or '')|tojson }}, sharedLabel: {{ (evenement.get('agenda_partage_libelle') or '')|tojson }}, color: {{ (('#A52D68' if (evenement['calendrier'] or '').lower() in ['#a52d68','#d94f9b'] else (evenement['calendrier'] or '').lower()) if (evenement['calendrier'] or '').lower() in ['#4f8fc9','#a52d68','#d94f9b','#54a66b','#e2a43b'] else '#A52D68')|tojson }}},
        {% endfor %}
        {% for evenement in evenements_pro %}
        {id: {{ evenement['id']|tojson }}, date: {{ evenement['date']|tojson }}, rangeStart: {{ (evenement.get('event_range_start') or evenement['date'])|tojson }}, rangeEnd: {{ (evenement.get('event_range_end') or evenement['date'])|tojson }}, title: {{ evenement['titre']|tojson }}, description: {{ (evenement['description'] or '')|tojson }}, reminder: {{ (evenement['rappel'] or 0)|tojson }}, reminderDelay: {{ (evenement['rappel_delai_minutes'] or 60)|tojson }}, time: {{ (evenement['heure'] or '')|tojson }}, endTime: {{ (evenement['heure_fin'] or '')|tojson }}, agenda: "pro", editable: {{ evenement['peut_gerer']|tojson }}, recurring: {{ ((evenement['recurrence_series_id'] is not none) or (evenement.get('recurrence_rule') not in (none, '')))|tojson }}, eventType: {{ (evenement['type_evenement'] or '')|tojson }}, sharedLabel: {{ (evenement.get('agenda_partage_libelle') or '')|tojson }}, color: {{ (('#A52D68' if (evenement['calendrier'] or '').lower() in ['#a52d68','#d94f9b'] else (evenement['calendrier'] or '').lower()) if (evenement['calendrier'] or '').lower() in ['#4f8fc9','#a52d68','#d94f9b','#54a66b','#e2a43b'] else '#4f8fc9')|tojson }}},
        {% endfor %}
    ];
    const agendaList = document.getElementById("calendar-agenda-list");
    const title = document.getElementById("calendar-period-title");
    const viewSelect = document.getElementById("calendar-view");
    const tabs = document.querySelectorAll(".agenda-tab");
    const viewCard = document.getElementById("calendar-view-card");
    let activeAgenda = {{ active_agenda|tojson }};
    // Pour un ex-conjoint avec garde partagée active, la date de référence
    // vient du fuseau Europe/Paris du serveur. Les autres agendas conservent
    // strictement leur initialisation navigateur actuelle.
    let current = {{ utiliser_date_serveur_garde|tojson }}
        ? new Date({{ (calendar_initial_date ~ 'T12:00:00')|tojson }})
        : new Date();
    current.setHours(12,0,0,0);

    function ymd(d) {
        return `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,"0")}-${String(d.getDate()).padStart(2,"0")}`;
    }
    function parseYmd(value) {
        const parts = (value || "").split("-").map(Number);
        return new Date(parts[0], (parts[1] || 1)-1, parts[2] || 1, 12);
    }
    function monday(d) {
        const x = new Date(d);
        x.setDate(x.getDate() - ((x.getDay()+6)%7));
        x.setHours(12,0,0,0);
        return x;
    }
    function addDays(d, amount) {
        const result = new Date(d);
        result.setDate(result.getDate()+amount);
        return result;
    }
    viewSelect.value = {{ calendar_view|tojson }};

    function syncReturnState() {
        const view = viewSelect.value;
        ["add-return-view", "voice-return-view", "edit-return-view", "delete-return-view"].forEach(id => {
            const field = document.getElementById(id); if (field) field.value = view;
        });
        ["add-return-agenda", "voice-return-agenda", "edit-return-agenda", "delete-return-agenda"].forEach(id => {
            const field = document.getElementById(id); if (field) field.value = activeAgenda;
        });
    }

    function render() {
        const mode = viewSelect.value;
        let start, end, heading;
        if (mode === "month") {
            start = new Date(current.getFullYear(), current.getMonth(), 1, 12);
            end = new Date(current.getFullYear(), current.getMonth()+1, 0, 12);
            heading = current.toLocaleDateString("fr-FR",{month:"long",year:"numeric"});
        } else if (mode === "week") {
            start = monday(current);
            end = addDays(start, 6);
            heading = `Semaine du ${start.toLocaleDateString("fr-FR",{day:"numeric",month:"long",year:"numeric"})}`;
        } else {
            start = new Date(current);
            end = new Date(current);
            heading = current.toLocaleDateString("fr-FR",{weekday:"long",day:"numeric",month:"long",year:"numeric"});
        }
        title.textContent = heading.charAt(0).toLocaleUpperCase("fr-FR")+heading.slice(1);
        agendaList.innerHTML = "";

        const visibleEvents = events
            .filter(e => e.agenda === activeAgenda && e.date >= ymd(start) && e.date <= ymd(end))
            .sort((a,b) => a.date.localeCompare(b.date) || (a.time||"").localeCompare(b.time||"") || String(a.id).localeCompare(String(b.id)));

        const byDate = new Map();
        visibleEvents.forEach(e => {
            if (!byDate.has(e.date)) byDate.set(e.date, []);
            byDate.get(e.date).push(e);
        });

        [...byDate.keys()].sort().forEach(key => {
            const day = parseYmd(key);
            const group = document.createElement("section");
            group.className = "agenda-date-group";

            const dateButton = document.createElement("button");
            dateButton.type = "button";
            dateButton.className = "agenda-date-heading";
            dateButton.innerHTML = `<span>${day.toLocaleDateString("fr-FR",{weekday:"long",day:"numeric",month:"long",year:"numeric"}).toLocaleUpperCase("fr-FR")}</span><span class="agenda-date-add">+ Ajouter</span>`;
            dateButton.addEventListener("click", () => showAddForm(key));
            group.appendChild(dateButton);

            const eventContainer = document.createElement("div");
            eventContainer.className = "agenda-date-events";
            (byDate.get(key) || []).forEach(e => {
                const row = document.createElement("button");
                row.type = "button";
                row.className = "agenda-event-row" + (e.eventType === "garde_partagee_vacances" ? " vacances-scolaires" : "");
                row.setAttribute("aria-label", `${e.time ? e.time + " " : ""}${e.title}`);
                const color = document.createElement("span");
                color.className = "agenda-event-color";
                // La couleur choisie pour le rendez-vous s'applique à toute sa bande.
                const normalizedEventColor = (e.color || "").toLowerCase();
                const isSharedAgendaEvent = Boolean(e.sharedLabel);
                const eventColor = isSharedAgendaEvent
                    ? "#ffffff"
                    : (e.eventType === "garde_partagee_vacances"
                        ? "#e2a43b"
                        : (["#4f8fc9", "#a52d68", "#54a66b", "#e2a43b", "#d94f9b"].includes(normalizedEventColor)
                            ? (normalizedEventColor === "#d94f9b" ? "#a52d68" : normalizedEventColor)
                            : "#4f8fc9"));
                row.style.setProperty("background-color", eventColor, "important");
                if (isSharedAgendaEvent) row.style.setProperty("border", "1px solid #b8c2cc", "important");
                const darkText = eventColor === "#e2a43b" || isSharedAgendaEvent;
                row.style.setProperty("color", darkText ? "#244967" : "#ffffff", "important");
                color.style.background = darkText ? "#bd8424" : "rgba(0,0,0,.13)";
                const time = document.createElement("span");
                time.className = "agenda-event-time";
                time.textContent = e.time && e.endTime ? `${e.time} – ${e.endTime}` : (e.time || (e.endTime ? `Fin ${e.endTime}` : "—"));
                time.style.setProperty("color", darkText ? "#244967" : "#ffffff", "important");
                time.style.setProperty("border-right-color", darkText ? "rgba(36,73,103,.22)" : "rgba(255,255,255,.28)");
                const content = document.createElement("span");
                content.className = "agenda-event-content";
                if (e.sharedLabel) {
                    const sharedLabel = document.createElement("span");
                    sharedLabel.className = "agenda-event-shared-label";
                    sharedLabel.textContent = e.sharedLabel;
                    sharedLabel.style.setProperty("color", "#244967", "important");
                    sharedLabel.style.fontWeight = "700";
                    sharedLabel.style.fontSize = "11px";
                    content.appendChild(sharedLabel);
                }
                const eventTitle = document.createElement("span");
                eventTitle.className = "agenda-event-title";
                eventTitle.style.setProperty("color", darkText ? "#244967" : "#ffffff", "important");
                eventTitle.textContent = e.title || "Événement";
                content.appendChild(eventTitle);
                if (e.description) {
                    const description = document.createElement("span");
                    description.className = "agenda-event-description";
                    description.textContent = e.description;
                    description.style.setProperty("color", darkText ? "#244967" : "#ffffff", "important");
                    description.style.opacity = "0.92";
                    content.appendChild(description);
                }
                row.append(color, time, content);
                row.addEventListener("click", () => openEvent(e));
                eventContainer.appendChild(row);
            });
            group.appendChild(eventContainer);
            agendaList.appendChild(group);
        });

        if (!visibleEvents.length) {
            const empty = document.createElement("div");
            empty.className = "agenda-no-events";
            empty.textContent = "Aucun événement enregistré pour cette période. Cliquez sur une date pour en ajouter un.";
            agendaList.appendChild(empty);
        }

        viewCard.classList.toggle("pro-mode",activeAgenda==="pro");
        tabs.forEach(tab=>tab.classList.toggle("active",tab.dataset.agenda===activeAgenda));
        const agendaSelect=document.getElementById("type_agenda");
        if (agendaSelect) agendaSelect.value=activeAgenda;
        syncReturnState();
    }
    const eventDialog = document.getElementById("calendar-event-dialog");
    const editEventForm = document.getElementById("calendar-edit-form");
    const deleteEventForm = document.getElementById("calendar-delete-form");
    const deleteEventButton = document.getElementById("calendar-event-delete");
    document.getElementById("event-edit-rappel").addEventListener("change", function () {
        document.getElementById("event-edit-rappel-container").hidden = !this.checked;
    });
    const inlineReminder = document.getElementById("rappel");
    if (inlineReminder) inlineReminder.addEventListener("change", function () {
        document.getElementById("rappel-delai-container").hidden = !this.checked;
    });

    function openEvent(eventData) {
        if (!eventData.editable) {
            alert("Cet événement est consultable, mais vous ne pouvez pas le modifier depuis cet agenda.");
            return;
        }
        editEventForm.action = `/edit_event/${eventData.id}`;
        deleteEventForm.action = `/delete_event/${eventData.id}`;
        document.getElementById("event-edit-title").value = eventData.title || "";
        document.getElementById("event-edit-description").value = eventData.description || "";
        const editStartDate = document.getElementById("event-edit-date");
        const editEndDate = document.getElementById("event-edit-date-fin");
        editStartDate.value = eventData.rangeStart || eventData.date || "";
        editEndDate.value = eventData.rangeEnd || eventData.date || "";
        editEndDate.min = editStartDate.value;
        editStartDate.onchange = () => {
            editEndDate.min = editStartDate.value;
            if (editEndDate.value < editStartDate.value) editEndDate.value = editStartDate.value;
        };
        document.getElementById("event-edit-time").value = eventData.time || "";
        document.getElementById("event-edit-color").value = eventData.color || "#4f8fc9";
        const reminderCheckbox = document.getElementById("event-edit-rappel");
        const reminderContainer = document.getElementById("event-edit-rappel-container");
        reminderCheckbox.checked = Number(eventData.reminder || 0) === 1;
        document.getElementById("event-edit-rappel-delai").value = String(eventData.reminderDelay || 60);
        reminderContainer.hidden = !reminderCheckbox.checked;
        const scopeBox = document.getElementById("event-series-scope-container");
        const futureOption = document.getElementById("event-series-future");
        const allOption = document.getElementById("event-series-all");
        scopeBox.hidden = false;
        futureOption.hidden = !eventData.recurring;
        allOption.hidden = !eventData.recurring;
        document.getElementById("event-series-scope").value = "single";
        document.getElementById("delete-series-scope").value = "single";
        eventDialog.dataset.recurring = eventData.recurring ? "1" : "0";
        eventDialog.showModal();
    }

    deleteEventButton.addEventListener("click",()=>{
        const scope = eventDialog.dataset.recurring === "1"
            ? document.getElementById("event-series-scope").value
            : "single";
        document.getElementById("delete-series-scope").value = scope;
        const labels = {
            single: "cette occurrence uniquement",
            all: "toute la série",
            future: "cette occurrence et les suivantes"
        };
        if (confirm("Supprimer " + labels[scope] + " ?")) deleteEventForm.submit();
    });
    document.getElementById("calendar-event-close").addEventListener("click",()=>eventDialog.close());

    tabs.forEach(tab=>tab.addEventListener("click",()=>{activeAgenda=tab.dataset.agenda;render();}));
    viewSelect.addEventListener("change",render);
    document.getElementById("calendar-prev").addEventListener("click",()=>{const mode=viewSelect.value;if(mode==="month")current=new Date(current.getFullYear(),current.getMonth()-1,1,12);else current.setDate(current.getDate()-(mode==="week"?7:1));render();});
    document.getElementById("calendar-next").addEventListener("click",()=>{const mode=viewSelect.value;if(mode==="month")current=new Date(current.getFullYear(),current.getMonth()+1,1,12);else current.setDate(current.getDate()+(mode==="week"?7:1));render();});
    document.getElementById("calendar-today").addEventListener("click",()=>{current=new Date();current.setHours(12,0,0,0);render();});
    render();

    // Actualise uniquement les rappels de l'agenda toutes les 5 secondes,
    // sans recharger la page ni perturber le calendrier ou la messagerie.
    const reminderBox = document.getElementById("agenda-reminder-notifications");
    const reminderList = document.getElementById("agenda-reminder-list");
    async function refreshAgendaReminders() {
        if (!reminderBox || !reminderList) return;
        try {
            const response = await fetch("{{ url_for('agenda_reminders_status') }}", {
                credentials: "same-origin", cache: "no-store"
            });
            if (!response.ok) return;
            const data = await response.json();
            if (!data.success || !Array.isArray(data.reminders)) return;
            reminderList.replaceChildren();
            data.reminders.forEach(item => {
                const li = document.createElement("li");
                const strong = document.createElement("strong");
                strong.textContent = item.titre || "Rappel";
                const span = document.createElement("span");
                span.textContent = " " + (item.message || "");
                li.append(strong, span);
                reminderList.appendChild(li);
            });
            reminderBox.hidden = data.reminders.length === 0;
        } catch (error) {
            console.warn("Actualisation des rappels agenda reportée :", error);
        }
    }
    refreshAgendaReminders();
    window.setInterval(refreshAgendaReminders, 5 * 1000);

    // Formulaire manuel intégré directement à l'agenda.
    const inlineForm = document.getElementById("calendar-inline-add");
    const openAddButton = document.getElementById("open-add-event");
    const closeAddButton = document.getElementById("close-add-event");
    const addDateInput = document.getElementById("date");
    const addEndDateInput = document.getElementById("date_fin");
    function showAddForm(dateValue) {
        if (!inlineForm) return;
        inlineForm.hidden = false;
        if (dateValue && addDateInput) addDateInput.value = dateValue;
        if (addEndDateInput && addDateInput) {
            addEndDateInput.min = addDateInput.value;
            if (!addEndDateInput.value || addEndDateInput.value < addDateInput.value) {
                addEndDateInput.value = addDateInput.value;
            }
        }
        const agendaField = document.getElementById("type_agenda");
        if (agendaField) agendaField.value = activeAgenda;
        inlineForm.scrollIntoView({behavior:"smooth", block:"start"});
        if (document.getElementById("titre")) document.getElementById("titre").focus({preventScroll:true});
    }
    if (openAddButton) openAddButton.addEventListener("click", () => showAddForm(ymd(new Date())));
    if (closeAddButton) closeAddButton.addEventListener("click", () => { inlineForm.hidden = true; });
    const recurrenceSelect = document.getElementById("recurrence_rule");
    const recurrenceEndContainer = document.getElementById("recurrence-end-container");
    if (recurrenceSelect && recurrenceEndContainer) {
        const syncRecurrenceEnd = () => { recurrenceEndContainer.hidden = recurrenceSelect.value === "none"; };
        recurrenceSelect.addEventListener("change", syncRecurrenceEnd);
        syncRecurrenceEnd();
    }
});
</script>
<script>
document.addEventListener("DOMContentLoaded", function () {
  const $ = id => document.getElementById(id);
  const button=$("voice-button"), stopButton=$("voice-stop-button"), status=$("voice-status"), transcript=$("voice-transcript"), preview=$("voice-preview");
  if (!button || !stopButton || !status || !preview) return;
  let recorder=null, stream=null, chunks=[], parsedRecipients=[];
  const normalize=s=>(s||"").toLocaleLowerCase("fr-FR").normalize("NFD").replace(/[\u0300-\u036f]/g,"").replace(/[’']/g," ").replace(/[^a-z0-9\s:/.\-]/g," ").replace(/\s+/g," ").trim();
  const months={janvier:1,fevrier:2,mars:3,avril:4,mai:5,juin:6,juillet:7,aout:8,septembre:9,octobre:10,novembre:11,decembre:12};
  function parseDate(t){let date="";let m=t.match(/\b(apres demain|demain|aujourd hui)\b/);if(m){let d=new Date();d.setDate(d.getDate()+(m[1]==="demain"?1:m[1]==="apres demain"?2:0));date=fmt(d);t=t.replace(m[0]," ");}
    if(!date){m=t.match(/\b(\d{1,2})[/.\-](\d{1,2})(?:[/.\-](\d{2,4}))?\b/);if(m){let y=m[3]?(m[3].length===2?"20"+m[3]:m[3]):new Date().getFullYear();date=`${y}-${m[2].padStart(2,"0")}-${m[1].padStart(2,"0")}`;t=t.replace(m[0]," ");}}
    if(!date){m=t.match(/\b(\d{1,2})\s+(janvier|fevrier|mars|avril|mai|juin|juillet|aout|septembre|octobre|novembre|decembre)(?:\s+(\d{4}))?\b/);if(m){let y=Number(m[3]||new Date().getFullYear()),mo=months[m[2]],day=Number(m[1]);date=`${y}-${String(mo).padStart(2,"0")}-${String(day).padStart(2,"0")}`;t=t.replace(m[0]," ");}}
    return {text:t,date};}
  function fmt(d){return `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,"0")}-${String(d.getDate()).padStart(2,"0")}`;}
  function parseTime(t){let m=t.match(/\b(\d{1,2})(?:\s*h\s*(\d{1,2})?|\s+heures?(?:\s*(\d{1,2}))?)\b/);if(!m)m=t.match(/\b(\d{1,2}):(\d{2})\b/);if(!m)return {text:t,time:""};let h=Number(m[1]),min=Number(m[2]||m[3]||0);return {text:t.replace(m[0]," "),time:h<24&&min<60?`${String(h).padStart(2,"0")}:${String(min).padStart(2,"0")}`:""};}
  function extract(text){let t=normalize(text),comment="";let cm=t.match(/(?:commentaire|commentaires|note|ne pas oublier|penser a|pense a)\s*(?:[:,-])?\s*(.+)$/);if(cm){comment=cm[1].trim();t=t.replace(cm[0]," ");}
    const candidates=[...document.querySelectorAll('input[name="destinataire_ids"]')].map(i=>({id:i.value,name:normalize(i.closest("label")?.dataset.destinataireNom||i.closest("label")?.innerText||"").replace(/\(moi\)/g,"")}));
    parsedRecipients=candidates.filter(c=>c.name && t.includes(c.name));if(parsedRecipients.length){parsedRecipients.forEach(c=>{t=t.replace(c.name," ");});}else{parsedRecipients=candidates.filter(c=>document.querySelector(`input[name="destinataire_ids"][value="${CSS.escape(c.id)}"]`)?.checked);}
    let agenda="perso";if(/agenda pro|en pro/.test(t))agenda="pro";t=t.replace(/agenda pro|agenda perso|en pro|en perso/g," ");
    let d=parseDate(t);t=d.text;let tm=parseTime(t);t=tm.text;
    t=t.replace(/\b(mets?|mettre|ajoute|ajouter|planifie|planifier|cree|creer|inscris|inscrire|dans|agenda|agendas|pour|moi|mon|ma|mes|le|la|les|un|une|a|au|aux|rendez vous|rdv|chez|demain|apres demain|aujourd hui)\b/g," ").replace(/\s+/g," ").trim();
    t=t.replace(/^(de|du|des)\s+/,"");
    return {title:t? t.charAt(0).toLocaleUpperCase("fr-FR")+t.slice(1):"",date:d.date,time:tm.time,comment,agenda};}
  function showPreview(data){$("voice-title").value=data.title;$("voice-date").value=data.date;$("voice-time").value=data.time;$("voice-comment").value=data.comment;$("voice-agenda-label").textContent=data.agenda.toUpperCase();$("voice-submit-agenda").value=data.agenda;
    const names=parsedRecipients.map(c=>c.name).filter(Boolean);$("voice-recipients").textContent=names.length?names.join(", "):"sélection par défaut";
    preview.hidden=false;status.textContent="Récapitulatif prêt. Vérifiez ou corrigez les informations avant de confirmer.";}
  button.addEventListener("click",async()=>{if(recorder)return;if(!navigator.mediaDevices?.getUserMedia||!window.MediaRecorder){status.textContent="Le microphone nécessite un navigateur récent et une connexion HTTPS.";return;}
    try{stream=await navigator.mediaDevices.getUserMedia({audio:true});chunks=[];let type=MediaRecorder.isTypeSupported("audio/webm;codecs=opus")?"audio/webm;codecs=opus":"audio/webm";recorder=new MediaRecorder(stream,{mimeType:type});recorder.ondataavailable=e=>{if(e.data?.size)chunks.push(e.data);};recorder.onstop=async()=>{let blob=new Blob(chunks,{type:recorder.mimeType||"audio/webm"});stream.getTracks().forEach(t=>t.stop());stream=null;recorder=null;stopButton.hidden=true;button.disabled=true;status.textContent="Transcription en cours…";try{let fd=new FormData();fd.append("audio",blob,"dictee.webm");let r=await fetch("{{ url_for('transcribe_voice_event') }}",{method:"POST",body:fd,credentials:"same-origin"});let data=await r.json();if(!r.ok)throw new Error(data.error||"Transcription impossible.");let phrase=(data.transcript||"").trim();if(!phrase)throw new Error("Aucune parole reconnue.");transcript.textContent="Vous avez dit : "+phrase;showPreview(extract(phrase));}catch(e){status.textContent=e.message||"Erreur de transcription.";}finally{button.disabled=false;chunks=[];}};recorder.start();button.disabled=true;stopButton.hidden=false;status.textContent="Je vous écoute… Appuyez sur ARRÊTER lorsque vous avez terminé.";
    }catch(e){if(stream)stream.getTracks().forEach(t=>t.stop());stream=null;recorder=null;button.disabled=false;status.textContent=e.name==="NotAllowedError"?"Autorisez l'accès au microphone.":"Impossible d'activer le microphone.";}});
  stopButton.addEventListener("click",()=>{if(recorder?.state==="recording"){status.textContent="Arrêt de l'enregistrement…";recorder.stop();}});
  $("voice-cancel").addEventListener("click",()=>{preview.hidden=true;transcript.textContent="";status.textContent="Dictée annulée. Le formulaire manuel reste indépendant.";});
  $("voice-confirm").addEventListener("click",()=>{let title=$("voice-title").value.trim(),date=$("voice-date").value,recipients=parsedRecipients.map(c=>c.id);if(!title||!date){status.textContent="Complétez au minimum le titre et la date dans le récapitulatif.";return;}if(!recipients.length){recipients=[...document.querySelectorAll('input[name="destinataire_ids"]:checked')].map(i=>i.value);}if(!recipients.length){status.textContent="Aucun destinataire sélectionné. Vérifiez le formulaire manuel.";return;}
    $("voice-submit-title").value=title;$("voice-submit-date").value=date;$("voice-submit-time").value=$("voice-time").value;$("voice-submit-comment").value=$("voice-comment").value;let form=$("voice-submit-form");form.querySelectorAll('input[name="destinataire_ids"]').forEach(x=>x.remove());recipients.forEach(id=>{let i=document.createElement("input");i.type="hidden";i.name="destinataire_ids";i.value=id;form.appendChild(i);});form.submit();});
});
</script>
{% endblock %}


<script>
document.addEventListener("DOMContentLoaded", function () {
  const start = document.getElementById("date");
  const end = document.getElementById("date_fin");
  if (!start || !end) return;
  start.addEventListener("change", function () {
    end.min = start.value;
    if (!end.value || end.value < start.value) end.value = start.value;
  });
  end.addEventListener("change", function () {
    if (start.value) end.min = start.value;
  });
});
</script>
