# 🍿  TechOps Examples #266 - 11 Dec 2025

**From:** TechOps Examples <govardhana.mk@techopsexamples.com>
**Date:** Thu, 11 Dec 2025 13:46:15 +0000 (UTC)
**Message-ID:** <EwQO5S8sQneH18P7DIp1FQ@geopod-ismtpd-2>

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
View image: (https://media.beehiiv.com/cdn-cgi/image/fit=scale-down,format=auto,onerror=redirect,quality=80/uploads/asset/file/8ac6cc7d-ea4f-449b-9f00-c0b1847d982b/logo.png?t=1760766133)
Follow image link: (https://kedify.io/book-demo?utm_source=techopsexamples&utm_medium=referral&utm_campaign=predictive_autoscaling_10off)
Caption: 

[**Kedify: Smarter Kubernetes Autoscaling — Live Demo**](https://kedify.io/book-demo?utm_source=techopsexamples&utm_medium=referral&utm_campaign=predictive_autoscaling_10off)

Struggling with cloud spend or unpredictable traffic?

In this 15-minute live demo, you’ll see how teams use Kedify to:

* **Cut cloud costs by 30–40%**

* Eliminate cold starts with **predictive autoscaling**

* **Stabilize HTTP, gRPC, and realtime workloads**

* Prevent performance incidents before they happen

Built and maintained by the **founding team behind KEDA**, Kedify gives you production-grade autoscaling without the engineering overhead.

 Book Your Free Demo →  (https://kedify.io/book-demo?utm_source=techopsexamples&utm_medium=referral&utm_campaign=predictive_autoscaling_10off)


----------

----------
##### 👀 **Remote Jobs**

* **Oscilar **is hiring a [**Sr./Staff - Infrastructure/Site Reliability Engineer (SRE)**](https://jobs.ashbyhq.com/oscilar/41bf0f36-fc46-4bad-940b-58ca82b09989)

Remote Location: Worldwide



* **Bespoke Labs** is hiring a [**Senior Devops/Backend Engineer (Contract)**](https://jobs.ashbyhq.com/bespokelabs/824c4751-e785-4c39-b3b5-66e2206b1fcf)

Remote Location: Worldwide



##### 📚️ **Resources**

* [**I can’t recommend Grafana anymore**](https://henrikgerdes.me/blog/2025-11-grafana-mess/)

* [**Scanning 5.6 million public GitLab repositories for secrets**](https://trufflesecurity.com/blog/scanning-5-6-million-public-gitlab-repositories-for-secrets)


----------

----------
**TOGETHER WITH THE BEEHIIV**

### You can (easily) launch a newsletter too

View image: (https://media.beehiiv.com/cdn-cgi/image/fit=scale-down,format=auto,onerror=redirect,quality=80/uploads/asset/file/e74e840b-ccc9-4bf2-9f73-da75db5038f5/image__7_.png?t=1764098140)
Follow image link: (http://www.beehiiv.com/splash?utm_medium=cpc&utm_source=beehiiv_ad_network&utm_content=V2&utm_source_platform=newsletter&utm_campaign=Q42025-BL-2DZNHNEHF4-techops_examples&utm_term=CPC&_bhiiv=opp_3ea08325-e26f-4cba-a502-b3de5a5deff7_ebb56c0d&bhcl_id=b898d82e-a8e8-4aab-a8a2-a96922f04b0a_5ed648ca-ee7b-4a57-92da-00bda099a0e5_e194e55c-99be-4d16-aa1b-24cea1c2a5a5)
Caption: 

This newsletter you couldn’t wait to open? It runs on [beehiiv](http://www.beehiiv.com/splash?utm_medium=cpc&utm_source=beehiiv_ad_network&utm_content=V2&utm_source_platform=newsletter&utm_campaign=Q42025-BL-2DZNHNEHF4-techops_examples&utm_term=CPC&_bhiiv=opp_3ea08325-e26f-4cba-a502-b3de5a5deff7_ebb56c0d&bhcl_id=b898d82e-a8e8-4aab-a8a2-a96922f04b0a_5ed648ca-ee7b-4a57-92da-00bda099a0e5_e194e55c-99be-4d16-aa1b-24cea1c2a5a5) — the absolute best platform for email newsletters.

Our editor makes your content look like Picasso in the inbox. Your website? Beautiful and ready to capture subscribers on day one.

And when it’s time to monetize, you don’t need to duct-tape a dozen tools together. Paid subscriptions, referrals, and a (super easy-to-use) global ad network — it’s all built in.

beehiiv isn’t just the best choice. It’s the only choice that makes sense.

[Start free today. No credit card required](http://www.beehiiv.com/splash?utm_medium=cpc&utm_source=beehiiv_ad_network&utm_content=V2&utm_source_platform=newsletter&utm_campaign=Q42025-BL-2DZNHNEHF4-techops_examples&utm_term=CPC&_bhiiv=opp_3ea08325-e26f-4cba-a502-b3de5a5deff7_ebb56c0d&bhcl_id=b898d82e-a8e8-4aab-a8a2-a96922f04b0a_5ed648ca-ee7b-4a57-92da-00bda099a0e5_e194e55c-99be-4d16-aa1b-24cea1c2a5a5)






----------

----------
### 🧠** ****DEEP DIVE USE CASE**

#### **Understanding Kube Proxy Modes**

When you call a Kubernetes Service, you never think about which Pod will receive the request or how the traffic finds it. You just hit a ClusterIP or NodePort and expect the cluster to “do the right thing”. That “right thing” is mostly the work of **kube-proxy**.

View image: (https://media.beehiiv.com/cdn-cgi/image/fit=scale-down,format=auto,onerror=redirect,quality=80/uploads/asset/file/79826507-5212-49ab-ad48-1fb14e2f9139/0.png?t=1765431024)
Caption: Kubernetes architecture

At a high level, every worker node runs kube-proxy. It watches the API server for Service and Endpoint/EndpointSlice updates and programs the node’s networking layer so that Service virtual IPs exist, traffic to those IPs is load balanced to the correct Pod IPs, and changes are applied automatically as Pods appear or disappear.

Kube-proxy can implement this routing in different ways, called **proxy modes**. In practice you’ll mostly see:

1. Iptables Proxy Mode

2. User Space Proxy Mode

3. IPVS Proxy Mode

#### **Iptables Proxy Mode**

kube-proxy programs iptables DNAT rules on every node. These rules map a Service ClusterIP or NodePort to the Pod IPs. **Traffic never touches kube-proxy after rules are written. The Linux kernel handles everything through connection tracking.**

View image: (https://media.beehiiv.com/cdn-cgi/image/fit=scale-down,format=auto,onerror=redirect,quality=80/uploads/asset/file/f5f19ce0-9f24-482f-9744-ecc4ada44a2d/1.png?t=1765431030)
Caption: 

##### **What kube-proxy actually does on the node**

Watches the API server for: Service objects, Endpoints or EndpointSlice objects

Generates iptables rule chains like: `KUBE-SERVICES, KUBE-NODEPORTS, KUBE-SEP-xxxx` (service endpoints), `KUBE-SVC-xxxx` (service VIP rules)

Injects these chains into the node’s **PREROUTING** and **OUTPUT** tables. So the node becomes “aware” of all Service virtual IPs and all Pod backends.

##### **Practical nuances that actually matter**

* **Rule explosion in large clusters**
Thousands of Services or rapidly changing Endpoints make rule updates slow. kube-proxy may spike CPU during heavy churn.

* **Failover isn’t instant**
If a Pod dies, traffic may still hit it for a short time until kube-proxy rewrites the rules. Applications may see brief 502/503 errors.

* **Debugging is straightforward**
You can inspect every routing decision with: _iptables -t nat -L KUBE-SERVICES -n --line-numbers_

* **NodePort behavior is transparent**
All NodePort rewrites live under `KUBE-NODEPORTS`, making it easy to trace external-to-pod traffic.

* **Not ideal for very large clusters**
If you have thousands of Services, heavy HPA, or frequent rollouts, iptables may struggle to keep up.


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
https://www.techopsexamples.com/p/understanding-kube-proxy-modes

