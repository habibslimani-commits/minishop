#!/usr/bin/env python3
"""Génère index.html du portfolio SAÉ (Mini-Shop Manager + LocaCar)."""
import html, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "img")


def esc(s):
    return html.escape(s, quote=True)


def code(lang, title, src):
    return (f'<figure class="code"><figcaption>{esc(title)}</figcaption>'
            f'<pre><code class="{lang}">{esc(src.strip())}</code></pre></figure>')


def shots(items, app="ms"):
    """items: list of (file, caption). Files missing on disk are skipped."""
    out = []
    for f, cap in items:
        if not os.path.exists(os.path.join(IMG, f)):
            continue
        out.append(f'<figure class="shot {app}"><img src="img/{f}" alt="{esc(cap)}" loading="lazy">'
                   f'<figcaption>{esc(cap)}</figcaption></figure>')
    if not out:
        return ""
    return '<div class="gallery">' + "".join(out) + "</div>"


def table(head, rows, cls=""):
    h = "".join(f"<th>{c}</th>" for c in head)
    b = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="tbl"><table class="{cls}"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'


# ---------------------------------------------------------------- traces code
T_LOGIN_XML = '''<androidx.constraintlayout.widget.ConstraintLayout ...>
    <View android:id="@+id/headerBg"
        android:layout_width="0dp" android:layout_height="300dp"
        android:background="@drawable/bg_header"
        app:layout_constraintStart_toStartOf="parent"
        app:layout_constraintEnd_toEndOf="parent"
        app:layout_constraintTop_toTopOf="parent" />

    <LinearLayout android:id="@+id/cardForm"
        android:layout_width="0dp" android:layout_height="wrap_content"
        android:layout_marginTop="240dp"
        android:background="@drawable/bg_card" android:elevation="6dp"
        app:layout_constraintStart_toStartOf="parent"
        app:layout_constraintEnd_toEndOf="parent"
        app:layout_constraintTop_toTopOf="parent">
        <EditText android:id="@+id/etEmail" android:inputType="textEmailAddress" ... />
        <EditText android:id="@+id/etPassword" android:inputType="textPassword" ... />
        <CheckBox android:id="@+id/cbRemember" android:text="@string/remember_me" />
        <Button android:id="@+id/btnLogin" android:layout_height="56dp" ... />
    </LinearLayout>
</androidx.constraintlayout.widget.ConstraintLayout>'''

T_CARD_XML = '''<com.google.android.material.card.MaterialCardView
    android:layout_width="match_parent" android:layout_height="wrap_content"
    android:layout_margin="6dp"
    app:cardCornerRadius="18dp" app:cardElevation="3dp">
    <LinearLayout android:orientation="vertical" android:padding="12dp" ...>
        <FrameLayout android:layout_height="110dp"
            android:background="@drawable/bg_image_box">
            <ImageView android:id="@+id/ivProduct" android:layout_gravity="center" ... />
            <TextView android:id="@+id/tvSource"
                android:layout_gravity="top|end"
                android:background="@drawable/bg_badge" ... />
        </FrameLayout>
        <TextView android:id="@+id/tvName" android:maxLines="1"
            android:ellipsize="end" android:textSize="15sp" ... />
        ...
    </LinearLayout>
</com.google.android.material.card.MaterialCardView>'''

T_INTENTS = '''// LoginActivity : Intent explicite + extra
val intent = Intent(this, ProfileActivity::class.java).apply {
    putExtra(EXTRA_USERNAME, username)
}
startActivity(intent)
finish()

// ProfileActivity : lecture de l'extra avec valeur par défaut
val username = intent.getStringExtra(LoginActivity.EXTRA_USERNAME) ?: "Utilisateur"
findViewById<TextView>(R.id.tvWelcome).text = "Bienvenue $username"

// Intents implicites : site web et SMS pré-rempli
startActivity(Intent(Intent.ACTION_VIEW, Uri.parse("https://www.google.com")))
val sms = Intent(Intent.ACTION_VIEW, Uri.parse("sms:123456789"))
sms.putExtra("sms_body", "Mini-Shop : $messagePromo")
startActivity(sms)'''

T_ADAPTER = '''adapter = ProductAdapter(
    emptyList(),
    onClick = { p -> ouvrirDetail(p) },
    onAddToCart = { p ->
        CartManager.ajouter(p)
        majBoutonPanier()
        Toast.makeText(this, "${p.nom} ajouté au panier", Toast.LENGTH_SHORT).show()
    }
)
rv.layoutManager = GridLayoutManager(this, 2)
rv.adapter = adapter

// Rechargé à chaque retour sur l'écran (après un ajout ou une commande)
override fun onResume() {
    super.onResume()
    val produits = dbHelper.lister() + chargerProduitsJson()
    adapter.mettreAJour(produits)
}'''

T_LIFECYCLE = '''override fun onStart()   { super.onStart();   etat("onStart") }
override fun onResume()  { super.onResume();  etat("onResume") }
override fun onPause()   { super.onPause();   etat("onPause") }
override fun onStop()    { super.onStop();    etat("onStop") }
override fun onRestart() { super.onRestart(); etat("onRestart") }
override fun onDestroy() { super.onDestroy(); Log.d("LIFECYCLE", "onDestroy appelé") }'''

T_PREFS = '''prefs = getSharedPreferences(PREFS_NAME, MODE_PRIVATE)

// Restauration au lancement
etUsername.setText(prefs.getString(KEY_USERNAME, ""))
cbRemember.isChecked = prefs.getBoolean(KEY_REMEMBER, false)

// Sauvegarde ou effacement selon la case « Se souvenir de moi »
val editor = prefs.edit()
if (cbRemember.isChecked) {
    editor.putString(KEY_USERNAME, username)
    editor.putBoolean(KEY_REMEMBER, true)
} else {
    editor.clear()
}
editor.apply()'''

T_JSON = '''private fun chargerProduitsJson(): List<Produit> = try {
    val json = assets.open("produits.json").bufferedReader().use { it.readText() }
    val tableau = JSONObject(json).getJSONArray("produits")
    (0 until tableau.length()).map { i ->
        val o = tableau.getJSONObject(i)
        Produit(nom = o.getString("nom"), prix = o.getDouble("prix"),
                description = o.optString("description", ""), source = "JSON")
    }
} catch (e: Exception) {
    Log.e("CATALOG", "Erreur de lecture JSON", e)
    emptyList()
}'''

