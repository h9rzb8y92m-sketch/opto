# OPTO

App di studio per il secondo parziale di Optoelettronica: quiz, simulazioni, domande aperte e statistiche sui capitoli 9-12, più una sezione Extra per i capitoli 7 e 8 (facoltativi, con statistiche a parte). In italiano e inglese. An ORENSO Production.

- `index.html`: porta all'app quando si apre il sito
- `dist/index.html`: l'app completa, si apre nel browser. Gli altri file di `dist/` servono per l'icona, il nome e l'uso senza internet
- `ios/OPTO.xcodeproj`: progetto per iPhone e iPad (istruzioni in `ios/LEGGIMI.txt`)
- `src/`: codice, stile e icona
- `data/`: domande, traduzioni, teoria e domande aperte
- `build/`: suoni e pagine della dispensa già convertiti

## Modificare e ricostruire

Servono Python 3 e Node.js.

    npm install
    python3 build.py

Il comando aggiorna `dist/` e la copia usata da Xcode.
