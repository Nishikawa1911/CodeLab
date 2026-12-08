# CodeLab — JavaScript (Node.js) sandbox runner image.
#
# Құрастыру: docker build -t codelab-node-runner:latest -f docker/node-runner/Dockerfile .
FROM node:20-slim

RUN useradd --uid 1000 --create-home --shell /usr/sbin/nologin sandbox

WORKDIR /sandbox
USER 1000:1000