T_SQLITE = '''class DBHelper(context: Context) :
    SQLiteOpenHelper(context, "minishop.db", null, 2) {

    override fun onCreate(db: SQLiteDatabase) {
        db.execSQL("""CREATE TABLE produits(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT NOT NULL,
            prix REAL NOT NULL CHECK(prix >= 0),
            description TEXT)""")
        creerTableCommandes(db)
    }

    // Version 1 -> 2 : ajout de la table commandes sans perdre les produits
    override fun onUpgrade(db: SQLiteDatabase, oldVersion: Int, newVersion: Int) {
        if (oldVersion < 2) creerTableCommandes(db)
    }

    fun enregistrerCommande(lignes: List<LignePanier>): Long {
        val values = ContentValues().apply {
            put("date", SimpleDateFormat("dd/MM/yyyy HH:mm", Locale.FRANCE).format(Date()))
            put("nb_articles", lignes.sumOf { it.quantite })
            put("total", lignes.sumOf { it.total })
            put("details", lignes.joinToString(", ") { "${it.quantite} × ${it.produit.nom}" })
        }
        return writableDatabase.insert(TABLE_COMMANDES, null, values)
    }
}'''

T_GIT = '''git init
git add .
git commit -m "TP1 : initialisation du projet MiniShopManager"
git branch -M main
git remote add origin https://github.com/habibslimani-commits/minishop.git
git push -u origin main'''

T_FLUTTER = '''Future<void> _chargerProduits() async {
  final json = await rootBundle.loadString('assets/produits.json');
  final liste = (jsonDecode(json)['produits'] as List)
      .map((e) => Produit.fromJson(e as Map<String, dynamic>))
      .toList();
  setState(() {
    _produits = liste;
    _chargement = false;
  });
}

// Persistance clé/valeur (package shared_preferences)
final prefs = await SharedPreferences.getInstance();
await prefs.setString('username', username);'''

T_LC_JSON = '''[
  {"id": 3, "marque": "Volkswagen", "modele": "Golf 8", "categorie": "Berline",
   "prixJour": 140, "places": 5, "boite": "Automatique", "carburant": "Diesel",
   "couleur": "#1E88E5", "disponible": true, "description": "..."},
  {"id": 5, "marque": "Dacia", "modele": "Duster", "categorie": "SUV",
   "prixJour": 120, ..., "disponible": false}
]'''

T_LC_DETAIL = '''// HomeActivity : objet Serializable transmis par l'Intent
startActivity(Intent(this, DetailActivity::class.java).putExtra(EXTRA_VOITURE, v))

// DetailActivity : calcul du prix et confirmation
private fun nbJours(): Int =
    TimeUnit.MILLISECONDS.toDays(fin.timeInMillis - debut.timeInMillis).toInt()

private fun confirmer() {
    val jours = nbJours()
    if (jours <= 0) { Toast.makeText(this, "Dates invalides", Toast.LENGTH_SHORT).show(); return }
    val total = jours * voiture.prixJour
    AlertDialog.Builder(this)
        .setTitle("Confirmer la réservation")
        .setMessage("${voiture.nom}\\nDu ${tvStart.text} au ${tvEnd.text} ($jours jour(s))")
        .setPositiveButton("Confirmer") { _, _ ->
            val id = DBHelper(this).ajouter(Reservation(0, voiture.id, voiture.nom,
                tvStart.text.toString(), tvEnd.text.toString(), jours, total))
            Toast.makeText(this, "Réservation n°$id enregistrée", Toast.LENGTH_LONG).show()
            startActivity(Intent(this, ReservationsActivity::class.java))
            finish()
        }
        .setNegativeButton("Annuler", null)
        .show()
}

// Rotation de l'écran : les dates choisies sont conservées
override fun onSaveInstanceState(outState: Bundle) {
    super.onSaveInstanceState(outState)
    outState.putLong("debut", debut.timeInMillis)
    outState.putLong("fin", fin.timeInMillis)
}'''

T_LC_SQL = '''CREATE TABLE reservations(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    voiture_id INTEGER NOT NULL,
    voiture TEXT NOT NULL,
    date_debut TEXT NOT NULL,
    date_fin TEXT NOT NULL,
    jours INTEGER NOT NULL CHECK(jours > 0),
    total REAL NOT NULL CHECK(total >= 0)
)'''

# ---------------------------------------------------------------- captures
LC = "lc"

def lc(items):
    return shots(items, LC)


INTRO_SHOTS = shots([
    ("ms_11_profil_v2.jpg", "Mini-Shop Manager : profil du gérant"),
    ("ms_12_catalogue_v2.jpg", "Mini-Shop Manager : catalogue en cartes"),
], "ms") + lc([
    ("lc_maquette_catalogue.jpg", "LocaCar : maquette du catalogue"),
    ("lc_maquette_detail.jpg", "LocaCar : maquette de la fiche véhicule"),
])

AC1_SHOTS = shots([
    ("ms_01_login.jpg", "v1 – Connexion (LinearLayout + header réutilisable)"),
    ("ms_04_ajout_produit.jpg", "v1 – Formulaire d'ajout de produit"),
    ("ms_11_profil_v2.jpg", "v2 – Profil : en-tête en dégradé, avatar, boutons Material"),
    ("ms_12_catalogue_v2.jpg", "v2 – Catalogue en grille de MaterialCardView"),
    ("ms_13_detail_quantite.jpg", "v2 – Détail avec sélecteur de quantité"),
    ("ms_14_panier.jpg", "v2 – Panier : lignes avec + / − et total"),
])
AC1_LC = lc([
    ("lc_maquette_catalogue.jpg", "LocaCar – maquette du catalogue (cartes + chips)"),
    ("lc_maquette_detail.jpg", "LocaCar – maquette de la fiche et des dates"),
    ("lc_01_login.jpg", "LocaCar – Connexion en ConstraintLayout"),
    ("lc_04_filtre_suv.jpg", "LocaCar – Filtres par catégorie (chips)"),
    ("lc_06_detail_dates.jpg", "LocaCar – Caractéristiques et choix des dates"),
])

AC2_SHOTS = shots([
    ("ms_02_profil.jpg", "Intent explicite : « Bienvenue [username] »"),
    ("ms_06_detail.jpg", "Clic sur un produit → détail (extras)"),
    ("ms_07_permission_notif.jpg", "Permission POST_NOTIFICATIONS (Android 13+)"),
    ("ms_08_promo_envoyee.jpg", "Promo envoyée (notification locale)"),
    ("ms_09_cycle_de_vie.jpg", "Démo du cycle de vie (onCreate → onStart → onResume)"),
    ("ms_15_confirmation.jpg", "Confirmation de commande (AlertDialog)"),
])

