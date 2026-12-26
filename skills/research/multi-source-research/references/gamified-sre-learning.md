# Gamified SRE Learning Resources for Indian Learners

Curated list of hands-on, game-based platforms for learning SRE/Kubernetes/observability skills. All free or free-tier accessible from India.

## Core Platforms (Start Here)

| Platform | Format | Focus Areas | Cost | Evidence Grade |
|----------|--------|-------------|------|----------------|
| **K8sQuest** | CLI game, 50 missions across 5 worlds | Troubleshooting, debugging, progressive challenges | Free (Apache-2.0) | A |
| **K8sGames** | Browser 3D simulator | Campaign (20 levels), Chaos mode, Sandbox, Architecture Advisor | Free | A |
| **SadServers** | "LeetCode for DevOps" — Linux fault scenarios | Linux troubleshooting, instant feedback | Free tier | A |
| **SnowOps Night Shift** | Incident reading practice | Real command output/logs, root cause ID, weekly shifts | Free, no account | A |
| **Kubernetes Mastery Path** | Interactive curriculum, 24 modules | CKA/CKAD prep, hands-on labs, MCQ quizzes | Free | A |

## Chaos Engineering Practice

| Platform | Format | Focus | Cost | Grade |
|----------|--------|-------|------|-------|
| **Litmus ChaosHub** | 100+ pre-built chaos experiments | Pod deletion, network latency, CPU stress, disk fill | Free (CNCF) | A |
| **Chaos Mesh** | K8s-native chaos platform with visual dashboard | Pod, network, DNS, HTTP, stress, JVM, kernel chaos | Free (CNCF) | A |
| **KubeInvaders** | Space Invaders style pod chaos game | Pod deletion chaos, resilience testing | Free | A |
| **AWS FIS** | Managed chaos engineering | EKS pod/container/node failures, AZ outage sim | USD 0.10/action-min | A |

## Incident Simulation Labs

| Lab | Format | Scenarios | Cost | Grade |
|-----|--------|-----------|------|-------|
| **K8s Incident Lab** (DecodingTheDevOps) | `./lab.sh start N` on kind | CreateContainerConfigError, OOMKilled, CrashLoopBackOff | Free | A |
| **K8s Troubleshooting Lab** (DecodingTheDevOps) | 2 free incidents on kind | Workload startup failures, config issues | Free | A |
| **SRE CrashLoopBackOff Exercise** (JosueCross) | Clean-room incident response | Observe→hypothesize→investigate→fix→verify | Free | A |
| **Production K8s Troubleshooting** (JumpToTech) | Worker node failure, cascade failures | Observability, incident response, RCA | Free | A |
| **10 Hands-on K8s Debugging Labs** (DocDiesel) | Browser-based | CrashLoopBackOff, OOMKilled, Ingress, RBAC, PVC | Free | A |

## Free Cloud Tiers for Practice

| Provider | Offering | Best For | Grade |
|----------|----------|----------|-------|
| **Oracle Cloud (OCI) Always Free** | 2 OCPUs, 12 GB ARM, 200 GB block, 10 TB egress, free OKE control plane | **Best overall** — real K8s, CPU-only labs | A |
| **Google Cloud (GKE)** | $74.40/mo credits = 1 free Autopilot/zonal cluster | GKE-specific features, Workload Identity | A |
| **Azure (AKS)** | Free control plane + 12 months Standard tier free | Azure-specific, hybrid scenarios | A |
| **Local (kind/k3d/minikube/k3s/MicroK8s)** | Full K8s locally, offline | **80% of labs** — zero cost, fastest iteration | A |

## Recommended Sequence for 8th Semester → First Job

```
Dec 2026 (Now)          Jan–Mar 2027           Apr–Jun 2027          Jul–Dec 2027
────────────────────────────────────────────────────────────────────────────────
SRE Labs Challenge 01   │  SadServers Linux    │  KodeKloud K8s      │  SRE Labs
(Ship monitoring stack) │  troubleshooting     │  (break/fix clusters)│  Challenge 02 +
                        │  (daily 30 min)      │  Terraform modules  │  1:1 mentorship
                        │                      │                     │
Abhishek Veeramalla     │  OwnYourCareer       │  Build: Deploy a    │  Define SLIs/SLOs
Linux + Docker + K8s    │  Stage 1–2 decisions │  web app on K8s     │  for it, calculate
playlist (2x speed)     │  (depth > breadth)   │  with Prom/Grafana  │  error budget,
                        │                      │  + Loki + Tempo     │  mock postmortem
                        │                      │                     │
HCL Internal:           │  HCL Internal:       │  HCL Internal:      │  HCL Internal:
Volunteer for on-call   │  Shadow SRE team     │  Automate a toil    │  Request SRE
shadow / incident review│  (ask manager)       │  task in your team  │  lateral transfer
```

## Indian Community Spaces

| Community | Format | Focus | Access |
|-----------|--------|-------|--------|
| **Kubernetes Bangalore (K8sBLR)** | Meetup + Slack | Largest, monthly meetups | meetup.com/kubernetes-india-meetup |
| **Kubernetes Pune** | Meetup | Beginner-friendly | meetup.com/kubernetes-pune/ |
| **Cloud Native Bangalore** | CNCF official | KCD Bangalore, KubeCon satellites | community.cncf.io/cloud-native-bangalore/ |
| **KCD India** | Community-run | Bangalore, Chennai, Pune, Delhi, Kochi | 2026 includes AI/ML tracks |
| **KubeCon India 2027** | Conference | Bengaluru, Sept 2027 | events.linuxfoundation.org/kubecon-cloudnativecon-india/ |
| **PyData Bangalore/Delhi** | Meetup | ML, MLOps, data engineering on K8s | meetup.com |
| **CNCF Slack** | Slack | #kubernetes-india, #kubeflow, #kserve, #kubestellar-dev | slack.cncf.io |
| **Kubernetes Slack** | Slack | #sig-contribex, #sig-scheduling, #sig-storage | slack.k8s.io |
| **LFX Mentorship CNCF** | Mentorship | Spring/Summer/Fall terms, Indians well-represented | mentorship.lfx.linuxfoundation.org |

## Portfolio Projects Using These Resources

1. **"From CrashLoop to SLO: A GameDay Report"** — LitmusChaos + Grafana + blameless postmortem
2. **"Serving Llama-3-8B at 50% Lower Cost: vLLM + KEDA HPA + Token Caching"** — Model serving infra
3. **"GPU Cluster Observability on a Budget: DCGM + Prometheus + MIG Partitioning Demo"** — CPU-feasible
4. **Bonus:** **"K8sQuest Mission 47 Writeup: RBAC Misconfiguration in Production"** — Deep troubleshooting narrative

## Key Principle

**Build breakable things. Document fixes. That's the portfolio.**

Every repo needs:
- Problem statement
- Architecture diagram (Mermaid)
- Setup steps
- A failure you hit and fixed
- Measured results
- 3-5 minute Loom walkthrough

> [!danger] Never title a project with a result you have not measured
> The earlier research proposes "Serving Llama-3-8B at 50% Lower Cost" before any measurement. Unverifiable metrics are one of the most common complaints in resume roasts.