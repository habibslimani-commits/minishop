package com.example.locacar

import android.content.Context
import android.graphics.Color
import android.graphics.drawable.Drawable
import android.graphics.drawable.LayerDrawable
import androidx.core.content.ContextCompat

/** Illustration d'un véhicule : carrosserie teintée à la couleur du modèle + vitres et roues. */
object CarIcon {
    fun creer(context: Context, couleur: String): Drawable {
        val carrosserie = ContextCompat.getDrawable(context, R.drawable.ic_car_body)!!.mutate()
        carrosserie.setTint(Color.parseColor(couleur))
        val details = ContextCompat.getDrawable(context, R.drawable.ic_car_parts)!!
        return LayerDrawable(arrayOf(carrosserie, details))
    }
}