AC3_SHOTS = shots([
    ("ms_03_catalogue.jpg", "5 produits chargés depuis produits.json"),
    ("ms_05_catalogue_sqlite.jpg", "Après ajout : 1 produit SQLite + 5 JSON"),
    ("ms_16_commande_ok.jpg", "Commande n°1 enregistrée (2100 DT)"),
    ("ms_17_mes_commandes.jpg", "Historique « Mes commandes » lu depuis SQLite"),
]) + lc([
    ("lc_15_login_memorise.jpg", "LocaCar – e-mail restauré après relance (SharedPreferences)"),
    ("lc_10_mes_reservations.jpg", "LocaCar – réservations lues depuis SQLite"),
])

AC4_SHOT = ('<figure class="wide"><img src="img/ms_10_android_studio.jpg" alt="Android Studio et émulateur">'
            '<figcaption>Android Studio : projet cloné depuis GitHub (branche main), application lancée sur '
            "l'émulateur Pixel 7a (API 34).</figcaption></figure>")

UC_SHOTS = lc([
    ("lc_01_login.jpg", "1. Écran de connexion"),
    ("lc_02_login_rempli.jpg", "2. Saisie + « Se souvenir de moi »"),
    ("lc_03_catalogue.jpg", "3. Catalogue : 7 véhicules, 6 disponibles"),
    ("lc_04_filtre_suv.jpg", "4. Filtre « SUV » (mémorisé)"),
    ("lc_05_detail.jpg", "5. Fiche de la Golf 8"),
    ("lc_06_detail_dates.jpg", "6. Dates et calcul du total"),
    ("lc_07_datepicker.jpg", "7. Choix de la date de restitution"),
    ("lc_08_confirmation.jpg", "8. Récapitulatif avant validation"),
    ("lc_09_reservations_toast.jpg", "9. Réservation enregistrée"),
    ("lc_10_mes_reservations.jpg", "10. Mes réservations (SQLite)"),
    ("lc_11_annulation.jpg", "11. Appui long : annulation"),
    ("lc_12_catalogue_bas.jpg", "12. Véhicule indisponible grisé"),
    ("lc_13_menu.jpg", "13. Menu : réservations, agence, déconnexion"),
    ("lc_14_appel_agence.jpg", "14. Intent implicite ACTION_DIAL"),
    ("lc_15_login_memorise.jpg", "15. Relance : e-mail mémorisé"),
])

# ---------------------------------------------------------------- page
CSS = r"""
/* VOICE  calme et précis, un dossier d'étudiant soigné, conclusions d'abord
   IDEA   un carnet de bord de projet : chaque AC est une fiche avec ses preuves (code + écrans)
   PICTURE les vrais écrans des deux applications, alignés comme des téléphones sur une table
   COLOUR blanc, encre #14182b ; indigo #3949AB = Mini-Shop, sarcelle #00897B = LocaCar, accent #FF7043
   TYPE   Outfit (titres) + Inter (texte) + JetBrains Mono (code) ; LAYOUT bandes pleine largeur, contenu 1120px */
:root{color-scheme:light dark;
 --bg:light-dark(#ffffff,#0f1220);--soft:light-dark(#f3f5fb,#171b2e);--ink:light-dark(#14182b,#e8eaf3);
 --mute:light-dark(#5a6078,#a3a9c2);--line:light-dark(#e2e5ef,#2a3048);
 --ms:#3949AB;--ms2:light-dark(#e8eaf6,#1f2550);--lc:#00897B;--lc2:light-dark(#e0f2f1,#103430);--acc:#FF7043;
 --codebg:light-dark(#f6f7fb,#12162a)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
html{scroll-padding-top:64px}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 Inter,system-ui,sans-serif;overflow-x:clip}
h1,h2,h3{font-family:Outfit,Inter,sans-serif;line-height:1.1;text-wrap:balance;margin:0 0 .5em}
h1{font-size:clamp(32px,5vw,50px);font-weight:700}
h2{font-size:clamp(26px,3.4vw,36px);font-weight:700;margin-top:0}
h3{font-size:21px;font-weight:600;margin-top:1.6em}
p,li{max-width:72ch}
a{color:var(--ms)}
.wrap{max-width:1120px;margin:0 auto}
.band{padding:clamp(28px,5vw,64px) max(5vw,16px)}
.soft{background:var(--soft)}
/* hero */
.hero{background:linear-gradient(135deg,#283593 0%,#3949AB 48%,#00897B 100%);color:#fff}
.hero .wrap{display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,1fr);gap:40px;align-items:center}
.hero .k{font-size:15px;opacity:.85;margin-bottom:12px}
.hero p{font-size:17px;opacity:.95}
.id{display:grid;grid-template-columns:auto minmax(0,1fr);gap:6px 18px;margin:22px 0 0;padding:18px 20px;
 background:rgba(255,255,255,.12);border-radius:14px;font-size:15px}
.id dt{opacity:.8}.id dd{margin:0;font-weight:600}
.id a{color:#fff}
.phones{display:flex;gap:14px;justify-content:center;align-items:flex-end}
.phones img{width:clamp(120px,15vw,190px);aspect-ratio:290/628;object-fit:cover;object-position:top;border-radius:18px;border:5px solid #11152a;box-shadow:0 18px 40px rgba(0,0,0,.35)}
.phones figure{margin:0;text-align:center}.phones figcaption{font-size:14px;font-weight:600;margin-top:10px}.phones figure:nth-child(2){transform:translateY(-22px)}
/* nav */
nav.toc{position:sticky;top:0;z-index:5;background:color-mix(in srgb,var(--bg) 92%,transparent);backdrop-filter:blur(8px);
 border-bottom:1px solid var(--line)}
nav.toc .scroll{display:flex;gap:6px;padding:10px max(5vw,16px);max-width:1220px;margin:0 auto}
nav.toc a{flex:none;text-decoration:none;color:var(--ink);font-size:14px;padding:6px 12px;border-radius:20px;background:var(--soft)}
nav.toc a:hover{background:var(--ms2)}
/* AC */
.ac-head{display:flex;gap:16px;align-items:flex-start;margin-bottom:8px}
.ac-tag{flex:none;font:700 15px Outfit,sans-serif;background:var(--ms);color:#fff;border-radius:10px;padding:8px 12px}
blockquote{margin:0 0 22px;padding:14px 18px;border-radius:12px;background:var(--ms2);font-style:italic;max-width:none}
.legend{display:flex;flex-wrap:wrap;gap:8px 18px;font-size:14px;color:var(--mute);margin:6px 0 0}
.dot{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:6px;vertical-align:middle}
/* galleries */
.gallery{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:18px;margin:18px 0 8px}
.shot{margin:0;text-align:center}
.shot img{width:100%;max-width:190px;aspect-ratio:290/650;object-fit:cover;object-position:top;border-radius:16px;
 border:4px solid #1b1f33;background:#1b1f33;display:block;margin:0 auto}
.shot.lc img{border-color:#0b3b36}
.shot figcaption{font-size:13px;color:var(--mute);margin-top:8px;line-height:1.35}
.shot.ms figcaption::before{content:"";display:inline-block;width:8px;height:8px;border-radius:50%;background:var(--ms);margin-right:6px}
.shot.lc figcaption::before{content:"";display:inline-block;width:8px;height:8px;border-radius:50%;background:var(--lc);margin-right:6px}
.wide{margin:18px 0}.wide img{width:100%;border-radius:12px;border:1px solid var(--line)}
.wide figcaption{font-size:13px;color:var(--mute);margin-top:6px}
/* code */
.code{margin:16px 0;border:1px solid var(--line);border-radius:12px;overflow:hidden;background:var(--codebg)}
.code figcaption{font-size:13px;font-weight:600;padding:8px 14px;border-bottom:1px solid var(--line);color:var(--mute)}
.code pre{margin:0;padding:14px;overflow-x:auto;font:13px/1.5 "JetBrains Mono",ui-monospace,monospace}
/* tables */
.tbl{overflow-x:auto;margin:16px 0}
table{border-collapse:collapse;width:100%;font-size:15px}
th,td{text-align:left;vertical-align:top;padding:9px 12px;border-bottom:1px solid var(--line)}
th{font-weight:600;background:var(--soft)}
.cols{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:28px}
.card{background:var(--bg);border:1px solid var(--line);border-radius:14px;padding:18px 20px}
.soft .card{background:var(--bg)}
.bilan{border-left:4px solid var(--ms);padding:10px 16px;background:var(--soft);border-radius:0 10px 10px 0;margin-top:20px}
.lcband h2,.lcband h3{color:var(--ink)}
.lcband .ac-tag{background:var(--lc)}
.lcband blockquote{background:var(--lc2)}
.lcband .bilan{border-color:var(--lc)}
/* self-eval meters */
.meter{display:grid;grid-template-columns:minmax(0,15em) minmax(0,1fr) 3.5em;gap:12px;align-items:center;margin:10px 0}
.bar{height:12px;background:var(--line);border-radius:8px;overflow:hidden}
.bar span{display:block;height:100%;background:linear-gradient(90deg,var(--ms),var(--lc));border-radius:8px}
.meter b{font-variant-numeric:tabular-nums;text-align:right}
footer{font-size:14px;color:var(--mute);text-align:center}
@media(max-width:820px){.hero .wrap,.cols{grid-template-columns:minmax(0,1fr)}.phones img{width:26%}}
@media(max-width:600px){table{font-size:13px}.stack thead{display:none}.stack tr{display:grid;padding-block:10px}
 .stack td{display:flow-root;border:0;padding:3px 0;padding-inline-start:8em;text-align:start}
 .stack td::before{content:attr(data-l);float:inline-start;width:7.5em;margin-inline-start:-8em;font-weight:600;white-space:normal}
 .meter{grid-template-columns:minmax(0,1fr) 3em}.meter .bar{grid-column:1/-1;grid-row:2}
 .gallery{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media print{nav.toc{display:none}.band{padding:18px 28px}.hero{-webkit-print-color-adjust:exact;print-color-adjust:exact}
 *{-webkit-print-color-adjust:exact;print-color-adjust:exact}
 #competences,#mise-en-situation,#auto-evaluation{break-before:page}
 .shot,.code,table,tr,.meter,.card{break-inside:avoid}h2,h3{break-after:avoid}
 .gallery{grid-template-columns:repeat(5,minmax(0,1fr));gap:10px}.shot img{max-width:120px}.shot figcaption{font-size:10px}body{font-size:13px}h2{font-size:24px}h3{font-size:16px}table{font-size:12px}
 .code pre{white-space:pre-wrap;font-size:11px}}
"""


