# SOGLIA

App di studio per il secondo parziale di Optoelettronica (capitoli 8-12): quiz, simulazioni, domande aperte e statistiche, in italiano e inglese. An ORENSO Production.

- `dist/index.html`: l'app completa, si apre nel browser
- `ios/SOGLIA.xcodeproj`: progetto per iPhone e iPad (istruzioni in `ios/LEGGIMI.txt`)
- `src/`: codice e stile
- `data/`: domande, traduzioni, teoria e domande aperte
- `build/`: suoni e pagine della dispensa già convertiti

## Modificare e ricostruire

Servono Python 3 e Node.js.

    npm install
    python3 build.py

Il comando aggiorna `dist/index.html` e la copia usata da Xcode.
