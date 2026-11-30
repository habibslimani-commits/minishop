package com.example.locacar

import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import android.widget.ImageView
import android.widget.TextView
import androidx.core.content.ContextCompat
import androidx.recyclerview.widget.RecyclerView

/** Adaptateur du catalogue : une carte par véhicule (pattern ViewHolder). */
class VoitureAdapter(
    private var voitures: List<Voiture>,
    private val onClick: (Voiture) -> Unit
) : RecyclerView.Adapter<VoitureAdapter.VH>() {

    class VH(v: View) : RecyclerView.ViewHolder(v) {
        val img: ImageView = v.findViewById(R.id.imgCar)
        val nom: TextView = v.findViewById(R.id.tvName)
        val badge: TextView = v.findViewById(R.id.tvBadge)
        val specs: TextView = v.findViewById(R.id.tvSpecs)
        val prix: TextView = v.findViewById(R.id.tvPrice)
    }

    override fun onCreateViewHolder(parent: ViewGroup, viewType: Int): VH =
        VH(LayoutInflater.from(parent.context).inflate(R.layout.item_car, parent, false))

    override fun getItemCount() = voitures.size

    override fun onBindViewHolder(h: VH, position: Int) {
        val v = voitures[position]
        val ctx = h.itemView.context
        h.img.setImageDrawable(CarIcon.creer(ctx, v.couleur))
        h.nom.text = v.nom
        h.specs.text = "${v.categorie} · ${v.places} places · ${v.boite}"
        h.prix.text = "${Format.prix(v.prixJour)} / jour"
        if (v.disponible) {
            h.badge.text = ctx.getString(R.string.available)
            h.badge.setBackgroundResource(R.drawable.bg_badge_ok)
            h.badge.setTextColor(ContextCompat.getColor(ctx, R.color.success))
            h.itemView.alpha = 1f
        } else {
            h.badge.text = ctx.getString(R.string.unavailable)
            h.badge.setBackgroundResource(R.drawable.bg_badge_ko)
            h.badge.setTextColor(ContextCompat.getColor(ctx, R.color.danger))
            h.itemView.alpha = 0.6f
        }
        h.itemView.setOnClickListener { onClick(v) }
    }

    fun mettreAJour(nouvelles: List<Voiture>) {
        voitures = nouvelles
        notifyDataSetChanged()
    }
}
