-- Base fictive hb_pos du lab (aucune donnée réelle). Exécutée par scripts/pos-srv/02-base-hb_pos.ps1.
-- Les mots de passe sont injectés au moment de l'exécution (jetons $(...) remplacés par le script, jamais dans Git).
IF DB_ID(N'hb_pos') IS NULL CREATE DATABASE hb_pos;
GO
USE hb_pos;
GO
IF OBJECT_ID(N'dbo.lignes_ticket') IS NOT NULL DROP TABLE dbo.lignes_ticket;
IF OBJECT_ID(N'dbo.tickets') IS NOT NULL DROP TABLE dbo.tickets;
IF OBJECT_ID(N'dbo.caissiers') IS NOT NULL DROP TABLE dbo.caissiers;
IF OBJECT_ID(N'dbo.articles') IS NOT NULL DROP TABLE dbo.articles;
GO
CREATE TABLE dbo.articles (
    code        VARCHAR(13)   NOT NULL PRIMARY KEY,      -- EAN-13 fictif (préfixe 200, usage interne)
    libelle     NVARCHAR(80)  NOT NULL,
    prix_dh     DECIMAL(10,2) NOT NULL CHECK (prix_dh > 0),
    rayon       NVARCHAR(30)  NOT NULL,
    actif       BIT           NOT NULL DEFAULT 1
);
CREATE TABLE dbo.caissiers (
    matricule   CHAR(6)       NOT NULL PRIMARY KEY,      -- magasin (2) + poste (2) + numéro (2), ex. 131001
    nom         NVARCHAR(60)  NOT NULL,
    pin_sel     CHAR(16)      NOT NULL,
    pin_hash    CHAR(64)      NOT NULL,                  -- SHA-256 hex de (sel + PIN)
    actif       BIT           NOT NULL DEFAULT 1
);
CREATE TABLE dbo.tickets (
    id          INT IDENTITY(1,1) PRIMARY KEY,
    magasin     CHAR(2)       NOT NULL,
    poste       CHAR(2)       NOT NULL,
    matricule   CHAR(6)       NOT NULL REFERENCES dbo.caissiers(matricule),
    date_vente  DATETIME2(0)  NOT NULL,
    date_recue  DATETIME2(0)  NOT NULL DEFAULT SYSDATETIME(),
    mode_paiement VARCHAR(10) NOT NULL CHECK (mode_paiement IN ('ESPECES','CARTE')),
    total_dh    DECIMAL(10,2) NOT NULL,
    ref_locale  VARCHAR(40)   NOT NULL UNIQUE           -- identifiant créé par la caisse : évite les doublons au renvoi de la file
);
CREATE TABLE dbo.lignes_ticket (
    id          INT IDENTITY(1,1) PRIMARY KEY,
    ticket_id   INT           NOT NULL REFERENCES dbo.tickets(id),
    code        VARCHAR(13)   NOT NULL REFERENCES dbo.articles(code),
    quantite    INT           NOT NULL CHECK (quantite > 0),
    prix_dh     DECIMAL(10,2) NOT NULL
);
GO
-- 50 articles inventés
INSERT INTO dbo.articles (code, libelle, prix_dh, rayon) VALUES
('2000000000017',N'Rouge à lèvres mat rose',59.00,N'Maquillage'),('2000000000024',N'Rouge à lèvres brillant corail',59.00,N'Maquillage'),
('2000000000031',N'Mascara volume noir',79.00,N'Maquillage'),('2000000000048',N'Eye-liner feutre',49.00,N'Maquillage'),
('2000000000055',N'Palette ombres 9 teintes',129.00,N'Maquillage'),('2000000000062',N'Fond de teint fluide beige',119.00,N'Maquillage'),
('2000000000079',N'Correcteur stick',45.00,N'Maquillage'),('2000000000086',N'Poudre compacte',69.00,N'Maquillage'),
('2000000000093',N'Blush pêche',55.00,N'Maquillage'),('2000000000109',N'Crayon sourcils brun',35.00,N'Maquillage'),
('2000000000116',N'Vernis à ongles rouge',25.00,N'Ongles'),('2000000000123',N'Vernis à ongles nude',25.00,N'Ongles'),
('2000000000130',N'Dissolvant doux 100 ml',19.00,N'Ongles'),('2000000000147',N'Lime à ongles',12.00,N'Ongles'),
('2000000000154',N'Coffret manucure',89.00,N'Ongles'),('2000000000161',N'Masque tissu hydratant',15.00,N'Soin'),
('2000000000178',N'Masque tissu éclat',15.00,N'Soin'),('2000000000185',N'Crème hydratante 50 ml',99.00,N'Soin'),
('2000000000192',N'Sérum vitamine C',149.00,N'Soin'),('2000000000208',N'Nettoyant moussant',65.00,N'Soin'),
('2000000000215',N'Eau micellaire 250 ml',55.00,N'Soin'),('2000000000222',N'Baume à lèvres',22.00,N'Soin'),
('2000000000239',N'Crème mains 30 ml',29.00,N'Soin'),('2000000000246',N'Écran solaire SPF50',119.00,N'Soin'),
('2000000000253',N'Patchs yeux',39.00,N'Soin'),('2000000000260',N'Shampoing doux 250 ml',45.00,N'Cheveux'),
('2000000000277',N'Après-shampoing 250 ml',45.00,N'Cheveux'),('2000000000284',N'Huile cheveux',69.00,N'Cheveux'),
('2000000000291',N'Pince à cheveux',15.00,N'Cheveux'),('2000000000307',N'Chouchou satin',12.00,N'Cheveux'),
('2000000000314',N'Brosse démêlante',49.00,N'Cheveux'),('2000000000321',N'Pinceau fond de teint',39.00,N'Accessoires'),
('2000000000338',N'Éponge à maquillage',25.00,N'Accessoires'),('2000000000345',N'Trousse de toilette',59.00,N'Accessoires'),
('2000000000352',N'Miroir de poche',29.00,N'Accessoires'),('2000000000369',N'Bandeau visage',19.00,N'Accessoires'),
('2000000000376',N'Coton démaquillant x80',14.00,N'Accessoires'),('2000000000383',N'Gourde 500 ml',49.00,N'Lifestyle'),
('2000000000390',N'Carnet A5',29.00,N'Lifestyle'),('2000000000406',N'Stylo gel',9.00,N'Lifestyle'),
('2000000000413',N'Porte-clés peluche',25.00,N'Lifestyle'),('2000000000420',N'Chaussettes motif',19.00,N'Lifestyle'),
('2000000000437',N'Bougie parfumée',59.00,N'Lifestyle'),('2000000000444',N'Coque téléphone',39.00,N'Lifestyle'),
('2000000000451',N'Câble USB-C 1 m',35.00,N'Lifestyle'),('2000000000468',N'Écouteurs filaires',59.00,N'Lifestyle'),
('2000000000475',N'Sac cabas',29.00,N'Lifestyle'),('2000000000482',N'Parfum 30 ml fleuri',149.00,N'Parfum'),
('2000000000499',N'Brume corps vanille',69.00,N'Parfum'),('2000000000505',N'Déodorant roll-on',29.00,N'Parfum');
GO
-- Caissiers fictifs (PIN hachés ; les PIN de test sont dans secrets/.env, jamais ici)
INSERT INTO dbo.caissiers (matricule, nom, pin_sel, pin_hash) VALUES
('131001', N'Caissier Test 1', '$(SEL1)', '$(HASH1)'),
('131002', N'Caissier Test 2', '$(SEL2)', '$(HASH2)'),
('131003', N'Responsable Test', '$(SEL3)', '$(HASH3)');
GO
-- Procédure unique d'écriture : l'application n'a aucun droit direct sur les tables de tickets
CREATE OR ALTER PROCEDURE dbo.hb_enregistrer_ticket
    @magasin CHAR(2), @poste CHAR(2), @matricule CHAR(6), @date_vente DATETIME2(0),
    @mode_paiement VARCHAR(10), @ref_locale VARCHAR(40), @lignes NVARCHAR(MAX)
