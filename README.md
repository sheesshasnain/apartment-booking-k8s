# Apartment Booking System — Kubernetes

A containerized apartment booking system deployed using a microservices architecture on Kubernetes.

## Project Overview

The system separates apartment booking, authentication, authorization, frontend delivery, and database management into independent components.

## Technology Stack

- Python and FastAPI
- MySQL
- Docker and Docker Compose
- Kubernetes
- Traefik Ingress Controller
- Nginx
- JWT Authentication
- Role-Based Access Control (RBAC)
- Git and GitHub

## System Architecture

```mermaid
flowchart TD
    U[User] --> T[Traefik Ingress]
    T --> F[Frontend]
    T --> A[App Service]
    T --> R[RBAC Service]
    A -->|Token Verification| R
    A --> D1[(Application MySQL)]
    R --> D2[(RBAC MySQL)]
    D1 --> P1[Persistent Volume]
    D2 --> P2[Persistent Volume]
    D1 --> B[Database Backup]
    D2 --> B
    B --> P3[Backup Storage]
```

## Project Structure

```text
apartment-booking-k8s/
├── app/
├── app-service/
├── rbac-service/
├── frontend/
├── k8s/
├── docs/
├── tests/
├── Dockerfile
├── docker-compose.yml
├── docker-compose.microservices.yml
├── docker-compose.rbac.yml
├── requirements.txt
└── README.md
```

## Kubernetes Resources

| Resource | Purpose |
|---|---|
| Namespace | Application resource isolation |
| Deployment | Frontend and backend microservices |
| StatefulSet | Persistent MySQL databases |
| Service | Internal and external connectivity |
| Ingress | HTTP traffic routing through Traefik |
| ConfigMap | Application configuration |
| Secret | Sensitive environment configuration |
| PersistentVolumeClaim | Persistent database and backup storage |
| Job | Database initialization and manual operations |
| CronJob | Scheduled backups and booking cleanup |
| DaemonSet | Node-level monitoring |
| ReplicaSet | Standalone service health monitoring |
| ServiceAccount | Kubernetes workload identity |
| RBAC | Kubernetes resource access control |
| Init Container | Database readiness verification |
| Sidecar Container | Application log monitoring |

## Kubernetes Manifests

| File | Description |
|---|---|
| 01-databases.yaml | Database infrastructure |
| 02-rbac-service.yaml | Authentication and authorization service |
| 03-app-db-init.yaml | Application database initialization |
| 04-app-service.yaml | Apartment booking backend |
| 05-frontend.yaml | Frontend deployment and service |
| 06-db-backup.yaml | Database backup resources |
| 07-booking-cleanup.yaml | Scheduled booking cleanup |
| 08-app-service-config.yaml | Application configuration |
| 09-debug-pod.yaml | Network and service diagnostics |
| 10-replicaset-health-monitor.yaml | Standalone health monitoring |
| 11-node-monitor-rbac.yaml | Node monitor permissions |
| 12-daemonset-node-monitor.yaml | Node monitoring DaemonSet |
| 13-developer-rbac.yaml | Developer access permissions |
| 14-apartment-ingress.yaml | Application ingress routing |

## Deployment Prerequisites

- Docker Desktop with Kubernetes enabled
- kubectl CLI
- Git
- Available application container images
- Traefik Ingress Controller
- A compatible persistent storage provisioner
- Required application and database secrets

## Deployment

Clone the repository:

```bash
git clone https://github.com/sheesshasnain/apartment-booking-k8s.git
cd apartment-booking-k8s
```

Verify Kubernetes connectivity:

```bash
kubectl cluster-info
kubectl get nodes
```

Create the application namespace if it does not already exist:

```bash
kubectl create namespace apartment-booking
```

Configure the required application and RBAC secrets using secure local credentials before deploying the workloads.

The application requires database connection settings and the RBAC service URL. The authentication service additionally requires a JWT signing secret.

