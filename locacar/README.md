# LocaCar — application Android de location de voitures

Mise en situation professionnelle (use case personnel) de la SAÉ « Conception et Déploiement d'une Solution Mobile ».
**Étudiant :** Habib SLIMANI — GTIC L3, Groupe 1

Kotlin + XML, Android Studio, AGP 9, minSdk 26.

| Écran | Notions mises en œuvre |
| --- | --- |
| Connexion | ConstraintLayout, validation, SharedPreferences (« Se souvenir de moi ») |
| Catalogue | RecyclerView + adaptateur, lecture de `assets/voitures.json`, filtre par catégorie mémorisé |
| Détail | Intent explicite + extra `Serializable`, DatePickerDialog, calcul du prix, `onSaveInstanceState` |
| Mes réservations | SQLite (`SQLiteOpenHelper`), insertion / lecture / suppression, AlertDialog |
| Menu | Intent implicite `ACTION_DIAL` pour appeler l'agence, déconnexion |

## Lancer
Android Studio → **File > Open** → ce dossier → Run ▶ sur un émulateur.

## Tests automatisés et captures
`outils/lancer_captures.bat` (Windows) compile l'APK, démarre l'émulateur, installe l'app, parcourt tous les écrans avec `adb`
et enregistre les captures dans `captures/`. Même chose depuis Android Studio : panneau Gradle → `app > Tasks > portfolio > capturesPortfolio`.
