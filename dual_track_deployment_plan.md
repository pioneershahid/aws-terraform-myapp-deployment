Key Highlights of the Strategy:
Track A (Modern Cloud-Native & Serverless):

Stack: S3 + CloudFront + API Gateway + AWS Lambda + DynamoDB.
CI/CD & Governance: GitHub Actions with SonarCloud, TFLint, and Checkov security scanning.
Value: Demonstrates zero-cost, high-scale modern cloud engineering.
Track B (Enterprise Infrastructure & Configuration Management):

Stack: AWS VPC + EC2 + Application Load Balancer + Nginx reverse proxy.
IaC & Config: Provisioned with Terraform, configured & hardened using Ansible playbooks and roles.
CI/CD & Governance: Jenkins pipeline (Jenkinsfile) integrated with SonarQube code quality gates and automated deployment.
Value: Demonstrates traditional enterprise DevOps and configuration management skills.
Once you approve the plan, we will proceed immediately with Phase 1 (App refactoring & backend logic) and Phase 2 (Track A Serverless implementation)!




# Architectural Assessment & Implementation Plan: AWS Portfolio Deployment

## 1. Executive Summary & Repository Assessment
Currently, the repository contains:
- `index.html`: A frontend web application ("To the Power of Math!") calling an AWS API Gateway endpoint (`POST https://8v92xtcgl4.execute-api.us-east-1.amazonaws.com/dev`).
- `README.md`: Basic title.

To maximize your portfolio impact and demonstrate full-spectrum DevOps & Cloud Engineering capabilities, we will structure the repository into **two clear architectural patterns**:

---

## 2. Dual-Track Architecture Blueprint

```
aws-terraform-myapp-deployment/
├── app/
│   ├── frontend/
│   │   └── index.html               # Updated dynamic API URL injector
│   └── backend/
│       ├── lambda/
│       │   └── lambda_function.py   # Python backend for Math calculation & DynamoDB logging
│       └── server/
│           ├── app.py / server.js   # Standalone web app for EC2/Container demo
│           └── requirements.txt / package.json
├── terraform/
│   ├── track1-serverless/           # TRACK A: S3 + CloudFront + API Gateway + Lambda + DynamoDB
│   │   ├── main.tf
│   │   ├── variables.tf
│   │   ├── outputs.tf
│   │   └── dynamodb.tf
│   └── track2-traditional-ec2/      # TRACK B: VPC + EC2 + ALB + Security Groups
│       ├── main.tf
│       ├── network.tf
│       ├── ec2.tf
│       ├── outputs.tf
│       └── variables.tf
├── ansible/                         # Configuration Management for Track B
│   ├── inventory.ini
│   ├── playbook.yml                 # Nginx reverse proxy, Python/Node app service, Security Hardening
│   └── roles/
│       ├── common/
│       ├── webserver/
│       └── app/
├── .github/workflows/               # Track A CI/CD: Cloud-Native GitHub Actions
│   └── serverless-ci-cd.yml         # Linting (TFLint/Checkov) + SonarCloud + Terraform Plan/Apply
├── jenkins/                         # Track B CI/CD: Enterprise Jenkins Pipeline
│   ├── Jenkinsfile                  # Stages: Checkout -> SonarQube -> Terraform -> Ansible Deploy
│   └── docker-compose-jenkins.yml   # Easy local/EC2 spin-up for Jenkins & SonarQube
└── README.md                        # Master Portfolio documentation with architecture diagrams
```

---

## 3. Track Comparison & Tooling Alignment

| Dimension | **Track A: Serverless Cloud-Native** | **Track B: Config Management & Infrastructure** |
| :--- | :--- | :--- |
| **Compute & Serving** | AWS Lambda + S3 Static Website + CloudFront | AWS EC2 (Ubuntu/Amazon Linux) + Nginx + ALB |
| **API & Database** | API Gateway (HTTP/REST) + DynamoDB | Flask/FastAPI backend on EC2 + SQLite/RDS |
| **IaC Tool** | Terraform (modular AWS provider) | Terraform (VPC, Subnets, SG, EC2, IAM) |
| **Config Management** | Not needed (immutable serverless) | **Ansible** (Playbooks for OS hardening, Nginx, App service) |
| **CI/CD Orchestration** | **GitHub Actions** (modern, declarative YAML) | **Jenkins** (`Jenkinsfile` scripted/declarative pipeline) |
| **Code Quality & Security**| **SonarCloud** + `tfsec`/`checkov` + `tflint` | **SonarQube** (integrated quality gate) + Trivy |
| **Portfolio Showcase** | Demonstrates Serverless, Microservices, Zero-Cost Cloud Ops | Demonstrates Enterprise DevOps, VPC networking, Ansible config orchestration |

---

## 4. Phase-by-Phase Execution Roadmap

### Phase 1: Application Logic & Decoupling
- Enhance [index.html](file:///c:/Users/shahi/Documents/aws-terraform-myapp-deployment/index.html) to dynamically accept the API Gateway URL via a generated `config.js` or runtime replacement instead of hardcoding.
- Create backend calculation logic:
  - `app/backend/lambda/lambda_function.py`: Handles base/exponent calculation, writes calculation record to DynamoDB, returns JSON response with CORS headers.
  - `app/backend/server/app.py`: Lightweight Python Flask/FastAPI service for Track B.

### Phase 2: Track A (Serverless) IaC & GitHub Actions
- Write modular Terraform in `terraform/track1-serverless/`:
  - S3 bucket for frontend hosting + CloudFront distribution + OAC (Origin Access Control).
  - DynamoDB table (`MathCalculations`) with partition key `id`.
  - IAM execution role with least-privilege policies.
  - Lambda function with Python runtime.
  - HTTP API Gateway with CORS enabled and Lambda integration proxy.
- Implement `.github/workflows/serverless-ci-cd.yml`:
  - Stage 1: Static analysis (TFLint, Checkov for security compliance).
  - Stage 2: SonarCloud code scan.
  - Stage 3: Terraform Plan & Apply.
  - Stage 4: Sync frontend code to S3 & invalidate CloudFront cache.

### Phase 3: Track B (Traditional/Ansible) IaC, Playbooks & Jenkins
- Write Terraform in `terraform/track2-traditional-ec2/`:
  - Custom VPC with public subnets, Internet Gateway, Route Tables.
  - Security Groups (port 80/443 for web, port 22 restricted for SSH).
  - EC2 instance with public IP and dynamic inventory output.
- Write Ansible structure in `ansible/`:
  - `playbook.yml` to install dependencies, Python, Nginx reverse proxy, deploy app as a systemd service.
- Implement Jenkins CI/CD in `jenkins/`:
  - `Jenkinsfile` multi-stage pipeline:
    1. Code Checkout
    2. SonarQube Scanner Analysis & Quality Gate
    3. Terraform Plan & Apply (Infrastructure provisioning)
    4. Ansible Provisioning (Application & server setup)
    5. Smoke Test / Healthcheck validation.
  - `docker-compose-jenkins.yml` to easily run Jenkins + SonarQube locally or on an evaluation VM.

### Phase 4: Portfolio Polish & Master Documentation
- Update [README.md](file:///c:/Users/shahi/Documents/aws-terraform-myapp-deployment/README.md) with:
  - Architecture diagrams (Mermaid).
  - Step-by-step reproduction instructions for hiring managers.
  - Cost breakdown (showing free-tier compatibility).
  - Security & CI/CD best practices checklist.