Review the manifests, image references, storage configuration and dependencies before applying them.

```bash
kubectl apply -f k8s/
```

Monitor deployment progress:

```bash
kubectl get all -n apartment-booking
kubectl get pvc -n apartment-booking
kubectl get ingress -n apartment-booking
```

## Accessing the Application

For local access, forward the Traefik service:

```bash
kubectl port-forward -n traefik svc/traefik 8081:80
```

Test the frontend:

```bash
curl -H "Host: apartment.localhost" http://127.0.0.1:8081/
```

Test the apartment API:

```bash
curl -H "Host: apartment.localhost" http://127.0.0.1:8081/api/apartments
```

On Windows PowerShell, use curl.exe instead of curl.

## Scaling and Availability

The demonstrated deployment includes:

| Component | Replicas |
|---|---:|
| Frontend | 2 |
| Application Service | 2 |
| RBAC Service | 2 |
| Application Database | 1 |
| RBAC Database | 1 |
| Health Monitor | 3 |
| Node Monitor | One per node |

Manual scaling example:

```bash
kubectl scale deployment app-service --replicas=3 -n apartment-booking
```

The database StatefulSets use persistent storage. Single-replica databases do not provide database-level high availability.

## Persistent Storage

| Storage | Capacity |
|---|---:|
| Application Database | 2 Gi |
| RBAC Database | 2 Gi |
| Database Backup | 5 Gi |

Database volumes preserve data independently of application pod replacement.

The root-level PV backup manifests are retained for recovery reference and should not be applied blindly to another cluster.

## Backup and Maintenance

Scheduled maintenance is configured using Kubernetes CronJobs.

| Task | Schedule |
|---|---|
| Booking Cleanup | Daily at 01:00 |
| Database Backup | Daily at 02:00 |

Timezone: Asia/Karachi.

Inspect scheduled and completed jobs:

```bash
kubectl get cronjobs -n apartment-booking
kubectl get jobs -n apartment-booking
```

Database backup and restore operations were demonstrated in the local development environment.

## Security

The project implements:

- JWT-based authentication
- Application-level role-based authorization
- Kubernetes RBAC and service accounts
- Separate application and authentication databases
- Kubernetes Secrets for sensitive configuration
- Resource requests and limits
- Container security contexts for selected workloads
- Health probes and database readiness checks
- Restricted container capabilities for selected workloads

Actual environment files and credentials must not be committed to Git.

## Testing and Verification

The following results were observed during local testing:

| Test | Result |
|---|---|
| Application backend tests | 10 passed |
| RBAC backend tests | 16 passed |
| Frontend HTTP request | HTTP 200 |
| Apartment API request | HTTP 200 |
| Database query | 2 apartments and 3 bookings |
| Application deployments | All replicas ready |
| Database StatefulSets | Both ready |
| Persistent volume claims | All 3 bound |
| Backup and cleanup jobs | Completed |

The 26 automated tests were executed against Docker Compose containers. Kubernetes endpoint verification was performed separately.

## Known Limitations

- The local Docker Desktop Kubernetes environment exhibited recurring kube-proxy failures. Application endpoints remained accessible during verification.
- NetworkPolicy isolation is not yet configured.
- Horizontal Pod Autoscaling is not configured.
- The Kubernetes Metrics API is not installed.
- Legacy development configuration defaults require further security cleanup.
- The deployment is intended for academic demonstration and development rather than production use.

## Future Improvements

- Resolve cluster-level kube-proxy instability.
- Introduce NetworkPolicies and stricter workload security.
- Configure metrics collection and automatic scaling.
- Implement CI/CD pipelines.
- Add centralized monitoring and logging.
- Configure TLS and production-grade secret management.
- Introduce database replication and disaster recovery automation.

## Repository

https://github.com/sheesshasnain/apartment-booking-k8s

## Author

Shees Hasnain

Academic Kubernetes and Microservices Project.
