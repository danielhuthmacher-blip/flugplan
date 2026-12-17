# Flugplan 5 · Web-Prototyp

Drei Dateien: `index.html` (die ganze App), `manifest.webmanifest` und `icon-512.png`.

## Sofort ansehen (ohne Internetdaten)

`index.html` muss über eine https-Adresse laufen, damit Standort und Wetterabruf funktionieren. Zum reinen Ansehen kannst du an die Adresse `?demo` anhängen. Dann zeigt die App erfundene Beispieldaten eines Sommertags.

## Auf dem iPhone nutzen

Die App braucht einen kostenlosen Webspeicher mit https. Zwei Wege:

**GitHub Pages (dauerhaft, kostenlos)**
1. Konto auf github.com anlegen.
2. Neues öffentliches Repository erstellen, z. B. `flugplan`.
3. Die drei Dateien hochladen („Add file“ → „Upload files“).
4. Settings → Pages → Branch `main` wählen → Save.
5. Nach etwa einer Minute läuft die App unter `https://DEINNAME.github.io/flugplan/`.

**Netlify Drop (am schnellsten)**
1. app.netlify.com/drop öffnen, mit kostenlosem Konto anmelden.
2. Den Ordner mit den drei Dateien ins Fenster ziehen.
3. Du bekommst sofort eine https-Adresse.

Dann auf dem iPhone in Safari öffnen → Teilen → „Zum Home-Bildschirm“. Die App startet danach wie eine normale App.

## Gut zu wissen

- Deine Vermutungen und Beobachtungen bleiben nur auf diesem iPhone. Unter „Journal“ kannst du eine Sicherung herunterladen.
- Wetter: ICON (DWD) über Open-Meteo. Startplätze im Umkreis: Paragliding Earth. Falls dieser Dienst den Abruf aus dem Browser nicht erlaubt, zeigt die App nur Hochries und Kössen. Gib mir dann Bescheid, ich baue einen anderen Weg ein.
- Bei einem neuen Stand ersetzt du einfach die Dateien. Deine Daten bleiben erhalten.
- Unter „Mehr“ stellst du dein Tal für den Talwind ein (voreingestellt: Inntal bei Oberaudorf, Talwind aus etwa 20°).
- Die Europakarte rechnet die App selbst aus Modelldaten. Für die echte Frontenanalyse verlinkt sie die Bodenwetterkarte des DWD.
- Planungshilfe zum Lernen, keine Flugfreigabe.
