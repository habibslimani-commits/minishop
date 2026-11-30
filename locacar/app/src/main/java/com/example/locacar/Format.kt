package com.example.locacar

import java.text.NumberFormat
import java.text.SimpleDateFormat
import java.util.Locale

/** Formats d'affichage partagés (prix en dinars, dates). */
object Format {
    private val nombre = NumberFormat.getNumberInstance(Locale.FRANCE).apply {
        maximumFractionDigits = 0
    }
    val date = SimpleDateFormat("dd/MM/yyyy", Locale.FRANCE)

    fun prix(montant: Double): String = "${nombre.format(montant)} DT"
}