def page():
    lc_hero = "lc_03_catalogue.jpg" if os.path.exists(os.path.join(IMG, "lc_03_catalogue.jpg")) else "lc_maquette_catalogue.jpg"
    lc_cap = "LocaCar" if lc_hero == "lc_03_catalogue.jpg" else "LocaCar (maquette)"
    phones = ('<figure><img src="img/ms_12_catalogue_v2.jpg" alt="Mini-Shop Manager"><figcaption>Mini-Shop Manager</figcaption></figure>'
              f'<figure><img src="img/{lc_hero}" alt="LocaCar"><figcaption>{lc_cap}</figcaption></figure>')

    p = []
    p.append(f"""<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Portfolio SAÉ mobile</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Outfit:wght@600;700&family=Inter:wght@400;600&family=JetBrains+Mono&display=swap" rel="stylesheet">
<style>{CSS}</style>
<script>new MutationObserver(()=>{{for(const c of document.querySelectorAll('.stack td:not([data-l])')){{let i=0,p=c;while(p=p.previousElementSibling)i+=p.colSpan;c.dataset.l=c.closest('table').rows[0].cells[i]?.textContent||''}}}}).observe(document,{{childList:true,subtree:true}})</script>
</head><body>
<header class="band hero"><div class="wrap">
 <div>
  <div class="k">Portfolio étudiant · SAÉ</div>
  <h1>Conception et Déploiement d'une Solution Mobile</h1>
  <p><b>Application support :</b> Mini-Shop Manager (Android natif Kotlin + version Flutter).<br>
     <b>Mise en situation professionnelle :</b> LocaCar, application de location de voitures.</p>
  <dl class="id">
   <dt>Nom &amp; Prénom</dt><dd>Habib SLIMANI</dd>
   <dt>Parcours / Groupe</dt><dd>GTIC L3 – Groupe 1</dd>
   <dt>Enseignants référents</dt><dd>Mme Asma AYARI (Cours) &amp; Mme Asma AYARI (TP)</dd>
   <dt>Dépôt GitHub</dt><dd><a href="https://github.com/habibslimani-commits/minishop">github.com/habibslimani-commits/minishop</a></dd>
  </dl>
 </div>
 <div class="phones">{phones}</div>
</div></header>
<nav class="toc"><div class="scroll">
 <a href="#presentation">1. Présentation</a><a href="#competences">2. Compétences &amp; traces</a>
 <a href="#ac1">AC 1</a><a href="#ac2">AC 2</a><a href="#ac3">AC 3</a><a href="#ac4">AC 4</a>
 <a href="#mise-en-situation">3. Mise en situation</a><a href="#auto-evaluation">4. Auto-évaluation</a>
</div></nav>
""")

    # 1 -----------------------------------------------------------------
    p.append(f"""<section class="band" id="presentation"><div class="wrap">
<h2>1. Présentation de la SAÉ et cadre du projet</h2>
<p>La SAÉ « Conception et Déploiement d'une Solution Mobile » m'a demandé de concevoir, développer, tester et versionner
une application mobile complète. J'ai mené <b>deux applications</b> : <b>Mini-Shop Manager</b>, le projet fil rouge
construit TP après TP, puis <b>LocaCar</b>, une application de location de voitures que j'ai développée seul pour réinvestir
les mêmes compétences sur un besoin client différent.</p>
<div class="cols">
 <div class="card"><h3 style="margin-top:0;color:var(--ms)">Mini-Shop Manager — application support</h3>
  <p><b>Besoin :</b> un petit commerçant veut gérer son catalogue sur smartphone, ajouter des produits, prendre des commandes et
  envoyer des promotions, même sans connexion internet fiable.</p>
  <ul><li>Connexion « Se souvenir de moi », profil personnalisé, déconnexion</li>
  <li>Catalogue (JSON + SQLite) en grille de cartes, ajout de produit, détail</li>
  <li>Panier, commande, historique « Mes commandes »</li>
  <li>Notification promo, site web et SMS (Intents implicites), démo du cycle de vie</li>
  <li>Portage en Flutter (Dart)</li></ul></div>
 <div class="card"><h3 style="margin-top:0;color:var(--lc)">LocaCar — use case personnel</h3>
  <p><b>Besoin :</b> une agence de location veut que ses clients consultent la flotte, comparent les véhicules,
  choisissent des dates et réservent depuis leur téléphone.</p>
  <ul><li>Connexion avec validation de l'e-mail et mémorisation</li>
  <li>Catalogue de 7 véhicules (JSON) avec filtres par catégorie mémorisés</li>
  <li>Fiche véhicule, choix des dates (DatePicker), calcul automatique du prix</li>
  <li>Réservations enregistrées dans SQLite, annulation par appui long</li>
  <li>Appel de l'agence (Intent implicite), gestion de la rotation</li></ul></div>
</div>
{INTRO_SHOTS}
<h3>Démarche : un projet fil rouge en 14 séances</h3>
{table(["Phase","Séances","Livrable principal"],[
 ["Mise en place","TP1","Android Studio, SDK, émulateur, dépôt GitHub, premier commit"],
 ["Composants &amp; navigation","TP2 – TP3","Écran Login → Profil « Bienvenue [username] », Intents"],
 ["Interfaces &amp; listes","TP4 – TP5","Layouts XML, catalogue en liste dynamique avec adaptateur"],
 ["Persistance","TP6 – TP7","Login persistant, catalogue JSON local + SQLite"],
 ["Finalisation Android","TP8","Notification promo, panier et commandes"],
 ["Version Flutter","TP9 – TP13","Login, profil, catalogue JSON, persistance en Dart"],
 ["Clôture","TP14","Démonstration, portfolio, mise en situation LocaCar"]],"stack")}
<h3>Environnement technique</h3>
<p>Android Studio, Kotlin, layouts XML, AGP 9 / Gradle 9.6, émulateur Pixel 7a (API 34), Logcat, Git / GitHub,
Flutter SDK et Dart.</p>
</div></section>""")

    # 2 -----------------------------------------------------------------
    p.append(f"""<section class="band soft" id="competences"><div class="wrap">
<h2>2. Compétences visées &amp; traces</h2>
<p>Chaque apprentissage critique (AC) est prouvé par des traces réelles : extraits du code source, captures d'écran prises
sur l'émulateur et commits GitHub. Les traces viennent surtout de Mini-Shop Manager ; LocaCar les complète.</p>
<div class="legend"><span><i class="dot" style="background:var(--ms)"></i>Capture Mini-Shop Manager</span>
<span><i class="dot" style="background:var(--lc)"></i>Capture LocaCar</span></div>
{table(["AC","Compétence","Où le voir"],[
 ["AC 1","Conception UI/UX mobile","12 layouts XML Mini-Shop, 6 layouts LocaCar"],
 ["AC 2","Logique applicative Kotlin","8 Activities Mini-Shop, 4 Activities LocaCar, 5 adaptateurs"],
 ["AC 3","Données &amp; persistance","SharedPreferences, 2 fichiers JSON, 2 bases SQLite"],
 ["AC 4","Environnement, versionnement, déploiement","12 commits GitHub, version Flutter"]],"stack")}
</div></section>""")

    # AC1
    p.append(f"""<section class="band" id="ac1"><div class="wrap">
<div class="ac-head"><span class="ac-tag">AC 1</span><h2>Conception UI/UX mobile (Interfaces &amp; Ergonomie)</h2></div>
<blockquote>« Concevoir et maquetter des interfaces utilisateur ergonomiques et réactives pour terminaux mobiles, en structurant
les composants graphiques en XML (Layouts, Vues et Contraintes). »</blockquote>
<h3>Ce que j'ai réalisé</h3>
<ul>
<li><b>Choix du gabarit selon l'écran :</b> LinearLayout vertical pour les formulaires (lecture de haut en bas),
ConstraintLayout pour les écrans composés (connexion LocaCar, cartes du catalogue), FrameLayout pour superposer un badge à une image.</li>
<li><b>Réutilisation :</b> <code>header.xml</code> inclus avec <code>&lt;include&gt;</code> dans chaque écran Mini-Shop ;
layouts de ligne <code>item_product_card.xml</code>, <code>item_cart.xml</code>, <code>item_order.xml</code>, <code>item_car.xml</code>.</li>
<li><b>Ressources séparées du code :</b> couleurs dans <code>colors.xml</code>, textes dans <code>strings.xml</code>, formes et dégradés
dans <code>res/drawable</code>, illustrations vectorielles (produits, voitures) plutôt que des images bitmap.</li>
<li><b>Évolution du design :</b> la v1 (listes simples) est devenue une v2 en cartes Material avec en-tête en dégradé,
avatar et boutons à icônes.</li>
</ul>
<h3>Choix ergonomiques</h3>
<ul>
<li>Navigation hiérarchique claire avec flèche retour (<code>parentActivityName</code>).</li>
<li><code>inputType</code> adapté à chaque champ (e-mail, mot de passe, nombre) pour afficher le bon clavier.</li>
<li>Tailles en dp, textes en sp, zones tactiles d'au moins 48 dp, boutons pleine largeur.</li>
<li>Retour immédiat : Toast, Snackbar « Voir le panier », badges « JSON / Nouveau » et « Disponible / Indisponible ».</li>
<li>État vide prévu (« Aucune réservation pour le moment ») et véhicule indisponible grisé.</li>
</ul>
{code("xml","Trace 1 — carte produit Mini-Shop (item_product_card.xml)",T_CARD_XML)}
{code("xml","Trace 2 — écran de connexion LocaCar en ConstraintLayout (activity_login.xml)",T_LOGIN_XML)}
{AC1_SHOTS}{AC1_LC}
<div class="bilan"><b>Bilan.</b> Je sais choisir le gabarit adapté, structurer une interface en XML avec des contraintes,
réutiliser des composants et faire évoluer un design vers Material. Axe de progrès : thème sombre et tests sur tablette.</div>
</div></section>""")

    # AC2
    p.append(f"""<section class="band soft" id="ac2"><div class="wrap">
<div class="ac-head"><span class="ac-tag">AC 2</span><h2>Développement &amp; logique applicative (Programmation Android)</h2></div>
<blockquote>« Développer la logique applicative et l'architecture d'une application mobile Android native en langage Kotlin,
en gérant le cycle de vie des Activités et la navigation inter-écrans via des Intents et des Adaptateurs »</blockquote>
<h3>Architecture de Mini-Shop Manager</h3>
{table(["Activity","Rôle"],[
 ["LoginActivity","Point d'entrée (LAUNCHER), connexion + « Se souvenir de moi »"],
 ["ProfileActivity","Bienvenue, catalogue, commandes, promo, site web, SMS, déconnexion"],
 ["CatalogActivity","RecyclerView en grille (GridLayoutManager), ajout au panier"],
 ["ProductDetailActivity","Détail reçu par les extras de l'Intent, quantité"],
 ["AddProductActivity","Formulaire validé puis insertion SQLite"],
 ["CartActivity / OrdersActivity","Panier (singleton CartManager) et historique des commandes"],
 ["LifeCycleActivity","Démonstration du cycle de vie dans Logcat (tag LIFECYCLE)"]],"stack")}
<p>Chaque écran hérite d'<code>AppCompatActivity</code>, est lié à son layout par <code>setContentView()</code> et déclaré dans
<code>AndroidManifest.xml</code>. Les données partagées sont isolées dans des classes dédiées : modèle <code>Produit</code>,
<code>DBHelper</code>, <code>CartManager</code>, <code>NotificationHelper</code>.</p>
{code("kotlin","Trace 3 — Intents explicite (avec extra) et implicites",T_INTENTS)}
{code("kotlin","Trace 4 — Adaptateur RecyclerView et rafraîchissement dans onResume()",T_ADAPTER)}
{code("kotlin","Trace 5 — cycle de vie observé dans Logcat (LifeCycleActivity)",T_LIFECYCLE)}
<p><b>Ce que j'ai observé :</b> au lancement <code>onCreate → onStart → onResume</code> ; bouton Home <code>onPause → onStop</code> ;
retour <code>onRestart → onStart → onResume</code>. J'en ai déduit où recharger les données (<code>onResume</code>) et où
sauvegarder l'état (<code>onPause</code>, <code>onSaveInstanceState</code>). Pour la notification promo, je gère aussi la
permission <code>POST_NOTIFICATIONS</code> d'Android 13 avec <code>onRequestPermissionsResult</code>.</p>
{AC2_SHOTS}
<div class="bilan"><b>Bilan.</b> Je maîtrise les Activities, le cycle de vie, les Intents explicites et implicites, le passage de
données et les adaptateurs (SimpleAdapter puis RecyclerView). Axe de progrès : séparer la logique de l'interface avec
ViewModel (architecture MVVM).</div>
</div></section>""")

    # AC3
    p.append(f"""<section class="band" id="ac3"><div class="wrap">
<div class="ac-head"><span class="ac-tag">AC 3</span><h2>Gestion des données &amp; persistance (Stockage local &amp; Modélisation)</h2></div>
<blockquote>« Concevoir et exploiter des mécanismes de persistance et de manipulation de données (SharedPreferences, fichiers JSON
locaux et base de données SQLite), garantissant la cohérence et la conservation de l'état applicatif »</blockquote>
<h3>Le bon stockage pour chaque donnée</h3>
{table(["Mécanisme","Mini-Shop Manager","LocaCar","Pourquoi"],[
 ["SharedPreferences","Nom d'utilisateur, case « Se souvenir de moi »","E-mail, case cochée, dernier filtre de catégorie","Petites données clé/valeur, fichier XML privé"],
 ["Fichier JSON (assets)","produits.json : catalogue initial","voitures.json : flotte de 7 véhicules","Données structurées en lecture seule, livrées avec l'app"],
 ["SQLite","minishop.db : tables produits et commandes","locacar.db : table reservations","Données créées par l'utilisateur, ajout / lecture / suppression durables"],
 ["onSaveInstanceState","—","Filtre et dates choisies","Survivre à la rotation de l'écran"]],"stack")}
{code("kotlin","Trace 6 — pattern « Remember Me » (LoginActivity, Mini-Shop)",T_PREFS)}
{code("kotlin","Trace 7 — lecture du catalogue JSON local avec gestion d'erreur",T_JSON)}
{code("kotlin","Trace 8 — base SQLite versionnée : produits puis commandes (DBHelper)",T_SQLITE)}
<h3>Cohérence des données</h3>
<ul>
<li>Validation avant insertion (champ vide, prix ou e-mail invalide, dates incohérentes) et message d'erreur sur le champ.</li>
<li>Contraintes dans le schéma : <code>NOT NULL</code>, <code>CHECK(prix &gt;= 0)</code>, <code>CHECK(jours &gt; 0)</code>.</li>
<li>Migration sans perte : passage de <code>minishop.db</code> en version 2 dans <code>onUpgrade()</code>.</li>
<li>Liste rechargée depuis la base dans <code>onResume()</code> après chaque ajout, commande ou annulation.</li>
</ul>
{AC3_SHOTS}
<div class="bilan"><b>Bilan.</b> Je sais modéliser une donnée, choisir le mécanisme de stockage adapté et garder une base
cohérente dans le temps. Axe de progrès : Room (DAO + entités) et EncryptedSharedPreferences pour les données sensibles.</div>
</div></section>""")

    # AC4
    commits = [["bec06db","Initialisation projet Android"],
               ["45c15b2","TP1-2 : passage au projet MiniShopManager (Kotlin + XML) : Gradle, Manifest, ressources"],
               ["6ca39cf","TP4 : interfaces XML (header réutilisable, login, profil, catalogue, item produit, ajout, détail)"],
               ["5efa4db","TP2-3 : Activities, cycle de vie, Intents explicites/implicites, passage du username"],
               ["a6d10b1","TP6 : login persistant avec SharedPreferences (Remember Me) et déconnexion"],
               ["e1acbc2","TP5-7 : catalogue JSON local + SQLite, ListView avec SimpleAdapter, ajout de produit"],
               ["915394e","TP8 : notification locale promo (canal + permission POST_NOTIFICATIONS)"],
               ["2e720cc","TP9-13 : version Flutter (login persistant, profil, catalogue JSON, ajout, promo)"],
               ["4d0b190","README : structure du projet et instructions de lancement"],
               ["09e273b","Ajout du portfolio SAÉ (PDF) et des captures d'écran dans le README"],
               ["6eaa64e","Panier, commandes (SQLite) et nouveau design : cartes RecyclerView, illustrations produits"],
               ["393c77a","Portfolio et README mis à jour avec le panier, les commandes et le nouveau design"]]
    commits = [[f"<code>{a}</code>", esc(b)] for a, b in commits]
    p.append(f"""<section class="band soft" id="ac4"><div class="wrap">
<div class="ac-head"><span class="ac-tag">AC 4</span><h2>Environnement, versionnement &amp; déploiement (Outillage &amp; Multiplateforme)</h2></div>
<blockquote>« Configurer l'environnement de développement mobile (Android Studio, Émulateur), assurer la traçabilité et le
versionnement du code source sur GitHub, et initier le déploiement multiplateforme (optionnel sur Flutter) »</blockquote>
<h3>Environnement configuré</h3>
<ul>
<li>Android Studio, SDK Android (compileSdk 37), Gradle 9.6 avec Kotlin intégré à AGP 9, catalogue de versions <code>libs.versions.toml</code>.</li>
<li>Émulateur Pixel 7a (API 34) créé dans le Device Manager ; débogage avec Logcat et le Database Inspector.</li>
<li>Pour LocaCar, j'ai réutilisé la même configuration Gradle et automatisé les tests visuels avec <code>adb</code>
(installation de l'APK, navigation, captures d'écran).</li>
<li>Flutter SDK et plugins Flutter / Dart installés dans Android Studio.</li>
</ul>
{AC4_SHOT}
<h3>Versionnement sur GitHub</h3>
<p>Un dépôt unique, un commit + push à la fin de chaque TP, des messages qui disent ce qui a changé, un <code>.gitignore</code> qui
exclut <code>build/</code>, <code>.gradle/</code> et <code>local.properties</code>.</p>
{code("bash","Mise en place du dépôt (TP1)",T_GIT)}
{table(["Commit","Contenu"],commits)}
<h3>Déploiement multiplateforme avec Flutter</h3>
<p>J'ai porté Mini-Shop Manager en Flutter (<code>flutter_app/</code>) : une seule base de code Dart pour Android et iOS,
avec connexion persistante, profil, catalogue JSON, ajout de produit et promo.</p>
{code("dart","Trace 9 — catalogue JSON et persistance en Flutter",T_FLUTTER)}
{table(["Critère","Android natif (Kotlin)","Flutter (Dart)"],[
 ["Interface","Layouts XML + Activities","Arbre de widgets déclaratif"],
 ["Navigation","Intents","Navigator / routes"],
 ["Listes","RecyclerView + Adapter","ListView.builder"],
 ["Clé / valeur","SharedPreferences","package shared_preferences"],
 ["Retour utilisateur","Toast / Snackbar","SnackBar"],
 ["Plateformes","Android","Android, iOS, Web, Desktop"]],"stack")}
<div class="bilan"><b>Bilan.</b> Je sais installer et configurer un environnement mobile complet, tester sur émulateur, versionner
proprement et porter une application vers Flutter. Axe de progrès : branches par fonctionnalité, APK signé et build automatique
avec GitHub Actions.</div>
</div></section>""")

    # 3 ----------------------------------------------------------------
    p.append(f"""<section class="band lcband" id="mise-en-situation"><div class="wrap">
<div class="ac-head"><span class="ac-tag">Use case</span><h2>3. Mise en situation professionnelle : LocaCar</h2></div>
<p>Je me place dans le rôle d'un développeur mobile junior à qui une agence demande une application de réservation.
J'ai mené le projet seul, de l'analyse du besoin aux tests sur émulateur, en réutilisant les compétences AC 1 à AC 4.</p>
<h3>Le client et son besoin</h3>
<blockquote>Client : une agence de location de voitures à Tunis (citadines, berlines, SUV, premium, minibus). Aujourd'hui les
réservations se font par téléphone et sur un cahier. Le gérant : « Je veux que mes clients voient les voitures disponibles,
connaissent le prix exact pour leurs dates et réservent sans m'appeler. Ils doivent pouvoir retrouver ou annuler leur réservation. »</blockquote>
<h3>Use case principal : « Réserver un véhicule »</h3>
{table(["Élément","Description"],[
 ["Acteur","Client de l'agence"],
 ["Précondition","Application installée ; le client s'est déjà connecté une fois"],
 ["Déclencheur","Le client a besoin d'une voiture pour un déplacement"],
 ["Résultat attendu","Réservation enregistrée durablement, visible dans « Mes réservations », prix total connu"]],"stack")}
<h3>Scénario nominal</h3>
<ol>
<li>Le client ouvre LocaCar : son e-mail est déjà rempli (SharedPreferences — AC 3).</li>
<li>Il se connecte ; l'e-mail est validé puis transmis au catalogue par un Intent explicite (AC 2).</li>
<li>Le catalogue affiche les 7 véhicules lus dans <code>voitures.json</code> en cartes (RecyclerView — AC 1 / AC 2 / AC 3).</li>
<li>Il filtre par catégorie ; le filtre est mémorisé pour la prochaine ouverture.</li>
<li>Il ouvre la fiche d'un véhicule (objet <code>Serializable</code> passé en extra) et choisit ses dates avec un DatePicker.</li>
<li>L'application calcule le nombre de jours et le total, puis affiche un récapitulatif à confirmer.</li>
<li>La réservation est insérée dans SQLite et apparaît dans « Mes réservations ».</li>
</ol>
<h3>Scénarios alternatifs</h3>
<ul>
<li>E-mail invalide ou mot de passe trop court : erreur affichée sur le champ, pas de connexion.</li>
<li>Date de restitution avant la prise en charge : total non calculé, réservation refusée.</li>
<li>Véhicule déjà loué : carte grisée, badge « Indisponible », message à la place de la fiche.</li>
<li>Changement d'avis : appui long sur une réservation puis confirmation d'annulation (suppression SQLite).</li>
<li>Question : menu « Appeler l'agence » qui ouvre le composeur (Intent implicite <code>ACTION_DIAL</code>).</li>
</ul>
<h3>Maquettes des écrans</h3>
<p>Maquettes réalisées à partir des layouts XML et des données réelles de <code>voitures.json</code> (mêmes couleurs, textes et dimensions).</p>
{lc([("lc_maquette_catalogue.jpg","Maquette – catalogue"),("lc_maquette_detail.jpg","Maquette – fiche véhicule et réservation")])}
{('<h3>Le parcours sur l\'émulateur</h3>' + UC_SHOTS) if UC_SHOTS else ''}
<h3>Réalisation technique</h3>
{code("json","Données : assets/voitures.json (extrait)",T_LC_JSON)}
{code("kotlin","Navigation, calcul du prix, confirmation et sauvegarde d'état (DetailActivity)",T_LC_DETAIL)}
{code("sql","Modèle de données SQLite (DBHelper LocaCar)",T_LC_SQL)}
<h3>Organisation du travail comme en entreprise</h3>
{table(["Étape","Action","AC"],[
 ["Analyse","Recueil du besoin, rédaction du use case et des scénarios alternatifs","AC 1"],
 ["Maquettage","4 écrans, palette sarcelle / ambre, navigation hiérarchique","AC 1"],
 ["Développement","4 Activities, 2 adaptateurs, Intents explicites et implicite, dialogues","AC 2"],
 ["Données","Modèle Voiture, JSON, table reservations, préférences","AC 3"],
 ["Tests","Script adb : installation, parcours complet, captures, relance de l'app","AC 2 / AC 4"],
 ["Livraison","Projet Android Studio documenté (README), prêt à être versionné sur GitHub","AC 4"]],"stack")}
<h3>Difficultés rencontrées et solutions</h3>
{table(["Difficulté","Solution appliquée"],[
 ["Une seule icône de voiture pour 7 modèles de couleurs différentes","Vecteur découpé en deux calques (carrosserie teintée + vitres et roues) assemblés dans un LayerDrawable"],
 ["Dates perdues quand on tourne l'écran","Sauvegarde dans onSaveInstanceState() et restauration dans onCreate()"],
 ["getSerializableExtra déprécié sur Android 13+","Version typée si SDK ≥ 33, ancienne version sinon"],
 ["Liste des réservations pas à jour après une annulation","Rechargement depuis SQLite dans onResume() et après chaque suppression"],
 ["Prix affichés de façon incohérente","Objet Format partagé (montant en DT, dates dd/MM/yyyy)"]],"stack")}
<div class="bilan"><b>Ce que ce use case prouve.</b> Je suis capable de partir d'un besoin client nouveau et de livrer seul une
application Android cohérente, en réutilisant les bonnes pratiques de Mini-Shop Manager plutôt qu'en copiant son code.</div>
</div></section>""")

    # 4 ----------------------------------------------------------------
    meters = [("AC 1 · UI/UX mobile", 85), ("AC 2 · Logique Kotlin", 85), ("AC 3 · Données & persistance", 80),
              ("AC 4 · Outillage & déploiement", 75)]
    mhtml = "".join(f'<div class="meter"><span>{esc(n)}</span><div class="bar"><span style="width:{v}%"></span></div><b>{v} %</b></div>'
                    for n, v in meters)
    p.append(f"""<section class="band soft" id="auto-evaluation"><div class="wrap">
<h2>4. Auto-évaluation et réflexions</h2>
<p>Mon niveau de maîtrise estimé pour chaque AC, au regard des traces présentées :</p>
{mhtml}
{table(["AC","Niveau","Ce qui le justifie","Ce qu'il me reste à travailler"],[
 ["AC 1","Acquis","Deux designs complets, ConstraintLayout, cartes Material, états vides","Thème sombre, accessibilité (TalkBack), tablettes"],
 ["AC 2","Acquis","12 Activities au total, Intents, adaptateurs, permissions, dialogues","Architecture MVVM, coroutines"],
 ["AC 3","Acquis","3 mécanismes utilisés dans 2 apps, migration de base, contraintes","Room, chiffrement, synchronisation avec une API"],
 ["AC 4","En cours de consolidation","GitHub tenu à chaque TP, version Flutter, tests via adb","Branches, APK signé, CI GitHub Actions, publication Play Store"]],"stack")}
<div class="cols">
 <div class="card"><h3 style="margin-top:0">Mes points forts</h3>
 <ul><li>Je justifie mes choix (gabarit, stockage, navigation) par rapport à l'utilisateur.</li>
 <li>Je fais évoluer une application sans casser l'existant (migration SQLite v1 → v2).</li>
 <li>Je documente et je versionne mon travail (README, messages de commit clairs).</li>
 <li>Je sais transférer mes acquis à un nouveau besoin (LocaCar).</li></ul></div>
 <div class="card"><h3 style="margin-top:0">Ce qui a été difficile</h3>
 <ul><li>Comprendre l'ordre réel du cycle de vie : je l'ai résolu en le traçant dans Logcat.</li>
 <li>Les permissions d'Android 13 pour les notifications.</li>
 <li>Garder les listes à jour après une modification de la base.</li>
 <li>Passer de la logique impérative d'Android à la logique déclarative de Flutter.</li></ul></div>
</div>
<h3>Réflexions</h3>
<p>Cette SAÉ m'a fait passer d'exercices isolés à un vrai produit : chaque TP ajoutait une brique au même projet, ce qui
oblige à écrire un code qu'on peut reprendre plus tard. LocaCar m'a montré que les mêmes briques (liste + détail + formulaire
+ stockage local) se retrouvent dans des métiers très différents ; ce qui change, c'est la modélisation des données et les
règles métier (dates, disponibilité, prix).</p>
<p>Le choix entre natif et Flutter dépend du contexte : le natif donne un accès complet au système Android ; Flutter fait gagner
du temps quand le client veut aussi une version iOS.</p>
<h3>Perspectives</h3>
<ul><li>Connecter les deux applications à une API REST ou à Firebase pour partager les données entre appareils.</li>
<li>Ajouter un espace gérant à LocaCar (gestion de la flotte et des disponibilités).</li>
<li>Publier une version signée sur le Google Play Store.</li></ul>
</div></section>
<footer class="band">Habib SLIMANI · GTIC L3 – Groupe 1 · Portfolio SAÉ « Conception et Déploiement d'une Solution Mobile » · 2026</footer>
</body></html>""")
    return "".join(p)


if __name__ == "__main__":
    out = os.path.join(HERE, "index.html")
    open(out, "w", encoding="utf-8").write(page())
    print("ok", out)
