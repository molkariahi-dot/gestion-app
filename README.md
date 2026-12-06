<<<<<<< HEAD
# Gestion de stock - Flask + PostgreSQL + Docker Compose

## Description
Application web de gestion de stock conteneurisée avec Docker Compose.
On peut ajouter des produits (nom, quantité, prix), modifier la quantité
(+1 / -1) et supprimer des produits.
Les données sont stockées dans PostgreSQL avec un volume persistant.

## Architecture
- web : application Flask (Python), accessible sur le port 5000
- db : PostgreSQL 16
- pgdata : volume Docker qui conserve les données
- .env : variables d'environnement (configuration)

## Prérequis
- Docker et Docker Compose installés
- Docker Desktop lancé (Windows / macOS)

## Installation
1. Récupérer le projet (git clone ou copie du dossier)
2. Vérifier la configuration dans le fichier .env

## Lancement
```
docker compose up -d --build
docker compose ps
```

## Accès
Ouvrir http://localhost:5000 dans le navigateur.

## Arrêt
```
docker compose down      # arrête et supprime les conteneurs, garde les données
docker compose down -v   # arrête ET supprime les données (volume)
```

## Test de persistance
1. Ajouter des produits dans l'application
2. Afficher les données :
   `docker compose exec db psql -U todo_user -d todo_db -c "SELECT * FROM products;"`
3. `docker compose down`
4. `docker compose up -d`
5. Réafficher les données : les produits sont toujours présents

## Structure du projet
```
todo-app/
├── docker-compose.yml
├── .env
├── README.md
└── app/
    ├── app.py
    ├── requirements.txt
    └── Dockerfile
```
=======
# gestion-app
>>>>>>> 640a7834385f18c7b96751101a3dd34231aa310e
