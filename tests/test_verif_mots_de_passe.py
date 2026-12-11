import unittest

import verif_mots_de_passe as app


class ChargementEtRecherchesTests(unittest.TestCase):
    def test_charge_listes_json_du_projet(self):
        donnees = app.charger_donnees()
        self.assertIn("demo", donnees["mots"])
        self.assertIn("Bleu", donnees["couleurs"])
        self.assertIn("!", donnees["speciaux"])

    def test_charge_base_synthetique(self):
        comptes = app.charger_utilisateurs()
        self.assertTrue(comptes)
        self.assertTrue(all(login.startswith("DEMO_") for login, _ in comptes))

    def test_recherches_par_dictionnaire(self):
        comptes = [("DEMO_a", "demo"), ("DEMO_b", "chat42"), ("DEMO_c", "soleilBleu")]
        self.assertEqual(app.trouver_mot_exact(comptes, ["demo"]), [("DEMO_a", "demo")])
        self.assertEqual(app.trouver_mot_nombre(comptes, ["chat"], borne=50), [("DEMO_b", "chat42")])
        self.assertEqual(app.trouver_mot_couleur(comptes, ["soleil"], ["Bleu"]), [("DEMO_c", "soleilBleu")])

    def test_recherches_speciales_et_force_brute_borne(self):
        comptes = [("DEMO_a", "cours!Vert"), ("DEMO_b", "demo?7"), ("DEMO_c", "A1!b")]
        self.assertEqual(app.trouver_mot_special_couleur(comptes, ["cours"], ["!"], ["Vert"]), [("DEMO_a", "cours!Vert")])
        self.assertEqual(app.trouver_mot_special_chiffre(comptes, ["demo"], ["?"], borne=10), [("DEMO_b", "demo?7")])
        # Alphabet volontairement minuscule : seules 2**4 possibilités sont testées.
        trouves, essais, complete = app.force_brute(comptes, [], charset="A1!b")
        self.assertEqual(trouves, [("DEMO_c", "A1!b")])
        self.assertEqual(essais, 28)
        self.assertTrue(complete)

    def test_force_brute_respecte_le_plafond(self):
        trouves, essais, complete = app.force_brute(
            [("DEMO_c", "bbbb")], [], charset="ab", max_candidates=5
        )
        self.assertEqual(trouves, [])
        self.assertEqual(essais, 5)
        self.assertFalse(complete)

    def test_affichage_masque_la_valeur(self):
        from contextlib import redirect_stdout
        from io import StringIO

        sortie = StringIO()
        with redirect_stdout(sortie):
            app.afficher_resultats("Test", [("DEMO_a", "mot-de-passe-fictif")])
        self.assertIn("valeur masquée", sortie.getvalue())
        self.assertNotIn("mot-de-passe-fictif", sortie.getvalue())


if __name__ == "__main__":
    unittest.main()
