package com.example.locacar

import android.content.Context
import org.json.JSONArray
import java.io.Serializable

/** Modèle de données d'un véhicule du catalogue. */
data class Voiture(
    val id: Int,
    val marque: String,
    val modele: String,
    val categorie: String,
    val prixJour: Double,
    val places: Int,
    val boite: String,
    val carburant: String,
    val couleur: String,
    val disponible: Boolean,
    val description: String
) : Serializable {
    val nom: String get() = "$marque $modele"
}

/** Lecture du catalogue depuis le fichier local assets/voitures.json. */
object CatalogueRepository {

    fun charger(context: Context): List<Voiture> {
        val json = context.assets.open("voitures.json").bufferedReader().use { it.readText() }
        val tableau = JSONArray(json)
        val liste = mutableListOf<Voiture>()
        for (i in 0 until tableau.length()) {
            val o = tableau.getJSONObject(i)
            liste.add(
                Voiture(
                    id = o.getInt("id"),
                    marque = o.getString("marque"),
                    modele = o.getString("modele"),
                    categorie = o.getString("categorie"),
                    prixJour = o.getDouble("prixJour"),
                    places = o.getInt("places"),
                    boite = o.getString("boite"),
                    carburant = o.getString("carburant"),
                    couleur = o.getString("couleur"),
                    disponible = o.getBoolean("disponible"),
                    description = o.getString("description")
                )
            )
        }
        return liste
    }
}
