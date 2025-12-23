# 🍿  TechOps Examples #267 - 13 Dec 2025

**From:** TechOps Examples <govardhana.mk@techopsexamples.com>
**Date:** Sat, 13 Dec 2025 13:46:25 +0000 (UTC)
**Message-ID:** <C_K_0T-ZQy6ZGP_4C8rBaA@geopod-ismtpd-17>

---

**[Upgrade](https://www.techopsexamples.com/upgrade)****  | ****[Advertise](https://www.techopsexamples.com/c/advertise-with-us)**

----------
**TechOps Examples**

**Hey — It's Govardhana MK **👋

Welcome to another technical edition.


----------

----------
**Every Tuesday** – You’ll receive a free edition with a byte-size use case, remote job opportunities, top news, tools, and articles.

**Every Thursday and Saturday **– You’ll receive a special edition with a deep dive use case, remote job opportunities, and articles.


----------

----------
👋 👋 A big thank you to today's sponsor **MINDSTREAM**

### Turn AI Into Extra Income

View image: (https://media.beehiiv.com/cdn-cgi/image/fit=scale-down,format=auto,onerror=redirect,quality=80/uploads/asset/file/feba62b8-adc0-415e-849d-df96ba689902/Make_Money_with_AI_Opt_2__1920_x_1080_.png?t=1763752068)
Follow image link: (https://www.mindstream.news/200-ideas-new?utm_medium=free-incentivized-signup&utm_source=beehiivads&utm_campaign=2DZNHNEHF4&utm_term=Version-G&_bhiiv=opp_eb049eff-2fad-4c8c-8b6c-0fc172cddc52_715dfee4&bhcl_id=19c6dedd-d14a-477c-b2c6-4dd2f2c64bef_5ed648ca-ee7b-4a57-92da-00bda099a0e5_e194e55c-99be-4d16-aa1b-24cea1c2a5a5)
Caption: 

You don’t need to be a coder to make AI work for you. Subscribe to [Mindstream](https://www.mindstream.news/200-ideas-new?utm_medium=free-incentivized-signup&utm_source=beehiivads&utm_campaign=2DZNHNEHF4&utm_term=Version-G&_bhiiv=opp_eb049eff-2fad-4c8c-8b6c-0fc172cddc52_715dfee4&bhcl_id=19c6dedd-d14a-477c-b2c6-4dd2f2c64bef_5ed648ca-ee7b-4a57-92da-00bda099a0e5_e194e55c-99be-4d16-aa1b-24cea1c2a5a5) and get 200+ proven ideas showing how real people are using ChatGPT, Midjourney, and other tools to earn on the side.

From small wins to full-on ventures, this guide helps you turn AI skills into real results, without the overwhelm.

[Get Your Free Guide](https://www.mindstream.news/200-ideas-new?utm_medium=free-incentivized-signup&utm_source=beehiivads&utm_campaign=2DZNHNEHF4&utm_term=Version-G&_bhiiv=opp_eb049eff-2fad-4c8c-8b6c-0fc172cddc52_715dfee4&bhcl_id=19c6dedd-d14a-477c-b2c6-4dd2f2c64bef_5ed648ca-ee7b-4a57-92da-00bda099a0e5_e194e55c-99be-4d16-aa1b-24cea1c2a5a5)


----------

----------
##### 👀 **Remote Jobs**

* **LI FI** is hiring a [**Senior DevOps Engineer**](https://jobs.ashbyhq.com/li.fi/551a9a67-6a39-484c-a952-8441a3b5f6d9)

Remote Location: EMEA



* **Raven **is hiring a [**Senior Platform Engineer(DevOps)**](https://jobs.clanx.ai/o/senior-platform-engineerdevops-remote)

Remote Location: India



##### 📚️ **Resources**

* [**Automating Cross-Region Backups in AWS with Terraform**](https://devopsonthetrail.com/automating-cross-region-backups-in-aws-with-terraform/)

* [**10K Docker images spray live cloud creds across the internet**](https://www.theregister.com/2025/12/11/docker_hub_secrets_leak/)

* [**Why we migrated from Terraspace to Terramate: A technical journey**](https://medium.com/alan/why-we-migrated-from-terraspace-to-terramate-a-technical-journey-91a6d667f6ec)


----------

----------
Looking to promote your company, product, service, or event to **58,000+** Cloud Native Professionals? Let's work together. [**Advertise With Us**](https://www.techopsexamples.com/c/advertise-with-us)


----------

----------
### 🧠** ****DEEP DIVE USE CASE**

#### **Kubernetes Sidecar Containers Practical Guide with Architecture Designs**

While sidecar containers are widely talked about in the Kubernetes world, I’ve seen many engineers confuse them with init containers. Both run inside the same pod, but their purpose and behavior are not the same.

Init containers run before your main app starts. They finish one by one. If even one fails, your pod won’t start.

View image: (https://media.beehiiv.com/cdn-cgi/image/fit=scale-down,format=auto,onerror=redirect,quality=80/uploads/asset/file/a2c7e568-db8a-47ea-bed2-2febf4b08c70/1.png?t=1765602838)
Caption: 

Real cases I’ve used:

* Waiting for a MySQL database to become reachable using a `curl` or `nc` based script.

* Copying static configuration files into a shared volume that the app will mount.

* Pulling secrets from Vault, decoding them, and storing them into a mounted path.

* Fixing volume permissions before the app mounts it as read-write.

They are ideal for blocking setup logic, especially when you want to isolate it in purpose built images rather than adding logic to the app itself.

View image: (https://media.beehiiv.com/cdn-cgi/image/fit=scale-down,format=auto,onerror=redirect,quality=80/uploads/asset/file/716dd0b0-403f-429d-935d-402f0247ee92/2.png?t=1765602844)
Caption: 

Sidecars run alongside your app container and stay alive throughout the pod lifecycle. They share volumes and network with the app and are designed to offload operational work.

Real cases I’ve implemented:

* A log shipper like Fluent Bit reading app logs from a shared volume and pushing to Loki.

* A cert-refresh agent that talks to cert-manager and injects renewed TLS certs without restarting the app.

* An Envoy proxy sidecar that adds mTLS, retries, and metrics in a service mesh setup.

* A backup sidecar that syncs files to S3 every few minutes while the app keeps writing to disk.

The key here is that sidecars are not startup helpers. They are co-runners. They support the app at runtime by handling things the app shouldn’t be bothered with.

This difference is important before we move forward to understand:

1. Kubernetes Sidecar Architecture

2. Service Mesh Sidecar Use Case Example

3. How to Get the Best Out of Sidecars

#### **1. Kubernetes Sidecar Architecture**


----------

----------
🔴 **[Get my DevOps & Kubernetes ebooks!](https://govardhanamk.gumroad.com/)** (free for Premium Club and Personal Tier newsletter subscribers)


----------

———————————————————————————

Upgrade to Paid to read the rest.

Become a paying subscriber to get access to this post and other subscriber-only content.

Upgrade: https://www.techopsexamples.com/upgrade

———

You are reading a plain text version of this post. For the best experience, copy and paste this link in your browser to view the post online:
https://www.techopsexamples.com/p/kubernetes-sidecar-containers-practical-guide-with-architecture-designs

