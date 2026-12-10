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
        self.assertEqual(app.force_brute(comptes, [], charset="A1!b"), [("DEMO_c", "A1!b")])


if __name__ == "__main__":
    unittest.main()
