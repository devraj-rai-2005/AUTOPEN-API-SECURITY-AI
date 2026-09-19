# CREATING THE QDRANT FROM DOCKER

```
docker run -d -p 6333:6333 -p 6334:6334 qdrant/qdrant
```

# CREATING THE POSTGRES FROM DOCKER

```
docker run -d -p 5432:5432 -e POSTGRES_USER=postgres -e POSTGRES_PASSWORD=postgres_secure_pass_2026 -e POSTGRES_DB=api_pen_test postgres:16-alpine
```

# CHECKING THE BACKEND

```
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

# CHECKING THE MOCK TARGET

```
uvicorn mock_target.main:app --host 127.0.0.1 --port 8080
```


# FOR CHECKING THE FRONTEND

```
cd frontend
npm run dev
```


### Note :- For testing purpose make change a variable from .env , chage the ENVIROMENT --> development and if yoiu are making a dockerize version of the project then use ENVROMENT --> production. 



## FOR TERMINAL TESTING OF THE SYSTEM 

```
python test_final_production_e2e.py
```


# FOR MAKING DOCKERIZE VERSION 

```
docker compose up --build -d
```

# CHECKING THE DOCKER RUNNING

```
docker compose ps
```



