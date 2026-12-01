# Java API

A Java 21 / Spring Boot companion API lives in `backend-java/`. It currently returns the same synthetic catalog slice as the FastAPI implementation. It is intentionally an independent API process; do not run both on the same port. Use `mvn -f backend-java/pom.xml test` to validate it and `mvn -f backend-java/pom.xml spring-boot:run` to start it on port 8080.
