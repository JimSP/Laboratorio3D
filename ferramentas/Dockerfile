FROM debian:bookworm-slim@sha256:8fc23199a66929a35c183c2592c022cd5a99f07fd512fc0e1b9cee4b7329fe2c
RUN apt-get update && apt-get install -y --no-install-recommends openfoam=1912.200626-1+b1 && rm -rf /var/lib/apt/lists/*
ENV WM_PROJECT_DIR=/usr/share/openfoam WM_PROJECT_VERSION=v1912
WORKDIR /case
RUN checkMesh -help >/dev/null && simpleFoam -help >/dev/null && pimpleFoam -help >/dev/null && blockMesh -help >/dev/null
