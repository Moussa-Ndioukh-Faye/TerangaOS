FROM docker.io/library/nginx:stable-alpine
COPY .teranga-nginx.conf /etc/nginx/conf.d/default.conf
COPY . /usr/share/nginx/html
RUN rm -f /usr/share/nginx/html/Dockerfile /usr/share/nginx/html/.teranga-nginx.conf /usr/share/nginx/html/.dockerignore
EXPOSE 8080
