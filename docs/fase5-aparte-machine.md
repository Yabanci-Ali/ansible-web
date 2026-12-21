# Fase 5: Docker-image testen op een aparte machine

Doel: bewijzen dat dezelfde Docker-image `de3pzzyy/panda-app:1.1.0` werkt op een aparte Debian-VM, zonder de Terraform- en Ansible-keten.

## Stap 1: Testmachine

Debian 13 VM (`debian-VM`) in VMware, bereikbaar via SSH en Tailscale (`100.118.197.87`).

```sh
hostnamectl
ip -4 a | grep inet
tailscale ip -4
```

## Stap 2: Docker handmatig installeren

Installatie via de officiele apt-repository van Docker.

```sh
sudo apt update
sudo apt install -y ca-certificates curl
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/debian/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc

sudo tee /etc/apt/sources.list.d/docker.sources <<EOF
Types: deb
URIs: https://download.docker.com/linux/debian
Suites: $(. /etc/os-release && echo "$VERSION_CODENAME")
Components: stable
Architectures: $(dpkg --print-architecture)
Signed-By: /etc/apt/keyrings/docker.asc
EOF

sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

sudo docker run --rm hello-world
sudo docker version
```

Resultaat: Docker Engine 29.10.2, `hello-world` slaagt.

## Stap 3: Image ophalen en starten

```sh
sudo docker pull de3pzzyy/panda-app:1.1.0
sudo docker run -d --name panda-app -p 8080:8000 de3pzzyy/panda-app:1.1.0
sudo docker ps
```

Resultaat: image rechtstreeks van Docker Hub opgehaald (digest `sha256:f56a581c4a67e31907c9e32f60e917726d262232bc57c229c63ec5550b3ef5e9`), container `panda-app` draait op poort 8080 naar 8000.

## Stap 4: Applicatie controleren

```sh
curl -i http://localhost:8080/
curl http://localhost:8080/version.txt
```

Vanaf een andere machine via Tailscale: `http://100.118.197.87:8080/` en `http://100.118.197.87:8080/version.txt`.

Resultaat:

- `curl -i /` geeft `HTTP/1.1 200 OK` (PandaSupply, gunicorn)
- `/version.txt` geeft `commit=46a6b3d` en `version=1.1.0`

## Conclusie

Dezelfde image die door de pipeline is gebouwd draait ook op een machine zonder Terraform of Ansible. De screenshots staan in het verslag.
