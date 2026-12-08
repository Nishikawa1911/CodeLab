# CodeLab Frontend — өндірістік (production) Docker образы.
# Көп сатылы (multi-stage) құрылым: алдымен Vite React жобасын статикалық
# файлдарға build етеміз, содан соң жеңіл Nginx образында тек сол
# файлдарды ғана (node_modules-сіз) береміз.

FROM node:20-alpine AS build
WORKDIR /app

COPY package*.json ./
RUN npm ci

COPY . .

# Vite айнымалылары build кезінде (compile-time) баулынады — сондықтан
# runtime-да емес, дәл осы жерде, docker-compose build arg-ы ретінде беріледі.
ARG VITE_API_BASE_URL=http://localhost:8000/api/v1
ENV VITE_API_BASE_URL=${VITE_API_BASE_URL}

RUN npm run build

FROM nginx:1.27-alpine
COPY --from=build /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
