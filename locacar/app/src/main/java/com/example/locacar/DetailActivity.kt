package com.example.locacar

import android.app.DatePickerDialog
import android.content.Intent
import android.os.Build
import android.os.Bundle
import android.widget.Button
import android.widget.ImageView
import android.widget.TextView
import android.widget.Toast
import androidx.appcompat.app.AlertDialog
import androidx.appcompat.app.AppCompatActivity
import java.util.Calendar
import java.util.concurrent.TimeUnit

/** Détail d'un véhicule, choix des dates et calcul du prix total. */
class DetailActivity : AppCompatActivity() {

    private lateinit var voiture: Voiture
    private val debut: Calendar = Calendar.getInstance().apply { add(Calendar.DAY_OF_MONTH, 1) }
    private val fin: Calendar = Calendar.getInstance().apply { add(Calendar.DAY_OF_MONTH, 4) }
    private lateinit var tvStart: TextView
    private lateinit var tvEnd: TextView
    private lateinit var tvTotal: TextView

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_detail)
        supportActionBar?.setDisplayHomeAsUpEnabled(true)
        supportActionBar?.elevation = 0f

        voiture = if (Build.VERSION.SDK_INT >= 33) {
            intent.getSerializableExtra(HomeActivity.EXTRA_VOITURE, Voiture::class.java)
        } else {
            @Suppress("DEPRECATION")
            intent.getSerializableExtra(HomeActivity.EXTRA_VOITURE) as? Voiture
        } ?: run { finish(); return }

        savedInstanceState?.let {
            debut.timeInMillis = it.getLong("debut")
            fin.timeInMillis = it.getLong("fin")
        }

        title = voiture.nom
        findViewById<ImageView>(R.id.imgCar).setImageDrawable(CarIcon.creer(this, voiture.couleur))
        findViewById<TextView>(R.id.tvCategory).text = voiture.categorie
        findViewById<TextView>(R.id.tvName).text = voiture.nom
        findViewById<TextView>(R.id.tvPrice).text = "${Format.prix(voiture.prixJour)} / jour"
        findViewById<TextView>(R.id.tvSeats).text = "${voiture.places} places"
        findViewById<TextView>(R.id.tvGear).text = voiture.boite
        findViewById<TextView>(R.id.tvFuel).text = voiture.carburant
        findViewById<TextView>(R.id.tvDescription).text = voiture.description

        tvStart = findViewById(R.id.tvStart)
        tvEnd = findViewById(R.id.tvEnd)
        tvTotal = findViewById(R.id.tvTotal)

        findViewById<android.view.View>(R.id.boxStart).setOnClickListener { choisirDate(debut) }
        findViewById<android.view.View>(R.id.boxEnd).setOnClickListener { choisirDate(fin) }
        findViewById<Button>(R.id.btnBook).setOnClickListener { confirmer() }

        rafraichir()
    }

    private fun nbJours(): Int =
        TimeUnit.MILLISECONDS.toDays(fin.timeInMillis - debut.timeInMillis).toInt()

    private fun choisirDate(cal: Calendar) {
        DatePickerDialog(
            this,
            { _, y, m, d -> cal.set(y, m, d); rafraichir() },
            cal.get(Calendar.YEAR), cal.get(Calendar.MONTH), cal.get(Calendar.DAY_OF_MONTH)
        ).apply { datePicker.minDate = System.currentTimeMillis() - 1000 }.show()
    }

    private fun rafraichir() {
        tvStart.text = Format.date.format(debut.time)
        tvEnd.text = Format.date.format(fin.time)
        val jours = nbJours()
        tvTotal.text = if (jours > 0)
            "$jours jour(s) × ${Format.prix(voiture.prixJour)} = ${Format.prix(jours * voiture.prixJour)}"
        else "La date de restitution doit suivre la prise en charge"
    }

    private fun confirmer() {
        val jours = nbJours()
        if (jours <= 0) {
            Toast.makeText(this, "Dates invalides", Toast.LENGTH_SHORT).show()
            return
        }
        val total = jours * voiture.prixJour
        AlertDialog.Builder(this)
            .setTitle("Confirmer la réservation")
            .setMessage(
                "${voiture.nom}\nDu ${tvStart.text} au ${tvEnd.text} ($jours jour(s))\n\nTotal : ${Format.prix(total)}"
            )
            .setPositiveButton("Confirmer") { _, _ ->
                val id = DBHelper(this).ajouter(
                    Reservation(0, voiture.id, voiture.nom, tvStart.text.toString(),
                        tvEnd.text.toString(), jours, total)
                )
                Toast.makeText(this, "Réservation n°$id enregistrée", Toast.LENGTH_LONG).show()
                startActivity(Intent(this, ReservationsActivity::class.java))
                finish()
            }
            .setNegativeButton("Annuler", null)
            .show()
    }

    override fun onSaveInstanceState(outState: Bundle) {
        super.onSaveInstanceState(outState)
        outState.putLong("debut", debut.timeInMillis)
        outState.putLong("fin", fin.timeInMillis)
    }

    override fun onSupportNavigateUp(): Boolean {
        finish(); return true
    }
}
