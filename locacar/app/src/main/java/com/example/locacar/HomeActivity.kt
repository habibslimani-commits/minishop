package com.example.locacar

import android.content.Intent
import android.net.Uri
import android.os.Bundle
import android.view.Menu
import android.view.MenuItem
import android.widget.LinearLayout
import android.widget.TextView
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import androidx.core.content.ContextCompat
import androidx.recyclerview.widget.LinearLayoutManager
import androidx.recyclerview.widget.RecyclerView

/** Catalogue des véhicules avec filtre par catégorie mémorisé. */
class HomeActivity : AppCompatActivity() {

    companion object {
        const val KEY_FILTRE = "FILTRE_CATEGORIE"
        const val EXTRA_VOITURE = "voiture"
        private const val TOUS = "Tous"
    }

    private lateinit var catalogue: List<Voiture>
    private lateinit var adapter: VoitureAdapter
    private lateinit var tvCount: TextView
    private lateinit var chipsRow: LinearLayout
    private var filtre = TOUS

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_home)
        supportActionBar?.elevation = 0f
        title = getString(R.string.app_name)

        val prefs = getSharedPreferences(LoginActivity.PREFS, MODE_PRIVATE)
        val email = intent.getStringExtra(LoginActivity.EXTRA_EMAIL)
            ?: prefs.getString(LoginActivity.KEY_EMAIL, "client@locacar.tn")!!
        val prenom = email.substringBefore("@").substringBefore(".").replaceFirstChar { it.uppercase() }
        findViewById<TextView>(R.id.tvHello).text = "Bonjour $prenom 👋"

        tvCount = findViewById(R.id.tvCount)
        chipsRow = findViewById(R.id.chipsRow)
        findViewById<TextView>(R.id.btnBookings).setOnClickListener {
            startActivity(Intent(this, ReservationsActivity::class.java))
        }

        catalogue = CatalogueRepository.charger(this)
        filtre = savedInstanceState?.getString(KEY_FILTRE)
            ?: prefs.getString(KEY_FILTRE, TOUS) ?: TOUS

        adapter = VoitureAdapter(emptyList()) { v ->
            if (v.disponible) {
                startActivity(Intent(this, DetailActivity::class.java).putExtra(EXTRA_VOITURE, v))
            } else {
                Toast.makeText(this, "${v.nom} est déjà loué(e) en ce moment", Toast.LENGTH_SHORT).show()
            }
        }
        findViewById<RecyclerView>(R.id.rvCars).apply {
            layoutManager = LinearLayoutManager(this@HomeActivity)
            adapter = this@HomeActivity.adapter
        }

        construireChips()
        appliquerFiltre()
    }

    private fun construireChips() {
        val categories = listOf(TOUS) + catalogue.map { it.categorie }.distinct()
        chipsRow.removeAllViews()
        categories.forEach { cat ->
            val chip = TextView(this).apply {
                text = cat
                textSize = 14f
                setPadding(36, 16, 36, 16)
                setOnClickListener {
                    filtre = cat
                    getSharedPreferences(LoginActivity.PREFS, MODE_PRIVATE)
                        .edit().putString(KEY_FILTRE, cat).apply()
                    appliquerFiltre()
                }
            }
            val lp = LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.WRAP_CONTENT, LinearLayout.LayoutParams.WRAP_CONTENT
            ).apply { marginEnd = 16 }
            chipsRow.addView(chip, lp)
        }
    }

    private fun appliquerFiltre() {
        val liste = if (filtre == TOUS) catalogue else catalogue.filter { it.categorie == filtre }
        adapter.mettreAJour(liste)
        tvCount.text = getString(R.string.cars_count, liste.size) +
            " · ${liste.count { it.disponible }} disponible(s)"
        for (i in 0 until chipsRow.childCount) {
            val chip = chipsRow.getChildAt(i) as TextView
            val actif = chip.text == filtre
            chip.setBackgroundResource(if (actif) R.drawable.bg_chip_selected else R.drawable.bg_chip)
            chip.setTextColor(ContextCompat.getColor(this, if (actif) R.color.primary_dark else R.color.white))
        }
    }

    override fun onSaveInstanceState(outState: Bundle) {
        super.onSaveInstanceState(outState)
        outState.putString(KEY_FILTRE, filtre)
    }

    override fun onCreateOptionsMenu(menu: Menu): Boolean {
        menuInflater.inflate(R.menu.menu_home, menu)
        return true
    }

    override fun onOptionsItemSelected(item: MenuItem): Boolean = when (item.itemId) {
        R.id.action_bookings -> {
            startActivity(Intent(this, ReservationsActivity::class.java)); true
        }
        R.id.action_call -> {
            // Intent implicite : ouverture du composeur téléphonique
            startActivity(Intent(Intent.ACTION_DIAL, Uri.parse("tel:+21671000000"))); true
        }
        R.id.action_logout -> {
            getSharedPreferences(LoginActivity.PREFS, MODE_PRIVATE).edit()
                .remove(LoginActivity.KEY_REMEMBER).apply()
            startActivity(Intent(this, LoginActivity::class.java))
            finish(); true
        }
        else -> super.onOptionsItemSelected(item)
    }
}
