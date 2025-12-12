### Instalation
```zsh
uv sync
```

### Setup
- Copy model to models/model.pth
- Setup DVC
```zsh
dvc init
dvc remote add -d storage s3://dvcstore-my-storage/shared
dvc add models/model.pth
git add models/model.pth.dvc
dvc push models/model.pth.dvc
```

- Apply ci-cd-iam-policy.json to the CI/CD bot

### Run (Local)
```bash
streamlit run src/l11_cats_dogs/main.py
```

### Run with Monitoring (Docker Compose)
Start the full stack with Prometheus & Grafana monitoring:
```bash
docker-compose up -d
```

Access:
- **App**: http://localhost:8080
- **Prometheus**: http://localhost:9090
- **Grafana**: http://localhost:3000 (admin/admin)

See [monitoring/README.md](monitoring/README.md) for details on metrics and dashboards.

### Deploy
Create the ECS cluster "dev-cluster" on AWS
```
pulumi login s3://my-pulumi-bucket
pulumi stack select cats-dogs.dev
pulumi up
```

### REMOVE ALL RESOURCE AFTER USAGE
```
pulumi destroy
```
