# 🍿  TechOps Examples #268 - 16 Dec 2025

**From:** TechOps Examples <govardhana.mk@techopsexamples.com>
**Date:** Tue, 16 Dec 2025 13:45:46 +0000 (UTC)
**Message-ID:** <jDdF7YSSQ2CeUJESQjMPuw@geopod-ismtpd-canary-0>

---

_**[Upgrade](https://www.techopsexamples.com/upgrade)**_**  | **_**[Advertise](https://www.techopsexamples.com/c/advertise-with-us)**_

----------
**TechOps Examples**

**Hey — It's Govardhana MK **👋

Welcome to another technical edition.


----------

----------
**Every Tuesday** – You’ll receive a free edition with a byte-size use case, remote job opportunities, top news, tools, and articles.

**Every Thursday and Saturday **– You’ll receive a special edition with a deep dive use case, remote job opportunities and articles.


----------

----------
👋 👋 A big thank you to today's sponsor **MINDSTREAM**

### Turn AI Into Extra Income

View image: (https://media.beehiiv.com/cdn-cgi/image/fit=scale-down,format=auto,onerror=redirect,quality=80/uploads/asset/file/feba62b8-adc0-415e-849d-df96ba689902/Make_Money_with_AI_Opt_2__1920_x_1080_.png?t=1763752068)
Follow image link: (https://www.mindstream.news/200-ideas-new?utm_medium=free-incentivized-signup&utm_source=beehiivads&utm_campaign=2DZNHNEHF4&utm_term=Version-G&_bhiiv=opp_23ae0383-9303-483f-949a-64157ef213b0_715dfee4&bhcl_id=17d60182-cf8e-438f-8c9a-0841983e49e4_5ed648ca-ee7b-4a57-92da-00bda099a0e5_e194e55c-99be-4d16-aa1b-24cea1c2a5a5)
Caption: 

You don’t need to be a coder to make AI work for you. Subscribe to [Mindstream](https://www.mindstream.news/200-ideas-new?utm_medium=free-incentivized-signup&utm_source=beehiivads&utm_campaign=2DZNHNEHF4&utm_term=Version-G&_bhiiv=opp_23ae0383-9303-483f-949a-64157ef213b0_715dfee4&bhcl_id=17d60182-cf8e-438f-8c9a-0841983e49e4_5ed648ca-ee7b-4a57-92da-00bda099a0e5_e194e55c-99be-4d16-aa1b-24cea1c2a5a5) and get 200+ proven ideas showing how real people are using ChatGPT, Midjourney, and other tools to earn on the side.

From small wins to full-on ventures, this guide helps you turn AI skills into real results, without the overwhelm.

[Get Your Free Guide](https://www.mindstream.news/200-ideas-new?utm_medium=free-incentivized-signup&utm_source=beehiivads&utm_campaign=2DZNHNEHF4&utm_term=Version-G&_bhiiv=opp_23ae0383-9303-483f-949a-64157ef213b0_715dfee4&bhcl_id=17d60182-cf8e-438f-8c9a-0841983e49e4_5ed648ca-ee7b-4a57-92da-00bda099a0e5_e194e55c-99be-4d16-aa1b-24cea1c2a5a5)


----------

----------
### **IN TODAY'S EDITION**

##### 🧠 **Use Case**

* How to Automatically Block Suspicious Traffic in AWS



##### 👀 **Remote Jobs**

* **Metabase **is hiring a [**Senior SRE/DevOps Engineer**](https://jobs.lever.co/metabase/1b702919-4d0b-4085-baec-8947f9b7e4ee)

Remote Location: Worldwide



* **Espresso Systems** is hiring a [**DevOps Engineer**](https://jobs.lever.co/Espresso/928cd4da-e76d-4d6a-ba58-fba57e6ae81a)

Remote Location: Worldwide



##### 📚️ **Resources**

* [**What's Wrong with Kubernetes Today**](https://www.devzero.io/blog/whats-wrong-with-kubernetes-today)

* [**How we deploy the largest GitLab instance 12 times daily**](https://about.gitlab.com/blog/continuously-deploying-the-largest-gitlab-instance/)

* [**Learning Project: Implementing a secure serverless architecture on AWS using Terraform**](https://github.com/rayanoss/secure-serverless-aws-terraform)


----------

----------
If you’re not a subscriber, here’s what you missed last week.

View image: (https://media.beehiiv.com/cdn-cgi/image/fit=scale-down,format=auto,onerror=redirect,quality=80/uploads/asset/file/271de82a-4fd5-48b9-9ff3-39de215fad58/1.png?t=1765866678)
Follow image link: (https://www.techopsexamples.com/p/understanding-kube-proxy-modes)
Caption: 

[**Understanding Kube Proxy Modes**](https://www.techopsexamples.com/p/understanding-kube-proxy-modes)

[**Kubernetes Sidecar Containers Practical Guide with Architecture Designs**](https://www.techopsexamples.com/p/kubernetes-sidecar-containers-practical-guide-with-architecture-designs)

To receive all the full articles and support TechOps Examples, consider subscribing:

**[One-time 25% OFF on all annual plans of memberships. Closes Soon.](https://www.techopsexamples.com/upgrade)**


----------

----------
### 🧠** USE CASE**

#### **How to Automatically Block Suspicious Traffic in AWS**

As a cloud engineer, you are forced to think about blocking traffic when systems start slowing down for the wrong reasons. It could be a small DDoS, a bot attack, credential stuffing, or a misbehaving crawler burning through resources. 

When the same sources keep hitting critical endpoints, blocking suspicious traffic is often the only practical way to keep the service stable.

#### **Basic IP Blocker Architecture**

When you are able to clearly identify the source IPs and they are only a handful, the solution does not need to be complicated. In this situation, the design can be as simple as stopping traffic as early as possible, before it reaches application compute.

View image: (https://media.beehiiv.com/cdn-cgi/image/fit=scale-down,format=auto,onerror=redirect,quality=80/uploads/asset/file/8d649acf-4950-4283-af7d-7beefbd514a7/1.png?t=1765855786)
Caption: Basic IP blocker architecture

Using existing network and load balancer controls inside the VPC is often enough to cut off the noise and stabilize the system quickly. This is usually the first pattern teams reach for when the problem is known, contained, and needs an immediate response.

When traffic patterns start changing constantly, source IPs are no longer predictable, and manual blocks stop scaling, automation becomes the only workable next step.

#### **Automation Workflow**

View image: (https://media.beehiiv.com/cdn-cgi/image/fit=scale-down,format=auto,onerror=redirect,quality=80/uploads/asset/file/12c98693-7733-4d54-9c76-5eb21e865f7a/2.png?t=1765855812)
Caption: 

##### **How this automation is implemented**

* **Detect and trigger**
GuardDuty flags suspicious activity like scans, brute force, or bot abuse and sends the event through Security Hub into EventBridge.

* **Standardize the response**
EventBridge starts a Step Functions workflow so every suspicious IP is handled the same way, without manual judgment during an incident.

* **Record before blocking**
The source IP and finding details are stored to avoid duplicate blocks and to keep a simple audit trail.

* **Block at the network layer**
A dedicated AWS Network Firewall rule group is updated to drop traffic from that IP before it reaches workloads.

* **Notify, don’t interrupt**
Engineers get notified about what was blocked, but the system works without waiting for human action.

#### **Practical nuances**

* Start with high confidence findings only.

* Always add expiry to automatic blocks.

* Make sure the firewall actually sees the traffic.

* Keep dynamic blocks separate from static rules.

This keeps the system effective under attack without adding operational overhead.

Tweet:  (https://twitter.com/techopsexamples/status/2000364967732941239)












----------

----------
🔴 **[Get my DevOps & Kubernetes ebooks!](https://govardhanamk.gumroad.com/)** (free for Premium Club and Personal Tier newsletter subscribers)


----------

----------
Looking to promote your company, product, service, or event to 58,000+ DevOps and Cloud Professionals? Let's work together.

ADVERTISE WITH US → (https://www.techopsexamples.com/c/advertise-with-us)


----------
———

You are reading a plain text version of this post. For the best experience, copy and paste this link in your browser to view the post online:
https://www.techopsexamples.com/p/how-to-automatically-block-suspicious-traffic-in-aws

