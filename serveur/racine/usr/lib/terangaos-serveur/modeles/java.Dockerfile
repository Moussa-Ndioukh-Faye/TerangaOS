FROM docker.io/library/maven:3-eclipse-temurin-21 AS construction
WORKDIR /app
COPY . .
RUN mvn -q -B -DskipTests package \
    && cp "$(find target -maxdepth 1 -name '*.jar' ! -name '*-sources.jar' ! -name 'original-*' | head -1)" /app.jar
FROM docker.io/library/eclipse-temurin:21-jre
COPY --from=construction /app.jar /app.jar
USER 1000
EXPOSE 8080
CMD ["sh", "-c", "exec java -Dserver.port=$PORT -jar /app.jar"]
