# 🧩 Projet Microservices – Todo App (Docker)

## 📌 Description
Cette application est une Todo App développée sous forme de microservices et orchestrée avec Docker Compose.  
Elle permet de gérer des tâches (todos) via une API backend, une base de données PostgreSQL et une interface frontend web.

---

## 🏗️ Architecture
Services :
- **Backend** : API REST (FastAPI)
- **Database** : PostgreSQL
- **Frontend** : application web servie par Nginx

Communication via un **réseau Docker personnalisé**.

---

## ⚙️ Prérequis
- Docker
- Docker Compose

---

## 🔐 Configuration
Créer les fichiers de configuration (si tu as des `.example`) :

```bash
cp .env.example .env
cp secrets/db_password.example secrets/db_password
