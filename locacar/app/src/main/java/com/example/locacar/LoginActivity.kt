package com.example.locacar

import android.content.Intent
import android.content.SharedPreferences
import android.os.Bundle
import android.util.Patterns
import android.widget.Button
import android.widget.CheckBox
import android.widget.EditText
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity

/** Connexion avec « Se souvenir de moi » (SharedPreferences). */
class LoginActivity : AppCompatActivity() {

    companion object {
        const val PREFS = "LocaCarPrefs"
        const val KEY_EMAIL = "EMAIL"
        const val KEY_REMEMBER = "REMEMBER"
        const val EXTRA_EMAIL = "email"
    }

    private lateinit var prefs: SharedPreferences
    private lateinit var etEmail: EditText
    private lateinit var etPassword: EditText
    private lateinit var cbRemember: CheckBox

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_login)
        supportActionBar?.hide()

        etEmail = findViewById(R.id.etEmail)
        etPassword = findViewById(R.id.etPassword)
        cbRemember = findViewById(R.id.cbRemember)
        prefs = getSharedPreferences(PREFS, MODE_PRIVATE)
        findViewById<android.widget.ImageView>(R.id.imgLogo)
            .setImageDrawable(CarIcon.creer(this, "#FFFFFF"))

        // Restauration de l'état sauvegardé
        etEmail.setText(prefs.getString(KEY_EMAIL, ""))
        cbRemember.isChecked = prefs.getBoolean(KEY_REMEMBER, false)

        findViewById<Button>(R.id.btnLogin).setOnClickListener { connecter() }
    }

    private fun connecter() {
        val email = etEmail.text.toString().trim()
        val password = etPassword.text.toString()

        when {
            !Patterns.EMAIL_ADDRESS.matcher(email).matches() -> {
                etEmail.error = "Adresse e-mail invalide"
                return
            }
            password.length < 4 -> {
                etPassword.error = "4 caractères minimum"
                return
            }
        }

        prefs.edit().apply {
            if (cbRemember.isChecked) {
                putString(KEY_EMAIL, email)
                putBoolean(KEY_REMEMBER, true)
            } else {
                remove(KEY_EMAIL)
                remove(KEY_REMEMBER)
            }
            apply()
        }

        Toast.makeText(this, "Bienvenue sur LocaCar !", Toast.LENGTH_SHORT).show()
        // Intent explicite vers le catalogue avec l'e-mail en extra
        startActivity(Intent(this, HomeActivity::class.java).putExtra(EXTRA_EMAIL, email))
        finish()
    }
}
