# spring-boot-learning
*A consolidated repository containing my Spring Boot learning projects, hands-on exercises, and…*
> This document was assembled automatically from the repository README. It is rewritten in full AETHER depth on the next sync with the LLM.

## 01 · Introduction
_Not covered in the README yet._

## 02 · Motivation
_Not covered in the README yet._

## 03 · First principles
_Not covered in the README yet._

## 04 · Mechanism
### spring-boot-learning
A consolidated repository containing my Spring Boot learning projects, hands-on exercises, and microservices applications.

Each project is a standalone Maven app in its own folder, merged here with its full commit history.

| Folder | Project | Stack | Database |
|---|---|---|---|
| [`backend/`](backend) | Multivendor platform (admin / vendor / customer portals) | Spring Boot 3.2.5, Java 17, Docker | PostgreSQL |
| [`finance/`](finance) | Finance app with JWT register/login | Spring Boot 3.5, Java 21 | MySQL |
| [`vendorsystem/`](vendorsystem) | Vendor Management System (onboarding, suppliers, procurement) | Spring Boot 3.5, Java 21, Spring Security, Thymeleaf | PostgreSQL |
### Secrets come from environment variables
No passwords or keys are stored in this repo. Set these before running:

| Project |
|---|
| `backend/` |
| `finance/` |
| `vendorsystem/` |

PowerShell: `$env:DB_PASSWORD = "..."` · Docker: `docker run -e DB_PASSWORD=... -e JWT_SECRET=... backend`

## 05 · Architecture
_Not covered in the README yet._

## 06 · Mathematics & key formulas
_Not covered in the README yet._

## 07 · Diagram
```mermaid
flowchart LR
  n0["backend"]
  n1["finance"]
  n2["vendorsystem"]
```
Top-level folders of the repository.

## 08 · Implementation
### Build files
Check the Maven configuration for [backend](backend/pom.xml), [finance](finance/pom.xml) or [vendorsystem](vendorsystem/pom.xml) before selecting a JDK.
### Run a project
```
cd finance          # or vendorsystem
./mvnw spring-boot:run
```
`backend/` has no Maven wrapper: use `mvn spring-boot:run`, or `docker build -t backend backend/`.

Set database settings in each project's `src/main/resources/application.properties`
(or as environment variables) before running.

## 09 · Experiments & results
_Not covered in the README yet._

## 10 · Applications
_Not covered in the README yet._

## 11 · Comparisons
_Not covered in the README yet._

## 12 · Trade-offs & limitations
_Not covered in the README yet._

## 13 · Research & next steps
_Not covered in the README yet._

## 14 · Quick reference
| Item | Value |
|---|---|
| Stack | Java, HTML, CSS, JavaScript |
| Files | 134 |
| Commits | 29 |

Run:
```bash
cd finance          # or vendorsystem
./mvnw spring-boot:run
```

## 15 · Checkpoint questions
_Generated with the full AETHER pass._
