\c donasi_mangrove;

CREATE TABLE IF NOT EXISTS donasi (
      id SERIAL PRIMARY KEY,
      donor VARCHAR(255),
      amount NUMERIC,
      campaign VARCHAR(255),
      donated_at TIMESTAMP DEFAULT now()
    );

INSERT INTO donasi (donor, amount, campaign, donated_at) VALUES
      ('Ali', 100.0, 'Reboisasi', now()),
      ('Siti', 200.5, 'Penanaman Mangrove', now()),
      ('Budi', 50, 'Pembersihan Pantai', now()),
      ('Dewi', 150.0, 'Reboisasi', now()),
      ('Eko', 75.5, 'Penanaman Mangrove', now()),
      ('Fani', 300.0, 'Pembersihan Pantai', now()),
      ('Gita', 120.0, 'Reboisasi', now()),
      ('Hadi', 180.0, 'Penanaman Mangrove', now()),
      ('Indra', 90.0, 'Pembersihan Pantai', now()),
      ('Joko', 250.0, 'Reboisasi', now());