AS
BEGIN
    SET NOCOUNT ON; SET XACT_ABORT ON;
    DECLARE @existant INT = (SELECT id FROM dbo.tickets WHERE ref_locale = @ref_locale);
    IF @existant IS NOT NULL BEGIN SELECT @existant AS ticket_id, CAST(1 AS BIT) AS deja_recu; RETURN; END;
    BEGIN TRAN;
    DECLARE @l TABLE (code VARCHAR(13), quantite INT);
    INSERT INTO @l SELECT code, quantite FROM OPENJSON(@lignes) WITH (code VARCHAR(13), quantite INT);
    DECLARE @total DECIMAL(10,2) = (SELECT SUM(l.quantite * a.prix_dh) FROM @l l JOIN dbo.articles a ON a.code = l.code);
    IF @total IS NULL OR @total <= 0 THROW 50001, 'Ticket vide ou articles inconnus', 1;
    INSERT INTO dbo.tickets (magasin, poste, matricule, date_vente, mode_paiement, total_dh, ref_locale)
    VALUES (@magasin, @poste, @matricule, @date_vente, @mode_paiement, @total, @ref_locale);
    DECLARE @id INT = SCOPE_IDENTITY();
    INSERT INTO dbo.lignes_ticket (ticket_id, code, quantite, prix_dh)
    SELECT @id, l.code, l.quantite, a.prix_dh FROM @l l JOIN dbo.articles a ON a.code = l.code;
    COMMIT;
    SELECT @id AS ticket_id, CAST(0 AS BIT) AS deja_recu;
END;
GO
-- Compte applicatif au moindre privilège (pas de sa)
USE master;
IF SUSER_ID(N'hb_pos_app') IS NULL
    CREATE LOGIN hb_pos_app WITH PASSWORD = N'$(APP_PASSWORD)', CHECK_POLICY = ON, DEFAULT_DATABASE = hb_pos;
ELSE
    ALTER LOGIN hb_pos_app WITH PASSWORD = N'$(APP_PASSWORD)';
GO
USE hb_pos;
IF USER_ID(N'hb_pos_app') IS NULL CREATE USER hb_pos_app FOR LOGIN hb_pos_app;
GRANT SELECT ON dbo.articles TO hb_pos_app;
GRANT SELECT ON dbo.caissiers TO hb_pos_app;
GRANT EXECUTE ON dbo.hb_enregistrer_ticket TO hb_pos_app;
GO
