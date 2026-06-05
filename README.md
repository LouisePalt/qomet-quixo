# Qomet - Quixo

Projet UE UL3IN113

Compatible Linux, macOS et Windows (via Docker Desktop).

## Installation du projet

**Cloner le dépôt depuis GitHub**

Avec une clé SSH : git clone git@github.com:LouisePalt/qomet.git

Avec HTTPS : git clone https://github.com/LouisePalt/qomet.git

## Lancement du projet

### Via Docker Compose (prod + dev)

Docker est la méthode recommandée et est multiplateforme.
Le backend et le frontend sont reliés par un server nginx qui est intégré au container Docker (pas de dépendance externe).

**Pré-requis**
Docker Desktop

#### En dev

```shell
cd qomet
docker compose -f docker-compose.dev.yml up --build
```

L'application est accessible sur http://localhost:5173.

#### En prod

```shell
cd qomet
docker compose up --build
```

L'application est accessible sur http://localhost.

### Manuellement

L'application est composée de deux parties : un backend FastAPI (Python) et un frontend React.
Il faut lancer les deux dans des terminaux séparés.

### Terminal 1 — backend

**Pré-requis**
Python 3.11+

1. **Configuration de l’environnement**

Créer et activer un environnement virtuel Python :

```shell
python3 -m venv venv
source venv/bin/activate   # sur Linux/Mac
venv\Scripts\activate      # sur Windows
```

2. **Installer les dépendances Python**

```pip install -r requirements.txt```

3. **Lancer l'api**

```uvicorn app:app --reload```

L'API tourne sur http://localhost:8000 (Swagger sur /docs).

### Terminal 2 — frontend

**Pré-requis** 
- Node.js (≥ 18) 
- npm

```shell
cd src/ui
npm install    # uniquement la première fois
npm run dev
```

L'interface tourne sur http://localhost:5173. Ouvre cette URL dans ton navigateur.
