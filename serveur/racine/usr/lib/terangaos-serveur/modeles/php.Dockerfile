FROM docker.io/library/composer:2 AS dependances
WORKDIR /app
COPY . .
RUN composer install --no-dev --no-interaction --optimize-autoloader --ignore-platform-reqs --no-scripts
FROM docker.io/library/php:8.4-apache
RUN apt-get update && apt-get install -y --no-install-recommends libpq-dev libzip-dev unzip \
    && docker-php-ext-install pdo_pgsql pdo_mysql zip opcache && rm -rf /var/lib/apt/lists/*
RUN a2enmod rewrite headers \
    && sed -i 's/^Listen 80$/Listen 8080/' /etc/apache2/ports.conf \
    && printf '<VirtualHost *:8080>\n  DocumentRoot @DOCROOT@\n  <Directory @DOCROOT@>\n    AllowOverride All\n    Require all granted\n  </Directory>\n  <FilesMatch "^\\.">\n    Require all denied\n  </FilesMatch>\n</VirtualHost>\n' > /etc/apache2/sites-available/000-default.conf
WORKDIR /app
COPY --from=dependances /app /app
RUN usermod -u 1000 www-data && chown -R www-data /app
USER www-data
EXPOSE 8080
