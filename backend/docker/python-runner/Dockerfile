# CodeLab — Python sandbox runner image.
#
# Бұл образ студенттің Python кодын орындауға арналған минималды, root-емес
# орта. `docker_executor.py` әр submission үшін осы образдан уақытша
# контейнер жасайды (желісіз, RAM/CPU/PID лимитті, оқуға ғана арналған ФЖ).
#
# Құрастыру: docker build -t codelab-python-runner:latest -f docker/python-runner/Dockerfile .
FROM python:3.12-slim

# Root емес пайдаланушы — контейнер ішінде де артық құқық берілмейді
# (docker_executor.py `user="1000:1000"` деп осы UID/GID-ды қолданады).
RUN useradd --uid 1000 --create-home --shell /usr/sbin/nologin sandbox

WORKDIR /sandbox
USER 1000:1000

# Бастапқы команда жоқ — docker_executor.py контейнер жасаған сайын
# нақты команда (`python3 /sandbox/solution.py ...`) өзі береді.
