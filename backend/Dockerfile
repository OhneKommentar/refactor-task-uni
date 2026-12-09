FROM docker.io/library/gradle:8.10-jdk23 AS build
WORKDIR /src
COPY build.gradle.kts settings.gradle.kts ./
COPY src src
RUN gradle bootJar --no-daemon -x test

FROM docker.io/library/eclipse-temurin:23-jre
WORKDIR /app
COPY --from=build /src/build/libs/*-SNAPSHOT.jar app.jar
EXPOSE 8080
ENTRYPOINT ["java", "-jar", "app.jar"]
