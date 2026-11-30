package com.example.locacar

import android.content.ContentValues
import android.content.Context
import android.database.sqlite.SQLiteDatabase
import android.database.sqlite.SQLiteOpenHelper

/** Une réservation enregistrée en base. */
data class Reservation(
    val id: Int,
    val voitureId: Int,
    val voiture: String,
    val dateDebut: String,
    val dateFin: String,
    val jours: Int,
    val total: Double
)

/** Base SQLite locale "locacar.db" : table reservations. */
class DBHelper(context: Context) : SQLiteOpenHelper(context, DB_NAME, null, DB_VERSION) {

    companion object {
        const val DB_NAME = "locacar.db"
        const val DB_VERSION = 1
        const val TABLE = "reservations"
    }

    override fun onCreate(db: SQLiteDatabase) {
        db.execSQL(
            """
            CREATE TABLE $TABLE(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                voiture_id INTEGER NOT NULL,
                voiture TEXT NOT NULL,
                date_debut TEXT NOT NULL,
                date_fin TEXT NOT NULL,
                jours INTEGER NOT NULL CHECK(jours > 0),
                total REAL NOT NULL CHECK(total >= 0)
            )
            """.trimIndent()
        )
    }

    override fun onUpgrade(db: SQLiteDatabase, oldVersion: Int, newVersion: Int) {
        db.execSQL("DROP TABLE IF EXISTS $TABLE")
        onCreate(db)
    }

    fun ajouter(r: Reservation): Long {
        val values = ContentValues().apply {
            put("voiture_id", r.voitureId)
            put("voiture", r.voiture)
            put("date_debut", r.dateDebut)
            put("date_fin", r.dateFin)
            put("jours", r.jours)
            put("total", r.total)
        }
        return writableDatabase.insert(TABLE, null, values)
    }

    fun lister(): List<Reservation> {
        val liste = mutableListOf<Reservation>()
        readableDatabase.rawQuery(
            "SELECT id, voiture_id, voiture, date_debut, date_fin, jours, total FROM $TABLE ORDER BY id DESC",
            null
        ).use { c ->
            while (c.moveToNext()) {
                liste.add(
                    Reservation(
                        c.getInt(0), c.getInt(1), c.getString(2),
                        c.getString(3), c.getString(4), c.getInt(5), c.getDouble(6)
                    )
                )
            }
        }
        return liste
    }

    fun annuler(id: Int): Int = writableDatabase.delete(TABLE, "id = ?", arrayOf(id.toString()))
}
