CREATE TABLE IF NOT EXISTS utilisateur (
    login TEXT PRIMARY KEY,
    password TEXT NOT NULL
);

-- Données de démonstration uniquement : valeurs volontairement reconnaissables.
DELETE FROM utilisateur;

INSERT INTO utilisateur (login, password) VALUES
    ('DEMO_exact', 'soleil'),
    ('DEMO_nombre', 'chat42'),
    ('DEMO_couleur', 'soleilBleu'),
    ('DEMO_special_couleur', 'cours!Vert'),
    ('DEMO_special_nombre', 'demo?7'),
    ('DEMO_force4', 'aaaa');
