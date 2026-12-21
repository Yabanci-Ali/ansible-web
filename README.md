# ansible-web

Een kleine DevOps-keten: infrastructuur uitrollen met Terraform, servers configureren met Ansible en een eigen webapplicatie (PandaSupply) als Docker-image draaien.

## Wat doet het project

Het project bouwt een complete keten van code tot draaiende webapplicatie:

1. **Terraform** maakt de machines en security groups aan in AWS (Debian 13).
2. **Ansible** configureert die machines: nginx op `web1`, Apache op `web2` en Docker met de applicatie op de Docker-hosts.
3. **Docker** verpakt de Flask-applicatie `panda-app` in een image dat op Docker Hub staat (`de3pzzyy/panda-app`).
4. De **GitHub-workflow** met issues, branches en pull requests bewaakt de kwaliteit van elke wijziging.

## Plaats in de DevOps-keten

```
Code (GitHub, PR's)  ->  Image bouwen en pushen (Docker Hub)
                              |
Terraform (AWS)  ->  Ansible (configuratie)  ->  Container draait  ->  /version.txt bewijst de versie
```

De versie van de draaiende applicatie is te controleren op `/version.txt`. Die toont de commit en de versie waarmee het image is gebouwd.

## Structuur

| Map of bestand | Doel |
|---|---|
| `terraform/` | AWS-infrastructuur: webservers, monitoring, Docker-hosts, security groups |
| `ansible/docker.yml` | Docker installeren en de applicatie starten |
| `roles/nginx`, `roles/apache` | Rollen voor de webservers |
| `site.yml`, `nginx.yml`, `apache.yml`, `bootstrap.yml` | Playbooks |
| `inventory/` | Hosts en groepsvariabelen |
| `app/` | Flask-applicatie, Dockerfile en `docker-compose.yml` voor lokaal testen |
| `docs/` | Documentatie per fase, onder andere de test op een aparte machine |
| `scripts/` | Hulpscripts, zoals `check-controller.sh` |

## Installatie en uitvoering

### Vereisten

- Terraform 1.6 of hoger en een AWS-account met ingestelde credentials
- Ansible en een SSH-sleutel die bij het key pair `aws-lab` hoort
- Docker, om de applicatie lokaal te bouwen of te testen

### 1. Infrastructuur met Terraform

```bash
cd terraform
terraform init
terraform plan
terraform apply
```

De variabelen (`region`, `public_key_path`, `my_ip_cidr`, `instance_type`, `monitoring_instance_type`) staan in `terraform/variables.tf`.

### 2. Configuratie met Ansible

```bash
ansible-galaxy collection install -r collections/requirements.yml
ansible-playbook bootstrap.yml -K
ansible-playbook site.yml
```

`site.yml` configureert nginx op `web1` en Apache op `web2`.

### 3. Applicatie in Docker uitrollen

```bash
ansible-playbook ansible/docker.yml
```

Het playbook installeert Docker, haalt `de3pzzyy/panda-app` op in de ingestelde tag, start de container op poort 80 en controleert `/health`.

### 4. Lokaal draaien

```bash
cd app
docker compose up --build
```

De applicatie is dan bereikbaar op `http://localhost:8080`.

### 5. Image testen op een aparte machine

Het image werkt ook zonder Terraform en Ansible, op een handmatig opgezette Debian-VM:

```bash
sudo docker pull de3pzzyy/panda-app:1.1.0
sudo docker run -d --name panda-app -p 8080:8000 de3pzzyy/panda-app:1.1.0
curl http://localhost:8080/version.txt
```

De volledige stappen staan in [docs/fase5-aparte-machine.md](docs/fase5-aparte-machine.md).

## Kwaliteit

```bash
ansible-lint
```
