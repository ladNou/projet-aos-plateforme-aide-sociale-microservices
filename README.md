# 🌍 Plateforme de Gestion de l'Aide Sociale

## 📋 Description

Plateforme intelligente pour la gestion de l'aide sociale et des associations basée sur une **architecture microservices**.

Cette plateforme permet de gérer :
- ✅ Les associations caritatives
- ✅ Les bénéficiaires de l'aide sociale
- ✅ Les aides distribuées (alimentaires, financières, médicales, etc.)
- ✅ Les dons (espèces, virements, dons matériels)

---

## 🏗️ Architecture Microservices

| Service | Port | Description |
|---------|------|-------------|
| **Auth Service** | 8001 | Authentification JWT + Gestion des rôles (Lecteur/Bibliothécaire) |
| **Association Service** | 8002 | Gestion des associations (CRUD) |
| **Beneficiaire Service** | 8003 | Gestion des bénéficiaires (CRUD) |
| **Aide Service** | 8004 | Gestion des aides et dons (CRUD) |
| **UI Service** | 8000 | Interface utilisateur (Bootstrap + Chart.js) |

## 🔧 Infrastructure Support

| Outil | Port | Rôle |
|-------|------|------|
| **RabbitMQ** | 5672 | Communication asynchrone (notifications) |
| **Consul** | 8500 | Service discovery |
| **Traefik** | 80 / 8080 | Reverse proxy / Load balancer |

---

## 📊 Schéma d'architecture

┌─────────────────┐
│ Traefik │
│ (Port 80) │
└────────┬────────┘
│
┌────────────────────┼────────────────────┐
▼ ▼ ▼
┌──────────────┐ ┌──────────────┐ ┌──────────────┐
│ UI Service │ │ Auth Service │ │ Association │
│ Port 8000 │◄────►│ Port 8001 │ │ Port 8002 │
└──────────────┘ └──────────────┘ └──────────────┘
│ │ │
└────────────────────┼────────────────────┘
│
┌──────────────┐ ┌──────────────┐
│ Beneficiaire │ │ Aide │
│ Port 8003 │◄────►│ Port 8004 │
└──────────────┘ └──────────────┘
│
┌──────────────┐ ┌──────────────┐
│ Consul │ │ RabbitMQ │
│ Port 8500 │ │ Port 5672 │
└──────────────┘ └──────────────┘

---

## 🛠️ Technologies utilisées

| Technologie | Version | Utilisation |
|-------------|---------|-------------|
| Python | 3.12 | Langage principal |
| Django | 6.0.4 | Framework web |
| Django REST Framework | 3.17 | API REST |
| Django REST Framework JWT | 5.5 | Authentification |
| RabbitMQ | 4.2 | File de messages |
| Consul | 1.22 | Service discovery |
| Traefik | 3.3 | Reverse proxy |
| Chart.js | 4.4 | Graphiques dashboard |
| Bootstrap | 5.1 | Interface utilisateur |

---

## 👥 Rôles et permissions

| Action | Lecteur | Bibliothécaire |
|--------|---------|----------------|
| Consulter les données | ✅ | ✅ |
| Créer une association | ❌ | ✅ |
| Modifier/Supprimer une association | ❌ | ✅ |
| Créer un bénéficiaire | ❌ | ✅ |
| Approuver/Distribuer une aide | ❌ | ✅ |
| Enregistrer un don | ❌ | ✅ |

---

## 🚀 Installation et démarrage

### Prérequis

- Python 3.12+
- RabbitMQ installé
- Consul téléchargé
- Traefik téléchargé

### Démarrer tous les services

```bash
# Service Auth (Port 8001)
cd auth_service && python manage.py runserver 0.0.0.0:8001

# Service Association (Port 8002)
cd association_service && python manage.py runserver 0.0.0.0:8002

# Service Beneficiaire (Port 8003)
cd beneficiaire_service && python manage.py runserver 0.0.0.0:8003

# Service Aide (Port 8004)
cd aide_service && python manage.py runserver 0.0.0.0:8004

# Service UI (Port 8000)
cd ui_service && python manage.py runserver 0.0.0.0:8000

# Consul
consul agent -dev

# Traefik
./traefik.exe
Accès à l'application
URL	Description
http://localhost:8000	Interface principale
http://localhost:8080	Traefik Dashboard
http://localhost:8500	Consul Dashboard
http://localhost:8001/admin	Admin Auth

📱 Fonctionnalités

🔐 Authentification JWT avec gestion des rôles

🏢 Gestion des associations (Création, consultation, suppression)

👤 Gestion des bénéficiaires avec numéro d'inscription unique

🎁 Gestion des aides (Approbation, distribution)

💰 Gestion des dons avec génération automatique de reçus

📊 Tableau de bord avec graphiques interactifs

🔔 Notifications asynchrones via RabbitMQ

🔍 Service discovery avec Consul

⚖️ Reverse proxy avec Traefik



