# 🚀 AWS DevOps Portfolio: Deploying "To the Power of Math!"

[![AWS Free Tier](https://img.shields.io/badge/Cost-100%25%20AWS%20Free%20Tier-success?logo=amazon-aws)](#-zero-cost-free-tier-breakdown)
[![Terraform](https://img.shields.io/badge/IaC-Terraform%201.7+-blue?logo=terraform)](terraform)
[![Ansible](https://img.shields.io/badge/Config%20Management-Ansible-red?logo=ansible)](ansible)
[![CI/CD](https://img.shields.io/badge/CI%2FCD-GitHub%20Actions%20%26%20Jenkins-blueviolet?logo=github-actions)](jenkins)
[![Code Quality](https://img.shields.io/badge/Quality-SonarQube%20%2F%20SonarCloud-4b9cd3?logo=sonarqube)](.github/workflows)

Welcome to my DevOps & Cloud Engineering hands-on project! 👋 

This repository documents my journey taking a simple web application (**"To the Power of Math!"**) and deploying it onto Amazon Web Services (AWS) using tools: **Terraform**, **Ansible**, **GitHub Actions**, **Jenkins**, and **SonarQube/SonarCloud**.

To demonstrate both cloud architectures and foundational practices, I created **two different deployment tracks**— designed to run at **$0.00 infrastructure cost**.

---

## 💡 What Does This Project Do?

The application is a simple interactive calculator that computes `base ^ exponent` and stores the calculation history.

Instead of just clicking around in the AWS Web Console, everything in this project is automated using **Infrastructure as Code (IaC)** and **automated CI/CD pipelines**:

1. **Track A (Modern Serverless Track)**:
   - Built for the cloud: no servers to manage or patch.
   - Uses S3, CloudFront CDN, API Gateway, AWS Lambda (Python), and DynamoDB.
   - Automated with **GitHub Actions**, with built-in security scans (Checkov, TFLint, SonarCloud).

2. **Track B (Traditional Infrastructure & Config Management Track)**:
   - Built to demonstrate enterprise Linux administration and networking.
   - Provisions a custom AWS VPC and an Ubuntu EC2 instance using **Terraform**.
   - Automatically configures Nginx reverse proxy, Python virtual environment, Gunicorn systemd service, and firewall rules using **Ansible**.
   - Orchestrated through an automated **Jenkins** pipeline with **SonarQube** code quality checks.

---


---
## Deployment architecture
- Frontend - Static HTML, CSS, JavaScript · S3
- Amazon CloudFront - HTTPS delivery using private S3 origin access
- API Gateway HTTP API - POST /calculate
- AWS Lambda — Python 3.11
- Amazon DynamoDB - Math calculation records · partition key ID (String)

---
## 📐 Architecture Overview

```mermaid
flowchart TD

    subgraph TrackA["Track A: Serverless Architecture (Zero Server Maintenance)"]
        UserA["User / Browser"] -->|HTTPS| CF["AWS CloudFront CDN"]
        CF -->|Static Assets| S3["Private Amazon S3 Bucket"]

        UserA -->|POST /calculate| APIGW["Amazon API Gateway v2"]
        APIGW -->|Trigger| Lambda["AWS Lambda (Python 3.11)"]
        Lambda -->|Write result| DDB["Amazon DynamoDB Table"]

        GHA["GitHub Actions CI/CD"] -->|TFLint + Checkov + Sonar| TF_A["Terraform Apply"]
        TF_A -->|Deploys & Updates| S3
        TF_A -->|Deploys| APIGW
        TF_A -->|Deploys| Lambda
    end

    subgraph TrackB["Track B: Traditional Infrastructure (Compute & Configuration)"]
        UserB["User / Browser"] -->|HTTP :80| EC2["Ubuntu 22.04 EC2 (t2.micro)"]
        EC2 -->|Reverse Proxy| Nginx["Nginx Web Server"]
        Nginx -->|Port 5000| Gunicorn["Gunicorn / Flask App"]
        Gunicorn -->|Local Storage| DB["SQLite Database"]

        Jenkins["Jenkins Pipeline"] -->|SonarQube Quality Gate| TF_B["Terraform Provisioning"]
        TF_B -->|VPC + Subnet + Security Group + EC2| EC2

        Jenkins -->|Ansible Playbook| Ansible["Ansible Orchestration"]
        Ansible -->|Configure & Deploy| Nginx
        Ansible -->|Configure & Start| Gunicorn
    end
```
---

## 🔍 Track Comparison

| Feature | Track A (Serverless) | Track B (EC2 & Ansible) |
| :--- | :--- | :--- |
| **Why I built it** | To demonstrate modern, zero-maintenance cloud engineering | To demonstrate networking, server configuration, and Linux administration |
| **Hosting & Compute** | AWS Lambda (Python 3.11) + S3 + CloudFront | AWS EC2 (`t2.micro`) + Nginx Reverse Proxy |
| **Database** | DynamoDB (NoSQL, On-Demand) | SQLite on EBS (Relational) |
| **IaC Tool** | Terraform (`terraform/track1-serverless`) | Terraform (`terraform/track2-traditional-ec2`) |
| **Configuration** | Immutable Serverless | **Ansible** (`ansible/playbook.yml`) |
| **CI/CD Platform** | **GitHub Actions** (`.github/workflows`) | **Jenkins** (`jenkins/Jenkinsfile`) |
| **Code Quality** | SonarCloud + Checkov + TFLint | SonarQube Scanner |
| **Cost** | **$0.00** (Free forever tier) | **$0.00** (Within AWS 12-month free tier) |

---

## 💵 Zero-Cost Free-Tier Breakdown

I specifically chose these architectures so anyone can follow along and deploy this without spending money:

- **AWS Lambda**: 1,000,000 free requests per month (*Permanent Free Tier*).
- **Amazon DynamoDB**: 25 GB storage + 25 RCU/WCU free (*Permanent Free Tier*).
- **Amazon CloudFront**: 1 TB data transfer out per month (*Permanent Free Tier*).
- **Amazon S3**: 5 GB storage (*12-Month Free Tier*).
- **Amazon EC2**: 750 hours/month of `t2.micro` or `t3.micro` (*12-Month Free Tier*).
- **SonarQube & Jenkins**: Run locally or inside free Docker containers.

---

## 📁 Repository Structure

```
├── app/
│   ├── frontend/                 # Interactive HTML/CSS UI + config.js
│   └── backend/
│       ├── lambda/               # Serverless Python code for AWS Lambda
│       └── server/               # Flask + Gunicorn web app for EC2
├── terraform/
│   ├── track1-serverless/        # Terraform files for S3, CloudFront, Lambda, DynamoDB
│   └── track2-traditional-ec2/   # Terraform files for VPC, Subnet, SG, EC2
├── ansible/
│   ├── playbook.yml              # Ansible playbook to install & configure Nginx + App
│   └── ansible.cfg               # Ansible settings (SSH host key checking disabled for lab)
├── jenkins/
│   ├── Jenkinsfile               # Declarative 7-stage CI/CD pipeline
│   └── docker-compose-jenkins.yml# Spin up Jenkins + SonarQube with one command
└── .github/workflows/
    └── serverless-ci-cd.yml      # GitHub Actions workflow for Track A
```

---

## 🛠️ Step-by-Step Setup Guide

### Prerequisites
- An [AWS Account](https://aws.amazon.com/free/) (Free Tier)
- [Terraform CLI](https://developer.hashicorp.com/terraform/downloads) installed (v1.5+)
- [AWS CLI](https://aws.amazon.com/cli/) configured (`aws configure`)
- *(For Track B)* [Ansible](https://docs.ansible.com/ansible/latest/installation_guide/intro_installation.html) installed (or run via WSL/Linux)

---

### Option 1: Deploy Track A (Serverless)

1. Open your terminal and enter the serverless folder:
   ```bash
   cd terraform/track1-serverless
   ```

2. Initialize Terraform to download the AWS provider:
   ```bash
   terraform init
   ```

3. Preview the infrastructure:
   ```bash
   terraform plan
   ```

4. Apply the configuration (creates S3, DynamoDB, Lambda, API Gateway, and CloudFront):
   ```bash
   terraform apply -auto-approve
   ```

5. Connect the frontend with the newly created API and upload to S3:
   ```bash
   # Extract the API Gateway URL and S3 bucket name
   API_URL=$(terraform output -raw calculate_api_url)
   S3_BUCKET=$(terraform output -raw s3_bucket_name)

   # Write configuration file
   echo "window._APP_CONFIG = { API_URL: \"$API_URL\" };" > ../../app/frontend/config.js

   # Upload frontend files to S3
   aws s3 sync ../../app/frontend/ s3://$S3_BUCKET/
   ```

6. Copy the `cloudfront_domain_name` from Terraform's outputs and visit it in your web browser!

---

### Option 2: Deploy Track B (EC2 + Ansible + Jenkins)

1. Navigate to the EC2 Terraform directory:
   ```bash
   cd terraform/track2-traditional-ec2
   ```

2. Deploy the VPC and EC2 instance:
   ```bash
   terraform init
   terraform apply -auto-approve
   ```
   *Notice: Terraform automatically generates an SSH key (`ansible/id_rsa`) and an inventory file (`ansible/inventory.ini`).*

3. Run Ansible to configure the server:
   ```bash
   cd ../../ansible
   ansible-playbook -i inventory.ini playbook.yml
   ```
   Ansible will automatically connect via SSH, install Python, Nginx, configure firewall rules, set up the systemd service, and test the `/health` endpoint.

4. Open `http://<EC2_PUBLIC_IP>` in your browser to test the live application!

5. **Remember to clean up when you're done testing** so you don't keep instances running:
   ```bash
   cd ../terraform/track2-traditional-ec2
   terraform destroy -auto-approve
   ```

---

## 🛡️ CI/CD & Quality Checks

### 1. GitHub Actions (Track A)
To enable automated testing and deployment:
1. Fork or push this repository to GitHub.
2. In your GitHub repository, go to **Settings > Secrets and variables > Actions**.
3. Add your AWS keys:
   - `AWS_ACCESS_KEY_ID`
   - `AWS_SECRET_ACCESS_KEY`
   - *(Optional)* `SONAR_TOKEN` from SonarCloud.io.
4. Push to `main` branch to see the pipeline run linting, security scanning (Checkov), and automated deployment.

### 2. Jenkins & SonarQube (Track B)
To run Jenkins and SonarQube locally for testing:
```bash
cd jenkins
docker compose -f docker-compose-jenkins.yml up -d
```
- **Jenkins**: `http://localhost:8080`
- **SonarQube**: `http://localhost:9000`
- Point a Jenkins Pipeline item to [jenkins/Jenkinsfile](jenkins/Jenkinsfile).

---

## 📚 Key Learnings & Takeaways
- **Infrastructure as Code (IaC)**: Learned how to model real-world cloud resources cleanly and avoid manual console mistakes.
- **Security First**: Avoided hardcoded credentials, used IAM roles with least-privilege permissions, and kept S3 buckets private behind CloudFront OAC.
- **Config Management with Ansible**: Understood how Ansible automates server setup idempotently (can run multiple times without breaking).
- **Cost Awareness**: Gained practical experience designing production-like architectures while strictly respecting AWS Free Tier limits.

---

## 👤 Author
- **Shahid** — Cloud & DevOps Enthusiast
- Questions, feedback, or suggestions are always welcome!


##
root@floci-cloud:/opt/floci# ss -tlnp | grep 2200
root@floci-cloud:/opt/floci# nc -zv 127.0.0.1 2200
docker exec floci-aws-ec2-i-a3da05b90b1b872cc sh -c 'ps aux | grep [s]shd; which sshd'
1. Start sshd in the container:

bash
docker exec floci-aws-ec2-i-a3da05b90b1b872cc sh -c 'mkdir -p /run/sshd && ssh-keygen -A && /usr/sbin/sshd && ps aux | grep [s]shd'

2. Authorize your key. On your PC (WSL), print the public key derived from your private key: ssh-keygen -y -f ansible/id_rsa

Then on the LXC, paste that output into:

docker exec floci-aws-ec2-i-a3da05b90b1b872cc sh -c 'mkdir -p /root/.ssh && chmod 700 /root/.ssh && echo "PASTE_PUBLIC_KEY_HERE" >> /root/.ssh/authorized_keys && chmod 600 /root/.ssh/authorized_keys'

3. Check root login is permitted:
docker exec floci-aws-ec2-i-a3da05b90b1b872cc grep -E '^(PermitRootLogin|PubkeyAuthentication)' /etc/ssh/sshd_config

If PermitRootLogin is no, change it to prohibit-password and restart sshd (pkill sshd; /usr/sbin/sshd).

4. Retry from your PC:
ssh -i ansible/id_rsa -p 2200 root@192.168.1.33