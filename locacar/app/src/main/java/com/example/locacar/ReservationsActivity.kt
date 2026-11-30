package com.example.locacar

import android.os.Bundle
import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import android.widget.TextView
import android.widget.Toast
import androidx.appcompat.app.AlertDialog
import androidx.appcompat.app.AppCompatActivity
import androidx.recyclerview.widget.LinearLayoutManager
import androidx.recyclerview.widget.RecyclerView

/** Historique des réservations lu depuis SQLite ; appui long pour annuler. */
class ReservationsActivity : AppCompatActivity() {

    private lateinit var db: DBHelper
    private lateinit var rv: RecyclerView
    private lateinit var tvEmpty: TextView

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_reservations)
        title = getString(R.string.my_bookings)
        supportActionBar?.setDisplayHomeAsUpEnabled(true)

        db = DBHelper(this)
        rv = findViewById(R.id.rvBookings)
        tvEmpty = findViewById(R.id.tvEmpty)
        rv.layoutManager = LinearLayoutManager(this)
    }

    override fun onResume() {
        super.onResume()
        charger()
    }

    private fun charger() {
        val liste = db.lister()
        tvEmpty.visibility = if (liste.isEmpty()) View.VISIBLE else View.GONE
        rv.adapter = ReservationAdapter(liste) { r -> demanderAnnulation(r) }
        supportActionBar?.subtitle = "${liste.size} réservation(s)"
    }

    private fun demanderAnnulation(r: Reservation) {
        AlertDialog.Builder(this)
            .setTitle("Annuler la réservation ?")
            .setMessage("${r.voiture} du ${r.dateDebut} au ${r.dateFin}")
            .setPositiveButton("Oui, annuler") { _, _ ->
                db.annuler(r.id)
                Toast.makeText(this, "Réservation annulée", Toast.LENGTH_SHORT).show()
                charger()
            }
            .setNegativeButton("Non", null)
            .show()
    }

    override fun onSupportNavigateUp(): Boolean {
        finish(); return true
    }
}

class ReservationAdapter(
    private val items: List<Reservation>,
    private val onLongClick: (Reservation) -> Unit
) : RecyclerView.Adapter<ReservationAdapter.VH>() {

    class VH(v: View) : RecyclerView.ViewHolder(v) {
        val ref: TextView = v.findViewById(R.id.tvRef)
        val car: TextView = v.findViewById(R.id.tvCar)
        val dates: TextView = v.findViewById(R.id.tvDates)
        val total: TextView = v.findViewById(R.id.tvTotal)
    }

    override fun onCreateViewHolder(parent: ViewGroup, viewType: Int) =
        VH(LayoutInflater.from(parent.context).inflate(R.layout.item_reservation, parent, false))

    override fun getItemCount() = items.size

    override fun onBindViewHolder(h: VH, position: Int) {
        val r = items[position]
        h.ref.text = "Réservation n°${r.id}"
        h.car.text = r.voiture
        h.dates.text = "Du ${r.dateDebut} au ${r.dateFin} · ${r.jours} jour(s)"
        h.total.text = Format.prix(r.total)
        h.itemView.setOnLongClickListener { onLongClick(r); true }
    }
}
